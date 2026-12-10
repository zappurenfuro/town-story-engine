"""Fourth-wall audio for everyone_kills_one: assemble the takes in my-notes/fw_takes/ into one continuous performance and mux it onto
the ORIGINAL picture (cut after the second shot). usage: python my-notes/fw_assemble.py  -> everyone_kills_one_FOURTH_WALL_1080x1920.mp4"""
import json, subprocess, sys
import numpy as np
from scipy import signal
SR = 48000
TK = "my-notes/fw_takes/"
CLIP = "bounce/clips/everyone_kills_one/audio/"
SRC = "everyone_kills_one_FINAL_1080x1920.mp4"
OUT = "everyone_kills_one_FOURTH_WALL_1080x1920.mp4"

def load(path, tempo=None):
    af = ["-af", "atempo=%s" % tempo] if tempo else []
    b = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path] + af + ["-f", "f32le", "-ac", "1", "-ar", str(SR), "-"])
    return np.frombuffer(b, np.float32).copy()
def db(x): return 10 ** (x / 20.0)
def rms(x): return float(np.sqrt(np.mean(x ** 2) + 1e-12))
def trim(x, thr=-42, pad=0.03):
    e = np.abs(x); idx = np.where(e > db(thr))[0]
    return x[max(0, idx[0] - int(pad * SR)): idx[-1] + int(pad * SR)] if len(idx) else x
def fade(x, i=0.01, o=0.01):
    x = x.copy(); n, m = int(i * SR), int(o * SR)
    if n: x[:n] *= np.linspace(0, 1, n)
    if m: x[-m:] *= np.linspace(1, 0, m)
    return x
def lp(x, f, order=4): return signal.sosfilt(signal.butter(order, f, "lp", fs=SR, output="sos"), x)
def hp(x, f, order=2): return signal.sosfilt(signal.butter(order, f, "hp", fs=SR, output="sos"), x)
def bp(x, a, b): return signal.sosfilt(signal.butter(2, [a, b], "bp", fs=SR, output="sos"), x)
def level(x, target_rms_db):                          # even loudness, peaks left alone
    return x * (db(target_rms_db) / max(rms(x), 1e-6))
def voice(x, rms_db=-21):                             # intimate close mic: no rumble, even level, soft ceiling
    x = level(hp(trim(x), 75), rms_db)
    return np.tanh(x * 1.6) / 1.6
def muffle(x, amt=1.0):                               # a hand over the mouth: highs gone, boxy 300-600 Hz, a little of the throat survives
    wet = lp(x, 900 - 250 * (amt - 1), 4) * 1.4 + bp(x, 250, 600) * 0.5
    return wet * amt + lp(x, 2800, 2) * (1 - amt)
T = {}                                               # name -> (start_s, array)
def put(name, t, x, g=0.0): T[name] = (t, x * db(g))
def mix(n):
    out = np.zeros(n, np.float32)
    for t, x in T.values():
        i = int(t * SR)
        if i < n: out[i:i + len(x)] += x[: n - i] if i + len(x) > n else x
    return out

# ---- line 1: the video's own narrator (same model/settings, tempo 1.2), cut INSIDE the word "kill"
al = json.load(open(TK + "l1.json"))
chars, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
k = "".join(chars).index("kill")
cut = (st[k] + 0.62 * (en[k + 3] - st[k])) / 1.2          # 62% into the word, after the 1.2 speed-up
l1 = load(TK + "l1.mp3", 1.2)[: int(cut * SR)]
l1 = voice(l1, -20); l1 = fade(l1, 0.005, 0.006)          # hard stop: involuntary, not a dramatic pause
t0 = 0.10
put("l1", t0, l1)
t_cut = t0 + len(l1) / SR

# ---- phase 2: the grab (rustle, chair, startle, hand clamps over mouth, muffled struggle)
t = t_cut - 0.03                                       # the hand lands as the word is cut: no gap, "kil-" runs straight into "-mmhh"
put("rustle", t, fade(level(hp(trim(load(TK + "rustle.mp3")), 60), -26), 0.005, 0.15), 0)
put("chair", t + 0.10, fade(level(trim(load(TK + "chair.mp3")), -27), 0.01, 0.15), 0)
put("handcover", t + 0.02, fade(level(trim(load(TK + "handcover.mp3")), -28), 0.002, 0.1))
st_ = muffle(voice(load(TK + "startle_0.mp3"), -21), 0.85)
put("startle", t + 0.05, fade(st_, 0.004, 0.02))
m1 = muffle(voice(load(TK + "mm_1.mp3"), -20), 1.0); m1 = fade(m1, 0.01, 0.2)
t_m1 = t + 0.05 + len(st_) / SR - 0.03
put("mm1", t_m1, level(m1, -19))
t_m1_end = t_m1 + len(m1) / SR
m0 = muffle(voice(load(TK + "mm_0.mp3", 1.1), -22), 1.15)[: int(1.5 * SR)]; m0 = fade(m0, 0.03, 1.0)   # the struggle runs out of strength
put("mm0", t_m1_end + 0.12, level(m0, -25))
t_struggle_end = t_m1_end + 0.12 + len(m0) / SR
nas = fade(level(lp(trim(load(TK + "nasal.mp3")), 3500), -33), 0.4, 0.8)
put("nasal", t + 0.2, nas)
put("cloth_a", t + 0.7, fade(level(load("assets/sfx/cloth_1.wav"), -30), 0.01, 0.1))
put("cloth_b", t + 2.1, fade(level(load("assets/sfx/cloth_3.wav"), -31), 0.01, 0.1))

# ---- phase 3: ~1 s of silence with shaky breathing, a fabric movement, the desperate inhale
t = t_struggle_end + 0.15
shaky = fade(level(lp(trim(load(TK + "shaky.mp3")), 4500), -32), 0.3, 0.5)
put("shaky", t, shaky)
put("cloth_free", t + 1.0, fade(level(load("assets/sfx/cloth_5.wav"), -29), 0.01, 0.15))
t_in = t + 1.35
gp = voice(load(TK + "gasp_0.mp3", 1.1), -22)[: int(1.6 * SR)]; gp = fade(gp, 0.01, 0.4)
put("gasp", t_in, gp)
wh = voice(load(TK + "what_0.mp3", 1.15), -21)
t_what = t_in + 1.05
put("what", t_what, fade(wh, 0.01, 0.05))
t = t_what + len(wh) / SR

# ---- phase 4: realization, begging (growing desperation: each line a little louder and tighter)
def line(name, take, gap, rms_db, tail=0.05):
    global t
    x = voice(load(TK + take, 1.15), rms_db)
    t += gap
    put(name, t, fade(x, 0.01, tail))
    t += len(x) / SR
line("wait", "wait_0.mp3", 0.6, -21)
line("noplease", "noplease_0.mp3", 0.5, -23)
line("dont", "dont_0.mp3", 0.45, -21)
line("didnt", "didnt_1.mp3", 0.4, -19)
line("begging", "begging_1.mp3", 0.4, -19)
fin = voice(load(TK + "final_1.mp3", 1.1), -17)
t_final = t + 0.35
t_shot1 = t_final + 1.4                       # lands inside "PLEASE"
fin = fade(fin[: int((t_shot1 - t_final + 0.02) * SR)], 0.01, 0.004)     # the first shot cuts him off mid-word
put("final", t_final, fin)
# breathing under the whole struggle after the inhale (never louder than the voice), then it stops with the voice
bed_len = t_shot1 - t_in
bed = np.tile(shaky, int(bed_len / (len(shaky) / SR)) + 2)[: int(bed_len * SR)]
put("bed", t_in + 0.2, fade(bed * db(-3), 1.0, 0.02))

# ---- phase 5: two shots, one second apart; the picture ends right after
def shot(f, peak_db):
    x = trim(load(TK + f), -50, 0.0)
    i = int(np.argmax(np.abs(x) > 0.25 * np.max(np.abs(x))))   # start on the crack
    x = x[max(0, i - int(0.004 * SR)):]
    return x * (db(peak_db) / np.max(np.abs(x)))
s1, s2 = shot("shot1.mp3", -6.0), shot("shot2.mp3", -5.5)
t_shot2 = t_shot1 + 1.1
put("shot1", t_shot1, s1[: int((t_shot2 - t_shot1) * SR)] * np.linspace(1, 0.35, min(len(s1), int((t_shot2 - t_shot1) * SR)))[: None] if False else fade(s1[: int((t_shot2 - t_shot1 + 0.2) * SR)], 0.0, 0.5))
end = t_shot2 + 0.55
put("shot2", t_shot2, fade(s2[: int(0.6 * SR)], 0.0, 0.05))

# ---- bed: original music (fades away after the interruption), room tone always, voice dry
n = int((end + 0.05) * SR)
room = np.tile(load("assets/sfx/amb_house.wav"), 1 + n // max(1, len(load("assets/sfx/amb_house.wav"))))[:n]
room = level(lp(room, 6000), -44) * np.linspace(1, 1.0, n)
mus = load(CLIP + "music.m4a")[:n]
mus = np.pad(mus, (0, max(0, n - len(mus))))
mus = level(mus, -31)
ts = np.arange(n) / SR
env = np.clip((11.5 - ts) / (11.5 - (t_cut + 0.4)), 0, 1) ** 1.5      # full until the interruption, gone by ~11 s
env[ts < t_cut + 0.4] = 1.0
mus = mus * env
tracks = mix(n) + mus + room
tracks = np.tanh(tracks * 0.9) / 0.9 if np.max(np.abs(tracks)) > 0.98 else tracks   # safety limiter only if needed
tracks[-int(0.012 * SR):] *= np.linspace(1, 0, int(0.012 * SR))
print({k:(round(a,2),round(len(x)/SR,2)) for k,(a,x) in T.items()})
peak = np.max(np.abs(tracks)); print("peak %.2f dBFS, ends %.2fs, cut %.2fs, shots %.2f/%.2f" % (20 * np.log10(peak), end, t_cut, t_shot1, t_shot2))
import soundfile as sf
sf.write("bounce/clips/everyone_kills_one/audio/fourth_wall.wav", tracks, SR, subtype="PCM_16")
subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-i", "bounce/clips/everyone_kills_one/audio/fourth_wall.wav", "-t", "%.3f" % end,
                       "-map", "0:v", "-map", "1:a", "-c:v", "h264_nvenc", "-preset", "p6", "-tune", "hq", "-rc", "vbr", "-cq", "16", "-b:v", "0",
                       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", OUT])
print("wrote", OUT)
