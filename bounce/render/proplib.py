"""Prop library (Blender side): chunky, bevelled, Roblox-style props built from code. Sizes and hand grips:
core/propinfo.py. Every builder makes its parts around a root empty: base at z = 0, front facing +y, 1 unit = 1 stud.

    root = build("cookie_jar")            # -> empty with the parts parented to it
"""
import math
import random

import bmesh
import bpy

import sets as S

_MATS = {}


def _m(color, rough=0.5, emit=0.0, spec=0.35):
    key = (color, rough, emit)
    if key not in _MATS:
        _MATS[key] = S.mat("prop_%s" % color.strip("#"), color, rough, emit, spec)
    return _MATS[key]


class Kit:
    def __init__(self, name):
        self.root = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(self.root)
        self.name = name

    def _ob(self, bm, color, loc, rot, rough, emit, bevel, smooth):
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        me.materials.append(_m(color, rough, emit))
        ob = bpy.data.objects.new(self.name + "_part", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = self.root
        ob.location = loc
        ob.rotation_euler = tuple(math.radians(a) for a in rot)
        if bevel:
            md = ob.modifiers.new("bevel", "BEVEL")
            md.width = bevel
            md.segments = 2
            md.limit_method = "ANGLE"
        return ob

    def box(self, size, loc, color, rot=(0, 0, 0), rough=0.5, emit=0.0, bevel=0.05):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, min(size) * 0.3), False)

    def cyl(self, r, h, loc, color, rot=(0, 0, 0), r2=None, sides=24, rough=0.5, emit=0.0, bevel=0.03):
        """Cylinder / frustum centred on loc (axis = local z before rot)."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r,
                              radius2=r if r2 is None else r2, depth=h)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, h * 0.3, r * 0.3), True)

    def torus(self, R, r, loc, color, rot=(0, 0, 0), seg=28, ring=10, rough=0.6, emit=0.0):
        bm = bmesh.new()
        rows = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            row = []
            for j in range(ring):
                b = 2 * math.pi * j / ring
                x = (R + r * math.cos(b)) * math.cos(a)
                y = (R + r * math.cos(b)) * math.sin(a)
                z = r * math.sin(b)
                row.append(bm.verts.new((x, y, z)))
            rows.append(row)
        for i in range(seg):
            for j in range(ring):
                a, b = rows[i][j], rows[(i + 1) % seg][j]
                c, d = rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]
                bm.faces.new((a, b, c, d))
        return self._ob(bm, color, loc, rot, rough, emit, 0.0, True)

    def sphere(self, r, loc, color, scale=(1, 1, 1), rough=0.5, emit=0.0):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
        bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
        return self._ob(bm, color, loc, (0, 0, 0), rough, emit, 0.0, True)


# ------------------------------------------------------------------ hand props

def controller(k):
    k.box((1.1, 0.55, 0.32), (0, 0, 0.16), "#2b2f3a", bevel=0.12)
    for sx in (-1, 1):
        k.box((0.36, 0.5, 0.36), (sx * 0.52, -0.15, 0.16), "#2b2f3a", rot=(0, 0, sx * 18), bevel=0.14)
    k.cyl(0.11, 0.12, (-0.28, 0.08, 0.36), "#111318")                           # sticks
    k.cyl(0.11, 0.12, (0.12, -0.1, 0.36), "#111318")
    for (x, y, c) in ((0.38, 0.14, "#ef4444"), (0.48, 0.04, "#3b82f6"), (0.28, 0.04, "#22c55e"), (0.38, -0.06, "#facc15")):
        k.cyl(0.05, 0.06, (x, y, 0.34), c, bevel=0.01)
    k.box((0.3, 0.12, 0.04), (0, 0.12, 0.33), "#60a5fa", emit=0.8, bevel=0.01)  # light bar


def mug(k):
    k.cyl(0.32, 0.8, (0, 0, 0.4), "#f8fafc", sides=24)
    k.cyl(0.27, 0.05, (0, 0, 0.78), "#5b3a1e", bevel=0.0)                       # coffee
    k.torus(0.2, 0.06, (0.36, 0, 0.42), "#f8fafc", rot=(90, 0, 0))
    k.cyl(0.325, 0.12, (0, 0, 0.5), "#ef4444", bevel=0.01)                      # stripe


def knife(k):
    k.box((0.16, 0.8, 0.12), (0, -0.55, 0.06), "#3a2416", bevel=0.05)            # handle
    k.box((0.2, 0.08, 0.16), (0, -0.13, 0.06), "#9ca3af", bevel=0.02)            # bolster
    k.box((0.22, 1.05, 0.03), (0, 0.45, 0.06), "#e5e7eb", rough=0.2, bevel=0.01)  # blade
    k.box((0.12, 0.25, 0.03), (0.04, 0.95, 0.06), "#e5e7eb", rot=(0, 0, 20), rough=0.2, bevel=0.01)


def soda(k):
    k.cyl(0.26, 0.95, (0, 0, 0.475), "#dc2626", sides=24, rough=0.3)
    k.cyl(0.2, 0.05, (0, 0, 0.97), "#d1d5db", rough=0.25)
    k.cyl(0.265, 0.25, (0, 0, 0.55), "#f8fafc", bevel=0.0)                       # label band


def toothbrush(k):
    k.box((0.12, 1.2, 0.1), (0, 0, 0.05), "#38bdf8", bevel=0.04)
    k.box((0.16, 0.32, 0.12), (0, 0.55, 0.15), "#f8fafc", bevel=0.03)            # bristles
    k.box((0.14, 0.2, 0.05), (0, 0.6, 0.24), "#7dd3fc", bevel=0.02)             # toothpaste


def ticket(k):
    k.box((1.0, 0.03, 0.5), (0, 0, 0.25), "#fbbf24", bevel=0.01)
    k.box((0.04, 0.035, 0.5), (0.3, 0, 0.25), "#b45309", bevel=0.0)
    k.box((0.5, 0.035, 0.12), (-0.15, 0, 0.32), "#7c2d12", bevel=0.0)


def remote(k):
    k.box((0.36, 1.2, 0.16), (0, 0, 0.08), "#1f2937", bevel=0.08)
    k.cyl(0.07, 0.04, (0, 0.42, 0.17), "#ef4444", bevel=0.01)
    for i in range(3):
        for j in range(2):
            k.box((0.08, 0.08, 0.03), (-0.07 + j * 0.14, 0.1 - i * 0.16, 0.17), "#9ca3af", bevel=0.01)


def remote_floor(k):
    remote(k)


def cookie(k):
    k.cyl(0.28, 0.12, (0, 0, 0.06), "#c98a4b", sides=20, bevel=0.04)
    rng = random.Random(3)
    for _ in range(5):
        k.box((0.06, 0.06, 0.04), (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0.13), "#3b2314", bevel=0.01)


def bread(k):
    k.box((0.9, 0.45, 0.32), (0, 0, 0.16), "#c68642", bevel=0.1)
    k.box((0.8, 0.4, 0.12), (0, 0, 0.36), "#d9a05b", bevel=0.06)
    for x in (-0.25, 0, 0.25):
        k.box((0.05, 0.3, 0.03), (x, 0, 0.43), "#a8672c", bevel=0.01)


def teddy(k):
    """A chunky toy teddy bear: big readable shapes (head, body, ears, snout, bow tie), flat saturated colours."""
    fur, belly = "#b9794a", "#ecd0a4"
    k.sphere(0.36, (0, 0, 0.5), fur, scale=(1.0, 0.85, 1.15))
    k.sphere(0.26, (0, -0.2, 0.46), belly, scale=(1.0, 0.5, 1.1))
    k.sphere(0.3, (0, 0, 1.08), fur)
    k.sphere(0.13, (0, -0.25, 1.0), belly, scale=(1.1, 0.9, 0.8))
    k.sphere(0.05, (0, -0.36, 1.04), "#2b1a10")
    for sx in (-1, 1):
        k.sphere(0.12, (sx * 0.22, 0, 1.31), fur)
        k.sphere(0.06, (sx * 0.22, -0.05, 1.31), "#d99a8a")
        k.sphere(0.04, (sx * 0.1, -0.26, 1.13), "#2b1a10")
        k.sphere(0.14, (sx * 0.43, 0, 0.66), fur)
        k.sphere(0.17, (sx * 0.2, -0.06, 0.14), fur, scale=(1, 1.15, 1))
    k.box((0.34, 0.08, 0.1), (0, -0.2, 0.84), "#ef4444", bevel=0.03)


def sneakers(k):
    """A pair of chunky sneakers: white sole, red upper, white toe cap, laces."""
    for sx in (-0.25, 0.25):
        k.box((0.36, 0.95, 0.14), (sx, 0, 0.07), "#f8fafc", bevel=0.05)
        k.box((0.34, 0.55, 0.3), (sx, 0.18, 0.29), "#ef4444", bevel=0.07)
        k.box((0.34, 0.4, 0.2), (sx, -0.25, 0.24), "#ef4444", bevel=0.07)
        k.box((0.35, 0.22, 0.17), (sx, -0.43, 0.2), "#f8fafc", bevel=0.07)
        k.box((0.2, 0.3, 0.06), (sx, -0.02, 0.43), "#ffffff", bevel=0.02)


def park_bench(k):
    """A park bench that faces +y (the camera at yaw 0): wooden slats on dark metal legs, seat top at z 1.45."""
    wood, metal = "#b0733f", "#1f2937"
    for dy in (-0.45, 0.0, 0.45):                                           # seat slats
        k.box((5.4, 0.38, 0.16), (0, dy, 1.37), wood, bevel=0.04)
    for dz in (2.0, 2.45, 2.9):                                              # back slats
        k.box((5.4, 0.14, 0.34), (0, -0.85, dz), wood, rot=(-8, 0, 0), bevel=0.03)
    for sx in (-2.5, 2.5):
        k.box((0.22, 1.6, 0.22), (sx, -0.1, 0.55), metal, bevel=0.03)        # legs
        k.box((0.22, 0.22, 1.2), (sx, 0.55, 0.65), metal, bevel=0.03)
        k.box((0.22, 0.22, 1.2), (sx, -0.75, 0.65), metal, bevel=0.03)
        k.box((0.28, 1.5, 0.14), (sx, -0.05, 1.85), metal, bevel=0.03)       # arm rests
        k.box((0.22, 0.22, 1.5), (sx, -0.8, 2.1), metal, bevel=0.03)


def black_card(k):
    """The black card: a thin matte-black card with a gold border, a gold seal and a stripe."""
    k.box((1.0, 0.04, 0.62), (0, 0, 0.31), "#0b0b0f", bevel=0.02)
    k.box((1.04, 0.03, 0.05), (0, 0, 0.6), "#d4af37", bevel=0.0)
    k.box((1.04, 0.03, 0.05), (0, 0, 0.04), "#d4af37", bevel=0.0)
    k.cyl(0.13, 0.05, (-0.25, -0.02, 0.34), "#d4af37", rot=(90, 0, 0), sides=12)
    k.box((0.42, 0.045, 0.06), (0.2, -0.02, 0.22), "#6b7280", bevel=0.0)


def document(k):
    """An official form: white sheet, red header band, grey text lines, red stamp, folder tab."""
    k.box((1.1, 0.04, 1.5), (0, 0, 0.75), "#f8fafc", bevel=0.01)
    k.box((1.1, 0.05, 0.28), (0, -0.01, 1.3), "#b91c1c", bevel=0.0)
    for i in range(5):
        k.box((0.8, 0.045, 0.06), (0, -0.01, 0.95 - i * 0.18), "#94a3b8", bevel=0.0)
    k.cyl(0.14, 0.05, (0.3, -0.02, 0.2), "#dc2626", rot=(90, 0, 0), sides=12)


def curtains(k):
    """A window with closed curtains: rod and two plum panels with folds."""
    k.cyl(0.1, 8.4, (0, 0, 6.6), "#d4af37", rot=(0, 90, 0))
    for sx in (-1, 1):
        for j in range(4):
            k.box((0.95, 0.35, 6.2), (sx * (0.5 + j * 0.95), 0.05 * (j % 2), 3.4), "#6d28d9" if j % 2 else "#5b21b6", bevel=0.05)


def bassinet(k):
    """A baby's bassinet: wooden legs, a low basket with a blue rim, a yellow blanket and a baby's round head on a pillow."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box((0.2, 0.2, 1.3), (sx * 1.25, sy * 0.7, 0.65), "#a0652f", bevel=0.04)
    k.box((3.0, 1.8, 0.2), (0, 0, 1.3), "#a0652f", bevel=0.05)
    k.box((3.0, 0.14, 0.45), (0, 0.9, 1.6), "#93c5fd", bevel=0.05)
    k.box((3.0, 0.14, 0.45), (0, -0.9, 1.6), "#93c5fd", bevel=0.05)
    k.box((0.14, 1.8, 0.45), (1.5, 0, 1.6), "#93c5fd", bevel=0.05)
    k.box((0.14, 1.8, 0.45), (-1.5, 0, 1.6), "#93c5fd", bevel=0.05)
    k.box((2.7, 1.6, 0.7), (0.15, 0, 1.85), "#fde047", bevel=0.2)               # blanket mound
    k.box((1.0, 1.0, 0.22), (-0.9, 0, 2.3), "#ffffff", bevel=0.08)             # pillow
    k.sphere(0.62, (-0.9, 0, 2.85), "#f6c9a3")                                  # the baby's head
    k.sphere(0.62, (-0.9, 0, 3.05), "#f9a8d4", scale=(1.02, 1.02, 0.65))        # little pink cap
    k.sphere(0.07, (-1.1, 0.55, 2.85), "#3b2f2f")                               # eyes (it lies facing the lens side)
    k.sphere(0.07, (-0.7, 0.55, 2.85), "#3b2f2f")


def memory_orb(k):
    """A glowing memory: a warm orb with a bright core and a thin ring."""
    k.sphere(0.5, (0, 0, 0.5), "#ffcf5a", emit=3.0)
    k.sphere(0.28, (0, 0, 0.5), "#fff6d0", emit=6.0)
    k.torus(0.72, 0.04, (0, 0, 0.5), "#ffe9a6", rot=(70, 0, 0), emit=3.0)


def memory_jar(k):
    """Lantern-style jar full of glowing memories on a dark lid and base."""
    k.cyl(0.7, 0.16, (0, 0, 0.08), "#3b2a1a", bevel=0.05)
    k.cyl(0.62, 1.3, (0, 0, 0.81), "#ffc247", emit=1.4, bevel=0.08)
    k.cyl(0.74, 0.18, (0, 0, 1.55), "#3b2a1a", bevel=0.05)
    for x, y, z in ((-0.2, 0.1, 0.5), (0.25, -0.1, 0.85), (-0.1, -0.2, 1.15)):
        k.sphere(0.2, (x, y, z), "#fff6d0", emit=5.0)


def pizza_slice(k):
    me = bmesh.new()
    v = [me.verts.new(p) for p in ((-0.5, 0.7, 0), (0.5, 0.7, 0), (0, -0.7, 0))]
    me.faces.new(v)
    ret = bmesh.ops.extrude_face_region(me, geom=me.faces[:])
    for vv in [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]:
        vv.co.z = 0.08
    k._ob(me, "#f59e0b", (0, 0, 0), (0, 0, 0), 0.6, 0.0, 0.02, False)
    k.box((1.0, 0.18, 0.14), (0, 0.66, 0.07), "#d97706", bevel=0.06)             # crust
    for (x, y) in ((-0.15, 0.3), (0.15, 0.25), (0.0, -0.05), (0.05, 0.45)):
        k.cyl(0.09, 0.03, (x, y, 0.1), "#b91c1c", bevel=0.0)                     # pepperoni


def homework(k):
    k.box((1.3, 1.7, 0.08), (0, 0, 0.04), "#2563eb", bevel=0.03)                 # notebook cover
    k.box((1.2, 1.6, 0.04), (0.02, 0, 0.09), "#f8fafc", bevel=0.01)
    for i in range(6):
        k.box((1.0, 0.025, 0.005), (0.05, 0.6 - i * 0.22, 0.112), "#93c5fd", bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.3, -0.1, 0.16), "#facc15", rot=(0, 0, 30), bevel=0.02)  # pencil


def homework_desk(k):
    for i, (dx, dy, r) in enumerate(((0, 0, 0), (0.25, 0.1, 12), (-0.3, -0.05, -9))):
        k.box((1.2, 1.55, 0.02), (dx, dy, 0.012 + i * 0.022), "#f8fafc", rot=(0, 0, r), bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.5, 0.2, 0.1), "#facc15", rot=(0, 0, 30), bevel=0.02)


# ------------------------------------------------------------------ table / floor props

def lamp(k):
    k.cyl(0.55, 0.15, (0, 0, 0.075), "#374151", bevel=0.05)
    k.cyl(0.08, 2.2, (0, 0, 1.25), "#9ca3af")
    k.cyl(0.65, 0.8, (0, 0, 2.7), "#fde68a", r2=0.38, rough=0.8, emit=0.6)
    k.sphere(0.2, (0, 0, 2.45), "#fff7d6", emit=2.0)


def lamp_broken(k):
    k.cyl(0.55, 0.15, (-0.6, 0.2, 0.075), "#374151", bevel=0.05)                  # base on its side
    k.cyl(0.08, 2.0, (0.2, -0.1, 0.12), "#9ca3af", rot=(0, 90, 25))               # pole lying down
    k.cyl(0.65, 0.8, (1.2, -0.4, 0.45), "#fde68a", r2=0.38, rot=(80, 0, 40), rough=0.8)   # shade tipped over
    rng = random.Random(7)
    for _ in range(6):                                                             # bulb glass shards
        s = rng.uniform(0.1, 0.22)
        k.box((s, s * 0.7, 0.03), (rng.uniform(-1.2, 1.4), rng.uniform(-1.0, 1.0), 0.02), "#e0f2fe",
              rot=(0, 0, rng.uniform(0, 90)), rough=0.15, bevel=0.0)


def mud(k):
    k.cyl(1.4, 0.04, (0, 0, 0.02), "#5b3a1e", sides=14, rough=0.9, bevel=0.0)
    k.cyl(0.8, 0.045, (1.2, 0.6, 0.022), "#4a2e17", sides=11, rough=0.9, bevel=0.0)
    for i in range(4):                                                              # muddy footprints leading off
        side = 0.35 if i % 2 else -0.35
        k.box((0.45, 0.75, 0.02), (1.6 + i * 0.75, -0.6 + side * 0.3, 0.012), "#5b3a1e", rot=(0, 0, -70), rough=0.9,
              bevel=0.0)


def cookie_jar(k):
    k.cyl(0.6, 1.2, (0, 0, 0.6), "#bfe3f5", rough=0.15, sides=28)                  # glass
    k.cyl(0.66, 0.2, (0, 0, 1.3), "#b45309", sides=28)                             # lid
    k.sphere(0.16, (0, 0, 1.48), "#92400e")
    k.box((0.7, 0.04, 0.35), (0, 0.6, 0.65), "#fef3c7", bevel=0.02)                # label
    k.box((0.5, 0.045, 0.08), (0, 0.61, 0.7), "#b45309", bevel=0.0)


def plates_broken(k):
    rng = random.Random(11)
    for _ in range(9):
        s = rng.uniform(0.3, 0.7)
        x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.1, 1.1)
        k.box((s, s * 0.6, 0.05), (x, y, 0.03), "#f8fafc", rot=(rng.uniform(-8, 8), 0, rng.uniform(0, 180)), rough=0.7,
              bevel=0.01)
        k.box((s * 0.9, 0.04, 0.055), (x, y + s * 0.25, 0.035), "#2563eb", rot=(0, 0, rng.uniform(0, 180)), bevel=0.0)
    k.cyl(0.5, 0.06, (1.0, -0.8, 0.03), "#f8fafc", r2=0.4, rough=0.7)               # one plate still whole


def tray(k):
    k.box((1.8, 1.3, 0.1), (0, 0, 0.05), "#ff7a59", bevel=0.05)
    for sx in (-1, 1):
        k.box((0.08, 1.3, 0.16), (sx * 0.86, 0, 0.12), "#e8663f", bevel=0.03)
    k.cyl(0.35, 0.08, (-0.45, 0.15, 0.14), "#f8fafc", rough=0.6)                     # plate
    k.sphere(0.24, (-0.45, 0.15, 0.24), "#fbbf24", scale=(1, 1, 0.5))               # mac and cheese
    k.box((0.55, 0.4, 0.22), (0.35, 0.25, 0.21), "#7cb342", bevel=0.06)              # salad cup
    k.box((0.3, 0.3, 0.45), (0.45, -0.35, 0.32), "#f8fafc", bevel=0.05)              # milk carton
    k.box((0.31, 0.31, 0.12), (0.45, -0.35, 0.4), "#3b82f6", bevel=0.02)
    k.box((0.5, 0.35, 0.1), (-0.3, -0.35, 0.15), "#c98a4b", bevel=0.04)              # cookie


def plate_stack(k):
    for i in range(5):
        k.cyl(0.75, 0.08, (0, 0, 0.05 + i * 0.1), "#f8fafc", r2=0.65, rough=0.7)
        k.cyl(0.76, 0.02, (0, 0, 0.08 + i * 0.1), "#60a5fa", bevel=0.0)


def pizza_box(k):
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)  # open lid
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    k.cyl(1.05, 0.08, (0, 0, 0.34), "#d97706")
    k.cyl(0.95, 0.06, (0, 0, 0.39), "#f59e0b")
    for a in range(8):
        r = 0.55 if a % 2 else 0.3
        k.cyl(0.13, 0.04, (r * math.cos(a), r * math.sin(a), 0.43), "#b91c1c", bevel=0.0)


def nest(k):
    for i in range(3):
        k.torus(0.7 - i * 0.05, 0.16, (0, 0, 0.18 + i * 0.13), ("#7a5230", "#8b6238", "#6b4423")[i])
    k.cyl(0.62, 0.12, (0, 0, 0.12), "#6b4423")
    for (x, y) in ((-0.18, 0.1), (0.15, 0.12), (0.0, -0.18)):
        k.sphere(0.17, (x, y, 0.32), "#bfdbfe", scale=(1, 1, 1.3))                   # eggs


def night_light(k):
    k.box((0.5, 0.15, 0.5), (0, 0, 0.25), "#f8fafc", bevel=0.06)
    k.sphere(0.2, (0, 0.1, 0.3), "#fff3a0", scale=(1, 0.6, 1), emit=4.0)


def console(k):
    k.box((3.0, 1.4, 1.2), (0, 0, 0.6), "#8b5a2b", rough=0.7)                    # TV stand
    k.box((2.8, 0.25, 1.6), (0, -0.2, 2.0), "#111318", rough=0.3, bevel=0.06)     # TV
    k.box((2.5, 0.05, 1.35), (0, -0.06, 2.0), "#38bdf8", emit=1.2, bevel=0.0)     # game on screen
    k.box((1.6, 0.06, 0.35), (0, -0.04, 2.25), "#22c55e", emit=1.4, bevel=0.0)
    k.box((0.9, 0.8, 0.25), (0.6, 0.1, 1.33), "#f8fafc", bevel=0.06)              # console


def skateboard(k):
    k.box((0.8, 2.6, 0.08), (0, 0, 0.36), "#7c3aed", bevel=0.04)
    k.box((0.78, 2.4, 0.01), (0, 0, 0.405), "#1f2937", bevel=0.0)                 # grip tape
    for y in (-0.85, 0.85):
        k.box((0.6, 0.12, 0.12), (0, y, 0.26), "#9ca3af", bevel=0.02)
        for x in (-0.33, 0.33):
            k.cyl(0.12, 0.12, (x, y, 0.13), "#facc15", rot=(0, 90, 0))


def bike(k):
    for y in (-1.6, 1.6):
        k.torus(0.8, 0.12, (0, y, 0.92), "#111318", rot=(0, 90, 0))
        k.cyl(0.08, 0.2, (0, y, 0.92), "#9ca3af", rot=(0, 90, 0))
        for a in range(0, 180, 45):                                                   # spokes
            k.box((0.03, 1.5, 0.03), (0, y, 0.92), "#d1d5db", rot=(a, 0, 0), bevel=0.0)
    col = "#ef4444"
    k.box((0.14, 2.1, 0.14), (0, 0.1, 1.75), col, rot=(-8, 0, 0), bevel=0.05)        # top tube
    k.box((0.14, 1.8, 0.14), (0, -0.6, 1.25), col, rot=(38, 0, 0), bevel=0.05)        # down tube
    k.box((0.14, 0.14, 1.3), (0, -0.55, 1.55), col, rot=(-15, 0, 0), bevel=0.05)      # seat tube
    k.box((0.14, 0.14, 1.2), (0, 1.35, 1.45), col, rot=(18, 0, 0), bevel=0.05)        # fork
    k.box((0.4, 0.8, 0.14), (0, -0.75, 2.27), "#1f2937", bevel=0.06)                   # seat
    k.box((1.4, 0.12, 0.12), (0, 1.15, 2.2), "#1f2937", bevel=0.04)                    # handlebar
    k.cyl(0.18, 0.2, (0, -0.1, 0.92), "#9ca3af", rot=(0, 90, 0))                        # pedals hub


def swing_set(k):
    wood, rope = "#8b5a2b", "#d6c4a8"
    for x in (-4.8, 4.8):
        for dy in (-1.6, 1.6):
            k.box((0.35, 0.35, 7.3), (x, dy * 0.5, 3.4), wood, rot=(math.degrees(math.atan2(dy, 7.0)) * -1, 0, 0),
                  bevel=0.06)
    k.box((10.0, 0.4, 0.4), (0, 0, 6.9), wood, bevel=0.06)
    for x in (-2.2, 2.2):
        for dx in (-0.55, 0.55):
            k.cyl(0.05, 5.2, (x + dx, 0, 4.25), rope, sides=8)
        k.box((1.4, 0.6, 0.12), (x, 0, 1.6), "#ef4444" if x < 0 else "#3b82f6", bevel=0.04)   # seats


def bleachers(k):
    for i in range(4):
        z = 0.9 + i * 1.0
        y = 2.0 - i * 1.3
        k.box((12.0, 1.0, 0.18), (0, y, z), "#cbd5e1", rough=0.3, bevel=0.03)              # bench plank
        k.box((12.0, 0.12, z - 0.1), (0, y + 0.55, (z - 0.1) / 2), "#64748b", bevel=0.0)      # riser
    for x in (-5.8, -2, 2, 5.8):
        k.box((0.2, 5.4, 0.2), (x, 0.0, 2.2), "#475569", rot=(-37, 0, 0), bevel=0.03)


def stairs(k):
    for i in range(6):
        k.box((5.0, 1.0, 0.5 * (i + 1)), (0, 2.5 - i * 1.0, 0.25 * (i + 1)), "#d6d3d1", rough=0.8, bevel=0.04)
    for x in (-2.6, 2.6):
        k.box((0.15, 6.4, 0.15), (x, 0, 3.4), "#9ca3af", rot=(-26, 0, 0), bevel=0.04)       # rails
        for i in range(4):
            k.box((0.12, 0.12, 1.2), (x, 2.2 - i * 1.6, 0.5 * (2 + i * 1.6) + 0.6), "#9ca3af", bevel=0.03)


# ------------------------------------------------------------------ cooties props (2026-11-19)

def marker(k):
    # chunky cartoon marker (about 1.7x real size, so it reads in a medium shot)
    k.cyl(0.24, 1.9, (0, 0, 0.95), "#f8fafc", sides=16, bevel=0.05)                    # barrel
    k.cyl(0.26, 0.7, (0, 0, 2.15), "#16a34a", sides=16, bevel=0.05)                     # cap
    k.cyl(0.25, 0.3, (0, 0, 0.6), "#16a34a", sides=16, bevel=0.03)                      # colour band
    k.cyl(0.11, 0.24, (0, 0, 2.62), "#16a34a", r2=0.04, sides=12, bevel=0.0)            # nib


def pool_noodle(k):
    k.cyl(0.32, 5.0, (0, 1.9, 0.32), "#f472b6", rot=(90, 0, 0), sides=10, rough=0.7, bevel=0.06)
    k.cyl(0.12, 5.02, (0, 1.9, 0.32), "#be185d", rot=(90, 0, 0), sides=10, bevel=0.0)   # hollow core


def oven_mitt(k):
    k.box((0.75, 0.6, 1.0), (0, 0, 0.5), "#ef4444", rough=0.9, bevel=0.22)
    k.box((0.3, 0.45, 0.55), (0.42, 0.05, 0.62), "#ef4444", rot=(0, 25, 0), rough=0.9, bevel=0.12)  # thumb
    k.box((0.8, 0.65, 0.25), (0, 0, 0.05), "#fde68a", rough=0.9, bevel=0.08)            # cuff


def mailbag(k):
    k.box((1.5, 0.6, 1.2), (0, 0, 0.6), "#1e3a8a", rough=0.8, bevel=0.15)
    k.box((1.52, 0.62, 0.45), (0, 0.02, 1.0), "#1e40af", rough=0.8, bevel=0.1)          # flap
    for i, c in enumerate(("#f8fafc", "#fde68a", "#f8fafc")):                            # letters poking out
        k.box((0.5, 0.06, 0.4), (-0.4 + i * 0.4, -0.1, 1.3), c, rot=(0, 0, 6 - i * 6), bevel=0.01)


def microphone(k):
    k.cyl(0.6, 0.12, (0, 0, 0.06), "#1f2937", sides=20)
    k.cyl(0.07, 4.2, (0, 0, 2.15), "#4b5563", sides=10, bevel=0.0)
    k.cyl(0.12, 0.6, (0, 0.1, 4.35), "#111827", rot=(-25, 0, 0), sides=12)
    k.sphere(0.2, (0, 0.25, 4.65), "#9ca3af", rough=0.3)


def soccer_ball(k):
    k.sphere(0.65, (0, 0, 0.65), "#f8fafc", rough=0.4)
    for i in range(12):                                   # small dark patches spread over the whole ball
        th = math.acos(1 - 2 * (i + 0.5) / 12)
        ph = math.pi * (1 + 5 ** 0.5) * i
        x, y, z = math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)
        k.sphere(0.13, (0.6 * x, 0.6 * y, 0.65 + 0.6 * z), "#111827", rough=0.4)


def laptop(k):
    """A laptop whose screen faces +y (the camera side): grey base with keys in front, a lit blue screen with text bars."""
    k.box((2.4, 1.5, 0.12), (0, 0.35, 0.06), "#9ca3af", bevel=0.04)
    k.box((2.0, 0.8, 0.03), (0, 0.45, 0.13), "#374151", bevel=0.0)
    k.box((2.4, 0.1, 1.6), (0, -0.7, 0.95), "#1f2937", bevel=0.04)
    k.box((2.15, 0.05, 1.35), (0, -0.63, 0.95), "#0b1220", emit=0.4, bevel=0.0)


def cake(k):
    """A birthday cake: white plate, two pink-and-cream tiers, berries, three candles with flames."""
    k.cyl(1.35, 0.1, (0, 0, 0.05), "#f8fafc", sides=24, bevel=0.02)
    k.cyl(1.05, 0.7, (0, 0, 0.45), "#fde68a", sides=24, bevel=0.04)
    k.cyl(1.07, 0.16, (0, 0, 0.82), "#f9a8d4", sides=24, bevel=0.03)
    k.cyl(0.7, 0.55, (0, 0, 1.18), "#fbcfe8", sides=24, bevel=0.04)
    k.cyl(0.72, 0.12, (0, 0, 1.5), "#f9a8d4", sides=24, bevel=0.03)
    for a in range(6):
        k.sphere(0.13, (math.cos(a * 1.05) * 0.5, math.sin(a * 1.05) * 0.5, 1.62), "#dc2626")
    for x in (-0.25, 0.0, 0.25):
        k.box((0.09, 0.09, 0.5), (x, 0.0, 1.8), ("#60a5fa", "#fef08a", "#f472b6")[int(x * 4) % 3], bevel=0.0)
        k.sphere(0.09, (x, 0.0, 2.12), "#ffb347", emit=6.0)


def cake_plain(k):
    """A small plain one-candle cake on a paper plate (the original father's, eaten alone)."""
    k.cyl(1.2, 0.08, (0, 0, 0.04), "#d1d5db", sides=24, bevel=0.02)
    k.cyl(0.85, 0.6, (0, 0, 0.4), "#92400e", sides=24, bevel=0.04)
    k.cyl(0.88, 0.14, (0, 0, 0.74), "#f5f5f4", sides=24, bevel=0.03)
    k.box((0.09, 0.09, 0.45), (0, 0, 1.0), "#f5f5f4", bevel=0.0)










def _xz(a_deg, r, cx=0.0, cz=0.0):
    a = math.radians(a_deg)
    return cx + r * math.cos(a), cz + r * math.sin(a)


def _radial(k, a_deg, r0, r1, w, y, color, cx=0.0, cz=0.0, emit=0.0, th=0.05):
    """A thin strip in the x-z plane from radius r0 to r1 at angle a (0 = +x, 90 = up)."""
    x, z = _xz(a_deg, (r0 + r1) / 2, cx, cz)
    k.box((r1 - r0, th, w), (x, y, z), color, rot=(0, -a_deg, 0), emit=emit, bevel=0.0)


def _phone(k, buttons):
    """Hero incoming-call screen (portrait, faces +y): bezel, status bar, ringing avatar, glowing buttons with icons."""
    k.box((4.4, 0.3, 8.0), (0, 0, 4.0), "#0b0a12", bevel=0.28, rough=0.35)                    # body
    k.box((4.0, 0.12, 7.6), (0, 0.1, 4.0), "#1b1a2b", bevel=0.2, rough=0.25)                  # screen
    k.box((4.0, 0.125, 2.6), (0, 0.1, 6.35), "#27244a", bevel=0.2, rough=0.3)                  # lighter header wash
    k.box((0.9, 0.05, 0.1), (0, 0.2, 7.72), "#05040a", bevel=0.04)                             # speaker slot
    for x in (-0.15, 0.15): k.sphere(0.06, (x + 0.75, 0.2, 7.72), "#111827")                   # camera dots
    for i in range(3):                                                                         # signal bars
        k.box((0.1, 0.05, 0.14 + 0.1 * i), (-1.5 + i * 0.16, 0.2, 7.3 + 0.07 * i), "#e5e7eb", bevel=0.0)
    k.box((0.5, 0.05, 0.22), (1.55, 0.2, 7.33), "#e5e7eb", bevel=0.03)                         # battery
    k.box((0.38, 0.06, 0.14), (1.57, 0.21, 7.33), "#4ade80", bevel=0.0, emit=0.5)
    for rr, em in ((1.55, 0.25), (1.28, 0.45), (1.02, 0.7)):                                  # ringing ripples
        k.torus(rr, 0.025, (0, 0.18, 5.9), "#818cf8", rot=(90, 0, 0), seg=40, ring=6, emit=em)
    k.cyl(0.85, 0.1, (0, 0.2, 5.9), "#475569", rot=(90, 0, 0), sides=32, bevel=0.02)         # avatar disc
    k.sphere(0.27, (0, 0.28, 6.1), "#cbd5e1", scale=(1, 0.5, 1))                               # head
    k.sphere(0.5, (0, 0.28, 5.55), "#cbd5e1", scale=(1, 0.45, 0.62))                           # shoulders
    k.box((2.5, 0.06, 0.62), (0, 0.2, 4.3), "#0f0e17", bevel=0.18)                             # name plate (text sits on it)
    k.box((1.1, 0.06, 0.07), (0, 0.2, 3.7), "#4b5563", bevel=0.0)                              # "mobile" hint line
    for x, c, icon in buttons:
        em = 1.6 if icon == "share" else 0.8
        k.torus(0.66, 0.045, (x, 0.2, 1.5), c, rot=(90, 0, 0), seg=36, ring=8, emit=em)       # glow ring
        k.cyl(0.58, 0.1, (x, 0.2, 1.5), c, rot=(90, 0, 0), sides=32, emit=em * 0.55)          # button
        k.cyl(0.46, 0.04, (x, 0.28, 1.5), c, rot=(90, 0, 0), sides=32, emit=em * 0.25)        # inner dish
        if icon == "end":                                                                      # handset, hung up
            k.box((0.62, 0.05, 0.14), (x, 0.32, 1.5), "#ffffff", rot=(0, 0, 0), bevel=0.04)
            k.box((0.2, 0.05, 0.22), (x - 0.27, 0.32, 1.57), "#ffffff", bevel=0.04)
            k.box((0.2, 0.05, 0.22), (x + 0.27, 0.32, 1.57), "#ffffff", bevel=0.04)
        elif icon == "take":                                                                   # handset, picked up
            k.box((0.1, 0.05, 0.62), (x, 0.32, 1.5), "#ffffff", rot=(0, 25, 0), bevel=0.04)
            k.box((0.22, 0.05, 0.2), (x - 0.08, 0.32, 1.78), "#ffffff", bevel=0.04)
            k.box((0.22, 0.05, 0.2), (x + 0.08, 0.32, 1.22), "#ffffff", bevel=0.04)
        else:                                                                                  # the share glyph: three nodes, two links
            for dx, dz in ((-0.2, 0.0), (0.18, 0.18), (0.18, -0.18)):
                k.sphere(0.1, (x + dx, 0.32, 1.5 + dz), "#ffffff", emit=1.5)
            k.box((0.4, 0.04, 0.04), (x, 0.31, 1.59), "#ffffff", rot=(0, -25, 0), bevel=0.0)
            k.box((0.4, 0.04, 0.04), (x, 0.31, 1.41), "#ffffff", rot=(0, 25, 0), bevel=0.0)
    k.box((1.3, 0.05, 0.08), (0, 0.2, 0.34), "#e5e7eb", bevel=0.03)                            # home bar
    k.box((0.08, 0.3, 0.9), (-2.22, 0, 5.6), "#1f2937", bevel=0.03)                            # side keys
    k.box((0.08, 0.3, 0.6), (2.22, 0, 6.3), "#1f2937", bevel=0.03)
    k.box((0.14, 0.04, 6.4), (-1.0, 0.17, 4.0), "#ffffff", rot=(0, 18, 0), emit=0.06, bevel=0.0)  # glass sheen


def call_ui(k):
    _phone(k, ((-1.35, "#dc2626", "end"), (0.0, "#16a34a", "take"), (1.35, "#8b5cf6", "share")))


def call_ui2(k):
    _phone(k, ((-0.95, "#dc2626", "end"), (0.95, "#16a34a", "take")))


def pillow(k):
    """A big soft pillow: puffy body, blue band with stitching, piping, a tufted button, four tassels, small stars."""
    k.sphere(1.0, (0, 0, 0.55), "#f8fafc", scale=(2.05, 1.3, 0.55), rough=0.9)                  # the puff
    k.box((3.5, 2.2, 0.55), (0, 0, 0.5), "#f1f5f9", bevel=0.28, rough=0.9)                      # fuller body
    k.box((4.04, 0.62, 0.84), (0, 0, 0.52), "#93c5fd", bevel=0.24, rough=0.85)                  # blue band
    for s in (-0.34, 0.34):
        k.box((4.06, 0.04, 0.86), (0, s, 0.53), "#eff6ff", bevel=0.0, rough=0.9)                # stitching
    for sx in (-1, 1):                                                                          # piping on the ends
        k.box((0.1, 2.5, 0.12), (sx * 2.0, 0, 0.55), "#3b82f6", bevel=0.05, rough=0.8)
    k.sphere(0.2, (0, 0, 0.98), "#3b82f6", scale=(1, 1, 0.7), rough=0.7)                        # tufted button
    for a in range(0, 180, 45):
        k.box((1.25, 0.05, 0.03), (0, 0, 0.92), "#cbd5e1", rot=(0, 0, a), bevel=0.0)           # creases from the button
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = (sx * 2.0, sy * 1.15, 0.45)
            k.sphere(0.2, c, "#2563eb", rough=0.7)                                              # tassels
            k.cyl(0.05, 0.4, (c[0] + sx * 0.12, c[1] + sy * 0.12, 0.28), "#1d4ed8", rot=(sy * 20, sx * 20, 0), sides=8)
    for i in range(6):                                                                          # little stars on the white
        sx = -1 if i < 3 else 1
        k.sphere(0.07, (sx * (0.9 + (i % 3) * 0.28), (-1) ** i * 0.9, 0.84), "#93c5fd", scale=(1, 1, 0.5))


def trion_eye(k):
    """The Trion, hero prop (faces +y, apex up): layered housing with an emissive trim, circuit traces to a corner node
    at each vertex, an eye with eyelids, iris rings and a slit pupil, glyph ticks on the edges, a ray crown, floating shards."""
    zc, R = 2.2, 2.7
    def tri(r, front, h, col, emit=0.0, rough=0.5):
        k.cyl(r, h, (0, front - h / 2, zc), col, rot=(90, 0, 0), sides=3, emit=emit, rough=rough, bevel=0.04)
    for rr, em in ((3.3, 0.9), (3.75, 0.55), (4.2, 0.3)):                                          # soft rings behind, no big plate
        k.torus(rr, 0.035, (0, -0.5, zc), "#22c55e", rot=(90, 0, 0), seg=60, ring=6, emit=em)
    tri(R + 0.25, 0.0, 0.5, "#06150d", rough=0.3)                                                # dark housing
    tri(R, 0.05, 0.5, "#22c55e", emit=2.8)                                                       # glowing trim
    tri(R - 0.17, 0.1, 0.5, "#0a2a19", rough=0.35)                                               # panel
    tri(R - 0.55, 0.14, 0.5, "#4ade80", emit=3.2)                                                # inner trim line
    tri(R - 0.62, 0.17, 0.5, "#06180f", rough=0.3)                                               # glass base
    tri(R - 1.05, 0.2, 0.5, "#0d3f26", rough=0.2)                                                # inner glass
    for a in (90, 210, 330):                                                                     # corner nodes with sockets
        x, z = _xz(a, R - 0.05, 0, zc)
        k.cyl(0.3, 0.14, (x, 0.12, z), "#052e16", rot=(90, 0, 0), sides=6, bevel=0.02)
        k.sphere(0.17, (x, 0.24, z), "#86efac", emit=4.0)
    for a in (90, 210, 330):                                                                     # circuit traces to the eye, with nodes
        _radial(k, a, 0.75, R - 0.45, 0.07, 0.25, "#4ade80", 0, zc, emit=2.4)
        _radial(k, a + 14, 1.15, 1.8, 0.05, 0.25, "#22c55e", 0, zc, emit=1.6)
        _radial(k, a - 14, 1.15, 1.8, 0.05, 0.25, "#22c55e", 0, zc, emit=1.6)
        x, z = _xz(a, 1.35, 0, zc)
        k.sphere(0.07, (x, 0.27, z), "#bbf7d0", emit=3.5)
    for e in range(3):                                                                           # glyph ticks along each edge
        a0, a1 = 90 + e * 120, 210 + e * 120
        (x0, z0), (x1, z1) = _xz(a0, R - 0.36, 0, zc), _xz(a1, R - 0.36, 0, zc)
        for i in range(1, 8):
            f = i / 8.0
            k.box((0.05, 0.04, 0.12 + 0.1 * ((i * 5 + e) % 3)), (x0 + (x1 - x0) * f, 0.21, z0 + (z1 - z0) * f), "#86efac", emit=1.8, bevel=0.0, rot=(0, 0, 0))
    ez = zc - 0.12                                                                               # --- the eye
    k.sphere(1.0, (0, 0.34, ez), "#e6fff0", scale=(1.25, 0.2, 0.72), emit=2.0)                  # sclera
    k.cyl(0.62, 0.1, (0, 0.5, ez), "#16a34a", rot=(90, 0, 0), sides=40, emit=3.2, bevel=0.0)    # iris
    k.torus(0.55, 0.045, (0, 0.55, ez), "#bbf7d0", rot=(90, 0, 0), seg=40, ring=6, emit=3.5)
    k.cyl(0.42, 0.06, (0, 0.56, ez), "#14532d", rot=(90, 0, 0), sides=40, emit=0.6, bevel=0.0)  # dark iris ring
    k.torus(0.34, 0.035, (0, 0.6, ez), "#4ade80", rot=(90, 0, 0), seg=36, ring=6, emit=3.0)
    for a in range(0, 360, 30):                                                                  # iris rays
        _radial(k, a, 0.38, 0.55, 0.04, 0.58, "#86efac", 0, ez, emit=2.4)
    k.sphere(0.2, (0, 0.62, ez), "#020a05", scale=(0.34, 0.2, 1.75))                            # slit pupil
    k.sphere(0.07, (0.18, 0.7, ez + 0.2), "#ffffff", emit=5.0)                                      # glint
    k.sphere(1.0, (0, 0.5, ez + 0.52), "#06150d", scale=(1.38, 0.24, 0.3), rough=0.35)          # upper lid
    k.sphere(1.0, (0, 0.5, ez - 0.5), "#06150d", scale=(1.3, 0.22, 0.26), rough=0.35)           # lower lid
    for i, a in enumerate(range(0, 360, 20)):                                                    # ray crown behind the housing
        L = 0.9 if i % 2 else 0.55
        _radial(k, a + 10, R + 0.75, R + 0.75 + L, 0.1 if i % 2 else 0.07, -0.2, "#22c55e", 0, zc, emit=2.0)
    for i, (a, r) in enumerate(((20, 3.7), (110, 3.55), (200, 3.8), (295, 3.6), (65, 4.2))):    # floating shards
        x, z = _xz(a, r, 0, zc)
        k.cyl(0.26, 0.07, (x, 0.0, z), "#4ade80", rot=(90, 0, a * 2), sides=3, emit=2.4, bevel=0.0)


def clock_tower(k):
    """Town clock tower (faces +y): stone base with courses, arched belfry, a dial split into day / night / Trion thirds."""
    def course(z, w, c): k.box((w, w * 1.0, 0.06), (0, 0, z), c, bevel=0.0)
    k.box((5.4, 5.4, 0.4), (0, 0, 0.2), "#64748b", bevel=0.05)                                   # plinth
    k.box((4.8, 4.8, 8.2), (0, 0, 4.5), "#cbd5e1", bevel=0.08, rough=0.85)                       # shaft
    for z in range(1, 9): k.box((4.84, 4.84, 0.07), (0, 0, 0.6 + z), "#94a3b8", bevel=0.0)       # stone courses
    for sx in (-1, 1): k.box((0.3, 4.9, 8.2), (sx * 2.3, 0, 4.5), "#94a3b8", bevel=0.04)          # corner quoins
    k.box((1.5, 0.3, 2.8), (0, 2.45, 1.8), "#7c2d12", bevel=0.1)                                  # door
    k.box((1.9, 0.18, 0.3), (0, 2.5, 3.3), "#94a3b8", bevel=0.05)                                 # lintel
    for sx in (-1, 1): k.box((0.28, 0.3, 0.14), (sx * 1.0, 2.4, 0.5), "#94a3b8", bevel=0.02)
    k.box((5.5, 5.5, 0.5), (0, 0, 8.8), "#475569", bevel=0.06)                                    # cornice
    k.box((5.6, 5.6, 5.6), (0, 0, 11.85), "#e2e8f0", bevel=0.08, rough=0.7)                       # clock block
    k.box((5.7, 5.7, 0.3), (0, 0, 14.85), "#facc15", bevel=0.04, rough=0.4)                       # gold band
    k.box((5.7, 5.7, 0.2), (0, 0, 9.15), "#facc15", bevel=0.04, rough=0.4)
    cz, fy = 11.85, 2.8
    k.cyl(2.35, 0.2, (0, fy, cz), "#facc15", rot=(90, 0, 0), sides=40, rough=0.35, bevel=0.03)   # bezel
    k.cyl(2.15, 0.22, (0, fy + 0.01, cz), "#f8fafc", rot=(90, 0, 0), sides=40, bevel=0.0)        # dial
    sect = ((90, 210, "#fde047"), (210, 330, "#3b82f6"), (330, 450, "#22c55e"))                    # day / night / Trion
    for a0, a1, col in sect:
        for j in range(0, 16):
            a = a0 + (a1 - a0) * (j + 0.5) / 16
            _radial(k, a, 0.35, 1.95, 0.34, fy + 0.13 + 0.0004 * j, col, 0, cz, th=0.03)
    k.cyl(0.55, 0.05, (0, fy + 0.16, cz), "#f8fafc", rot=(90, 0, 0), sides=24, bevel=0.0)         # clean hub
    for h in range(12):
        _radial(k, h * 30, 1.72, 1.98, 0.09 if h % 3 else 0.16, fy + 0.2, "#0f172a", 0, cz, th=0.04)
    _radial(k, 60, 0.0, 1.15, 0.14, fy + 0.26, "#0f172a", 0, cz, th=0.06)                          # hour hand
    _radial(k, 160, 0.0, 1.7, 0.09, fy + 0.3, "#0f172a", 0, cz, th=0.06)                           # minute hand
    k.sphere(0.16, (0, fy + 0.33, cz), "#facc15")
    k.box((3.4, 0.2, 0.5), (0, 2.82, 14.2), "#facc15", bevel=0.05)                                 # name plate above the dial
    k.cyl(3.7, 4.2, (0, 0, 17.1), "#0f766e", rot=(0, 0, 45), r2=0.05, sides=4, bevel=0.06)         # roof
    k.cyl(3.9, 0.3, (0, 0, 15.1), "#115e59", rot=(0, 0, 45), sides=4, bevel=0.04)
    k.sphere(0.34, (0, 0, 19.3), "#facc15")
    k.cyl(0.07, 1.1, (0, 0, 19.9), "#facc15", sides=8)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(0.4, 1.5, (sx * 2.55, sy * 2.55, 15.9), "#0f766e", r2=0.02, sides=4, rot=(0, 0, 45), bevel=0.03)   # pinnacles
            k.box((0.55, 0.55, 0.9), (sx * 2.55, sy * 2.55, 15.2), "#e2e8f0", bevel=0.05)


def weather_board(k):
    """Town weather board (faces +y): posts, navy panel with gold trim, a thermometer, a readout and three lamps (hot / cold / Pord)."""
    for sx in (-1, 1): k.box((0.4, 0.4, 5.6), (sx * 3.0, -0.1, 2.8), "#5b3a29", bevel=0.06, rough=0.8)
    k.box((7.2, 0.5, 4.2), (0, 0, 4.6), "#0b1b3a", bevel=0.12, rough=0.35)
    k.box((7.4, 0.3, 0.22), (0, 0.05, 6.8), "#facc15", bevel=0.04, rough=0.35)
    k.box((7.4, 0.3, 0.22), (0, 0.05, 2.5), "#facc15", bevel=0.04, rough=0.35)
    for sx in (-1, 1): k.box((0.22, 0.3, 4.4), (sx * 3.7, 0.05, 4.6), "#facc15", bevel=0.04, rough=0.35)
    k.box((6.6, 0.1, 0.8), (0, 0.3, 6.15), "#1e3a8a", bevel=0.08)                                  # header band (text sits here)
    k.box((3.4, 0.1, 2.3), (1.45, 0.3, 4.55), "#020617", bevel=0.1)                                # screen
    for i in range(5): k.box((2.8 - 0.25 * (i % 3), 0.06, 0.12), (1.45, 0.38, 5.3 - i * 0.4), "#fbbf24", emit=1.5, bevel=0.0)
    k.cyl(0.2, 2.5, (-1.55, 0.35, 4.55), "#e0f2fe", sides=16, rough=0.15)                           # thermometer tube
    k.cyl(0.11, 1.9, (-1.55, 0.4, 4.15), "#ef4444", sides=12, emit=1.2)                             # mercury
    k.sphere(0.34, (-1.55, 0.38, 3.1), "#ef4444", emit=1.2)
    for i in range(9): k.box((0.18 if i % 2 else 0.3, 0.05, 0.04), (-1.18, 0.4, 3.5 + i * 0.25), "#e5e7eb", bevel=0.0)
    for x, c in ((1.9, "#ef4444"), (0.0, "#38bdf8"), (-1.9, "#a855f7")):                            # hot / cold / Pord lamps
        k.torus(0.5, 0.06, (x, 0.34, 1.35), "#facc15", rot=(90, 0, 0), seg=28, ring=6)
        k.sphere(0.42, (x, 0.4, 1.35), c, scale=(1, 0.5, 1), emit=2.4)
    k.box((7.0, 0.5, 0.5), (0, 0, 1.4), "#0b1b3a", bevel=0.1, rough=0.35)                          # lamp rail
    k.box((7.8, 0.8, 0.3), (0, 0.05, 7.1), "#1e3a8a", bevel=0.08)                                   # little roof
    for sx in (-1, 1):
        for z in (6.55, 2.7): k.sphere(0.09, (sx * 3.4, 0.22, z), "#e5e7eb")                        # bolts


def cereal_bowl(k):
    k.cyl(0.65, 0.5, (0, 0, 0.25), "#60a5fa", r2=0.8, sides=24, bevel=0.04)
    k.cyl(0.72, 0.06, (0, 0, 0.47), "#fef3c7", sides=24, bevel=0.0)                     # milk
    for i in range(9):
        a = i * 0.7
        k.torus(0.1, 0.04, (math.cos(a) * 0.4 * (i % 3) / 2, math.sin(a) * 0.4 * (i % 3) / 2, 0.52),
                ("#f59e0b", "#ef4444", "#22c55e")[i % 3], seg=10, ring=6)
    k.box((0.12, 1.1, 0.06), (0.35, 0.2, 0.62), "#d1d5db", rot=(20, 0, 30), rough=0.25, bevel=0.02)  # spoon


def wedding_arch(k):
    for x in (-3.4, 3.4):
        k.box((0.4, 0.4, 6.0), (x, 0, 3.0), "#f8fafc", bevel=0.08)
    for i in range(9):                                                                   # arched top
        a = math.radians(180 * i / 8)
        k.box((0.5, 0.5, 0.9), (-3.4 * math.cos(a), 0, 6.0 + 1.6 * math.sin(a)), "#f8fafc", rot=(0, -90 + 180 * i / 8, 0), bevel=0.08)
    for i in range(14):                                                                  # flowers
        a = math.radians(180 * i / 13)
        k.sphere(0.32, (-3.4 * math.cos(a), 0.25, 6.0 + 1.6 * math.sin(a)), ("#f9a8d4", "#fde68a", "#f8fafc")[i % 3])
    for x in (-3.4, 3.4):
        for j in range(4):
            k.sphere(0.28, (x, 0.25, 1.2 + j * 1.3), ("#f9a8d4", "#86efac")[j % 2])


def rocking_chair(k):
    wood = "#92400e"
    for x in (-0.9, 0.9):
        k.box((0.2, 2.6, 0.2), (x, 0, 0.15), wood, rot=(0, 0, 0), bevel=0.06)           # rockers
        k.box((0.2, 0.2, 1.4), (x, 0.8, 0.85), wood, bevel=0.05)
        k.box((0.2, 0.2, 3.4), (x, -0.8, 1.9), wood, rot=(-8, 0, 0), bevel=0.05)
        k.box((0.18, 1.6, 0.18), (x, 0.05, 2.3), wood, bevel=0.05)                     # arms
    k.box((2.0, 1.8, 0.25), (0, 0, 1.55), wood, bevel=0.06)                             # seat
    k.box((1.6, 0.18, 2.0), (0, -0.85, 2.9), wood, rot=(-8, 0, 0), bevel=0.06)          # back
    k.box((1.7, 1.5, 0.2), (0, 0.05, 1.75), "#dc2626", rough=0.9, bevel=0.08)           # cushion


def shelf_photo(k):
    k.box((3.0, 0.9, 0.18), (0, 0, 0), "#a16207", bevel=0.04)
    k.box((1.0, 0.12, 1.2), (-0.6, 0.0, 0.7), "#78350f", rot=(-8, 0, 0), bevel=0.04)    # frame
    k.box((0.8, 0.04, 1.0), (-0.6, 0.07, 0.7), "#93c5fd", rot=(-8, 0, 0), bevel=0.0)    # photo
    k.box((0.3, 0.05, 0.45), (-0.6, 0.1, 0.6), "#ef4444", rot=(-8, 0, 0), bevel=0.0)    # kid in the photo
    k.box((0.22, 0.05, 0.22), (-0.6, 0.1, 0.92), "#facc15", rot=(-8, 0, 0), bevel=0.0)


def sandbox(k):
    for (sx, sy, x, y) in ((9.0, 0.6, 0, 3.9), (9.0, 0.6, 0, -3.9), (0.6, 8.4, 4.2, 0), (0.6, 8.4, -4.2, 0)):
        k.box((sx, sy, 0.9), (x, y, 0.45), "#a16207", rough=0.8, bevel=0.08)
    k.box((7.8, 7.2, 0.5), (0, 0, 0.3), "#f2d48a", rough=1.0, bevel=0.0)                # sand
    k.box((1.0, 1.0, 0.8), (-2.5, 1.5, 0.75), "#ef4444", rot=(0, 0, 20), bevel=0.12)    # toy bucket
    k.box((0.4, 1.2, 0.15), (2.0, -1.8, 0.6), "#3b82f6", rot=(10, 0, -30), bevel=0.05)  # spade
    for i in range(5):                                                                   # mounds
        k.sphere(0.9, (-2.6 + i * 1.3, -0.6 + (i % 2) * 1.4, 0.45), "#ebc877", scale=(1, 1, 0.45), rough=1.0)


def slide(k):
    k.box((3.0, 3.0, 0.3), (0, -3.0, 5.0), "#f59e0b", bevel=0.08)                       # deck
    for (x, y) in ((-1.4, -4.4), (1.4, -4.4), (-1.4, -1.6), (1.4, -1.6)):
        k.cyl(0.18, 5.0, (x, y, 2.5), "#2563eb", sides=12)
    for i in range(6):                                                                   # ladder
        k.box((2.0, 0.2, 0.2), (0, -4.6, 0.8 * (i + 1)), "#2563eb", bevel=0.05)
    k.box((2.4, 8.0, 0.25), (0, 2.4, 2.6), "#ef4444", rot=(-35, 0, 0), bevel=0.06)       # chute
    for x in (-1.25, 1.25):
        k.box((0.18, 8.0, 0.6), (x, 2.4, 2.9), "#dc2626", rot=(-35, 0, 0), bevel=0.05)
    for x in (-1.4, 1.4):
        k.box((0.15, 3.0, 0.15), (x, -3.0, 6.2), "#2563eb", bevel=0.04)                 # rails


def jungle_gym(k):
    blue, yel = "#2563eb", "#facc15"
    for x in (-3.0, 0.0, 3.0):
        for y in (-1.5, 1.5):
            k.cyl(0.14, 5.0, (x, y, 2.5), blue, sides=10)
    for z in (1.6, 3.2, 4.8):
        for y in (-1.5, 1.5):
            k.cyl(0.11, 6.0, (0, y, z), yel, rot=(0, 90, 0), sides=10)
        for x in (-3.0, 0.0, 3.0):
            k.cyl(0.11, 3.0, (x, 0, z), yel, rot=(90, 0, 0), sides=10)


def exam_bed(k):
    k.box((2.6, 6.0, 0.5), (0, 0, 2.6), "#93c5fd", rough=0.7, bevel=0.12)                # padded top
    k.box((2.7, 6.1, 0.2), (0, 0, 2.3), "#e5e7eb", bevel=0.05)
    for (x, y) in ((-1.1, -2.6), (1.1, -2.6), (-1.1, 2.6), (1.1, 2.6)):
        k.box((0.25, 0.25, 2.2), (x, y, 1.1), "#9ca3af", bevel=0.04)
    k.box((2.4, 1.6, 0.2), (0, -2.3, 3.1), "#bfdbfe", rot=(-20, 0, 0), bevel=0.08)       # pillow end
    k.box((2.5, 5.8, 0.04), (0, 0.3, 2.87), "#f8fafc", rough=0.9, bevel=0.0)           # paper sheet


def medical_cabinet(k):
    k.box((4.0, 1.6, 3.2), (0, 0, 1.6), "#f8fafc", bevel=0.06)
    k.box((4.1, 1.7, 0.15), (0, 0, 3.25), "#cbd5e1", bevel=0.04)
    for x in (-1.0, 1.0):
        k.box((1.85, 0.06, 2.8), (x, 0.82, 1.6), "#e2e8f0", bevel=0.02)
        k.box((0.12, 0.1, 0.6), (x * 0.2, 0.88, 1.8), "#94a3b8", bevel=0.02)
    k.box((1.2, 0.1, 1.2), (0, 0.85, 4.6), "#f8fafc", bevel=0.04)                       # red cross sign
    k.box((0.8, 0.12, 0.25), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.box((0.25, 0.12, 0.8), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.cyl(0.3, 0.7, (1.3, 0, 3.7), "#fbbf24", sides=12)                                  # jar of lollipops
    for i in range(4):
        k.sphere(0.13, (1.15 + i * 0.1, 0.1 * (i % 2), 4.25), ("#ef4444", "#22c55e", "#3b82f6", "#f472b6")[i])



# ------------------------------------------------------------------ the maze (2026-11-20)

STONE, STONE2, GROOVE, IVY = "#8a8e93", "#9da0a3", "#55595e", "#2f8f3a"


def maze_door(k):
    """One leaf of the great gate: a 36-stud stone slab with iron bands (slides sideways to shut)."""
    k.box((7.4, 2.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((7.5, 2.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    for z in (6.0, 18.0, 30.0):
        k.box((7.6, 2.3, 0.8), (0, 0, z), "#3a3f47", rough=0.45, bevel=0.06)
        for x in (-2.8, 0.0, 2.8):
            k.sphere(0.28, (x, 1.18, z), "#2b2f36", rough=0.4)
    k.box((1.2, 0.3, 14.0), (2.4, 1.05, 22.0), IVY, rough=0.9, bevel=0.05)


def maze_slab(k):
    """A moving maze wall segment, 16 long x 3 thick x 36 tall (slides across a hall at night)."""
    k.box((16.0, 3.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((16.1, 3.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    k.box((16.6, 3.6, 0.8), (0, 0, 36.4), "#b9bcbf", rough=0.85, bevel=0.05)
    k.box((16.5, 3.5, 1.2), (0, 0, 0.6), "#3f7d36", rough=0.95, bevel=0.05)
    for (x, L) in ((-5.0, 16.0), (3.5, 11.0)):
        k.box((2.2, 3.4, L), (x, 0, 36 - L / 2), IVY, rough=0.9, bevel=0.05)


def door_leaf(k):
    """The tiny door's wooden leaf, hinged at x = 0 and extending to +x (swing it with path yaw)."""
    k.box((3.5, 0.3, 5.5), (1.8, 0, 2.75), "#7c4a24", rough=0.7, bevel=0.06)
    for z in (1.0, 4.4):
        k.box((3.6, 0.42, 0.35), (1.8, 0, z), "#3a3f47", rough=0.45, bevel=0.04)
    k.sphere(0.2, (3.1, 0.28, 2.7), "#facc15", rough=0.3)


def statue_broken(k):
    """A broken stone statue on a pedestal: legs and half a torso standing, the head on the ground."""
    k.box((4.0, 4.0, 2.4), (0, 0, 1.2), STONE2, rough=0.9, bevel=0.15)
    k.box((4.4, 4.4, 0.4), (0, 0, 2.5), STONE, rough=0.9, bevel=0.1)
    for x in (-0.6, 0.6):
        k.box((1.0, 1.0, 3.0), (x, 0, 4.2), STONE2, rough=0.9, bevel=0.1)
    k.box((2.4, 1.2, 2.0), (0, 0, 6.6), STONE2, rough=0.9, bevel=0.1)
    k.box((1.2, 1.1, 0.8), (-0.4, 0.1, 7.9), STONE2, rot=(0, 25, 10), rough=0.9, bevel=0.1)
    k.box((1.0, 1.0, 1.0), (1.5, 0.2, 3.2), STONE2, rot=(30, 10, 0), rough=0.9, bevel=0.1)
    k.box((1.6, 1.6, 1.6), (2.6, 2.0, 0.8), STONE2, rot=(15, 0, 35), rough=0.9, bevel=0.2)
    for x in (2.3, 2.9):
        k.box((0.3, 0.1, 0.3), (x, 2.75, 1.05), "#3b3f45", rot=(15, 0, 35), rough=0.9, bevel=0.0)
    k.box((1.5, 0.35, 6.0), (-1.4, 2.0, 4.0), IVY, rough=0.9, bevel=0.05)


def puddle(k):
    """A dark, shiny puddle with two ripple rings (the stomps make it ripple)."""
    k.cyl(2.2, 0.05, (0, 0, 0.04), "#1e3a5f", rough=0.05, bevel=0.0, sides=28)
    k.cyl(1.4, 0.06, (0.4, -0.5, 0.045), "#27507d", rough=0.04, bevel=0.0, sides=24)
    k.torus(1.0, 0.05, (0.3, 0.2, 0.08), "#9cc3e6", rough=0.1)
    k.torus(1.6, 0.04, (0.3, 0.2, 0.08), "#7ea7cf", rough=0.1)


def fallen_slab(k):
    """A big wall slab fallen against the wall behind it (-y), leaving a low gap underneath to hide in."""
    k.box((9.0, 1.6, 9.5), (0, -1.8, 3.6), STONE, rot=(-48, 0, 0), rough=0.9, bevel=0.12)
    for (x, y, sz) in ((-4.0, 1.2, 1.2), (4.2, 0.8, 1.0), (3.4, 2.0, 0.7), (-3.0, 2.1, 0.6)):
        k.box((sz, sz, sz), (x, y, sz / 2), STONE2, rot=(0, 0, 25), rough=0.9, bevel=0.1)
    k.box((2.0, 0.4, 5.0), (-2.5, -0.2, 6.0), IVY, rot=(-48, 0, 0), rough=0.9, bevel=0.05)


def _maze_lines(k, w, h, y, z0, color="#3b2f2f", seed=3):
    r = random.Random(seed)
    for i in range(7):
        horiz = r.random() < 0.5
        L = r.uniform(0.25, 0.7) * (w if horiz else h)
        x, z = r.uniform(-w / 2 + 0.1, w / 2 - 0.1), r.uniform(z0 - h / 2 + 0.1, z0 + h / 2 - 0.1)
        sx, sz = (L, 0.05) if horiz else (0.05, L)
        x = max(-w / 2 + sx / 2, min(w / 2 - sx / 2, x))
        z = max(z0 - h / 2 + sz / 2, min(z0 + h / 2 - sz / 2, z))
        k.box((sx, 0.02, sz), (x, y, z), color, rough=0.8, bevel=0.0)


def map_paper(k):
    """A hand-drawn paper map of the maze (held up in the fist, face toward +y)."""
    k.box((1.5, 0.04, 1.15), (0, 0, 0.58), "#f3e3bf", rough=0.85, bevel=0.0)
    _maze_lines(k, 1.4, 1.05, 0.03, 0.58)


def map_stack(k):
    """A tall wobbly stack of paper maps (stack several to reach a ceiling)."""
    r = random.Random(9)
    z = 0.0
    while z < 9.6:
        t = r.uniform(0.25, 0.6)
        k.box((2.4, 1.8, t), (r.uniform(-0.15, 0.15), r.uniform(-0.12, 0.12), z + t / 2),
              r.choice(("#f3e3bf", "#efe0bb", "#f8ecd0", "#e9d6aa")), rot=(0, 0, r.uniform(-6, 6)), rough=0.9, bevel=0.0)
        z += t
    k.box((2.0, 0.02, 1.4), (0.1, 0.92, 9.0), "#f3e3bf", rot=(70, 0, 8), rough=0.9, bevel=0.0)


def map_pile(k):
    """Maps spread on a desk, the same corner circled in red on every one (top at z ~0.3)."""
    r = random.Random(4)
    for i in range(6):
        x, y = r.uniform(-1.1, 1.1), r.uniform(-0.6, 0.6)
        k.box((1.5, 1.15, 0.04), (x, y, 0.05 + i * 0.045), "#f3e3bf", rot=(0, 0, r.uniform(-20, 20)), rough=0.9, bevel=0.0)
        k.torus(0.18, 0.025, (x + 0.45, y - 0.3, 0.09 + i * 0.045), "#dc2626", rough=0.6)


def pizza_box_open(k):
    """An open pizza box, lid up, completely empty except crumbs."""
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.2, 2.2, 0.04), (0, 0, 0.31), "#c08a5a", rough=0.85, bevel=0.0)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    for (x, y) in ((0.3, 0.2), (-0.5, -0.1), (0.1, -0.6)):
        k.box((0.12, 0.12, 0.06), (x, y, 0.35), "#b45309", rough=0.9, bevel=0.0)


def finish_ribbon(k):
    """Two posts with a finish banner on top and a ribbon across (race finish line)."""
    for x in (-4.0, 4.0):
        k.box((0.35, 0.35, 4.6), (x, 0, 2.3), "#f8fafc", rough=0.5, bevel=0.05)
    k.box((8.4, 0.2, 1.0), (0, 0, 4.3), "#16a34a", rough=0.6, bevel=0.05)
    k.box((8.0, 0.06, 0.14), (0, 0, 2.7), "#ef4444", rough=0.6, bevel=0.0)
    for x in range(-3, 4):
        k.box((0.45, 0.22, 0.45), (x * 1.1, 0.02, 4.3), "#111827" if x % 2 else "#ffffff", rough=0.6, bevel=0.0)


BUILDERS = {name: fn for name, fn in globals().items() if callable(fn) and name in (
    "controller mug knife soda toothbrush ticket remote remote_floor cookie bread black_card document curtains park_bench teddy sneakers memory_orb memory_jar pizza_slice homework homework_desk lamp "
    "lamp_broken mud cookie_jar plates_broken plate_stack tray pizza_box nest night_light console skateboard bike "
    "swing_set bleachers stairs marker pool_noodle oven_mitt mailbag microphone soccer_ball cereal_bowl laptop cake cake_plain call_ui call_ui2 pillow trion_eye clock_tower weather_board wedding_arch "
    "rocking_chair shelf_photo sandbox slide jungle_gym exam_bed medical_cabinet maze_door maze_slab door_leaf "
    "bassinet statue_broken puddle fallen_slab map_paper map_stack map_pile pizza_box_open finish_ribbon").split()}


def build(name, parent=None):
    k = Kit("prop_" + name)
    BUILDERS[name](k)
    if parent is not None:
        k.root.parent = parent
    return k.root
