"""Per-shot camera checks for one built segment (no rendering). Added 2026-11-19 after the old-video review
(bounce/review/OLD_VIDEO_ISSUES.md items 12-18): these problems got through every earlier check.

    msgs = check(S)          # S = an anim.Scene built by story.build(i)

Flags, per shot (sampled just after the cut and at its middle):
  BACK    the subject's face is turned more than 80 deg from the lens (Roblox faces are decals: side/back = no face)
  BLOCK   another character or a box prop sits between the lens and the subject's head
  INSIDE  the camera is inside a character or a box prop
  EDGE    the subject's head is cut off or pushed to the frame edge
  TINY    the subject fills less than 12 % of the frame height
  CLIP    bodies overlap a creature, or extras overlap cast/each other (the old check skipped extras)
"""
import math

ASPECT = 9 / 16.0


def _sub(a, b):
    return [a[k] - b[k] for k in range(3)]


def _dot(a, b):
    return sum(a[k] * b[k] for k in range(3))


def _norm(a):
    n = math.sqrt(_dot(a, a)) or 1e-9
    return [x / n for x in a]


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def _seg_box(p, q, lo, hi):
    """Parameter u in [0, 1] where segment p->q first enters the box, or None."""
    t0, t1 = 0.0, 1.0
    for k in range(3):
        d = q[k] - p[k]
        if abs(d) < 1e-9:
            if p[k] < lo[k] or p[k] > hi[k]:
                return None
            continue
        a, b = (lo[k] - p[k]) / d, (hi[k] - p[k]) / d
        if a > b:
            a, b = b, a
        t0, t1 = max(t0, a), min(t1, b)
        if t0 > t1:
            return None
    return t0


def _inside(p, lo, hi):
    return all(lo[k] < p[k] < hi[k] for k in range(3))


def _prop_at(p, t):
    """(x, y, z, yaw) of a prop at time t: follows its path keys [t, x, y, yaw(, z ...)] when it moves."""
    x, y, z = p["pos"]
    yaw = p.get("yaw", 0.0)
    ks = sorted(p.get("path") or [], key=lambda k: k[0])
    if not ks:
        return x, y, z, yaw
    val = lambda k: (k[1], k[2], k[4] if len(k) > 4 else z, k[3])
    if t <= ks[0][0]:
        return val(ks[0])
    for a, b in zip(ks, ks[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0])
            return tuple(va + (vb - va) * u for va, vb in zip(val(a), val(b)))
    return val(ks[-1])


def _visible_prop(p, t):
    vis = True
    for tv, on in p.get("vis") or [[0.0, True]]:
        if t >= tv:
            vis = on
    return vis


def _prop_boxes(S, t):
    out = []
    for p in S.props:
        if p.get("kind") in ("box", "lib") and _visible_prop(p, t):
            x, y, z, yaw = _prop_at(p, t)
            sx, sy, sz = p["size"]
            if abs(((yaw + 45) % 180) - 45) > 45:          # turned ~90 deg: swap the footprint
                sx, sy = sy, sx
            if sz < 0.3:                       # flat things on the floor (mud, paper) never block
                continue
            out.append(((p.get("name") or "prop") + "@(%.0f,%.0f)" % (x, y), [x - sx / 2, y - sy / 2, z], [x + sx / 2, y + sy / 2, z + sz]))
    return out


def _creatures(S, t):
    """(name, lo, hi) for visible turkey/pigeon props at time t (plan_story.add_turkeys: vis + path keys)."""
    out = []
    for p in S.props:
        if p.get("kind") != "turkey":
            continue
        vis = True
        for tv, on in p.get("vis", [[0.0, True]]):
            if t >= tv:
                vis = on
        if not vis:
            continue
        ks = sorted(p.get("path") or [(0.0, p["pos"][0], p["pos"][1], 0.0, 0.0)], key=lambda k: k[0])
        cur = ks[0]
        for a, b in zip(ks, ks[1:]):
            if a[0] <= t <= b[0]:
                u = (t - a[0]) / max(1e-6, b[0] - a[0])
                cur = tuple(a[i] + (b[i] - a[i]) * u for i in range(5)) if len(a) > 4 else a
                break
            if t > b[0]:
                cur = b
        x, y = cur[1], cur[2]
        z = cur[4] if len(cur) > 4 else 0.0
        sc = p.get("scale", 1.0)
        h = (1.1 * sc, 1.1 * sc, 3.2 * sc)
        out.append((p.get("style", "turkey"), [x - h[0], y - h[1], z], [x + h[0], y + h[1], z + h[2]]))
    return out


def _shot_problems(S, t, cam, subj, others):
    s = cam.sample(t)
    p, tgt, fov = list(s["pos"]), list(s["target"]), s["fov"]
    b = subj.bounds(t)
    head = list(b["head"])
    out = []
    fwd = _norm(_sub(tgt, p))
    right = _norm(_cross(fwd, [0, 0, 1]))
    up = _cross(right, fwd)
    rel = _sub(head, p)
    depth = _dot(rel, fwd)
    th = math.tan(math.radians(fov) / 2)
    if depth <= 0.1:
        return ["EDGE: %s is behind the camera" % subj.name]
    yv = _dot(rel, up) / (depth * th) / 2            # -0.5..0.5 of frame height
    xv = _dot(rel, right) / (depth * th * ASPECT) / 2
    if abs(yv) > 0.47 or abs(xv) > 0.47:
        out.append("EDGE: %s's head is out of frame" % subj.name)
    elif abs(xv) > 0.36:
        out.append("EDGE: %s's head is at the frame edge" % subj.name)
    zlo = max(b["min"][2], 0.0)
    span = b["top"] - zlo
    lying = (b["max"][2] - b["min"][2]) < 3.0 and b["min"][2] > -0.3
    frac = span / (depth * 2 * th)
    if b["top"] < 0.3:                       # gone under the floor on purpose: nothing to judge
        return out
    if frac < 0.12 and not lying:
        out.append("TINY: %s fills %d%% of the frame height" % (subj.name, round(frac * 100)))
    if not lying and not (getattr(cam, "info", None) or {}).get("side_ok"):
        yaw = subj.world(t)["yaw"]
        f = [-math.sin(yaw), math.cos(yaw)]
        v = _norm([p[0] - head[0], p[1] - head[1], 0.0])
        ang = math.degrees(math.acos(max(-1, min(1, f[0] * v[0] + f[1] * v[1]))))
        if ang > 70:                      # 70+ deg: a profile of a Roblox head reads as the back of it
            out.append("BACK: %s faces %d deg away from the lens (side/back of the head)" % (subj.name, ang))
    for o in others:
        if not o.visible_at(t):
            continue
        ob = o.bounds(t, hair=0.0)
        lo, hi = [v + 0.15 for v in ob["min"]], [v - 0.15 for v in ob["max"]]
        if _inside(p, lo, hi):
            out.append("INSIDE: the camera is inside %s" % o.name)
            continue
        u = _seg_box(p, head, lo, hi)
        touching = any(c0 <= t <= c1 and {o.name, subj.name} == set(pair)        # hugging / drawing on / carrying:
                       for (pair, c0, c1) in getattr(S, "contacts", []))           # an overlap is the point
        if u is not None and 0.02 < u < 0.9 and not touching:
            out.append("BLOCK: %s stands between the lens and %s" % (o.name, subj.name))
    for name, lo, hi in _prop_boxes(S, t):
        if _inside(p, lo, hi):
            out.append("INSIDE: the camera is inside %s" % name)
        else:
            u = _seg_box(p, head, lo, hi)
            if u is not None and 0.02 < u < 0.9:
                out.append("BLOCK: %s is between the lens and %s" % (name, subj.name))
    return out


DECOR = {"dining_room_desk": [("candle", [-7.625, -6.125, 3.06], [-7.375, -5.875, 4.7]), ("candle", [7.375, -6.125, 3.06], [7.625, -5.875, 4.7])],
         "dining_room": [("ham", [-1.4, -7.4, 3.06], [1.4, -4.6, 4.5]), ("dish", [-5.9, -6.9, 3.06], [-4.1, -5.1, 3.4]), ("dish", [-3.4, -6.9, 3.06], [-1.6, -5.1, 3.4]),
                         ("dish", [1.7, -6.9, 3.06], [3.5, -5.1, 3.4]), ("dish", [4.1, -6.9, 3.06], [5.9, -5.1, 3.4]), ("candle", [-7.625, -6.125, 3.06], [-7.375, -5.875, 4.7]), ("candle", [7.375, -6.125, 3.06], [7.625, -5.875, 4.7])]}


def _solid_clip_problems(S, fps=4):
    """RULE CLIP (props): a character's body must not pass through a placed prop or a piece of furniture, and two placed
    props (or a prop and the set's own table decor, e.g. the candles) must not overlap. Held items and seats are exempt."""
    import propinfo
    out, worst = [], {}
    sname = getattr(S, "set", None) or ""
    furn = [(n, [x0, y0, 0.0], [x1, y1, z]) for n, (x0, y0, x1, y1, z) in propinfo.SURFACES.get(sname, {}).items() if "bed" not in n and "table" not in n]
    n = max(1, int(S.duration * fps))
    for i in range(n):
        t = i / fps
        boxes = [(nm, lo, hi) for nm, lo, hi in _prop_boxes(S, t)] + furn
        for a in S.actors:
            if getattr(a, "extra", False) or not a.visible_at(t):
                continue
            bb = a.bounds(t, hair=0.0)
            lo, hi = [v + 0.4 for v in bb["min"]], [v - 0.4 for v in bb["max"]]
            for nm, plo, phi in boxes:
                ov = min(min(hi[q], phi[q]) - max(lo[q], plo[q]) for q in range(3))
                if ov > 0.3 and ov > worst.get((a.name, nm), (0, 0))[1]:
                    worst[(a.name, nm)] = (t, ov)
    t0 = 0.0
    pb = _prop_boxes(S, t0)
    if pb or DECOR.get(sname):
        for ai, (n1, l1, h1) in enumerate(pb):
            for n2, l2, h2 in pb[ai + 1:] + DECOR.get(sname, []):
                ov = min(min(h1[q], h2[q]) - max(l1[q], l2[q]) for q in range(3))
                if ov > 0.05:
                    worst[(n1, n2)] = (0.0, ov)
    for (a, c), (t, ov) in worst.items():
        out.append("CLIP: %s overlaps %s at %.2fs (%.2f studs)" % (a, c, t, ov))
    return out


def _face_problems(S, fps=4, near=14.0, limit=55.0):
    """RULE FACE: two standing people close together must look at each other (a conversation where both stare past
    each other is the classic bug). Flags a pair when either one is turned > `limit` deg off the other for 0.75 s+."""
    cast = [a for a in S.actors if not getattr(a, "extra", False) and not a.name.startswith("_")]
    out, n = [], int(S.duration * fps)
    if getattr(S, "lens_ok", False):                 # beat says they look at the camera on purpose (it is someone's POV)
        return out
    if len(cast) > 2:                                # a group: each person only has to face one neighbour
        for a in cast:
            bad = 0
            for k in range(n):
                t = k / fps
                if not a.visible_at(t) or a.bounds(t)["head"][2] < 4.2 or a.value("lleg.swing", t) > 45:
                    continue
                best = 999.0
                for o in cast:
                    if o is a or not o.visible_at(t):
                        continue
                    ax, ay = a.value("root.x", t), a.value("root.y", t)
                    dx, dy = o.value("root.x", t) - ax, o.value("root.y", t) - ay
                    if 0.5 < math.hypot(dx, dy) < near:
                        f = a.forward(t)
                        v = _norm([dx, dy, 0.0])
                        best = min(best, math.degrees(math.acos(max(-1, min(1, f[0] * v[0] + f[1] * v[1])))))
                if best != 999.0 and best > limit:
                    bad += 1
            if bad >= 3:
                out.append("FACE: %s stands in a group but looks at nobody (plan: place yaw / autoface; lens_ok for a POV beat)" % a.name)
        return out
    for i, a in enumerate(cast):
        for b in cast[i + 1:]:
            bad = {a.name: 0, b.name: 0}
            for k in range(n):
                t = k / fps
                if not (a.visible_at(t) and b.visible_at(t)):
                    continue
                if any(c0 <= t <= c1 and {a.name, b.name} == set(pair) for (pair, c0, c1) in getattr(S, "contacts", [])):
                    continue
                ax, ay, bx, by = a.value("root.x", t), a.value("root.y", t), b.value("root.x", t), b.value("root.y", t)
                d = math.hypot(bx - ax, by - ay)
                if d > near or d < 0.5:
                    continue
                if any(q.bounds(t)["head"][2] < 4.2 or q.value("lleg.swing", t) > 45 for q in (a, b)):   # sitting / lying: the seat decides
                    continue
                moving = any(math.hypot(q.value("root.x", t + 0.25) - q.value("root.x", t),
                                        q.value("root.y", t + 0.25) - q.value("root.y", t)) > 0.4 for q in (a, b))
                if moving:
                    continue
                for who, (px, py), (qx, qy) in ((a, (ax, ay), (bx, by)), (b, (bx, by), (ax, ay))):
                    f = who.forward(t)
                    v = _norm([qx - px, qy - py, 0.0])
                    ang = math.degrees(math.acos(max(-1, min(1, f[0] * v[0] + f[1] * v[1]))))
                    if ang > limit:
                        bad[who.name] += 1
            for who, cnt in bad.items():
                if cnt >= 3:
                    other = b.name if who == a.name else a.name
                    out.append("FACE: %s stands next to %s but is turned away from them (plan: place yaw / autoface)" % (who, other))
    return out


def _stare_problems(S, near=14.0):
    """RULE STARE: a single shot of a person who is turned < 20 deg from the lens while someone stands next to them
    off-screen reads as 'looking at the camera, not at each other'. Open on a two-shot or use a 3/4 view (world_az)."""
    out = []
    if getattr(S, "lens_ok", False):
        return out
    cuts = sorted(S.cuts, key=lambda c: c[0])
    cast = [a for a in S.actors if not getattr(a, "extra", False) and not a.name.startswith("_")]
    for k, (t0, cam) in enumerate(cuts):
        t1 = cuts[k + 1][0] if k + 1 < len(cuts) else S.duration
        subs = [a for a in (getattr(cam, "info", None) or {}).get("subjects", []) if a.visible_at(t0 + 0.05)]
        if len(subs) != 1:
            continue
        a, t = subs[0], min(t1 - 0.02, t0 + 0.3)
        partner = [b for b in cast if b is not a and b.visible_at(t) and
                   math.hypot(b.value("root.x", t) - a.value("root.x", t), b.value("root.y", t) - a.value("root.y", t)) < near]
        if not partner or a.bounds(t)["head"][2] < 4.2 or a.value("lleg.swing", t) > 45:
            continue
        s = cam.sample(t)
        h = a.bounds(t)["head"]
        f = a.forward(t)
        v = _norm([s["pos"][0] - h[0], s["pos"][1] - h[1], 0.0])
        ang = math.degrees(math.acos(max(-1, min(1, f[0] * v[0] + f[1] * v[1]))))
        if ang < 20:
            out.append("shot %.1f-%.1fs STARE: %s stares into the lens while %s stands beside them off-screen "
                       "(use a two-shot or world_az 3/4 view)" % (t0, t1, a.name, partner[0].name))
    return out


def check(S, fps=12):
    S.prepare()
    msgs = list(_face_problems(S)) + list(_stare_problems(S)) + list(_solid_clip_problems(S))
    cuts = sorted(S.cuts, key=lambda c: c[0])
    cast = [a for a in S.actors if not getattr(a, "extra", False)]
    for k, (t0, cam) in enumerate(cuts):
        t1 = cuts[k + 1][0] if k + 1 < len(cuts) else S.duration
        info = getattr(cam, "info", None) or {}
        subs = [a for a in info.get("subjects", []) if a.visible_at(t0 + 0.05)]
        if not subs:
            continue
        seen = set()
        for subj in subs:                       # every subject of a group shot must read (face, not blocked)
            others = [a for a in cast if a is not subj]
            for t in (min(t1 - 0.02, t0 + 0.15), (t0 + t1) / 2):
                for m in _shot_problems(S, t, cam, subj, others):
                    if len(subs) > 1 and m.startswith(("TINY", "EDGE: %s's head is at" % subj.name)):
                        continue                # group shots: size/edge judged on the group, not each member
                    key = (m.split(":")[0], subj.name, m.split(" ")[1])
                    if key not in seen:
                        seen.add(key)
                        msgs.append("shot %.1f-%.1fs %s" % (t0, t1, m))
    # every named prop must be seen: centre in frame, big enough, in at least one shot (the line names it)
    seen_ok, missing = set(), []
    for pr in S.props:
        if pr.get("kind") not in ("lib", "box") or not pr.get("said"):   # only props this beat's line names
            continue
        (x, y, z), (sx, sy, sz) = pr["pos"], pr["size"]
        c = [x, y, z + sz / 2]
        if pr.get("path"):                                 # moving prop: judged where it is during each shot
            c = None
        best = 0.0
        for k, (t0, cam) in enumerate(cuts):
            t1 = cuts[k + 1][0] if k + 1 < len(cuts) else S.duration
            for t in (t0 + 0.1, (t0 + t1) / 2):
                if pr.get("path"):
                    px_, py_, pz_, _ = _prop_at(pr, t)
                    c = [px_, py_, pz_ + sz / 2]
                smp = cam.sample(t)
                p, tgt, fov = smp["pos"], smp["target"], smp["fov"]
                fwd = _norm(_sub(tgt, p))
                right = _norm(_cross(fwd, [0, 0, 1]))
                up = _cross(right, fwd)
                rel = _sub(c, p)
                d = _dot(rel, fwd)
                if d <= 0.2:
                    continue
                th = math.tan(math.radians(fov) / 2)
                yv = _dot(rel, up) / (d * th) / 2
                xv = _dot(rel, right) / (d * th * ASPECT) / 2
                if abs(yv) < 0.38 and abs(xv) < 0.38:
                    best = max(best, max(sx, sy, sz) / (d * 2 * th))
        if best >= 0.07:
            seen_ok.add(pr["name"])
        elif pr["name"] not in missing:
            missing.append(pr["name"])
    for nm in missing:
        if nm not in seen_ok:
            msgs.append("PROP: %s is never clearly in frame (the line names it): add a shot on \"prop:%s\"" % (nm, nm))
    # collisions the old check skipped: extras, and anyone vs creatures
    ext = {q.name for q in S.actors if getattr(q, "extra", False)}
    crowd = []
    for (t, a, b, ov) in S.collisions(skip_extras=False):
        if a in ext and b in ext:
            crowd.append((ov, a, b, t))
        elif a in ext or b in ext:
            msgs.append("CLIP: %s + %s overlap at %.2fs (%.2f studs)" % (a, b, t, ov))
    if crowd:                                   # one line per segment: the crowd is packed too tight
        ov, a, b, t = max(crowd)
        msgs.append("CLIP: %d pairs of extras/crowd members pass through each other (worst %s + %s, %.2f studs "
                    "at %.2fs): spread the crowd" % (len(crowd), a, b, ov, t))
    n = int(round(S.duration * fps))
    worst = {}
    for i in range(n):
        t = i / fps
        crs = _creatures(S, t)
        if not crs:
            continue
        for a in S.actors:
            if not a.visible_at(t):
                continue
            bb = a.bounds(t, hair=0.0)
            lo, hi = [v + 0.35 for v in bb["min"]], [v - 0.35 for v in bb["max"]]
            for name, clo, chi in crs:
                ov = min(min(hi[q], chi[q]) - max(lo[q], clo[q]) for q in range(3))
                if ov > 0.25 and ov > worst.get((a.name, name), (0, 0))[1]:
                    worst[(a.name, name)] = (t, ov)
    for (a, c), (t, ov) in worst.items():
        msgs.append("CLIP: %s overlaps a %s at %.2fs (%.2f studs)" % (a, c, t, ov))
    return msgs
