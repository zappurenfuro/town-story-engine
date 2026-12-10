"""Staging for bounce/clips/content_creator ("In This Town, Everyone Is a Content Creator", the skill ad).
usage: python my-notes/content_creator_make_plan.py bounce/clips/content_creator
Floating signs are the 'views' counters; a laptop on the dining table carries the 'screen' text as a sign panel in front of its screen."""
import json, sys
clip = sys.argv[1]
p = json.load(open(clip + "/plan.json", encoding="utf8"))
T = [b["text"] for b in p["beats"]]
if len(T) == 26: T[2:4] = [T[2] + " " + T[3]]       # "Not enough views?" + "No food, no rent, no electricity." = one beat
p["cast"] = {"ethan": "theo", "jax": "jax", "skye": "skye", "tess": "tess", "kai": "kai", "dex": "dex", "ivy": "ivy"}
B = []
def d(who, do, at=0, **k): return dict(who=who, do=do, at=at, **k)
def P(x, y=0.5, yaw=0): return [x, y, yaw]
def beat(i, set_, place, do=None, **k): B.append(dict(text=T[i], set=set_, place=place, do=do or [], **k))
def sg(text, over=None, pos=None, color="#facc15", size=0.7, z=6.5, name=None, **k):
    s = dict(dict(sfx=False), text=text, color=color, size=size, name=name or ("s_" + text[:6].strip().lower().replace(" ", "_")), **k)
    if over: s.update(over=over, z=z)
    else: s["pos"] = pos
    return s
LAP = lambda x: [dict(prop="laptop", name="laptop", on="dining_table", x=x, y=-5.5, scale=1.5)]
SCR = lambda x, text, col="#34d399", size=0.35, **k: sg(text, pos=[x, -6.3, 4.45], color=col, size=size, name="screen", **k)
RED, BLUE, GOLD, GREEN = "#ef4444", "#60a5fa", "#facc15", "#34d399"

# ---- the hook: everyone films (0-2)
beat(0, "park", {"skye": P(-9), "tess": P(0), "kai": P(9)},
     [d("skye", "hold", 0, item="phone", until=9), d("tess", "hold", 0, item="camera", until=9), d("kai", "hold", 0, item="phone", until=9),
      d("skye", "hop", "w3"), d("kai", "hop", "w5"), d("tess", "face", 0, face="joy")], life=[1, 0], no_autoface=True, lens_ok=True,
     signs=[sg("LIVE", over="skye", color=RED, size=0.6, name="s_live1", show=0.3), sg("REC", over="tess", color=RED, size=0.6, name="s_live2", show=0.6),
            sg("LIVE", over="kai", color=RED, size=0.6, name="s_live3", show=0.9)],
     not_shown={"town": "the park", "everyone": "the crowd with phones", "creator": "they film themselves"})
beat(1, "park", {"skye": P(-9), "tess": P(0), "kai": P(9)},
     [d("skye", "face", 0, face="joy"), d("tess", "face", 0, face="sad"), d("kai", "face", 0, face="smug"),
      d("skye", "hold", 0, item="phone", until=9), d("kai", "hold", 0, item="phone", until=9)], life=[1, 0], no_autoface=True, lens_ok=True,
     signs=[sg("12M views", over="skye", color=GOLD, name="s_v1", show="w5", sfx="ui_confirm", sfx_gain=0.6), sg("40 views", over="tess", color=RED, name="s_v2", show="w5"),
            sg("3K views", over="kai", color=BLUE, name="s_v3", show="w5")],
     not_shown={"money": "no coins: only views count", "survive": "idiom"})
beat(2, "dining_room", {"kai": P(0, 3)}, [d("kai", "face", 0, face="sad")], life=[0, 0],
     props=[dict(prop="lamp", name="lamp", on="dining_table", x=9), dict(prop="plate_stack", name="plates", on="dining_table", x=-9)],
     signs=[sg("NO FOOD", pos=[-7, -3.0, 8.6], color=RED, size=0.55, name="s_food", show="w4"), sg("NO RENT", pos=[0, -3.0, 8.6], color=RED, size=0.55, name="s_rent", show="w6"),
            sg("NO POWER", pos=[7, -3.0, 8.6], color=RED, size=0.55, name="s_power", show="w8")],
     not_shown={"views": "the empty counters", "enough": "idiom", "food": "the empty plate and sign", "electricity": "the NO POWER sign and the lamp"})
# ---- Ethan vs the neighbor (3-6)
E = dict(set="dining_room", life=[0, 0])
beat(3, "dining_room", {"ethan": P(-4, 0.5)}, [d("ethan", "sit", 0, on="chair2"), d("ethan", "face", 0, face="worried")], life=[0, 0], props=LAP(-4),
     signs=[SCR(-4, "once upon..."), sg("12 HOURS", over="ethan", color=BLUE, size=0.6, z=7.4, name="s_12", show="w6")],
     not_shown={"boy": "ethan", "stories": "the story text on his screen", "every": "idiom", "day": "idiom"})
beat(4, "dining_room", {"ethan": P(-4, 0.5)}, [d("ethan", "sit", 0, on="chair2"), d("ethan", "face", 0, face="sad")], life=[0, 0], props=LAP(-4),
     signs=[SCR(-4, "once upon..."), sg("37 views", over="ethan", color=RED, size=0.6, z=7.4, name="s_37", show="w4", sfx="ui_error")],
     not_shown={"latest": "idiom", "video": "his screen", "thirty": "the 37 sign", "seven": "the 37 sign"})
beat(5, "bedroom", {"jax": [-8.6, -3.6, 0]}, [d("jax", "sleep", 0, on="bed"), d("jax", "stand", "w3"), d("jax", "pose", "w7", pose="both_arms_up"), d("jax", "face", "w11", face="joy")],
     life=[0, 0], signs=[sg("12:00", over="jax", color=BLUE, size=0.6, z=5.2, name="s_noon", show="w5"), sg("5M views", over="jax", color=GOLD, size=0.6, z=6.5, name="s_5m", show="w11", sfx="ui_confirm", sfx_gain=0.7)],
     not_shown={"unemployed": "idiom", "neighbor": "jax", "uploads": "idiom", "three": "idiom", "videos": "idiom", "millions": "the 5M sign"})
beat(6, "dining_room", {"ethan": P(0, 1.5)}, [d("ethan", "face", 0, face="worried")], life=[0, 0],
     signs=[sg("?", over="ethan", color=GOLD, size=0.9, z=7.0, name="s_q", show="w1", sfx="ui_pop")], not_shown={"becomes": "idiom", "suspicious": "the question mark"})
# ---- the window and the cereal (7-11)
beat(7, "driveway", {"ethan": [3, -2, 100]}, [d("ethan", "face", 0, face="worried"), d("ethan", "look", "w5", turn=-20)], life=[0, 0], look="night", no_autoface=True,
     not_shown={"night": "the night sky", "window": "the neighbor's house window", "neighbor's": "the house"})
beat(8, "dining_room", {"jax": P(0), "tess": P(-9, 2.5), "ivy": P(9, 2.5)},
     [d("jax", "sit", 0, on="chair3"), d("tess", "hold", 0, item="camera", until=9), d("ivy", "hold", 0, item="phone", until=9), d("jax", "face", 0, face="joy"),
      d("tess", "face", 0, face="happy"), d("ivy", "face", 0, face="happy")], life=[0, 0], props=LAP(0),
     signs=[sg("PRODUCTION TEAM", pos=[0, -3.0, 8.8], color=BLUE, size=0.5, name="s_team", show="w4")], no_autoface=True, lens_ok=True, not_shown={"expects": "his imagination: the crew", "entire": "idiom"})
beat(9, "dining_room", {"jax": P(0)}, [d("jax", "sit", 0, on="chair3"), d("jax", "hold", 0, item="cereal_bowl", until=9), d("jax", "eat", "w5", item="cereal_bowl", until=9), d("jax", "face", 0, face="blank")], life=[0, 0], props=LAP(0),
     not_shown={"cereal": "the held cereal bowl he eats from", "instead": "idiom", "alone": "he is the only one", "man": "jax"})
beat(10, "dining_room", {"jax": P(0)}, [d("jax", "sit", 0, on="chair3"), d("jax", "face", 0, face="smug")], life=[0, 0], props=LAP(0),
     signs=[SCR(0, "> make a story", show="w5", sfx="ui_pop"), sg("AI AGENT", pos=[0, -3.0, 8.6], color=BLUE, size=0.5, name="s_ai", show="w7")],
     not_shown={"types": "the command text on screen", "single": "idiom", "into": "idiom"})
beat(11, "dining_room", {"jax": P(0)}, [d("jax", "sit", 0, on="chair3"), d("jax", "face", 0, face="joy")], life=[0, 0], props=LAP(0),
     signs=[SCR(0, "STORY READY", show="w2", sfx="ui_confirm"), ], sfx=[["sparkle", "w2", 0.6]], not_shown={"entire": "idiom", "appears": "the STORY READY text"})
# ---- the revelation (12-14)
beat(12, "park", {"ethan": P(-6), "jax": P(6)}, [d("ethan", "face", 0, face="shock"), d("jax", "face", 0, face="smug")], life=[0, 0],
     signs=[sg("37 views", over="ethan", color=RED, size=0.6, name="s_e", show=0.0), sg("5M views", over="jax", color=GOLD, size=0.6, name="s_j", show=0.0)],
     not_shown={"wasn't": "idiom", "better": "idiom", "writer": "jax"})
beat(13, "baseplate", {"jax": P(0)}, [d("jax", "face", 0, face="smug")], life=[0, 0],
     signs=[sg("AI SKILL: IN THIS TOWN", pos=[0, -3.0, 8.6], color=GREEN, size=0.55, name="s_skill", show="w5", sfx="ui_pop")],
     not_shown={"using": "idiom", "built": "idiom", "stories": "the sign"})
beat(14, "baseplate", {"jax": P(0)}, [d("jax", "face", 0, face="joy"), d("jax", "pose", "w1", pose="both_arms_up")], life=[0, 0],
     signs=[sg("HOOKS", pos=[9, -3.0, 6.0], color=GOLD, size=0.5, name="s_h1", show="w0", sfx="ui_pop"), sg("TWISTS", pos=[3, -3.0, 8.0], color=BLUE, size=0.5, name="s_h2", show="w1", sfx="ui_pop"),
            sg("REHOOKS", pos=[-3, -3.0, 8.0], color=GREEN, size=0.5, name="s_h3", show="w3", sfx="ui_pop"), sg("SPICY ENDINGS", pos=[-9, -3.0, 6.0], color=RED, size=0.5, name="s_h4", show="w5", sfx="ui_pop")],
     not_shown={"controversial": "the SPICY ENDINGS sign", "plot": "the TWISTS sign", "and": "idiom"})
# ---- Ethan tries it (15-20)
beat(15, "dining_room", {"ethan": P(-4)}, [d("ethan", "sit", 0, on="chair2"), d("ethan", "face", 0, face="smug")], life=[0, 0], props=LAP(-4),
     signs=[SCR(-4, "> make a story", show=0.0)], not_shown={"decides": "idiom", "try": "idiom", "himself": "idiom"})
beat(16, "bedroom", {"ethan": [1.0, 1.5, 0]}, [d("ethan", "face", 0, face="joy"), d("ethan", "hold", 0, item="phone", until=9)], life=[0, 0],
     signs=[sg("UPLOADED!", over="ethan", color=GREEN, size=0.6, z=7.2, name="s_up", show="w4", sfx="ui_confirm"), sg("1 view", over="ethan", color=GOLD, size=0.5, z=8.7, name="s_1", show="w6")],
     not_shown={"morning": "the sunny room", "first": "idiom", "story": "the UPLOADED sign"})
beat(17, "dining_room", {"ethan": P(-4)}, [d("ethan", "sit", 0, on="chair2"), d("ethan", "face", 0, face="worried")], life=[0, 0], props=LAP(-4),
     signs=[SCR(-4, "In this town...", show="w1")], not_shown={"opening": "the first line on screen", "line": "the first line on screen"})
beat(18, "park", {"skye": P(-9), "tess": P(0), "kai": P(9)},
     [d("skye", "hold", 0, item="phone", until=9), d("tess", "hold", 0, item="camera", until=9), d("kai", "hold", 0, item="phone", until=9),
      d("skye", "hop", "w3"), d("kai", "hop", "w5"), d("tess", "face", 0, face="joy")], life=[1, 0], no_autoface=True, lens_ok=True,
     signs=[sg("LIVE", over="skye", color=RED, size=0.6, name="s_live1", show=0.0), sg("REC", over="tess", color=RED, size=0.6, name="s_live2", show=0.0),
            sg("LIVE", over="kai", color=RED, size=0.6, name="s_live3", show=0.0)],
     not_shown={"town": "the park", "everyone": "the crowd with phones", "creator": "they film themselves"})
beat(19, "dining_room", {"ethan": P(-4)}, [d("ethan", "sit", 0, on="chair2"), d("ethan", "face", 0, face="smug")], life=[0, 0], props=LAP(-4),
     signs=[SCR(-4, "In this town...", show=0.0)], not_shown={"slowly": "idiom", "camera": "the camera pulls back"})
beat(20, "dining_room", {"ethan": P(-4)}, [d("ethan", "sit", 0, on="chair2"), d("ethan", "face", 0, face="smug")], life=[0, 0], props=LAP(-4),
     signs=[SCR(-4, "In this town...", show=0.0), sg("THIS VIDEO", pos=[-4, -3.0, 8.8], color=GOLD, size=0.6, name="s_this", show="w5", sfx="ui_pop")],
     not_shown={"editing": "he works at the laptop", "exact": "idiom", "watching": "the camera view", "right": "idiom", "now": "idiom"})
# ---- the CTA (21-24)
beat(21, "dining_room", {"ethan": [-4, 1.0, 60]}, [d("ethan", "turn", "w2", yaw=0), d("ethan", "face", 0, face="smug")], life=[0, 0], no_autoface=True, lens_ok=True,
     not_shown={"turns": "he turns to the lens", "camera": "the lens", "toward": "idiom"})
beat(22, "dining_room", {"ethan": P(-1, 1.0)}, [d("ethan", "face", 0, face="smug"), d("ethan", "point", "w1", xy=[0, 8])], life=[0, 0], no_autoface=True, lens_ok=True,
     not_shown={"still": "idiom", "watching": "he stares at the viewer"})
beat(23, "dining_room", {"ethan": P(-1, 1.0)}, [d("ethan", "face", 0, face="joy")], life=[0, 0], no_autoface=True, lens_ok=True,
     signs=[sg("Want stories like this?", pos=[-1, -2.0, 8.6], color=GREEN, size=0.5, name="s_want", show="w1", sfx="ui_pop")],
     not_shown={"create": "the sign", "stories": "the sign", "like": "idiom", "this": "idiom"})
beat(24, "dining_room", {"ethan": P(-1, 1.0)}, [d("ethan", "face", 0, face="happy"), d("ethan", "wave", "w6", side="r")], life=[0, 0], no_autoface=True, lens_ok=True,
     signs=[sg("COMMENT: STORY", pos=[-1, -2.0, 8.6], color=GOLD, size=0.75, name="s_cta", show=0.2, sfx="ui_confirm"), sg("get the skill", pos=[-1, -2.0, 6.9], color=GREEN, size=0.6, name="s_cta2", show="w6")],
     not_shown={"comment": "the sign", "send": "the sign", "skill": "the sign", "story": "the sign"})

def tg(b, who):
    names = {s["name"] for s in b["signs"]}
    return list(who) + ["prop:" + n for n in names if n in ("screen", "s_cta", "s_want")]
for i, b in enumerate(B):
    b.setdefault("signs", [])
    if not b.get("not_shown"): b.pop("not_shown", None)
    who = list(b["place"]); n = len(b["text"].split())
    extra = ["prop:" + s["name"] for s in b["signs"] if s.get("pos") is not None]
    extra += ["prop:laptop"] if any(pr.get("name") == "laptop" for pr in b.get("props", [])) else []
    if len(who) == 1:
        sh = [dict(on=who + extra, size="medium", height="chest", az=0, world_az=True, at=0),
              dict(on=who + extra, size="medium", height="chest", az=0, world_az=True, at="w%d" % max(2, n // 2))]
    elif len(who) == 2:
        sh = [dict(on=who + extra, size="medium", height="chest", az=0, world_az=True, at=0), dict(on=who[:1] + extra, size="medium", height="chest", az=0, world_az=True, at="w%d" % max(1, n // 2))]
    else:
        sh = [dict(on=who + extra, size="wide", height="chest", az=0, world_az=True, at=0)]
    if any(pr.get("name") == "laptop" for pr in b.get("props", [])):      # the laptop sits between lens and sitter: shoot from the side
        for s in sh: s.update(az=60 if i in (17, 19) else 45, world_az=True)
        if i == 8: [s.update(az=0) for s in sh]
        else: sh[0].update(size="medium" if i == 10 else "wide")
    b["shots"] = sh
# hand-fixed shots
B[10]["shots"][0] = dict(on=["jax", "prop:laptop"], size="wide", height="chest", az=45, world_az=True, at=0)
B[5]["shots"] = [dict(on=["jax"], size="medium", height="chest", az=0, world_az=True, at=0), dict(on=["jax", "prop:s_5m"], size="medium", height="chest", az=0, world_az=True, at="w5"),
                 dict(on=["jax", "prop:s_5m"], size="medium", height="chest", az=0, world_az=True, at="w9")]
B[7]["shots"] = [dict(on=["ethan"], size="medium", height="chest", az=0, world_az=True, at=0, side=True)]
B[19]["shots"] = [dict(on=["ethan", "prop:laptop"], size="wide", height="chest", az=45, world_az=True, at=0, move="pull", amount=0.05, drift=0.05)]
B[20]["shots"] = [dict(on=["ethan", "prop:laptop", "prop:s_this"], size="medium", height="chest", az=45, world_az=True, at=0, move="hold")]
B[21]["shots"] = [dict(on=["ethan"], size="medium", height="chest", az=0, world_az=True, at=0), dict(on=["ethan"], size="close", height="chest", az=0, world_az=True, at="w3")]
B[22]["shots"] = [dict(on=["ethan"], size="close", height="chest", az=0, world_az=True, at=0)]
B[23]["shots"] = [dict(on=["ethan", "prop:s_want"], size="medium", height="chest", az=0, world_az=True, at=0)]
B[24]["shots"] = [dict(on=["ethan", "prop:s_cta", "prop:s_cta2"], size="medium", height="chest", az=0, world_az=True, at=0)]
# round 2: close hook shots, bigger CTA
for i in (0, 1, 18):
    n = len(B[i]["text"].split())
    sg_ = lambda w: ["prop:" + s["name"] for s in B[i]["signs"] if s.get("over") == w]
    B[i]["shots"] = [dict(on=[w] + sg_(w), size="medium", height="chest", az=0, world_az=True, at="w%d" % k if k else 0) for w, k in (("skye", 0), ("tess", max(1, n // 3)), ("kai", max(2, 2 * n // 3)))]
for b in B:
    for s in b["signs"]:
        if s["name"] == "s_cta": s["size"] = 1.0
        if s["name"] == "s_cta2": s["size"] = 0.6
        if s["name"] == "s_want": s["size"] = 0.7
for i, b in enumerate(B):
    if any(pr.get("name") == "laptop" for pr in b.get("props", [])):
        b["set"] = "dining_room_desk"
        for w in b["place"]:
            if any(x.get("do") == "sit" and x.get("who") == w for x in b["do"]):
                b["place"][w] = [-4 if w == "ethan" else 0, -10.0, 0]
assert len(B) == len(T), (len(B), len(T))
p["beats"] = B
json.dump(p, open(clip + "/plan.json", "w", encoding="utf8"), indent=1)
print("beats", len(B))
