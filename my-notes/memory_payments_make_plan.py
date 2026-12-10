"""Builds bounce/clips/memory_payments/plan.json staging from the starter plan texts.
usage: python my-notes/memory_payments_make_plan.py bounce/clips/memory_payments
Yaw of conversing pairs is NOT set here: the engine's autoface rule (plan_story.autoface) turns them toward each other."""
import json, sys
clip = sys.argv[1]
p = json.load(open(clip + "/plan.json", encoding="utf8"))
T = [b["text"] for b in p["beats"]]
p["cast"] = {"leo": "red", "mom": "mom", "baker": "pizza_guy", "dad": "dad"}

def d(who, do, at=0, **k):
    return dict(who=who, do=do, at=at, **k)

B = []
def beat(i, set_, place, do, **k):
    B.append(dict(text=T[i], set=set_, place=place, do=do, **k))

C = "cafeteria"
# 0 hook: a customer sprints in, shakes the baker's hand and staggers back, memory gone
beat(0, C, {"dad": [-12, 0.5, -90], "baker": [6, 0.5, 90]},
     [d("dad", "run", 0, to=[0, 0.5]), d("baker", "wave", "w3"), d("baker", "face", "w3", face="grin"),
      d("dad", "face", "w5", face="dizzy"), d("dad", "fall_back", "w5")],
     sfx=[["sparkle", "w4", 0.7]], life=[0, 0])
beat(1, C, {"dad": [-2, 0.5, 0], "baker": [5, 0.5, 0]},
     [d("dad", "face", 0, face="dizzy"), d("baker", "face", 0, face="grin"), d("baker", "nod", "w2")], life=[0, 0])
beat(2, C, {"dad": [-2, 0.5, 0], "baker": [5, 0.5, 0]},
     [d("baker", "wave", "w2"), d("dad", "face", "w3", face="shock"), d("dad", "fall_back", "w7"),
      d("dad", "face", "w8", face="blank")], sfx=[["sparkle", "w2", 0.6]], life=[0, 0])
beat(3, C, {"leo": [-3, 0.5, 0], "baker": [3, 0.5, 0]},
     [d("baker", "give", "w1", to="leo", item="bread"), d("leo", "face", "w2", face="happy")], life=[0, 0])
beat(4, C, {"leo": [-3, 0.5, 0], "baker": [3, 0.5, 0]},
     [d("leo", "hold", 0, item="bread", until=3.0), d("leo", "face", 0, face="happy"),
      d("baker", "face", "w2", face="smug")], life=[0, 0])
beat(5, "park", {"leo": [-14, 0.5, -90]},
     [d("leo", "ride", "w5", to=[12, 0.5], until="w10"), d("leo", "face", "w5", face="joy")], life=[2, 1],
     props=[dict(prop="sneakers", name="shoes", pos=[-4, 4.0, 0], yaw=15, scale=1.5)])
beat(6, "north_pole", {"leo": [0, 0.5, 0]},
     [d("leo", "face", 0, face="joy"), d("leo", "hop", "w5"),
      d("leo", "look", "w5", turn=0, nod=-20)], life=[0, 0],
     props=[dict(prop="teddy", name="toy", pos=[4.5, 2.0, 0], yaw=155, scale=1.8)])
beat(7, C, {"baker": [0, 0.5, 0]},
     [d("baker", "face", "w2", face="evil")],
          shots=[dict(on="baker", size="medium", height="chest", az=0, at=0),
            dict(on="prop:jar", size="close", height="chest", az=0, at="w6")], life=[0, 0])
beat(8, "dining_room", {"mom": [-4, -10, 0], "leo": [4, -10, 0]},
     [d("mom", "sit", 0, on="chair2"), d("leo", "sit", 0, on="chair4"),
      d("leo", "eat", "w1", item="bread", until=3.0), d("mom", "face", "w1", face="sad")], life=[0, 0])
beat(9, "bedroom", {"mom": [-4, -3, -90]}, [d("mom", "sit", 0, on="bed"), d("mom", "face", 0, face="pain")], life=[0, 0])
beat(10, "bedroom", {"mom": [-4, -3, -90]}, [d("mom", "sit", 0, on="bed"), d("mom", "face", 0, face="sad")], life=[0, 0])
beat(11, "baseplate_night", {"mom": [-12, 0.5, -90], "baker": [6, 0.5, 90]},
     [d("mom", "walk", 0, to=[0, 0.5]), d("baker", "wave", "w4"), d("mom", "face", "w4", face="pain")],
     sfx=[["sparkle", "w4", 0.6]], life=[0, 0])
beat(12, "driveway", {"leo": [-3, 0.5, 0], "mom": [3, 0.5, 0]},
     [d("leo", "face", "w3", face="worried"), d("leo", "nod", "w5")], life=[0, 0],
     props=[dict(prop="sneakers", name="shoes", pos=[0, 3.5, 0], yaw=0, scale=1.6)])
beat(13, "driveway", {"leo": [-3, 0.5, 0], "mom": [3, 0.5, 0]},
     [d("mom", "face", 0, face="blank"), d("leo", "face", "w12", face="shock")], life=[0, 0])
beat(14, C, {"leo": [-13, 0.5, -90], "baker": [4, 0.5, 90]},
     [d("leo", "run", 0, to=[-2, 0.5])], life=[0, 0])
beat(15, C, {"leo": [-2.5, 0.5, 0], "baker": [3.5, 0.5, 0]},
     [d("leo", "face", "w3", face="cry")], life=[0, 0])
beat(16, C, {"leo": [-2.5, 0.5, 0], "baker": [3.5, 0.5, 0]},
     [d("baker", "face", 0, face="worried"), d("leo", "point", "w2", xy=[3.5, 0.5])], life=[0, 0],
     not_shown={"give": "idiom: asking for her memories back"})
beat(17, C, {"leo": [-2.5, 0.5, 0], "baker": [3.5, 0.5, 0]},
     [d("baker", "face", 0, face="sad"), d("baker", "nod", "w3")], life=[0, 0])
beat(18, C, {"leo": [-2.5, 0.5, 0], "baker": [3.5, 0.5, 0]},
     [d("baker", "face", 0, face="sad"), d("baker", "nod", "w4")], life=[0, 0])
beat(19, C, {"leo": [-2.5, 0.5, 0], "baker": [3.5, 0.5, 0]},
     [d("leo", "give", "w2", to="baker", item="ticket"), d("leo", "face", "w2", face="sad")],
     sfx=[["sparkle", "w5", 0.7]], life=[0, 0])
beat(20, "park", {"mom": [2, -4.6, 0]},
     [d("mom", "sit", 0, on="bench5"), d("mom", "face", "w3", face="cry")], life=[1, 0],
     props=[dict(prop="park_bench", name="bench", pos=[2, -4.6, 0], yaw=0)])
beat(21, "park", {"leo": [-14, 0.5, -90], "mom": [2, -4.6, 0]},
     [d("mom", "sit", 0, on="bench5"), d("mom", "face", 0, face="cry"),
      d("leo", "walk", 0, to=[-6, 0.5]), d("leo", "face", "w3", face="worried")], life=[1, 0])
beat(22, "park", {"leo": [-6, 2.9, 0], "mom": [-6, 0.0, 0]},
     [d("mom", "face", 0, face="teary"), d("mom", "hug", "w1", to="leo", until="w3")], life=[0, 0], no_autoface=True)
beat(23, "park", {"leo": [-9, 0.5, 0], "mom": [-3, 0.5, 0]},
     [d("leo", "face", "w2", face="worried"), d("mom", "face", 0, face="teary")], life=[0, 0])
beat(24, "park", {"leo": [-9, 0.5, 0], "mom": [-3, 0.5, 0]},
     [d("mom", "face", 0, face="teary"), d("mom", "face", "w5", face="sad")], life=[0, 0])
beat(25, "park", {"leo": [-9, 0.5, 0], "mom": [-3, 0.5, 0]},
     [d("mom", "hold", 0, item="bread", until=3.0), d("mom", "face", "w1", face="happy")], life=[0, 0])
beat(26, "park", {"leo": [-9, 0.5, 0], "mom": [-3, 0.5, 0]},
     [d("mom", "face", 0, face="teary"), d("leo", "face", "w4", face="happy")],
     sfx=[["sparkle", "w2", 0.7]], life=[0, 0])

WALK = {0, 5, 11, 14, 21}
for i, b in enumerate(B):
    if "shots" in b or i in WALK:
        continue
    who = [w for w in b["place"]]
    n = len(b["text"].split())
    sh = []
    if len(who) == 2:                       # RULE: a pair opens on a two-shot, then 3/4 singles (world az: the turn shows)
        sh.append(dict(on=who, size="medium", height="chest", az=0, world_az=True, at=0))
        sh.append(dict(on=who[0], size="medium", height="chest", az=0, world_az=True, at="w%d" % max(1, n // 3)))
        sh.append(dict(on=who[1], size="medium", height="chest", az=0, world_az=True, at="w%d" % max(2, 2 * n // 3)))
    else:
        for k, w in enumerate(who):
            sh.append(dict(on=w, size="medium", height="chest", az=0, at=0))
    b["shots"] = sh
B[0]["shots"] = [dict(on="dad", size="wide", height="chest", az=0, at=0, follow=True),
                 dict(on="baker", size="medium", height="chest", az=0, at="w3")]
B[5]["shots"] = [dict(on="leo", size="wide", height="chest", az=50, at=0, follow=True)]
B[5]["life"] = [0, 0]
B[11]["shots"] = [dict(on="mom", size="wide", height="chest", az=40, at=0, follow=True),
                  dict(on="baker", size="medium", height="chest", az=0, at="w4")]
B[14]["shots"] = [dict(on="leo", size="wide", height="chest", az=40, at=0, follow=True)]
B[21]["shots"] = [dict(on="leo", size="medium", height="chest", az=60, at=0, follow=True),
                  dict(on="mom", size="medium", height="chest", az=0, at="w3")]
B[22]["shots"] = [dict(on="mom", size="medium", height="chest", az=0, at=0)]
B[15]["shots"] = [dict(on=["leo", "baker"], size="medium", height="chest", az=0, world_az=True, at=0),
                  dict(on="leo", size="close", height="chest", az=0, world_az=True, at="w3")]
B[7]["shots"] = [dict(on="baker", size="medium", height="chest", az=0, at=0),
                 dict(on=["baker", "prop:jar"], size="medium", height="chest", az=0, at="w6")]

# ---- QA pass 2: glowing memories, jar, framing, poses
JAR = [4, -2.2, 2.6]
def jar(i, pos=JAR):
    B[i].setdefault("props", []).append(dict(prop="memory_jar", name="jar", pos=list(pos), yaw=0))
def orb(i, a, b, i0, i1, sc=1.0):
    mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, max(a[2], b[2]) + 2.2]
    keys = [["w%d" % i0, a[0], a[1], 0, a[2], 0, 0.7 * sc], ["w%d+0.3" % i0, mid[0], mid[1], 0, mid[2], 0, 1.0 * sc],
            ["w%d" % i1, b[0], b[1], 0, b[2], 0, 0.5 * sc]]
    B[i].setdefault("props", []).append(dict(prop="memory_orb", name="memory", pos=a, yaw=0, path=keys,
                                             show="w%d" % i0, hide="w%d+0.1" % i1))
for i in (1, 2, 3, 4, 7, 14, 15, 16, 17, 18, 19):
    jar(i)
jar(0, [9, -2.2, 2.6])
JTOP = [4, -2.2, 3.9]
orb(0, [0, 0.5, 5.2], [9, -2.2, 3.9], 3, 5)
orb(2, [-2, 0.5, 5.2], JTOP, 4, 7)
orb(3, [-3, 0.5, 5.2], JTOP, 4, 6)
jar(11, [9, -0.5, 0.0]); orb(11, [0, 0.5, 5.2], [9, -0.5, 2.6], 4, 6)
for a_, b_ in ((2, 4), (3, 5), (4, 6)):
    orb(19, [-2.5, 0.5, 5.2], JTOP, a_, b_)
orb(26, [-3, 0.5, 5.2], [-3, 0.5, 14], 2, 8)
B[7]["props"].append(dict(prop="memory_orb", name="glow", pos=[4, -2.2, 4.8], yaw=0, scale=1.9, show="w10"))
B[7]["do"].append(d("baker", "nod", "w6"))
# framing: no giant close-ups except Leo's cry
for i, b in enumerate(B):
    for s in b.get("shots", []):
        if s.get("size") == "close" and i not in (15, 6):
            s["size"] = "medium"
B[0]["shots"] = [dict(on="dad", size="medium", height="chest", az=35, at=0, follow=True),
                 dict(on="baker", size="medium", height="chest", az=0, at="w3")]
# mom on the bench: hands to face instead of the bouncy arms-out sit
B[20]["do"].append(d("mom", "pose", "w4", pose="hands_on_face", face="cry"))
B[21]["do"].append(d("mom", "pose", "w1", pose="hands_on_face", face="cry"))
B[21].setdefault("props", []).append(dict(prop="park_bench", name="seat", pos=[2, -4.6, 0], yaw=0))

# ---- QA pass 3
B[7]["shots"] = [dict(on="baker", size="medium", height="chest", az=0, at=0),
                 dict(on="baker", size="medium", height="chest", az=30, at="w4"),
                 dict(on=["baker", "prop:jar"], size="wide", height="chest", az=-20, at="w8")]
B[7]["do"].append(d("baker", "wave", "w3"))
B[20]["shots"] = [dict(on="mom", size="wide", height="chest", az=25, world_az=True, at=0)]
B[26]["shots"] = [dict(on="mom", size="medium", height="chest", az=0, at=0, world_az=True)]
B[26]["place"]["leo"] = [-7.5, 0.5, 0]
for pr in B[26]["props"]:
    if pr["prop"] == "memory_orb":
        pr["path"][2][4] = 7.4
        pr["name"] = "lightball"
B[5]["shots"] = [dict(on="prop:shoes", size="wide", height="high", az=0, at=0),
                 dict(on="leo", size="wide", height="chest", az=35, at="w5", follow=True, pose_at="w7")]
B[6]["shots"] = [dict(on="leo", size="medium", height="chest", az=0, at=0)]
B[6]["place"]["leo"] = [-1.5, 0.5, 20]
for i in (3, 19):                          # a hand-over reads in profile (the give verb turns both to face each other)
    for s in B[i]["shots"]:
        s["side"] = True
assert len(B) == len(T), (len(B), len(T))
p["beats"] = B
json.dump(p, open(clip + "/plan.json", "w", encoding="utf8"), indent=1)
print("beats", len(B))
