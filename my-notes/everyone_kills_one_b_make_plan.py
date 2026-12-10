"""Staging for bounce/clips/everyone_kills_one_b (Version B). usage: python my-notes/everyone_kills_one_b_make_plan.py bounce/clips/everyone_kills_one_b
Door and curtains are mounted ON the dining room's back wall (y = -13): door at x -17.85..-14.35 (left of the table, clear of the
kitchen cabinets; +x is screen-LEFT), curtains over the right-hand window (x = 11, raised so the rod sits at the window top). Nothing floats in the middle of the room."""
import json, sys
clip = sys.argv[1]
p = json.load(open(clip + "/plan.json", encoding="utf8"))
T = [b["text"] for b in p["beats"]]
p["cast"] = {"noah": "red", "dad": "dad", "mom": "mom", "kai": "kai", "mia": "mia", "milo": "milo", "ivy": "ivy",
             "ben": "ben", "dex": "dex", "lily": "lily", "crook": "pizza_guy", "gov": "mayor"}
B = []
def d(who, do, at=0, **k): return dict(who=who, do=do, at=at, **k)
def beat(i, set_, place, do=None, **k): B.append(dict(text=T[i], set=set_, place=place, do=do, **k))
def P(x, y=0.5): return [x, y, 0]
def fam(noah_yaw, mom_yaw=-45, dad_yaw=45): return {"mom": [-6, 1.5, mom_yaw], "noah": [0, 1.5, noah_yaw], "dad": [6, 1.5, dad_yaw]}
DOOR = lambda: [dict(prop="door_leaf", name="door", pos=[-17.9, -12.75, 0], yaw=0)]
CURT = lambda show=None: [dict(prop="curtains", name="curtains", pos=[11, -12.1, 1.8], yaw=0, **({"show": show} if show else {}))]
PAPER = lambda nm: [dict(prop="document", name=nm, pos=[1.9, 0, 3.6], yaw=180, scale=2.2)]
CARD = lambda x, y=0.5, s=2.6: [dict(prop="black_card", name="card", pos=[x, y, 4.6], yaw=0, scale=s)]

# ---- the rules of the town (0-6)
beat(0, "park", {"mia": P(-4), "milo": P(4)}, [d("mia", "nod", "w3"), d("milo", "nod", "w5"), d("mia", "face", 0, face="happy")], life=[1, 0],
     not_shown={"kill": "idiom, nothing to stage"})
beat(1, "park", {"noah": P(-2)}, [d("noah", "hold", 0, item="black_card", until=9), d("noah", "face", 0, face="happy")], life=[1, 0],
     sfx=[["sparkle", "w5", 0.6]], props=CARD(1.6))
beat(2, "park", {"noah": P(-2)}, [d("noah", "hold", 0, item="black_card", until=9), d("noah", "face", "w2", face="worried")], life=[0, 0], props=CARD(1.6))
beat(3, "park", {"ben": P(-4), "dex": P(4)}, [d("ben", "wave", "w2"), d("dex", "wave", "w3"), d("ben", "face", 0, face="happy"), d("dex", "face", 0, face="happy")], life=[1, 0])
beat(4, "park", {"ivy": P(-4), "lily": P(4)}, [d("ivy", "nod", "w2"), d("lily", "nod", "w4"), d("ivy", "face", 0, face="worried"), d("lily", "face", 0, face="worried")], life=[1, 0],
     not_shown={"card": "idiom: whose card was used; the card is shown in beats 1-2"})
beat(5, "park", {"crook": P(-4), "lily": P(4)}, [d("crook", "face", 0, face="shock"), d("lily", "face", 0, face="smug"), d("lily", "nod", "w4")], life=[1, 0])
beat(6, "park", {"dad": P(-3, 2.5), "mom": P(3, 2.5)}, [d("dad", "face", 0, face="happy"), d("mom", "face", 0, face="smug"), d("mom", "nod", "w9")], life=[0, 0],
     props=[dict(prop="wedding_arch", name="arch", pos=[0, -3, 0], yaw=0)], not_shown={"sleep": "narration idiom, nothing to stage", "kill": "idiom"})
# ---- the dinner (standing in front of the long table: seated people vanish behind it from the lens)
beat(7, "dining_room", {"noah": [0, 1.5, 0]}, [d("noah", "face", 0, face="joy"), d("noah", "hop", "w3")], life=[0, 0])
beat(8, "dining_room", fam(45), [d("noah", "face", 0, face="worried"), d("noah", "nod", "w3")], life=[0, 0], no_autoface=True, props=CARD(0.6, 1.5, 1.8),
     not_shown={"cards": "idiom: who they used them on"})
beat(9, "dining_room", fam(45), [d("dad", "face", 0, face="blank"), d("noah", "face", 0, face="happy")], life=[0, 0], no_autoface=True)
beat(10, "dining_room", fam(-45), [d("mom", "face", 0, face="blank"), d("noah", "face", 0, face="happy")], life=[0, 0], no_autoface=True)
beat(11, "dining_room", {"noah": [0, 1.5, 0], "kai": [6, 1.5, 0]}, [d("kai", "face", 0, face="blank"), d("noah", "face", 0, face="happy")], life=[0, 0])
beat(12, "dining_room", {"noah": [0, 1.5, 0]}, [d("noah", "face", 0, face="happy"), d("noah", "hop", "w1")], life=[0, 0])
beat(13, "dining_room", fam(0, -30, 30), [d("noah", "face", 0, face="happy"), d("dad", "face", "w3", face="smug")], life=[0, 0], no_autoface=True, lens_ok=True)
# ---- the paper (14-21)
beat(14, "bedroom", {"noah": [0, 0, 0]}, [d("noah", "hold", "w5", item="document", until=9), d("noah", "face", 0, face="worried")], life=[0, 0], props=PAPER("paper"),
     not_shown={"drawer": "the drawer is off-screen; the paper is what matters"})
for i, f in ((15, "blank"), (16, "shock"), (17, "sad"), (18, "shock"), (19, "shock"), (20, "pain"), (21, "pain")):
    beat(i, "bedroom", {"noah": [0, 0, 0]}, [d("noah", "hold", 0, item="document", until=9), d("noah", "face", 0, face=f)], life=[0, 0], props=PAPER("program" if i == 15 else "paper"),
         not_shown={"killed": "idiom, the policy text is not staged", "card": "an unused card is a term in the policy paper"} if i == 16 else None)
# ---- the door: back wall, right of the table (22-25)
beat(22, "dining_room", {"noah": [-7, 1.5, 0]}, [d("noah", "run", 0, to=[-13, -2.0]), d("noah", "face", 0, face="shock")], life=[0, 0], props=DOOR())
beat(23, "dining_room", {"noah": [-11, -3.5, 0], "dad": [-15.5, -3.5, 0]}, [d("dad", "face", 0, face="evil"), d("noah", "face", 0, face="shock")], life=[0, 0], props=DOOR())
beat(24, "dining_room", {"mom": [12.5, -7.0, 0]}, [d("mom", "face", 0, face="smug"), d("mom", "pose", "w1", pose="both_arms_up")], life=[0, 0], props=CURT("w1"))
beat(25, "dining_room", {"dad": [-6, 1.5, -45], "noah": [0, 1.5, -45], "kai": [6, 1.5, 45]}, [d("kai", "face", 0, face="evil"), d("noah", "face", 0, face="worried"), d("dad", "face", 0, face="smug")], life=[0, 0],
     no_autoface=True, not_shown={"card": "idiom: which of us uses a card; shown in beats 1 and 26"})
beat(26, "dining_room", {"noah": [0, 1.5, 0]}, [d("noah", "hold", "w3", item="black_card", until=9), d("noah", "face", 0, face="worried")], life=[0, 0], props=CARD(2.0, 0.5, 2.6))
beat(27, "dining_room", {"dad": [-6, 1.5, 0], "mom": [0, 1.5, 0], "kai": [6, 1.5, 0]}, no_autoface=True, lens_ok=True,
     do=[d("dad", "face", 0, face="shock"), d("mom", "face", 0, face="shock"), d("kai", "face", 0, face="shock")], life=[0, 0])
beat(28, "dining_room", {"dad": [-4, 1.5, 0], "noah": [4, 1.5, 0]}, [d("dad", "face", 0, face="joy"), d("dad", "hop", "w1"), d("noah", "face", 0, face="worried")], life=[0, 0])
beat(29, "dining_room", {"dad": [-4, 1.5, 0], "noah": [4, 1.5, 0]}, [d("dad", "face", 0, face="smug"), d("noah", "face", 0, face="worried")], life=[0, 0])
beat(30, "dining_room", {"dad": [-4, 1.5, 0], "noah": [4, 1.5, 0]}, [d("noah", "face", 0, face="evil"), d("dad", "face", 0, face="smug")], life=[0, 0])
beat(31, "dining_room", {"noah": [0, 1.5, 0]}, [d("noah", "face", 0, face="evil")], life=[0, 0])
# ---- the morning (32-38)
beat(32, "dining_room", {"gov": [0, 3.0, 0]}, [d("gov", "face", 0, face="blank"), d("gov", "nod", "w4")], life=[0, 0])
beat(33, "dining_room", {"dad": [-5, 1.0, 0]}, [d("dad", "lie", 0, x=-5, y=1.0, z=0, yaw=0, face="sleep")], life=[0, 0], not_shown={"dead": "shown by the father lying on the floor"})
beat(34, "dining_room", {"mom": [-4, 1.5, -30], "kai": [4, 1.5, 30]}, [d("mom", "face", 0, face="blank"), d("kai", "face", 0, face="blank")], life=[0, 0], no_autoface=True, lens_ok=True,
     not_shown={"sat": "they stand motionless by the table: seated people vanish behind it from the lens"})
beat(35, "dining_room", {"gov": [-3, 1.5, 0], "mom": [3, 1.5, 0]}, [d("gov", "hold", 0, item="document", until=9), d("gov", "give", "w3", to="mom", item="document"), d("mom", "face", 0, face="blank")], life=[0, 0],
     not_shown={"cheque": "a paper cheque is the same prop as the document; it is handed over"})
beat(36, "dining_room", {"noah": [-3, 1.5, 0], "mom": [3, 1.5, 0]}, [d("noah", "face", 0, face="evil"), d("mom", "face", 0, face="blank")], life=[0, 0])
beat(37, "dining_room", {"noah": [0, 1.5, 0]}, [d("noah", "face", 0, face="evil")], life=[0, 0])
beat(38, "dining_room", {"noah": [0, 1.5, 0]}, [d("noah", "face", 0, face="evil")], life=[0, 0])

for i, b in enumerate(B):
    if b.get("not_shown") is None:
        b.pop("not_shown", None)
    if "shots" in b or i == 22:
        continue
    who = list(b["place"]); n = len(b["text"].split())
    if len(who) == 1:
        sh = [dict(on=who[0], size="medium", height="chest", az=0, at=0)]
    elif len(who) == 2:
        sh = [dict(on=who, size="medium", height="chest", az=0, world_az=True, at=0),
              dict(on=who[0], size="medium", height="chest", az=0, world_az=True, at="w%d" % max(1, n // 3)),
              dict(on=who[1], size="medium", height="chest", az=0, world_az=True, at="w%d" % max(2, 2 * n // 3))]
    else:
        sh = [dict(size="wide", height="chest", az=0, world_az=True, at=0)]
    b["shots"] = sh
for i in range(14, 22):          # the paper must be in frame with Noah
    nm = [pr["name"] for pr in B[i]["props"] if pr["prop"] == "document"][0]
    B[i]["shots"] = [dict(on=["noah", "prop:" + nm], size="medium", height="chest", az=0, world_az=True, at=0)]
B[22]["shots"] = [dict(on=["noah"], size="wide", height="chest", az=0, world_az=True, at=0, side=True, follow=True)]
B[23]["shots"] = [dict(on=["noah", "dad"], size="wide", height="chest", az=0, world_az=True, at=0, side=True),
                  dict(on=["dad", "prop:door"], size="medium", height="chest", az=0, world_az=True, at="w2", side=True)]
B[35]["shots"] = [dict(on=["gov", "mom"], size="medium", height="chest", az=0, world_az=True, at=0, side=True)]
B[16]["shots"] = B[16]["shots"] + [dict(on=["noah", "prop:paper"], size="medium", height="chest", az=0, world_az=True, at="w6")]
B[24]["shots"] = [dict(on=["mom", "prop:curtains"], size="wide", height="chest", az=0, world_az=True, at=0)]
B[27]["shots"] = [dict(on="dad", size="medium", height="chest", az=0, world_az=True, at=0), dict(on="kai", size="medium", height="chest", az=0, world_az=True, at="w2")]
B[25]["shots"] = [dict(size="wide", height="chest", az=0, world_az=True, at=0), dict(on="kai", size="medium", height="chest", az=0, world_az=True, at="w2"),
                  dict(on="noah", size="medium", height="chest", az=0, world_az=True, at="w8")]
for i in (1, 2, 36, 37, 38):
    if len(B[i]["place"]) == 1:
        B[i]["shots"] = [dict(on="noah", size="close", height="chest", az=0, at=0)]
assert len(B) == len(T), (len(B), len(T))
p["beats"] = B
json.dump(p, open(clip + "/plan.json", "w", encoding="utf8"), indent=1)
print("beats", len(B))
