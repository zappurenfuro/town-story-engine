"""Story-level lint (user rules 2026-12-11): the things a per-shot check cannot see.

    for beat, tag, msg in check(plan, segments, timings): ...

DEAD AIR   a silent stretch over MAX_GAP s (no narration, no new word). Waive one beat with "silence_ok": "why".
RESIT      an actor sits down again at a cut though the previous beat already had them on that seat:
           add "seated": true to the sit (they are already sitting when the beat starts).
REPEAT     two shots in a row (across a beat cut too) with the same subject, size and angle: change one.
SCENE RUN  more than MAX_RUN beats in a row in the same set and look with no cutaway/insert (warning only).
HANDLING   the line says a handled item (cake, phone, pizza...) was brought/given/eaten/grabbed, but nobody holds,
           carries, gives or eats anything in that beat.
"""
import re

MAX_GAP = 1.4
MAX_RUN = 6
HANDLE_VERBS = re.compile(r"\b(hand(?:s|ed)?|gave|give[sn]?|grab(?:s|bed)?|took|take[sn]?|pick(?:s|ed)?|brought|bring[s]?|"
                          r"carr(?:y|ies|ied)|ate|eat[s]?|drank|drink[s]?|pour(?:s|ed)?|slid|passed|serve[sd]?)\b", re.I)
HANDLE_DO = {"hold", "give", "eat", "carry", "drop", "drink", "throw", "take", "pour", "put", "place"}


def _seat(d):
    return (d.get("who"), d.get("on"))


def check(plan, segments=None, timings=None):
    import propinfo
    out, beats = [], plan["beats"]
    # RESIT
    prev = {}
    for i, b in enumerate(beats):
        cur = {}
        for d in b.get("do", []):
            if d.get("do") == "sit":
                cur[d["who"]] = d.get("on")
                if prev.get(d["who"]) == d.get("on") and not d.get("seated") and d.get("at", 0) <= 0.05:
                    out.append((i, "RESIT", "%s sits down again on %s at the cut (they were already seated): add \"seated\": true" % (d["who"], d.get("on"))))
            elif d.get("do") in ("stand", "walk", "run", "lie", "sleep") and d.get("who") in cur:
                cur.pop(d["who"])
        prev = cur
    # REPEAT
    last = None
    for i, b in enumerate(beats):
        for sh in b.get("shots", []):
            sig = (tuple(sorted(sh.get("on", []))), sh.get("size"), round(sh.get("az", 0) / 25), b.get("set"))
            if sig == last:
                out.append((i, "REPEAT", "same shot twice in a row (%s, %s, az %s): change the subject, size or angle" % (",".join(sig[0]), sig[1], sh.get("az", 0))))
            last = sig
    # SCENE RUN
    run, start = 1, 0
    for i in range(1, len(beats) + 1):
        same = i < len(beats) and (beats[i].get("set"), beats[i].get("look")) == (beats[i - 1].get("set"), beats[i - 1].get("look")) \
            and not beats[i].get("cutaway")
        if same:
            run += 1
        else:
            if run > MAX_RUN:
                out.append((start, "SCENE RUN", "warning: beats %d-%d (%d in a row) stay in %s: cut to another place or an insert in between" % (start, i - 1, run, beats[start].get("set"))))
            run, start = 1, i
    # HANDLING
    for i, b in enumerate(beats):
        txt = b.get("text", "")
        if not HANDLE_VERBS.search(txt):
            continue
        words = {w.lower() for w in re.findall(r"[A-Za-z_]+", txt)}
        items = [h for h in propinfo.HAND if h.split("_")[0] in words or h in words]
        if items and not any(d.get("do") in HANDLE_DO for d in b.get("do", [])):
            out.append((i, "HANDLING", "the line handles %s but nobody holds/gives/eats anything here: add hold/give/eat at the word" % "/".join(items)))
    # DEAD AIR
    if segments and timings:
        w, t = timings["words"], timings["times"]
        spans = [(0.0 if not w else 0.0, t[0][0])] if w else []
        spans += [(t[k][1], t[k + 1][0]) for k in range(len(w) - 1)]
        for a, c in spans:
            if c - a <= MAX_GAP:
                continue
            for i, seg in enumerate(segments):
                if seg[1] <= a < seg[2] + 1e-6 or (a <= seg[1] and c > seg[1]):
                    if not beats[i].get("silence_ok"):
                        out.append((i, "DEAD AIR", "%.1f s with no narration (%.1f-%.1f s): add a line, tighten the beat, or \"silence_ok\": \"why\"" % (c - a, a, c)))
                    break
    return out
