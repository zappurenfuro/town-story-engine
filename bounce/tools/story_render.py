"""Render a segmented story clip end to end.

    python bounce/tools/story_render.py <clip_dir> [--res 540x960] [--samples 12] [--quality preview|final]
                                        [--segs 0,3,5] [--only-post]

<clip_dir>/story.py defines SEGMENTS and build(index); timings.json holds word times; audio/vo.wav the voice.
Steps: each segment -> run.py (frames in <clip>/segs/<i>/frames) -> joined into <clip>/frames (absolute numbering)
-> word captions (1-2 words, just below the middle) -> sfx.json from the segments' "sfx" effects + impacts
-> audio mix (audio_tools/mix.py) -> <clip>/out.mp4.
"""
import argparse
import glob
import importlib.util
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
ROOT = os.path.dirname(B)
sys.path.insert(0, HERE)
import post  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("clip")
ap.add_argument("--res", default="540x960")
ap.add_argument("--samples", type=int, default=12)
ap.add_argument("--quality", default=None)
ap.add_argument("--segs", default=None)
ap.add_argument("--only-post", action="store_true")
ap.add_argument("--ambience", action="store_true", help="add per-set ambience beds (off by default: user 2026-11-18)")
ap.add_argument("--segdir", default="segs", help="folder (inside the clip) for segment frames: use segs_final for finals so previews never overwrite them")
ap.add_argument("--jobs", type=int, default=3, help="segments rendered at the same time")
ap.add_argument("--grade", default="vivid", help="colour grade preset from grade.py, or none")
ap.add_argument("--cpu-post", action="store_true", help="old grade/captions/encode chain through PNG files (fallback)")
ap.add_argument("--music-db", default="21", help="music bed level under the voice, dB")
args = ap.parse_args()
clip = os.path.abspath(args.clip)

spec = importlib.util.spec_from_file_location("story", os.path.join(clip, "story.py"))
story = importlib.util.module_from_spec(spec)
spec.loader.exec_module(story)
FPS = story.FPS
segs = list(range(len(story.SEGMENTS))) if not args.segs else [int(s) for s in args.segs.split(",")]

import time
_T0 = time.time()


def _lap(what):
    print("[time] %-22s %6.1fs" % (what, time.time() - _T0), flush=True)


def _cuda():
    try:
        import torch
        return torch.cuda.is_available()
    except Exception:
        return False


GPU_POST = (not args.cpu_post) and args.grade != "none" and _cuda()

# ------------------------------------------------------------------ 1. render segments
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
futs, pool = {}, None


def render_seg(i):
    out = os.path.join(clip, args.segdir, str(i))
    cmd = [sys.executable, os.path.join(B, "run.py"), os.path.join(clip, "story.py"), "--fps", str(FPS),
           "--res", args.res, "--samples", str(args.samples), "--sheet-only", "--out", out]
    if args.quality:
        cmd += ["--quality", args.quality]
    env = dict(os.environ, SEG=str(i))
    r = subprocess.run(cmd, env=env, capture_output=True, text=True)
    ok = "done ->" in r.stdout
    print("segment %d %s %s" % (i, story.SEGMENTS[i][0], "ok" if ok else "FAILED"), flush=True)
    if not ok:
        print(r.stdout[-2000:], r.stderr[-2000:], flush=True)
    return ok


if not args.only_post:
    pool = ThreadPoolExecutor(max(1, args.jobs))
    futs = {i: pool.submit(render_seg, i) for i in segs}
    if not GPU_POST:                           # old chain: wait for every segment first. GPU post streams instead (below)
        if not all(f.result() for f in futs.values()):
            sys.exit(1)
        _lap("segments rendered")


def seg_done(i):
    """Block until segment i has its frames (GPU post starts grading the first beats while later ones still render)."""
    if i in futs and not futs[i].result():
        raise SystemExit("segment %d failed to render" % i)


# ------------------------------------------------------------------ word captions data (one word at a time, lowercase)
tm = json.load(open(os.path.join(clip, "timings.json")))
words, times = tm["words"], tm["times"]
cp = os.path.join(clip, "captions.json")       # a dub (tools/dub.py): staging keeps the source words, captions
if os.path.exists(cp):                         # show the spoken language
    c = json.load(open(cp, encoding="utf8"))
    words, times = c["words"], c["times"]
caps = []
for k, w in enumerate(words):
    t0 = times[k][0]
    t1 = times[k + 1][0] if k + 1 < len(words) else tm["duration"]
    text = w.strip('".,!?;:\u00bf\u00a1\u2026').lower()
    if text:
        caps.append([t0, t1, text, "word"])
data = dict(fps=FPS, captions=caps, effects=[])

import foley  # noqa: E402


def foley_pass(wait):
    """sfx.json / amb.json from every segment's bake. wait=True blocks on each segment (GPU post runs this in a thread)."""
    sfx, amb, prev_set = [], [], None
    for i, (name, t0, t1, set_name, fn) in enumerate(story.SEGMENTS):
        if wait:
            seg_done(i)
        f0, f1 = story.frames_of(t0, t1)
        bake = json.load(open(os.path.join(clip, args.segdir, str(i), "bake.json")))
        base = f0 / FPS
        fx, bed = foley.segment(bake, base, set_name, prev_set)
        sfx += fx
        if bed and args.ambience:          # ambience beds read as hiss/noise to the user: off unless asked for
            amb.append(bed)
        prev_set = set_name
        for e in bake.get("effects", []):
            if e["kind"] == "sfx":
                sfx.append([round(base + e["t"], 3), e["name"], e.get("gain", 1.0), e.get("dur")])
    sfx.sort(key=lambda e: e[0])
    json.dump(sfx, open(os.path.join(clip, "sfx.json"), "w"))
    json.dump(amb, open(os.path.join(clip, "amb.json"), "w"))


MIX = [sys.executable, os.path.join(ROOT, "audio_tools", "mix.py"), "%.3f" % tm["duration"]]
MIX_KW = dict(cwd=clip, env=dict(os.environ, MUSIC_DB=args.music_db))

if GPU_POST:
    # ------------------------------------------------------------ one streaming pass: render || grade + captions + encode
    import threading
    import post_gpu
    cache, lock = {}, threading.Lock()

    def seg_src(i):
        with lock:
            if i not in cache:
                seg_done(i)
                cache[i] = sorted(glob.glob(os.path.join(clip, args.segdir, str(i), "frames", "*.png")))
            return cache[i]

    pairs = []
    for i, (name, t0, t1, set_name, fn) in enumerate(story.SEGMENTS):
        f0, f1 = story.frames_of(t0, t1)
        n = len(sorted(glob.glob(os.path.join(clip, args.segdir, str(i), "frames", "*.png")))) if i not in futs else f1 - f0
        if n != f1 - f0:
            print("segment %d has %d frames, expected %d" % (i, n, f1 - f0))
        pairs += [((lambda i=i, k=k: seg_src(i)[min(k, len(seg_src(i)) - 1)]), f0 + k + 1) for k in range(f1 - f0)]
    err = []

    def audio():
        try:
            foley_pass(True)
            _lap("segments rendered")
            if subprocess.run(MIX, **MIX_KW).returncode:
                err.append("audio mix failed")
            _lap("audio mixed")
        except BaseException as e:             # reported after the frames are done
            err.append(repr(e))

    at = threading.Thread(target=audio)
    at.start()
    silent = os.path.join(clip, "silent.mp4")
    post_gpu.run(pairs, caps, FPS, args.grade, silent, clip)
    _lap("grade + captions + encode (GPU)")
    at.join()
    if err:
        sys.exit("; ".join(err))
    out = os.path.join(clip, "out.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", os.path.join(clip, "audio", "final_audio.wav"),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    _lap("mux")
    print("done ->", out)
    sys.exit(0)

# ------------------------------------------------------------------ 2. join frames (old chain, PNG files all the way)
fdir = os.path.join(clip, "frames")
os.makedirs(fdir, exist_ok=True)
for f in glob.glob(os.path.join(fdir, "*.png")):
    os.remove(f)
pairs = []
for i, (name, t0, t1, set_name, fn) in enumerate(story.SEGMENTS):
    f0, f1 = story.frames_of(t0, t1)
    src = sorted(glob.glob(os.path.join(clip, args.segdir, str(i), "frames", "*.png")))
    if len(src) != f1 - f0:
        print("segment %d has %d frames, expected %d" % (i, len(src), f1 - f0))
    for k, s in enumerate(src[: f1 - f0]):
        pairs.append((s, os.path.join(fdir, "%04d.png" % (f0 + k + 1))))
foley_pass(False)
if args.grade != "none":
    import grade
    grade.grade_files([(s, d) for s, d in pairs], args.grade)
else:
    for s, d in pairs:
        shutil.copyfile(s, d)

_lap("joined + graded")
post.captions(fdir, data)

_lap("captions")
# ------------------------------------------------------------------ 4. audio + encode
subprocess.run(MIX, **MIX_KW, check=True)
post.sheet(fdir, clip, FPS, per=FPS * 3, cols=8, w=120)
silent = os.path.join(clip, "silent.mp4")
post.encode(fdir, silent, FPS)
out = os.path.join(clip, "out.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", os.path.join(clip, "audio", "final_audio.wav"),
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
_lap("audio + encode")
print("done ->", out)
