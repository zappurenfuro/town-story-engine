"""Staging for bounce/clips/price_tag (Version B: forgiveness ending). usage: python my-notes/price_tag_b_make_plan.py bounce/clips/price_tag_b
Every actor wears a floating price tag (plan "signs", over: actor) in every beat they appear: gold = millions, blue = thousands,
red = under $100; after the reveal (beats 18-21) the tags turn red = 'what people would pay to see you dead'. Oliver's is always $0 (green)."""
import json, sys
clip = sys.argv[1]
p = json.load(open(clip + "/plan.json", encoding="utf8"))
T = [b["text"] for b in p["beats"]]
p["cast"] = {"oliver": "red", "dad": "dad", "mom": "mom", "mayor": "mayor", "jax": "jax", "fogg": "fogg", "gov": "principal", "ben": "ben",
             "dex": "dex", "ivy": "ivy", "lily": "lily", "gary": "gary", "zoe": "zoe", "skye": "skye", "kai": "kai"}
PRICE = {"oliver": ("$0", "#34d399"), "dad": ("$2.45M", "#facc15"), "mom": ("$310K", "#60a5fa"), "mayor": ("$15M", "#facc15"),
         "jax": ("$800K", "#60a5fa"), "fogg": ("$70K", "#60a5fa"), "gov": ("$1.1M", "#facc15"), "ben": ("$48K", "#60a5fa"),
         "dex": ("$31K", "#60a5fa"), "ivy": ("$3.2M", "#facc15"), "lily": ("$900", "#60a5fa"), "gary": ("$60", "#ef4444"),
         "zoe": ("$85", "#ef4444"), "skye": ("$22M", "#facc15"), "kai": ("$12M", "#facc15")}
B = []
RED = False
def tags(who, red=None, **k):
    k = dict(dict(sfx=False), **k)
    out = []
    for w in who:
        txt, col = PRICE[w]
        out.append(dict(text=txt, over=w, color="#ef4444" if (RED if red is None else red) and w != "oliver" else col, size=0.7, z=7.6 if w == "mayor" else 6.5,
                        name="tag_" + w, **k))
    return out
def d(who, do, at=0, **k): return dict(who=who, do=do, at=at, **k)
def beat(i, set_, place, do=None, **k):
    sg = tags(list(place) if not k.pop("notags", False) else [], red=k.pop("red", None), **k.pop("tagkw", {}))
    B.append(dict(text=T[i], set=set_, place=place, do=do, signs=sg + k.pop("signs", []), **k))
def P(x, y=0.5, yaw=0): return [x, y, yaw]
CRIB = lambda: [dict(prop="bassinet", name="crib", pos=[0, 0.5, 0], yaw=0, scale=1.4)]
BABY = lambda txt, **k: [dict(dict(text=txt, pos=[-1.26, 0.5, 6.1], color="#34d399", size=0.9, name="tag_baby", sfx=False), **k)]
DOOR = lambda: [dict(prop="door_leaf", name="door", pos=[-17.9, -12.75, 0], yaw=0)]

# ---- the rules of the town (0-4)
beat(0, "park", {"ben": P(-8), "ivy": P(0), "dex": P(8)}, [d("ben", "face", 0, face="happy"), d("ivy", "face", 0, face="smug"), d("dex", "face", 0, face="worried")],
     life=[1, 0], no_autoface=True, lens_ok=True, tagkw=dict(show=0.5))
beat(1, "park", {"mayor": P(-5), "gary": P(5)}, [d("mayor", "face", 0, face="smug"), d("gary", "face", 0, face="worried")], life=[1, 0])
beat(2, "dining_room", {"skye": [-5, 1.5, 0], "kai": [5, 1.5, 0]}, [d("skye", "face", 0, face="joy"), d("kai", "face", 0, face="smug")], life=[0, 0],
     not_shown={"mansions": "the dining room is the mansion"})
beat(3, "park", {"jax": P(-5), "gary": P(5)}, [d("jax", "face", 0, face="smug"), d("gary", "face", 0, face="sad"), d("jax", "point", "w5", xy=[5, 0.5])], life=[1, 0],
     not_shown={"garbage": "idiom: treated like garbage"})
beat(4, "park", {"ben": P(-4), "ivy": P(4)}, [d("ben", "face", 0, face="worried"), d("ivy", "face", 0, face="worried"), d("ben", "nod", "w6")], life=[1, 0],
     not_shown={"numbers": "tags are the numbers"})
# ---- the worthless child (5-10)
beat(5, "doctor_office", {"mom": P(-5), "dad": P(5)}, [d("mom", "face", 0, face="joy"), d("dad", "face", 0, face="joy")], life=[0, 0], props=CRIB(),
     not_shown={"born": "the baby sleeps in the bassinet"}, notags=True)
beat(6, "doctor_office", {"mom": P(-5), "dad": P(5)}, [d("mom", "face", 0, face="worried"), d("dad", "face", 0, face="worried")], life=[0, 0], notags=True, props=CRIB(),
     signs=BABY("$?", show="w3", sfx="ui_pop"), not_shown={"head": "the tag floats above the baby's head"})
beat(7, "doctor_office", {"mom": P(-5), "dad": P(5)}, [d("mom", "face", 0, face="shock"), d("dad", "face", 0, face="shock")], life=[0, 0], notags=True, props=CRIB(),
     signs=BABY("$0", show=0.0, sfx="ui_error"), not_shown={"dollars": "shown as the $0 tag"})
beat(8, "doctor_office", {"mom": P(-5), "dad": P(5)}, [d("mom", "face", 0, face="shock"), d("dad", "face", 0, face="worried")], life=[0, 0], notags=True, props=CRIB(),
     signs=BABY("$0", show=0.0), not_shown={"person": "the baby is in the bassinet"})
beat(9, "doctor_office", {"mom": P(-5), "dad": P(5)}, [d("mom", "face", 0, face="sad"), d("dad", "face", 0, face="sad")], life=[0, 0], notags=True, props=CRIB(), signs=BABY("$0", show=0.0),
     no_autoface=True, lens_ok=True, not_shown={"ashamed": "sad faces", "abandoned": "they turn from the baby"})
beat(10, "park", {"oliver": P(-4), "jax": P(4)}, [d("oliver", "hold", 0, item="pizza_slice", until=9), d("oliver", "face", 0, face="worried"), d("jax", "face", 0, face="smug"),
     d("jax", "point", "w10", xy=[-4, 0.5])], life=[1, 0], not_shown={"job": "he works with whatever he carries", "mistreated": "jax sneers", "hate": "idiom"})
# ---- the incident (11-16)
beat(11, "park", {"mayor": P(-4), "jax": P(4)}, [d("mayor", "face", 0, face="smug"), d("jax", "face", 0, face="evil"), d("mayor", "fall_back", "w10")], life=[0, 0],
     not_shown={"murdered": "the second richest man falls", "second": "idiom: rank"})
beat(12, "park", {"jax": P(0)}, [d("jax", "face", 0, face="joy"), d("jax", "pose", "w4", pose="both_arms_up")], life=[0, 0], notags=True,
     signs=[dict(text="+$15M", over="jax", color="#facc15", size=0.7, z=6.4, name="tag_jax", show="w4", sfx="ui_confirm"), ],
     not_shown={"payment": "the +$15M tag", "anonymous": "idiom", "system": "idiom", "received": "the +$15M tag", "murderer": "jax"})
beat(13, "map_room", {"fogg": P(-5), "gov": P(5)}, [d("fogg", "face", 0, face="worried"), d("gov", "face", 0, face="shock")], life=[0, 0],
     signs=[dict(text="DATABASE", pos=[0, -3.0, 6.2], color="#60a5fa", size=0.6, name="db", show=0.0, sfx="ui_error")], not_shown={"police": "fogg", "hidden": "idiom", "anonymous": "idiom", "payments": "the DATABASE sign"})
beat(14, "map_room", {"fogg": P(-5), "gov": P(5)}, [d("fogg", "face", 0, face="shock"), d("gov", "face", 0, face="blank")], life=[0, 0],
     signs=[dict(text="$15M = $15M", pos=[0, -3.0, 6.2], color="#facc15", size=0.55, name="db", show=0.0, sfx="ui_confirm")], not_shown={"payment": "the = sign", "tag": "the tags", "price": "the tags"})
# ---- the revelation (17-21): tags turn red
RED = True
beat(15, "park", {"ben": P(-8), "ivy": P(0), "dex": P(8)}, [d("ben", "face", 0, face="shock"), d("ivy", "face", 0, face="worried"), d("dex", "face", 0, face="shock")], life=[0, 0],
     no_autoface=True, lens_ok=True, red=False, not_shown={"numbers": "tags", "valuable": "idiom"})
beat(16, "park", {"ben": P(-8), "ivy": P(0), "dex": P(8)}, [d("ben", "face", 0, face="shock"), d("ivy", "face", 0, face="shock"), d("dex", "face", 0, face="shock")], life=[0, 0],
     no_autoface=True, lens_ok=True, tagkw=dict(sfx="ui_error"), not_shown={"dead": "the tags turn blood red", "pay": "idiom"})
beat(17, "dining_room", {"skye": [-5, 1.5, 0], "kai": [5, 1.5, 0]}, [d("skye", "face", 0, face="shock"), d("kai", "face", 0, face="worried")], life=[0, 0],
     not_shown={"gone": "idiom"})
RED = False
beat(18, "park", {"oliver": P(0)}, [d("oliver", "face", 0, face="happy")], life=[0, 0], not_shown={"worthless": "idiom"})
beat(19, "park", {"oliver": P(0)}, [d("oliver", "face", 0, face="joy"), d("oliver", "hop", "w3")], life=[0, 0], not_shown={"dead": "idiom"},
     sfx=[["sparkle", "w1", 0.6]])
# ---- the reversal (22-29)
beat(20, "park", {"skye": P(-5), "kai": P(5)}, [d("skye", "face", 0, face="shock"), d("kai", "face", 0, face="shock")], life=[1, 0], not_shown={"hierarchy": "idiom", "collapsed": "idiom"})
beat(21, "dining_room", {"skye": [-8, 1.5, 0], "kai": [4, 1.5, 0]}, [d("skye", "face", 0, face="worried"), d("kai", "face", 0, face="worried")], life=[0, 0], props=DOOR(),
     not_shown={"mansions": "the dining room is the mansion", "locked": "they stand against the door"})
beat(22, "park", {"ben": P(-8), "gary": P(0), "lily": P(8)}, [d("ben", "face", 0, face="happy"), d("gary", "face", 0, face="happy"), d("lily", "face", 0, face="happy")], life=[0, 0],
     no_autoface=True, lens_ok=True, not_shown={"numbers": "tags", "wanted": "idiom", "friends": "smiles", "partners": "smiles"})
beat(23, "park", {"ivy": P(-8), "oliver": P(0), "lily": P(8)}, [d("ivy", "face", 0, face="happy"), d("oliver", "face", 0, face="happy"), d("lily", "face", 0, face="happy")], life=[0, 0],
     no_autoface=True, lens_ok=True, not_shown={"trusted": "idiom", "town": "the park"})
beat(24, "dining_room", {"oliver": [-11, -3.0, 90]}, [d("oliver", "face", 0, face="worried")], life=[0, 0], props=DOOR(), sfx=[["wood_knock_0", "w5", 0.9], ["wood_knock_1", "w6", 0.9]],
     not_shown={"evening": "idiom", "knocked": "the knock sound", "someone": "idiom"})
beat(25, "dining_room", {"oliver": [-9, -3.0, 0], "dad": [-15, -3.0, 0]}, [d("dad", "face", 0, face="worried"), d("oliver", "face", 0, face="shock")], life=[0, 0], props=DOOR())
beat(26, "dining_room", {"oliver": [-9, -3.0, 0], "dad": [-15, -3.0, 0]}, [d("dad", "face", 0, face="worried"), d("oliver", "face", 0, face="shock")], life=[0, 0], props=DOOR(),
     tagkw=dict(sfx=False), not_shown={"dollars": "the $2.45M tag"})
beat(27, "dining_room", {"oliver": [-9, -3.0, 0], "dad": [-15, -3.0, 0]}, [d("dad", "face", 0, face="cry"), d("dad", "pose", "w2", pose="both_arms_up"), d("oliver", "face", 0, face="blank")], life=[0, 0], props=DOOR(),
     not_shown={"let": "idiom", "begged": "arms up"})
# ---- the ending (30-37)

# ---- the ending (28-38): forgiveness
IN = dict(life=[0, 0], props=DOOR())
beat(28, "dining_room", {"oliver": [-9, -3.0, 0], "dad": [-15, -3.0, 0]}, [d("oliver", "walk", 0, to=[-6, -3.0], stop=True), d("dad", "walk", "w2", to=[-11, -3.0]), d("dad", "face", 0, face="worried"), d("oliver", "face", 0, face="blank")], **IN)
beat(29, "dining_room", {"oliver": [-6, -3.0, 0], "dad": [-11, -3.0, 0]}, [d("dad", "face", 0, face="cry"), d("oliver", "face", 0, face="blank")], **IN)
beat(30, "dining_room", {"oliver": [-6, -3.0, 0], "dad": [-11, -3.0, 0]}, [d("dad", "face", 0, face="cry"), d("dad", "pose", "w3", pose="both_arms_up"), d("oliver", "face", 0, face="sad")], **IN, not_shown={"help": "idiom"})
beat(31, "dining_room", {"oliver": [-6, -3.0, 0], "dad": [-11, -3.0, 0]}, [d("oliver", "face", 0, face="sad"), d("dad", "face", 0, face="worried")], **IN, not_shown={"someone": "idiom"})
beat(32, "dining_room", {"oliver": [-6, -3.0, 0], "dad": [-11, -3.0, 0]}, [d("dad", "face", 0, face="sad"), d("dad", "nod", "w3"), d("oliver", "face", 0, face="blank")], **IN, not_shown={"shame": "his bowed head"})
# the tag changes: the old one hides, the new one pops in on "changed"
OLD = dict(text="$2.45M", over="dad", color="#facc15", size=0.7, z=6.5, name="tag_dad", sfx=False, hide="w6")
NEW = dict(text="$2.449M", over="dad", color="#facc15", size=0.7, z=6.5, name="tag_dad2", sfx="ui_error", sfx_gain=0.9, show="w6")
beat(33, "dining_room", {"oliver": [-6, -3.0, 0], "dad": [-11, -3.0, 0]}, [d("dad", "face", 0, face="sad"), d("oliver", "face", 0, face="blank")], **IN, notags=True,
     signs=tags(["oliver"]) + [OLD, NEW], not_shown={"number": "the tag", "head": "the tag above it"})
NEW0 = dict(NEW, show=0.0, sfx=False)
beat(34, "dining_room", {"oliver": [-6, -3.0, 0], "dad": [-11, -3.0, 0]}, [d("dad", "face", 0, face="sad"), d("oliver", "face", 0, face="blank")], **IN, notags=True,
     signs=tags(["oliver"]) + [NEW0], not_shown={"dollars": "the $2.449M tag"})
BOUNTY = dict(text="BOUNTY $1,000", over="dad", color="#ef4444", size=0.6, z=8.3, name="bounty", sfx="ui_error", sfx_gain=0.8, show="w3")
beat(35, "dining_room", {"oliver": [-6, -3.0, 0], "dad": [-11, -3.0, 0]}, [d("oliver", "face", 0, face="smug"), d("dad", "face", 0, face="shock")], **IN, notags=True,
     signs=tags(["oliver"]) + [NEW0, BOUNTY], not_shown={"secretly": "the bounty sign", "placed": "the bounty sign", "years": "idiom", "dollar": "the bounty sign"})
beat(36, "dining_room", {"oliver": [-6, -3.0, 0], "dad": [-11, -3.0, 0]}, [d("oliver", "face", 0, face="happy"), d("dad", "face", 0, face="joy")], **IN, notags=True,
     signs=tags(["oliver"]) + [NEW0, dict(BOUNTY, show=0.0, hide="w3", sfx=False)], not_shown={"withdrawn": "the bounty sign disappears"})
beat(37, "dining_room", {"oliver": [-6, -3.0, 0]}, [d("oliver", "face", 0, face="happy")], life=[0, 0], not_shown={"changed": "idiom", "number": "the tag"})
beat(38, "dining_room", {"oliver": [-6, -3.0, 0]}, [d("oliver", "face", 0, face="happy")], life=[0, 0], not_shown={"dollars": "the $0 tag"})

def tg(b, who):
    """the actors plus their floating tags (and any beat sign) as framing targets, so the number is always in frame"""
    names = {s["name"] for s in b["signs"]}
    return list(who) + ["prop:tag_" + w for w in who if "tag_" + w in names]
for i, b in enumerate(B):
    if b.get("not_shown") is None:
        b.pop("not_shown", None)
    who = list(b["place"]); n = len(b["text"].split())
    extra = ["prop:" + s["name"] for s in b["signs"] if s.get("pos") is not None]       # fixed signs (baby tag, DATABASE)
    extra += ["prop:crib"] if any(pr.get("name") == "crib" for pr in b.get("props", [])) else []
    if len(who) == 1:
        sh = [dict(on=tg(b, who) + extra, size="medium", height="chest", az=0, world_az=True, at=0)]
    elif len(who) == 2:
        sh = [dict(on=tg(b, who) + extra, size="medium", height="chest", az=0, world_az=True, at=0),
              dict(on=tg(b, who[:1]) + extra, size="medium", height="chest", az=0, world_az=True, at="w%d" % max(1, n // 3)),
              dict(on=tg(b, who[1:]) + extra, size="medium", height="chest", az=0, world_az=True, at="w%d" % max(2, 2 * n // 3))]
    else:
        sh = [dict(on=tg(b, who), size="wide", height="chest", az=0, world_az=True, at=0)]
    b["shots"] = sh
B[0]["shots"] = [dict(on=tg(B[0], ["ben", "ivy"]), size="medium", height="chest", az=0, world_az=True, at=0),
                 dict(on=tg(B[0], ["ivy", "dex"]), size="medium", height="chest", az=0, world_az=True, at="w8"),
                 dict(on=tg(B[0], ["ben", "ivy", "dex"]), size="wide", height="chest", az=0, world_az=True, at="w12")]
for i in (6, 7, 8):             # close on the bassinet and the tag floating above the baby's head
    B[i]["shots"] = B[i]["shots"][:1] + [dict(on=["prop:crib", "prop:tag_baby"], size="medium", height="chest", az=0, world_az=True, at="w3" if i == 6 else "w1")]
B[12]["shots"] = [dict(on=["jax", "prop:tag_jax"], size="medium", height="chest", az=0, world_az=True, at=0),
                  dict(on=["jax", "prop:tag_jax"], size="close", height="chest", az=0, world_az=True, at="w5")]
B[24]["shots"] = [dict(on=["oliver", "prop:door"], size="wide", height="chest", az=0, world_az=True, at=0, side=True)]
B[28]["shots"] = [dict(on=["oliver", "dad", "prop:tag_dad"], size="wide", height="chest", az=0, world_az=True, at=0, side=True, pose_at="w2")]
for i in (33, 34):
    B[i]["shots"] = [dict(on=["dad", "prop:tag_dad2"] if i == 34 else ["dad", "prop:tag_dad"], size="medium", height="chest", az=0, world_az=True, at=0),
                     dict(on=["dad", "prop:tag_dad2"], size="medium", height="chest", az=0, world_az=True, at="w6" if i == 33 else "w2")]
B[35]["shots"] = [dict(on=["oliver", "dad", "prop:tag_dad2", "prop:bounty"], size="wide", height="chest", az=0, world_az=True, at=0),
                  dict(on=["oliver", "prop:tag_oliver"], size="medium", height="chest", az=0, world_az=True, at="w8")]
B[36]["shots"] = [dict(on=["oliver", "dad", "prop:tag_dad2"], size="wide", height="chest", az=0, world_az=True, at=0)]
assert len(B) == len(T), (len(B), len(T))
p["beats"] = B
json.dump(p, open(clip + "/plan.json", "w", encoding="utf8"), indent=1)
print("beats", len(B))
