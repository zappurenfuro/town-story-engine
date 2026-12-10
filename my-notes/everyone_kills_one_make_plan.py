"""Staging for bounce/clips/everyone_kills_one. usage: python my-notes/everyone_kills_one_make_plan.py bounce/clips/everyone_kills_one
Pair yaws are left to the engine's autoface rule; pairs open on a two-shot (world az) so the turn shows."""
import json, sys
clip = sys.argv[1]
p = json.load(open(clip + "/plan.json", encoding="utf8"))
T = [b["text"] for b in p["beats"]]
p["cast"] = {"noah": "red", "dad": "dad", "mom": "mom", "kai": "kai", "mia": "mia", "milo": "milo", "ivy": "ivy",
             "ben": "ben", "dex": "dex", "lily": "lily", "crook": "pizza_guy"}
B = []
def d(who, do, at=0, **k): return dict(who=who, do=do, at=at, **k)
def beat(i, set_, place, do=None, **k): B.append(dict(text=T[i], set=set_, place=place, do=do, **k))
def P(x, y=0.5): return [x, y, 0]

# ---- the rules of the town
beat(0, "park", {"mia": P(-4), "milo": P(4)}, [d("mia", "nod", "w3"), d("milo", "nod", "w5"), d("mia", "face", 0, face="happy")], life=[1, 0])
beat(1, "park", {"noah": P(-2)}, [d("noah", "hold", 0, item="black_card", until=9), d("noah", "face", 0, face="happy")], life=[1, 0],
     sfx=[["sparkle", "w5", 0.6]], props=[dict(prop="black_card", name="card", pos=[1.6, 0.5, 4.6], yaw=0, scale=2.6)])
beat(2, "park", {"noah": P(-2)}, [d("noah", "hold", 0, item="black_card", until=9), d("noah", "face", "w2", face="worried")], life=[0, 0])
beat(3, "park", {"ben": P(-4), "dex": P(4)}, [d("ben", "wave", "w2"), d("dex", "wave", "w3"), d("ben", "face", 0, face="happy"), d("dex", "face", 0, face="happy")], life=[1, 0])
beat(4, "park", {"ivy": P(-4), "lily": P(4)}, [d("ivy", "nod", "w2"), d("lily", "nod", "w4"), d("ivy", "face", 0, face="worried"), d("lily", "face", 0, face="worried")], life=[1, 0], not_shown={"card": "idiom: whose card was used; the card is shown in beats 1-2"})
beat(5, "park", {"milo": P(-4), "ben": P(4)}, [d("milo", "nod", "w2"), d("ben", "nod", "w4"), d("milo", "face", 0, face="worried"), d("ben", "face", "w3", face="worried")], life=[1, 0])
beat(6, "park", {"crook": P(-4), "lily": P(4)}, [d("crook", "face", 0, face="shock"), d("lily", "face", 0, face="smug"), d("lily", "nod", "w4")], life=[1, 0])
beat(7, "park", {"dad": P(-3, 2.5), "mom": P(3, 2.5)}, [d("dad", "face", 0, face="happy"), d("mom", "face", 0, face="smug"), d("mom", "nod", "w9")], life=[0, 0],
     props=[dict(prop="wedding_arch", name="arch", pos=[0, -3, 0], yaw=0)], not_shown={"sleep": "narration idiom, nothing to stage", "kill": "idiom"})
# ---- the dinner (standing in front of the long table: seated people vanish behind it from the lens)
beat(8, "dining_room", {"noah": [0, 1.5, 0]}, [d("noah", "face", 0, face="joy"), d("noah", "hop", "w3")], life=[0, 0])
def fam(noah_yaw, mom_yaw=-45, dad_yaw=45): return {"mom": [-6, 1.5, mom_yaw], "noah": [0, 1.5, noah_yaw], "dad": [6, 1.5, dad_yaw]}
beat(9, "dining_room", fam(45), [d("noah", "face", 0, face="worried"), d("noah", "nod", "w3")], life=[0, 0], no_autoface=True,
     props=[dict(prop="black_card", name="card", pos=[0.6, 1.5, 4.6], yaw=0, scale=1.8)])
beat(10, "dining_room", fam(45), [d("dad", "face", 0, face="blank"), d("noah", "face", 0, face="happy")], life=[0, 0], no_autoface=True)
beat(11, "dining_room", fam(-45), [d("mom", "face", 0, face="blank"), d("noah", "face", 0, face="happy")], life=[0, 0], no_autoface=True)
beat(12, "dining_room", {"noah": [0, 1.5, 0], "kai": [6, 1.5, 0]}, [d("kai", "face", 0, face="blank"), d("noah", "face", 0, face="happy")], life=[0, 0])
beat(13, "dining_room", {"noah": [0, 1.5, 0]}, [d("noah", "face", 0, face="happy"), d("noah", "hop", "w1")], life=[0, 0])
beat(14, "dining_room", fam(0, -30, 30), [d("noah", "face", 0, face="happy"), d("dad", "face", "w3", face="smug")], life=[0, 0], no_autoface=True, lens_ok=True)
# ---- the paper
PAPER = lambda nm: [dict(prop="document", name=nm, pos=[1.9, 0, 3.6], yaw=180, scale=2.2)]
beat(15, "bedroom", {"noah": [0, 0, 0]}, [d("noah", "hold", "w5", item="document", until=9), d("noah", "face", 0, face="worried")], life=[0, 0], props=PAPER("paper"),
     not_shown={"drawer": "the drawer is off-screen; the paper is what matters"})
for i, f in ((16, "blank"), (17, "shock"), (18, "shock"), (19, "sad"), (20, "shock"), (21, "pain")):
    beat(i, "bedroom", {"noah": [0, 0, 0]}, [d("noah", "hold", 0, item="document", until=9), d("noah", "face", 0, face=f)], life=[0, 0], props=PAPER("program" if i == 16 else "paper"),
         not_shown={"cards": "unused cards are a number in the policy, not an object"} if i == 18 else None)
beat(22, "bedroom", {"noah": [0, 0, 0]}, [d("noah", "face", 0, face="cry")], life=[0, 0])
beat(23, "bedroom", {"noah": [0, 0, 0]}, [d("noah", "face", 0, face="pain")], life=[0, 0])
# ---- the door
DOOR = [dict(prop="door_leaf", name="door", pos=[10, 4, 0], yaw=0)]
beat(24, "dining_room", {"noah": [-8, 1.5, -90]}, [d("noah", "run", 0, to=[5, 1.5]), d("noah", "face", 0, face="shock")], life=[0, 0], props=DOOR)
beat(25, "dining_room", {"noah": [0, 1.5, 0], "dad": [6, 1.5, 0]}, [d("dad", "face", 0, face="evil"), d("noah", "face", 0, face="shock")], life=[0, 0], props=DOOR)
beat(26, "dining_room", {"mom": [-6, 1.5, 0]}, [d("mom", "face", 0, face="smug"), d("mom", "pose", "w1", pose="both_arms_up")], life=[0, 0],
     props=[dict(prop="curtains", name="curtains", pos=[-5, -12.2, 0], yaw=0, show="w1")],
     shots=[dict(on="mom", size="medium", height="chest", az=0, world_az=True, at=0), dict(on="prop:curtains", size="wide", height="chest", az=0, world_az=True, at="w1")])
beat(27, "dining_room", {"dad": [-6, 1.5, -45], "noah": [0, 1.5, -45], "kai": [6, 1.5, 45]}, [d("kai", "face", 0, face="evil"), d("noah", "face", 0, face="worried"), d("dad", "face", 0, face="smug")], life=[0, 0], no_autoface=True,
     not_shown={"card": "idiom: which of us uses a card; shown in beats 1 and 29"})
beat(28, "dining_room", {"noah": [0, 1.5, 0]}, [d("noah", "hold", "w3", item="black_card", until=9), d("noah", "face", 0, face="worried")], life=[0, 0])
beat(29, "dining_room", {"noah": [0, 1.5, 0]}, [d("noah", "hold", 0, item="black_card", until=9), d("noah", "face", 0, face="evil")], life=[0, 0],
     props=[dict(prop="black_card", name="card", pos=[2.0, 0.5, 4.8], yaw=0, scale=2.6)])
beat(30, "dining_room", {"dad": [-6, 1.5, 0], "mom": [0, 1.5, 0], "kai": [6, 1.5, 0]}, no_autoface=True, lens_ok=True, do=[d("dad", "face", 0, face="shock"), d("mom", "face", 0, face="shock"), d("kai", "face", 0, face="shock")], life=[0, 0])
beat(31, "dining_room", {"dad": [-6, 1.5, 0], "mom": [0, 1.5, 0], "kai": [6, 1.5, 0]}, no_autoface=True, lens_ok=True, do=[d("dad", "face", 0, face="worried"), d("mom", "face", 0, face="worried"), d("kai", "face", 0, face="worried")], life=[0, 0])

WALK = {24}
for i, b in enumerate(B):
    if b.get("not_shown") is None:
        b.pop("not_shown", None)
    if "shots" in b or i in WALK:
        continue
    who = list(b["place"]); n = len(b["text"].split())
    if len(who) == 1:
        sh = [dict(on=who[0], size="medium", height="chest", az=0, at=0)]
    if 0:
        pass
    elif len(who) == 2:
        sh = [dict(on=who, size="medium", height="chest", az=0, world_az=True, at=0),
              dict(on=who[0], size="medium", height="chest", az=0, world_az=True, at="w%d" % max(1, n // 3)),
              dict(on=who[1], size="medium", height="chest", az=0, world_az=True, at="w%d" % max(2, 2 * n // 3))]
    else:
        sh = [dict(size="wide", height="chest", az=0, world_az=True, at=0)]
        for k, w in enumerate(who):
            if any(dd.get("who") == w and dd.get("do") == "face" and dd.get("face") in ("blank", "smug", "evil") for dd in b["do"]):
                sh.append(dict(on=w, size="medium", height="chest", az=0, world_az=True, at="w1"))
    b["shots"] = sh
B[24]["shots"] = [dict(on="noah", size="wide", height="chest", az=30, at=0, follow=True, pose_at="w2")]
B[27]["shots"] = [dict(size="wide", height="chest", az=0, world_az=True, at=0), dict(on="kai", size="medium", height="chest", az=0, world_az=True, at="w2"),
                  dict(on="noah", size="medium", height="chest", az=0, world_az=True, at="w8")]
B[30]["shots"] = [dict(on="dad", size="medium", height="chest", az=0, world_az=True, at=0), dict(on="kai", size="medium", height="chest", az=0, world_az=True, at="w2")]
B[31]["shots"] = [dict(on="mom", size="medium", height="chest", az=0, world_az=True, at=0), dict(on="dad", size="medium", height="chest", az=0, world_az=True, at="w5"),
                  dict(on="kai", size="medium", height="chest", az=0, world_az=True, at="w9")]
for i in range(15, 22):          # the paper must be in frame with Noah (two-shot with the paper prop)
    nm = [pr["name"] for pr in B[i]["props"] if pr["prop"] == "document"][0]
    B[i]["shots"] = [dict(on=["noah", "prop:" + nm], size="medium", height="chest", az=0, world_az=True, at=0)]
B[25]["shots"] = [dict(on=["noah", "dad"], size="medium", height="chest", az=0, world_az=True, at=0),
                  dict(on=["dad", "prop:door"], size="medium", height="chest", az=0, world_az=True, at="w2")]
for i in (22, 23):
    B[i]["shots"] = [dict(on="noah", size="close", height="chest", az=0, at=0)]
for i in (1, 2):
    B[i]["shots"] = [dict(on="noah", size="close", height="chest", az=0, at=0)]
assert len(B) == len(T), (len(B), len(T))
p["beats"] = B
json.dump(p, open(clip + "/plan.json", "w", encoding="utf8"), indent=1)
print("beats", len(B))
