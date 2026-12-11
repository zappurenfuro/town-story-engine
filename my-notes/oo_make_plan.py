"""Staging for 'The Odd One Out'. python my-notes/oo_make_plan.py bounce/clips/odd_one_out"""
import json, sys
sys.path.insert(0, "my-notes")
import oo_audio as OA
clip = sys.argv[1]
ver = sys.argv[2] if len(sys.argv) > 2 else "a"
p = json.load(open(clip + "/plan.json", encoding="utf8"))
LINES = OA.LINES if ver == "a" else OA.LINES[:19] + OA.TAIL_B
p["cast"] = {"theo": "red", "jax": "jax", "dad": "dad", "dad_p": "dad_p", "fogg_p": "fogg_p"}
p["polish"] = "soft_outline"
GREEN, RED, PURPLE, WHITE, BLUE = "#34d399", "#ef4444", "#a78bfa", "#e5e7eb", "#60a5fa"
CUE = "pord_cue_ref"
B = []
def d(who, do, at=0, **k): return dict(who=who, do=do, at=at, **k)
def P(x, y=0.5, yaw=0): return [x, y, yaw]
def sg(text, pos=None, over=None, color=WHITE, size=0.35, z=6.5, name=None, **k):
    s = dict(dict(sfx=False), text=text, color=color, size=size, name=name or "s_" + text[:5].lower().replace(" ", "_"), **k)
    if over: s.update(over=over, z=z)
    else: s["pos"] = pos
    return s
def UI(x, y, z, s, caller, three=True, name="ui"):
    """the call card (prop) and its text. three=False: the narrator's phone with only Decline / Accept"""
    pr = [dict(prop="call_ui" if three else "call_ui2", name=name, pos=[x, y, z], yaw=0, scale=s)]
    f = y + 0.45 * s
    dx = 1.35 if three else 0.95
    sgn = [sg("Incoming call", [x, f, z + 7.2 * s], color="#9ca3af", size=0.22 * s, name=name + "_in"), sg(caller, [x, f, z + 4.7 * s], color=WHITE, size=0.5 * s, name=name + "_name"),
           sg("Decline", [x - dx * s, f, z + 0.5 * s], color="#fca5a5", size=0.2 * s, name=name + "_dec"), sg("Accept", [x + (0 if three else -dx * s * -1) * 1, f, z + 0.5 * s], color="#86efac", size=0.2 * s, name=name + "_acc")]
    if three: sgn.append(sg("Sicnorp", [x + dx * s, f, z + 0.5 * s], color=PURPLE, size=0.2 * s, name=name + "_sic"))
    return pr, sgn
def beat(i, set_, place, do=None, **k): B.append(dict(text=LINES[i][1], set=set_, place=place, do=do or [], **k))

# 0 the rule: the three parts of the day (screen-left is +x, so DAY is the left-most sign)
beat(0, "park", {"theo": P(-5, -9), "jax": P(5)}, [d("theo", "run", 0, to=[-5, 0.5]), d("theo", "turn", 1.4, yaw=-60), d("jax", "jump", 0.6, dx=0, dy=0, height=1.6), d("theo", "face", 0, face="joy"), d("jax", "face", 0, face="happy")], life=[0, 0], props=[dict(prop="clock_tower", name="clocktower", pos=[0, -26, 0], yaw=0, scale=1.3)],
     signs=[sg("DAY", [6, -2, 9], color="#fde047", size=0.9, name="s_day", show="w8", sfx="ui_pop"), sg("NIGHT", [0, -2, 9], color=BLUE, size=0.9, name="s_night", show="w9", sfx="ui_pop"),
            sg("TRION", [-6, -2, 9], color=GREEN, size=0.9, name="s_trion", show="w11", sfx="ui_pop")], sfx=[[CUE, "w11", 0.55]],
     not_shown={"town": "idiom", "every": "idiom", "has": "idiom", "parts": "the three signs"})
# 1 the third phone option
pr1, s1 = UI(0, -2.0, 2.2, 1.0, "MOM")
beat(1, "park", {"jax": P(8), "theo": P(-8)}, [d("jax", "hold", 0, item="phone", until=9), d("jax", "face", 0, face="happy"), d("theo", "face", 0, face="worried")], life=[0, 0], props=pr1 + [dict(prop="clock_tower", name="clocktower", pos=[0, -26, 0], yaw=0, scale=1.3)], signs=s1,
     sfx=[[CUE, "w16", 0.5]], not_shown={"secret": "idiom", "everything": "idiom", "option": "the three buttons", "third": "the purple button", "town": "idiom"})
# 2 Jax and the pizza: the phone turns into a pizza in his hand
beat(2, "park", {"jax": P(6), "theo": P(-6)}, [d("jax", "hold", 0, item="phone", until=2.8), d("jax", "hold", 2.9, item="pizza_slice", until=9), d("jax", "eat", 4.4, item="pizza_slice", until=9), d("jax", "face", 0, face="sad"), d("jax", "face", 3.0, face="joy"), d("theo", "face", 0, face="shock")],
     life=[0, 0], props=[dict(prop="clock_tower", name="clocktower", pos=[0, -26, 0], yaw=0, scale=1.3)], sfx=[[CUE, 2.8, 0.5]], not_shown={"yesterday": "idiom", "skipped": "he looks hungry", "lunch": "the pizza", "turned": "phone becomes pizza"})
# 3 the weather sign
beat(3, "park", {"jax": P(6), "theo": P(-6)}, [d("jax", "face", 0, face="happy"), d("theo", "face", 0, face="sad")], life=[0, 0], props=[dict(prop="weather_board", name="wboard", pos=[0, -6, 0], yaw=0, scale=1.3), dict(prop="clock_tower", name="clocktower", pos=[0, -26, 0], yaw=0, scale=1.3)],
     signs=[sg("HOT", [3.4, -5.3, 8.0], color="#f87171", size=0.62, name="w_hot", show="w5"), sg("COLD", [0, -5.3, 8.0], color="#93c5fd", size=0.62, name="w_cold", show="w6"), sg("PORD", [-3.4, -5.3, 8.0], color=PURPLE, size=0.62, name="w_pord", show="w8", sfx="ui_pop")],
     not_shown={"weather": "the three signs", "nobody": "idiom", "likes": "idiom"})
# 4 the odd one out: two buttons
pr4, s4 = UI(-6, -2.0, 2.2, 0.9, "MOM", three=False, name="ui2")
beat(4, "park", {"theo": P(-1), "jax": P(8, 0.5, -25)}, no_autoface=True, lens_ok=True, do=[d("theo", "hold", 0, item="phone", until=9), d("theo", "face", 0, face="sad"), d("jax", "face", 0, face="happy")], life=[0, 0], props=pr4 + [dict(prop="clock_tower", name="clocktower", pos=[0, -26, 0], yaw=0, scale=1.3)], signs=s4,
     not_shown={"everybody": "idiom", "except": "idiom", "option": "the three-button phone in the last beat", "buttons": "his two-button phone"})
# 5 the Trion rule (green look)
beat(5, "park", {"theo": P(-3), "jax": P(7)}, [d("theo", "face", 0, face="worried"), d("jax", "face", 0, face="worried")], life=[0, 0], look="trion",
     props=[dict(prop="trion_eye", name="eye", pos=[0, -12, 12.5], yaw=0, scale=2.3), dict(prop="clock_tower", name="clocktower", pos=[0, -26, 0], yaw=0, scale=1.3)], sfx=[[CUE, 0.3, 0.55]], not_shown={"hates": "the eye", "anything": "idiom", "options": "idiom", "third": "the eye"})
# 6 Mr. Fogg, purple and floating
beat(6, "park", {"theo": P(-5, 0.5, -60), "fogg_p": P(5, 0.5, 60)}, no_autoface=True, lens_ok=True, do=[d("fogg_p", "fly", 0, h=5), d("fogg_p", "face", 0, face="blank"), d("theo", "face", 0, face="shock")], life=[0, 0], look="trion", flying={"fogg_p": 5},
     not_shown={"last": "idiom", "year": "idiom", "stayed": "idiom", "awake": "idiom", "mr": "idiom"})
# 7 dad guards the door every night (bedroom, green sky)
beat(7, "bedroom", {"theo": P(-4, -3.5, 0), "dad": P(5, -1.0, 0)}, [d("theo", "sit", 0, on="floor"), d("theo", "face", 0, face="worried"), d("dad", "face", 0, face="worried")], life=[0, 0], look="trion",
     not_shown={"sky": "the green look", "green": "the green look", "turns": "idiom", "locks": "dad at the door", "door": "dad stands at the door", "night": "idiom", "every": "idiom", "room": "the set"})
# 8 morning: dad tired at breakfast
beat(8, "dining_room_desk", {"dad": [4, -10.0, 0], "theo": [-4, -10.0, 0]}, [d("dad", "sit", 0, on="chair4"), d("theo", "sit", 0, on="chair2"), d("dad", "hold", 0, item="mug", until=9), d("dad", "face", 0, face="sad"), d("theo", "face", 0, face="sad")], life=[0, 0],
     not_shown={"every": "idiom", "morning": "idiom", "looked": "idiom"})
# 9 dad falls asleep in the hallway (bedroom, green)
beat(9, "bedroom", {"theo": P(-4, -3.5, 0), "dad": P(5, -1.0, 0)}, [d("theo", "sit", 0, on="floor"), d("theo", "face", 0, face="shock"), d("dad", "sleep", 0.2, x=5, y=-1.0, z=0, yaw=0)], life=[0, 0], look="trion",
     not_shown={"fell": "idiom (fell asleep)", "then": "idiom", "one": "idiom", "hallway": "the bedroom doorway"})
# 10 the green light takes him: purple and floating
beat(10, "bedroom", {"theo": P(-4, -3.5, 0), "dad_p": P(1, -2.0, 0)}, [d("theo", "sit", 0, on="floor"), d("theo", "face", 0, face="scream"), d("dad_p", "fly", 0, h=3.5), d("dad_p", "face", 0, face="blank")], life=[0, 0], look="trion", flying={"dad_p": 3.5},
     sfx=[[CUE, 0.5, 0.55]], not_shown={"light": "the green look", "touched": "idiom", "asleep": "idiom", "awake": "idiom", "into": "idiom", "sky": "idiom"})
# 11 he climbs outside, awake: the Trion eye
beat(11, "driveway", {"theo": P(-2, -4.0, 0)}, [d("theo", "face", 0, face="angry")], life=[0, 0], look="trion_out", flying={"dad_p": 9},
     props=[dict(prop="trion_eye", name="eye", pos=[1, -10, 10.0], yaw=0, scale=1.9)], not_shown={"hide": "idiom", "climbed": "he walks out", "outside": "the driveway", "wide": "idiom", "eye": "the Trion eye"})
# 12 the shout
beat(12, "driveway", {"theo": P(-2, -4.0, 0)}, [d("theo", "face", 0, face="scream"), d("theo", "point", 0.2, xy=[2, 8])], life=[0, 0], look="trion_out", flying={"dad_p": 9},
     props=[dict(prop="trion_eye", name="eye", pos=[1, -10, 10.0], yaw=0, scale=1.9)], not_shown={"give": "idiom: he demands his dad back"})
# 13 the call: two buttons
pr13, s13 = UI(-6, -3.0, 2.0, 0.9, "TRION", three=False, name="ui2")
beat(13, "driveway", {"theo": P(-1, -4.0, 0)}, [d("theo", "hold", 0, item="phone", until=9), d("theo", "face", 0, face="worried")], life=[0, 0], look="trion_out", props=pr13, signs=s13,
     sfx=[["phone_ring_0", 0.0, 0.8]], not_shown={"then": "idiom", "rang": "the ringing call card", "purple": "idiom", "too": "idiom", "forever": "idiom", "dad": "idiom", "stays": "idiom"})
# 14 two buttons
beat(14, "driveway", {"theo": P(-1, -4.0, 0)}, [d("theo", "hold", 0, item="phone", until=9), d("theo", "face", 0, face="cry")], life=[0, 0], look="trion_out", props=pr13, signs=s13, not_shown={"two": "his two-button phone", "buttons": "his two-button phone", "ever": "idiom"})
# 15 Jax with the three-button phone
pr15, s15 = UI(-7, -3.0, 2.0, 1.0, "TRION", three=True, name="ui")
beat(15, "driveway", {"theo": P(-1, -4.0, 0), "jax": P(5, -4.0, 0)}, [d("jax", "hold", 0, item="phone", until=9), d("jax", "face", 0, face="happy"), d("theo", "face", 0, face="shock")], life=[0, 0], look="trion_out", props=pr15, signs=s15,
     not_shown={"use": "idiom", "mine": "his phone", "never": "idiom", "gives": "idiom", "ask": "idiom", "need": "idiom"})
# 16 Theo presses Sicnorp
beat(16, "driveway", {"theo": P(-1, -4.0, 0), "jax": P(4, -4.0, -25)}, no_autoface=True, lens_ok=True, do= [d("theo", "point", 0.3, xy=[-3, -12]), d("theo", "face", 0, face="scream"), d("jax", "face", 0, face="happy")], life=[0, 0], look="trion_out", props=pr15, signs=s15,
     sfx=[[CUE, 0.7, 0.8]], not_shown={"pressed": "he points at the purple button"})
# 17 the sky goes soft: a pillow
beat(17, "driveway", {"theo": P(-1, -4.0, 0), "jax": P(4, -4.0, 0)}, [d("theo", "face", 0, face="joy"), d("jax", "face", 0, face="joy")], life=[0, 0], flying={"dad_p": 9},
     props=[dict(prop="pillow", name="pillow", pos=[2, -8, 8.0], yaw=0, scale=2.3)], sfx=[["sparkle", 0.3, 0.6]], not_shown={"green": "idiom", "sky": "idiom", "went": "idiom", "soft": "idiom", "middle": "idiom", "hung": "idiom"})
# 18 dad floats down, himself again
beat(18, "driveway", {"theo": P(-1, -4.0, 0), "jax": P(5, -4.0, 0), "dad": P(2, -4.0, 0)}, [d("dad", "fly", 0, h=8), d("dad", "land", 1.4), d("dad", "sleep", 2.6, x=2, y=-4.0, z=0, yaw=0), d("theo", "face", 0, face="love")], life=[0, 0], flying={"dad": 8}, lens_ok=True,
     sfx=[["sparkle", 0.2, 0.5]], not_shown={"floated": "dad lands", "right": "idiom", "side": "idiom", "started": "idiom", "snoring": "he sleeps"})
if ver == "a":
    # 19 callback: day, night, nap
    beat(19, "park", {"theo": P(-3), "jax": P(6), "dad": P(1)}, [d("theo", "face", 0, face="joy"), d("jax", "face", 0, face="joy"), d("dad", "sleep", 0, x=1, y=0.5, z=0, yaw=0)], life=[0, 0], props=[dict(prop="clock_tower", name="clocktower", pos=[0, -26, 0], yaw=0, scale=1.3)],
         signs=[sg("DAY", [3.6, -2, 7], color="#fde047", size=0.8, name="s_day", show="w9"), sg("NIGHT", [0, -2, 7], color=BLUE, size=0.8, name="s_night", show="w10"), sg("NAP", [-3.6, -2, 7], color="#f9a8d4", size=0.8, name="s_nap", show="w12", sfx="ui_pop")],
         sfx=[[CUE, "w12", 0.55]], not_shown={"every": "idiom", "now": "idiom", "town": "idiom", "has": "idiom", "parts": "the three signs"})
else:
    # B 19-21: the next morning, Dad's phone has two buttons too
    prB, sB = UI(-7, -3.0, 2.0, 0.9, "NANA", three=False, name="ui2")
    beat(19, "driveway", {"dad": P(4, -4.0, -25), "theo": P(-1, -4.0, 0)}, no_autoface=True, lens_ok=True, do=[d("dad", "hold", 0, item="phone", until=9), d("dad", "face", 0, face="worried"), d("theo", "face", 0, face="happy")],
         life=[0, 0], props=prB, signs=sB, sfx=[["phone_ring_0", 0.0, 0.8]], not_shown={"morning": "idiom", "dad": "idiom", "rang": "the ringing card"})
    beat(20, "driveway", {"dad": P(4, -4.0, -25), "theo": P(-1, -4.0, 0)}, no_autoface=True, lens_ok=True, do=[d("dad", "hold", 0, item="phone", until=9), d("dad", "face", 0, face="sad"), d("theo", "face", 0, face="shock")],
         life=[0, 0], props=prB, signs=sB, sfx=[[CUE, "w1", 0.6]], not_shown={"odd": "idiom", "one": "idiom", "out": "idiom", "always": "idiom", "had": "idiom", "too": "idiom", "buttons": "his two-button phone card"})
    beat(21, "driveway", {"dad": P(4, -4.0, -25), "theo": P(-1, -4.0, 0)}, no_autoface=True, lens_ok=True, do=[d("dad", "face", 0, face="sad"), d("theo", "face", 0, face="sad")],
         life=[0, 0], props=prB, signs=sB, not_shown={"never": "idiom", "told": "idiom", "afraid": "his face", "take": "idiom", "both": "idiom"})
    # B 22-23: Theo hands over his phone; the new count of the day
    beat(22, "park", {"theo": P(-4, 0.5, -60), "dad": P(4, 0.5, 60)}, no_autoface=True, lens_ok=True, do=[d("theo", "hold", 0, item="phone", until=0.8), d("theo", "give", 0.8, to="dad", item="phone"), d("theo", "face", 0, face="happy"), d("dad", "face", 0, face="sad")], life=[0, 0], props=[dict(prop="clock_tower", name="clocktower", pos=[0, -26, 0], yaw=0, scale=1.3)],
         not_shown={"so": "idiom", "handed": "he gives the phone", "him": "dad"})
    beat(23, "park", {"theo": P(-4), "dad": P(4)}, [d("theo", "hold", 0, item="phone", until=0.1), d("dad", "hold", 0, item="phone", until=9), d("theo", "face", 0, face="love"), d("dad", "face", 0, face="joy")], life=[0, 0], props=[dict(prop="clock_tower", name="clocktower", pos=[0, -26, 0], yaw=0, scale=1.3)],
         signs=[sg("DAY", [3.6, -2, 7], color="#fde047", size=0.8, name="s_day", show="w9"), sg("NIGHT", [0, -2, 7], color=BLUE, size=0.8, name="s_night", show="w10"), sg("US", [-3.6, -2, 7], color="#f9a8d4", size=0.8, name="s_us", show="w12", sfx="ui_pop")],
         sfx=[[CUE, "w12", 0.55], ["sparkle", "w12", 0.5]], not_shown={"every": "idiom", "now": "idiom", "town": "idiom", "has": "idiom", "parts": "the three signs", "us": "the two of them"})

for b in B:
    if b.get("not_shown") is not None and "" in b["not_shown"]: b.pop("not_shown")
    b.setdefault("signs", [])
_prev = {}
for b in B:                                  # people who are already sitting do not sit down again at the cut
    cur = {}
    for x in b["do"]:
        if x["do"] == "sit":
            cur[x["who"]] = x["on"]
            if _prev.get(x["who"]) == x["on"] and x["at"] == 0: x["seated"] = True
    _prev = cur
# shots: each actor and the prop/card the line talks about; alternate sizes, never the same shot twice
TL = json.load(open(clip + "/timeline.json")); TOTAL = json.load(open(clip + "/timings.json"))["duration"]
DUR = [TL[i + 1]["start"] - TL[i]["start"] if i + 1 < len(TL) else TOTAL - TL[i]["start"] for i in range(len(TL))]
def cuts(dur):
    n = max(2 if dur >= 1.8 else 1, -(-int(dur * 100) // 250)); return [round(k * dur / n, 2) for k in range(n)]
KEYPROP = {0: ["prop:s_day", "prop:s_trion"], 1: ["prop:ui"], 3: ["prop:w_hot", "prop:w_pord"], 4: ["prop:ui2"], 5: ["prop:eye"], 11: ["prop:eye"], 12: ["prop:eye"], 13: ["prop:ui2"], 14: ["prop:ui2"], 15: ["prop:ui"], 16: ["prop:ui"], 17: ["prop:pillow"], 19: (["prop:s_day", "prop:s_nap"] if ver == "a" else ["prop:ui2"]), 20: ["prop:ui2"], 21: ["prop:ui2"], 23: ["prop:s_day", "prop:s_us"]}
_last = None
for i, b in enumerate(B):
    who = list(b["place"]); sh = []; kp = KEYPROP.get(i, [])
    for k, at in enumerate(cuts(DUR[i])):
        if k % 3 == 0: on, size = who + (kp[:1] if kp and i in (4, 13, 14, 15, 16, 19, 20, 21) else []), "medium"
        elif k % 3 == 1: on, size = (who if len(who) > 1 else [who[0]]), "close"   # a pair is never cut apart (STARE): a tight two-shot instead
        else: on, size = (kp if kp else who), "medium"
        az = (0, 14, -14)[(k + i) % 3]
        if (tuple(sorted(on)), size, round(az / 25)) == _last: az = (0, 14, -14)[(k + i + 1) % 3]
        _last = (tuple(sorted(on)), size, round(az / 25))
        if len(on) == 1 and size == "close": sh.append(dict(on=on, size=size, height="chest", az=az, at=at))      # one face: relative to where it looks
        else: sh.append(dict(on=on, size=size, height="chest", az=az, world_az=True, at=at))                   # a group: from the front of the set
    if i == 0: sh = [dict(on=who + ["prop:clocktower"], size="wide", height="chest", az=0, world_az=True, at=0), dict(on=who + ["prop:s_day", "prop:s_trion"], size="medium", height="chest", az=14, world_az=True, at=2.0)]
    if i == 3: sh = [dict(on=who + ["prop:wboard"], size="medium", height="chest", az=0, world_az=True, at=0), dict(on=who + ["prop:w_hot", "prop:w_pord"], size="medium", height="chest", az=-14, world_az=True, at=1.7)]
    if i in (5, 11, 12): sh = [dict(on=who + ["prop:eye"], size="medium", height="chest", az=0, world_az=True, at=0), dict(on=who, size="medium", height="chest", az=14 if i != 12 else -14, world_az=True, at=round(DUR[i] / 2, 2))]
    if i == 19 and ver == "a": sh = [dict(on=who + ["prop:s_day", "prop:s_night", "prop:s_nap"], size="medium", height="chest", az=0, world_az=True, at=0), dict(on=who + ["prop:s_day", "prop:s_night", "prop:s_nap"], size="medium", height="chest", az=-16, world_az=True, at=2.3)]
    if ver == "b" and i == 23: sh = [dict(on=who + ["prop:s_day", "prop:s_night", "prop:s_us"], size="medium", height="chest", az=0, world_az=True, at=0), dict(on=who + ["prop:s_day", "prop:s_night", "prop:s_us"], size="medium", height="chest", az=14, world_az=True, at=2.1)]
    if ver == "b" and i == 22: sh = [dict(on=who, size="medium", height="chest", az=0, world_az=True, at=0, side=True)]       # a hand-over is filmed from the side
    if i == 17: sh = [dict(on=["prop:pillow"], size="wide", height="chest", az=0, world_az=True, at=0), dict(on=who + ["prop:pillow"], size="wide", height="chest", az=0, world_az=True, at=1.5), dict(on=who, size="medium", height="chest", az=14, world_az=True, at=3.0)]
    if i == 18: sh = [dict(on=who, size="wide", height="chest", az=0, world_az=True, at=0), dict(on=who, size="medium", height="chest", az=-14, world_az=True, at=round(DUR[i] / 2, 2))]
    b["shots"] = sh
p["beats"] = B
json.dump(p, open(clip + "/plan.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
print("beats", len(B), "lines", len(LINES))
