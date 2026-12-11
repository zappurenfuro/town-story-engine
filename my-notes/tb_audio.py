"""The Third Button (Sicnorp) audio: narrator + 3 dialogue voices, original synthesized cue/ringtone/music, per-version timeline.
usage: python my-notes/tb_audio.py   -> writes bounce/clips/third_button_{a,b}/audio/{vo.wav,music.m4a}, timings.json, stems/, timeline.json
The reference cue WAVs were only analysed (spectrum/envelope); the effect here is synthesized from scratch (assets/sfx/sicnorp_*.wav)."""
import json, os, subprocess, sys, urllib.request
import numpy as np
from scipy import signal
import soundfile as sf
sys.path.insert(0, ".")
import settings
KEY = settings.key("ELEVENLABS_API_KEY")
SR = 48000
TK = "my-notes/tb_takes/"
ADAM, EVAN, CLYDE, CHRIS, WILL = "pNInz6obpgDQGcFmaJgB", "TWutjvRaJqAX89preB4e", "2EiwWnXFnvU5JabPnv8n", "iP95p4xoKVk53GoZ742B", "bIHbv24MWmeRgasZH58o"

def tts(name, text, voice, model="eleven_v3", stab=0.5):
    p = TK + name + ".mp3"
    if os.path.exists(p): return p
    vs = dict(stability=stab, similarity_boost=0.8)
    for v in ([voice] + ([WILL] if voice == CLYDE else [])):
        r = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/%s" % v, data=json.dumps(dict(text=text, model_id=model, voice_settings=vs)).encode(),
                                   headers={"xi-api-key": KEY, "Content-Type": "application/json", "Accept": "audio/mpeg"})
        try:
            open(p, "wb").write(urllib.request.urlopen(r, timeout=300).read()); print("voice", name, v[:6]); return p
        except urllib.error.HTTPError as e:
            print("voice", name, "failed", e.code, e.read()[:120])
    raise SystemExit("no voice for " + name)

def load(path, tempo=None):
    af = ["-af", "atempo=%s" % tempo] if tempo else []
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", path] + af + ["-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), np.float32).copy()
db = lambda v: 10 ** (v / 20.0)
def trim(x, thr=-42):
    i = np.where(np.abs(x) > db(thr))[0]; return x[max(0, i[0] - 300): i[-1] + 600] if len(i) else x
def level(x, d): return x * db(d) / max(float(np.sqrt(np.mean(x ** 2))), 1e-6)
def hp(x, f): return signal.sosfilt(signal.butter(2, f, "hp", fs=SR, output="sos"), x)
def phone(x):                                      # a voice down a phone line: band-limited, slightly crunchy, thin noise
    y = signal.sosfilt(signal.butter(4, [380, 3200], "bp", fs=SR, output="sos"), x)
    y = np.tanh(y * 3.0) / 3.0
    return level(y, -22) + np.random.RandomState(1).randn(len(y)).astype(np.float32) * 0.004

# ---------------------------------------------------------------- the lines: (speaker, text, kind)
SHARED = [
 ("N", "In this town, every phone call has a third option."),
 ("N", "Press it, and the caller is replaced by a better version of themselves."),
 ("N", "On Evan's nineteenth birthday, his dad forgot about him. Again."),
 ("N", "When he finally called, Evan pressed Sicnorp."),
 ("N", "That evening, his dad came home with a birthday cake."),
 ("N", "For the first time, Evan felt loved."),
 ("N", "For a whole year, Dad showed up. Pizza after school, and a big hug."),
 ("N", "A year later, on his birthday, his phone rang."),
 ("N", "It was Dad."),
 ("S", "it rings", 0.9),
 ("N", "But Dad was sitting right next to him."),
 ("N", "Then everything turned green."),
 ("O", "Evan? Please bring me home. I've been here for a year."),
 ("S", "pause", 0.8),
 ("N", "Press it again, and they switch back."),
 ("N", "But the man beside him grabbed his hand."),
 ("R", "My son pressed that button on me, too."),
 ("N", "Evan looked at one father, then the other."),
 ("N", "Both fathers had been thrown away. But Evan could only keep one of them."),
 ("N", "Two dads. One cake. One choice."),
]
END = {"a": [("R", "Whatever you choose... happy birthday, son.")], "b": [("E", "Let's finish the cake, Dad."), ("S", "missed call", 1.1), ("N", "In the other town, a father sat alone with a cake.")]}
GAP = {"N": 0.42, "O": 0.7, "R": 0.7, "E": 0.7, "S": 0.0}
TAGS = {"O": "[desperate, voice breaking, speaking on a phone] ", "R": "[quiet, shaken, gentle] ", "E": "[quiet, steady, a little hurt] "}
VOICE = {"O": CLYDE, "R": CHRIS, "E": EVAN}

def clip_for(i, spk, text, sec=0):
    if spk == "N":
        return trim(level(hp(load(tts("n%02d" % i, text, ADAM, "eleven_multilingual_v2", 0.45), 1.2), 70), -21))
    if spk == "S": return np.zeros(int(sec * SR), np.float32)
    tag = "[softly, tenderly] " if (spk == "R" and text.startswith("Whatever")) else TAGS[spk]
    x = trim(level(hp(load(tts("%s%02d" % (spk.lower(), i), tag + text, VOICE[spk]), 1.08), 70), -20))
    return phone(x) if spk == "O" else x

def build(ver):
    lines = SHARED + END[ver]
    out, tl, words, times = [], [], [], []
    t = 0.0
    for i, ln in enumerate(lines):
        spk, text = ln[0], ln[1]
        x = clip_for(i, spk, text, ln[2] if len(ln) > 2 else 0)
        t += GAP[spk] if i else 0.05
        if spk == "S":
            words.append("…"); times.append([t, t + 0.2]); tl.append(dict(i=i, who=spk, text="(silence: %s)" % text, start=round(t, 2), end=round(t + len(x) / SR, 2)))
        else:
            ws = text.split(); w = np.array([len(q.strip(".,?!'")) + 1 for q in ws], float); c = np.concatenate([[0], np.cumsum(w) / w.sum()]) * (len(x) / SR)
            for k, q in enumerate(ws):
                words.append(q); times.append([round(t + c[k], 3), round(t + c[k + 1] - 0.02, 3)])
            tl.append(dict(i=i, who=spk, text=text, start=round(t, 2), end=round(t + len(x) / SR, 2)))
        out.append((t, x)); t += len(x) / SR
    dur = t + (0.45 if ver == "a" else 0.1)
    vo = np.zeros(int(dur * SR), np.float32)
    for s, x in out: vo[int(s * SR): int(s * SR) + len(x)] += x[: len(vo) - int(s * SR)]
    return lines, vo, words, times, tl, dur

# ---------------------------------------------------------------- original sound design
def sicnorp(dur, f0=278.0, amp=0.5, seed=3):
    """A low tonal onset with a long decaying tail: a few slightly detuned partials around 220-500 Hz, slow beating, soft attack."""
    t = np.arange(int(dur * SR)) / SR; rs = np.random.RandomState(seed); y = np.zeros_like(t)
    for k, (m, a, d) in enumerate(((0.5, 0.5, 1.2), (1.0, 1.0, 1.0), (1.13, 0.8, 1.15), (1.5, 0.55, 1.4), (1.77, 0.35, 1.7), (2.01, 0.2, 2.2))):
        f = f0 * m * (1 + 0.004 * np.sin(2 * np.pi * (0.7 + 0.3 * k) * t))
        y += a * np.sin(2 * np.pi * np.cumsum(f) / SR + rs.rand() * 6) * np.exp(-t * d * 1.3)
    y *= np.minimum(1, t / 0.045) * (1 + 0.15 * np.sin(2 * np.pi * 5 * t) * np.exp(-t * 2))
    y = np.tanh(y * 1.4) / 1.4
    return (y / np.max(np.abs(y)) * amp).astype(np.float32)
def ring(n=2):
    t = np.arange(int(0.45 * SR)) / SR; tone = (np.sin(2 * np.pi * 880 * t) + np.sin(2 * np.pi * 1320 * t)) * 0.5 * np.minimum(1, t * 80) * np.minimum(1, (0.45 - t) * 80)
    one = np.concatenate([tone, np.zeros(int(0.15 * SR)), tone, np.zeros(int(1.0 * SR))])
    return (np.tile(one, n) * 0.35).astype(np.float32)
def music(dur, t_off):
    """Warm, sparse: a soft pad and a slow arpeggio in E-flat; it stops at t_off (the Trion hour) with a long lowpassed fade."""
    t = np.arange(int(dur * SR)) / SR; y = np.zeros_like(t); notes = [196.0, 261.6, 311.1, 392.0, 466.2, 392.0, 311.1, 261.6]
    for k in range(int(dur / 0.9) + 1):
        f = notes[k % 8] * (1 if (k // 8) % 2 == 0 else 1.122); s = int(k * 0.9 * SR); n = int(1.6 * SR); e = np.arange(n) / SR
        v = (np.sin(2 * np.pi * f * e) + 0.3 * np.sin(2 * np.pi * 2 * f * e)) * np.exp(-e * 2.4) * np.minimum(1, e * 60)
        y[s: s + n] += v[: len(y) - s] * 0.5
    for f in (130.8, 196.0, 311.1):
        y += 0.12 * np.sin(2 * np.pi * f * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t))
    env = np.clip((t_off + 1.6 - t) / 1.6, 0, 1) ** 2
    return (y * env * 0.5).astype(np.float32)

def wav(x, p): sf.write(p, x.astype(np.float32), SR, subtype="PCM_16")
if __name__ == "__main__":
    wav(sicnorp(3.5), "assets/sfx/sicnorp_0.wav"); wav(sicnorp(2.4, 233.0, 0.3, 5), "assets/sfx/sicnorp_1.wav"); wav(ring(2), "assets/sfx/phone_ring_0.wav")
    for ver in "ab":
        lines, vo, words, times, tl, dur = build(ver)
        d = "bounce/clips/third_button_%s/" % ver; os.makedirs(d + "audio/stems", exist_ok=True)
        wav(vo, d + "audio/vo.wav"); wav(vo, d + "audio/stems/dialogue_and_narration.wav")
        json.dump(dict(words=words, times=times, duration=round(dur, 3)), open(d + "timings.json", "w"))
        json.dump(tl, open(d + "timeline.json", "w"), indent=1)
        t_trion = [x for x in tl if x["text"].startswith("But Dad")][0]["start"]                                  # "But Dad was sitting right next to him": the green hour starts, the music is gone
        m = music(dur, t_trion); wav(m, d + "audio/stems/music.wav")
        subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", d + "audio/stems/music.wav", "-c:a", "aac", "-b:a", "160k", d + "audio/music.m4a"])
        print(ver, "words", len(words), "duration %.1f" % dur, "trion at %.1f" % t_trion, [(x["i"], x["who"], x["start"]) for x in tl])
