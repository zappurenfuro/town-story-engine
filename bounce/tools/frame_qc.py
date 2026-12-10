"""Rendered-frame QC (runs after `make_video.py preview`): finds frames where the camera shows nothing, e.g. it sits
inside a wall, counter or body (sp #40 was a solid teal frame) or a shot is aimed at empty floor. Set geometry is
invisible to the plan checks, so this looks at the pixels. usage: python frame_qc.py <clip dir>"""
import os
import subprocess
import sys

from PIL import Image, ImageStat


def _gray_frames(clip):
    """54x96 grayscale frames of the finished video (the GPU post leaves no frames/ folder), else of frames/*.png."""
    mp4 = os.path.join(clip, "out.mp4")
    if os.path.exists(mp4):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", "scale=54:96:flags=area,format=gray", "-f", "rawvideo", "-"],
                             capture_output=True).stdout
        for k in range(len(raw) // (54 * 96)):
            yield Image.frombytes("L", (54, 96), raw[k * 5184:(k + 1) * 5184])
        return
    fd = os.path.join(clip, "frames")
    for f in sorted(os.listdir(fd)):
        yield Image.open(os.path.join(fd, f)).convert("L").resize((54, 96))


def scan(clip, step=1, fps=24):
    bad = []
    for i, im in enumerate(_gray_frames(clip)):
        top = im.crop((0, 0, 54, 70))                  # above the caption band
        sd = ImageStat.Stat(top).stddev[0]
        px = list(top.getdata())
        med = sorted(px)[len(px) // 2]
        flat = sum(1 for v in px if abs(v - med) < 10) / len(px)       # share of pixels within 10 grey levels of the median
        if sd < 9.0 or flat > 0.82:
            bad.append((i / fps, sd))
    runs = []
    for t, sd in bad:
        if runs and t - runs[-1][1] <= step / fps + 0.01:
            runs[-1][1] = t
        else:
            runs.append([t, t])
    return runs


if __name__ == "__main__":
    runs = scan(sys.argv[1])
    for a, b in runs:
        print("FRAME %.1f-%.1fs: almost a single flat colour (camera inside something, or aimed at nothing)" % (a, b))
    print(len(runs), "empty-frame problem(s)")
