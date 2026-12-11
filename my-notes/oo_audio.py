"""Audio for 'The Odd One Out' (Trion / Sicnorp trend). python my-notes/oo_audio.py"""
import json, os, subprocess, sys
import numpy as np
sys.path.insert(0, "my-notes")
import tb_audio as TA
from tb_audio import SR, wav
LINES = [
 ("N", "In this town, every day has three parts. Day, night, and Trion."),
 ("N", "Everything here has a secret third option. When your phone rings, you can accept, decline, or Sicnorp."),
 ("N", "Jax presses Sicnorp every time. Yesterday, he skipped lunch, and his phone turned into a pizza."),
 ("N", "The weather is hot, cold, or Pord. Nobody likes Pord."),
 ("N", "Everybody has three options. Except me. My phone has two buttons."),
 ("N", "And Trion hates anything with only two options. So it gives it a third."),
 ("N", "Last year, Mr. Fogg stayed awake for it. Now he's purple, and he floats."),
 ("N", "So every night when the sky turns green, Dad locks me in my room and guards the door."),
 ("N", "Every morning, he looked more tired."),
 ("N", "Then one Trion, he fell asleep in the hallway."),
 ("N", "The green light touched him. He wasn't asleep, and he wasn't awake. He was purple, and floating up into the sky."),
 ("N", "So I didn't hide. I climbed outside, wide awake, and looked the sky right in the eye."),
 ("E", "Give me my dad back!"),
 ("N", "Then my phone rang. Accept, and I'd be purple too. Decline, and Dad stays purple forever."),
 ("N", "Two buttons. I've only ever had two buttons."),
 ("J", "Use mine, Theo. Sicnorp never gives you what you ask for. Only what you need."),
 ("N", "I pressed Sicnorp."),
 ("N", "The green sky went soft. And in the middle of it, hung a giant pillow."),
 ("N", "Dad floated down, right side up, and started snoring."),
 ("N", "Now every day in this town has three parts. Day, night, and nap."),
]
TAIL_B = [   # version B: the same story up to line 18, then Dad's own two buttons
 ("N", "In the morning, Dad's phone rang."),
 ("N", "It had two buttons. It always had. He was the odd one out too."),
 ("D", "I never told you. I was afraid it would take both of us."),
 ("N", "So I handed him my phone."),
 ("N", "Now every day in this town has three parts. Day, night, and us."),
]
GAP = {"N": 0.4, "E": 0.55, "J": 0.5, "D": 0.55}
TAG = {"E": "[shouting, desperate, voice cracking] ", "J": "[calm, friendly, confident] ", "D": "[quiet, tired, gentle] "}
VO = {"E": TA.EVAN, "J": TA.CHRIS, "D": TA.CLYDE}
def clip(i, spk, text, pre="oo"):
    if spk == "N": return TA.trim(TA.level(TA.hp(TA.load(TA.tts("%s_n%02d" % (pre, i), text, TA.ADAM, "eleven_multilingual_v2", 0.45), 1.2), 70), -21))
    return TA.trim(TA.level(TA.hp(TA.load(TA.tts("%s_%s%02d" % (pre, spk.lower(), i), TAG[spk] + text, VO[spk]), 1.08), 70), -20))
def build(ver="a"):
    lines = LINES if ver == "a" else LINES[:19] + TAIL_B
    out, tl, words, times, t = [], [], [], [], 0.0
    for i, (spk, text) in enumerate(lines):
        x = clip(i, spk, text, "oo" if (ver == "a" or i < 19) else "oob"); t += GAP[spk] if i else 0.05
        ws = text.split(); w = np.array([len(q.strip(".,?!'")) + 1 for q in ws], float); c = np.concatenate([[0], np.cumsum(w) / w.sum()]) * (len(x) / SR)
        for k, q in enumerate(ws): words.append(q); times.append([round(t + c[k], 3), round(t + c[k + 1] - 0.02, 3)])
        tl.append(dict(i=i, who=spk, text=text, start=round(t, 2), end=round(t + len(x) / SR, 2))); out.append((t, x)); t += len(x) / SR
    dur = t + 0.5
    vo = np.zeros(int(dur * SR), np.float32)
    for s, x in out: vo[int(s * SR): int(s * SR) + len(x)] += x[: len(vo) - int(s * SR)]
    return vo, words, times, tl, dur
if __name__ == "__main__":
    ver = sys.argv[1] if len(sys.argv) > 1 else "a"
    d = "bounce/clips/odd_one_out%s/" % ("" if ver == "a" else "_b"); os.makedirs(d + "audio/stems", exist_ok=True)
    vo, words, times, tl, dur = build(ver)
    wav(vo, d + "audio/vo.wav"); wav(vo, d + "audio/stems/dialogue_and_narration.wav")
    json.dump(dict(words=words, times=times, duration=round(dur, 3)), open(d + "timings.json", "w")); json.dump(tl, open(d + "timeline.json", "w"), indent=1)
    t5 = tl[5]["start"]; t17 = tl[17]["start"]            # music: bright until Trion is explained, gone while it is green, back with the pillow
    m1 = TA.music(dur, t5); m2 = TA.music(dur - t17, 1e9) * np.minimum(1, np.arange(int((dur - t17) * SR)) / SR / 1.2).astype(np.float32)
    m = m1.copy(); m[int(t17 * SR):] += m2[: len(m) - int(t17 * SR)]
    wav(m, d + "audio/stems/music.wav")
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", d + "audio/stems/music.wav", "-c:a", "aac", "-b:a", "160k", d + "audio/music.m4a"])
    nw = len(words); print("words", nw, "dur %.1f" % dur, [(x["i"], x["start"]) for x in tl])
