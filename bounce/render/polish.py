"""Opt-in look upgrade for the Blender renderer (off by default, so every existing clip renders as before).

    blender -b --python bounce/render/blender_render.py -- bake.json out --polish soft_outline
    (or the POLISH env var; story_render passes it through)

Presets: none | soft | soft_outline | toon
    soft          surface variation on set materials, calmer ceiling lamps, key/fill/rim lights, trim + table skirt
    soft_outline  soft + a thin dark inverted-hull outline on characters and props
    toon          soft_outline + 3-band cel shading on characters and props (Shader to RGB, EEVEE only)
Called once, after the actors and held items exist, so outlines reach them too.
"""
import math

import bmesh
import bpy
from mathutils import Vector

import sets as S

PRESETS = {
    "none": {},
    "soft": dict(vary=True, calm=True, lights=True, extras=True),
    "soft_outline": dict(vary=True, calm=True, lights=True, extras=True, outline=0.07),
    "toon": dict(vary=True, calm=True, lights=True, extras=True, outline=0.07, toon=True),
}
OUTLINE_COLOR = "#24140d"          # warm near-black: pure black reads harsh on pastel sets
MAX_OUTLINED = 14.0                # studs: bigger objects are set architecture, never outlined
_PAIRS = []                        # (original, outline copy): the copy follows the original's visibility


def _is_image_mat(m):
    return any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes)


def _principled(m):
    for n in m.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            return n


def vary_surfaces(skip):
    """Subtle low-frequency colour + roughness variation so flat fills read as painted wood / plaster, not CG."""
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.name in skip or _is_image_mat(m) or m.name.startswith("NPR_"):
            continue
        b = _principled(m)
        if b is None or b.inputs["Base Color"].is_linked or b.inputs["Emission Strength"].default_value > 0.01:
            continue
        nt = m.node_tree
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 0.45
        nz.inputs["Detail"].default_value = 5.0
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")                       # grey 0.86 .. 1.0
        ramp.color_ramp.elements[0].color = (0.86, 0.86, 0.86, 1)
        ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1)
        nt.links.new(nz.outputs["Fac"], ramp.inputs[0])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        mix.inputs["A"].default_value = b.inputs["Base Color"].default_value
        nt.links.new(ramp.outputs[0], mix.inputs["B"])
        nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
        r = b.inputs["Roughness"].default_value
        rm = nt.nodes.new("ShaderNodeMapRange")
        rm.inputs["To Min"].default_value = max(0.0, r - 0.12)
        rm.inputs["To Max"].default_value = min(1.0, r + 0.12)
        nt.links.new(nz.outputs["Fac"], rm.inputs["Value"])
        nt.links.new(rm.outputs["Result"], b.inputs["Roughness"])


def calm_lamps(names=("chandelier", "ceiling_light", "lamp_glow"), k=0.3):
    """Ceiling fixtures were blown-out white blobs (plus bloom): keep them warm and readable."""
    for m in bpy.data.materials:
        if m.use_nodes and any(n in m.name for n in names):
            for node in m.node_tree.nodes:
                if node.type == "EMISSION":
                    node.inputs["Strength"].default_value *= k
                elif node.type == "BSDF_PRINCIPLED":
                    node.inputs["Emission Strength"].default_value *= k


def _area(name, loc, size, energy, color, target, shadow=False):
    d = bpy.data.lights.new(name, "AREA")
    d.use_shadow = shadow                    # shadowed area lights cost ~0.5 s/frame each: only the key casts
    d.shape, d.size, d.energy = "SQUARE", size, energy
    d.color = tuple(int(color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    ob = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


FIXED_RIG = {"dining_room": (0.0, -7.0), "dining_room_desk": (0.0, -7.0)}   # one rig per set, so it never jumps between cuts


def lights(rigs, frames, set_name=""):
    """Soft three-point: warm key from the camera side, cool fill, rim. Anchored per set where known, else on the
    average actor position over the whole beat."""
    if set_name in FIXED_RIG:
        cx, cy = FIXED_RIG[set_name]
    else:
        pts = [st["loc"] for f in frames for st in f["actors"].values()] or [(0, 0, 0)]
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
    t = (cx, cy, 3.5)
    _area("pol_key", (cx + 7, cy + 12, 11), 9.0, 900, "#ffe6c8", t, shadow=True)
    _area("pol_fill", (cx - 9, cy + 10, 6), 12.0, 350, "#cfe0ff", t)
    _area("pol_rim", (cx - 3, cy - 9, 9), 6.0, 700, "#ffd9b0", t)


def extras(set_name):
    """Set-specific dressing that hides the cheap bits: trim, panelling, table skirt."""
    if set_name not in ("dining_room", "dining_room_desk"):
        return
    X0, X1, Y0, H = -18.0, 18.0, -13.0, 11.0
    B = S.Batch("pol_trim")
    trim = S.mat("pol_trim", "#fff3dc", 0.45)
    wood = S.mat("pol_wood", "#5a2d18", 0.5)
    B.box((0, Y0 + 0.2, 0.5), (X1 - X0, 0.3, 1.0), wood)                          # baseboard
    B.box((0, Y0 + 0.2, 4.0), (X1 - X0, 0.4, 0.3), trim)                           # chair rail on the wainscot
    B.box((0, Y0 + 0.2, H - 0.35), (X1 - X0, 0.5, 0.7), trim)                      # crown moulding
    for x in range(-16, 17, 4):                                                    # wainscot panel frames
        B.box((x, Y0 + 0.2, 2.2), (0.18, 0.2, 2.6), trim)
    B.box((0, Y0 + 0.2, 1.25), (X1 - X0, 0.2, 0.16), trim)
    B.box((0, Y0 + 0.2, 3.2), (X1 - X0, 0.2, 0.16), trim)
    B.build(shadows=False)
    cloth, lace, fold = S.mat("pol_skirt", "#eadbbd", 0.85), S.mat("pol_lace", "#c9a45a", 0.5), S.mat("pol_fold", "#d4bf98", 0.85)
    T = S.Batch("pol_skirt")                                                          # tablecloth hangs to hide the table legs
    for (loc, size) in (((0, -3.42, 1.95), (20.5, 0.08, 2.2)), ((-10.2, -6.0, 1.95), (0.08, 5.4, 2.2)), ((10.2, -6.0, 1.95), (0.08, 5.4, 2.2))):
        T.box(loc, size, cloth)
    for x in [i * 1.25 - 10.0 for i in range(17)]:                                    # pleats
        T.box((x, -3.37, 1.95), (0.16, 0.05, 2.0), fold)
    T.box((0, -3.4, 0.95), (20.6, 0.1, 0.22), lace)                                    # lace hem
    T.build()
    for m in bpy.data.materials:                                                      # ceiling was a blown-out white sheet
        if m.name == "ceiling" and m.use_nodes and _principled(m):
            _principled(m).inputs["Base Color"].default_value = S.hexcol("#efe6d6")


def _outline_mat():
    m = bpy.data.materials.new("NPR_outline")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = S.hexcol(OUTLINE_COLOR)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Backfacing"], mx.inputs[0])       # near side of the flipped shell is a backface: hidden
    nt.links.new(em.outputs[0], mx.inputs[1])                   # front-facing (far side of the flipped shell): the rim
    nt.links.new(tr.outputs[0], mx.inputs[2])                   # backfacing (near side): invisible
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def outlines(width, skip_names, only_prefixes):
    om = _outline_mat()
    col = bpy.data.collections.new("pol_outlines")
    bpy.context.scene.collection.children.link(col)
    for ob in list(bpy.data.objects):
        if ob.type != "MESH" or not ob.name.startswith(only_prefixes) or any(s in ob.name for s in skip_names):
            continue
        if max(ob.dimensions) > MAX_OUTLINED or max(ob.dimensions) < 0.02:
            continue
        if any(s.material and s.material.use_nodes and _principled(s.material) and
               _principled(s.material).inputs["Emission Strength"].default_value > 0.5 for s in ob.material_slots):
            continue                                                                # flames / screens: no outline
        cp = ob.copy()
        cp.data = _shell_mesh(ob, width)                                            # rigid parts: no armature, the copy follows the same parent
        cp.modifiers.clear()
        cp.data.materials.clear()
        cp.data.materials.append(om)
        cp.name = "pol_ol_" + ob.name
        col.objects.link(cp)                                                        # own collection: the actor handler must not touch it
        cp.visible_shadow = cp.visible_diffuse = cp.visible_glossy = cp.visible_transmission = cp.visible_volume_scatter = False   # camera-only: else the shell shades the body it wraps
        _PAIRS.append((ob, cp))


def _shell_mesh(ob, w):
    """The outline hull as its own mesh: every vertex pushed out along its normal, faces reversed. Only the shell is kept
    (a Solidify copy also keeps the original surface, which renders as a solid fill). Roblox part meshes wind outward."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    sc = sum(ob.matrix_world.to_scale()) / 3.0 or 1.0
    for v in bm.verts:
        v.co += v.normal * (w / sc)
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("pol_shell_" + ob.data.name)
    bm.to_mesh(me)
    bm.free()
    return me


def _follow(scn, *_):
    for o, c in _PAIRS:
        c.hide_render, c.hide_viewport = o.hide_render, o.hide_viewport


def toon(only):
    """3-band cel shading on every non-set material that has a Principled base: Shader-to-RGB of a white diffuse (lights + shadows)."""
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.name not in only or m.name.startswith(("NPR_", "pol_")):
            continue
        b = _principled(m)
        if b is None or b.inputs["Emission Strength"].default_value > 0.01:
            continue
        nt = m.node_tree
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if out is None:
            continue
        src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].is_linked else None
        diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
        diff.inputs["Color"].default_value = (1, 1, 1, 1)
        s2r = nt.nodes.new("ShaderNodeShaderToRGB")
        nt.links.new(diff.outputs[0], s2r.inputs[0])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "CONSTANT"
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (0.62, 0.58, 0.80, 1)        # cool, saturated shadow tint (never grey)
        e1 = ramp.color_ramp.elements.new(0.22)
        e1.color = (0.84, 0.82, 0.92, 1)
        e2 = ramp.color_ramp.elements.new(0.55)
        e2.color = (1.0, 1.0, 1.0, 1)
        nt.links.new(s2r.outputs[0], ramp.inputs[0])
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
        mul.inputs["Factor"].default_value = 1.0
        if src is not None:
            nt.links.new(src, mul.inputs["A"])
        else:
            mul.inputs["A"].default_value = b.inputs["Base Color"].default_value
        nt.links.new(ramp.outputs[0], mul.inputs["B"])
        em = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(mul.outputs["Result"], em.inputs["Color"])
        nt.links.new(em.outputs[0], out.inputs["Surface"])


def apply(preset, set_name, rigs, frames, look=""):
    cfg = PRESETS.get(preset or "none", {})
    if not cfg:
        return
    char_mats = {s.material.name for r in rigs.values() for ob in r["collection"].objects for s in ob.material_slots if s.material}
    if cfg.get("extras"):
        extras(set_name)
    if cfg.get("calm"):
        calm_lamps()
    if cfg.get("vary"):
        vary_surfaces(char_mats)
    if cfg.get("lights") and not look.startswith("trion"):      # the green hour carries its own ambient: warm lights tint it
        lights(rigs, frames, set_name)
    if cfg.get("outline"):
        outlines(cfg["outline"], ("belly", "hole", "shell", "chandelier", "ceiling", "lamp"), tuple(n + "_" for n in rigs) + ("prop_",))
        bpy.app.handlers.frame_change_pre.append(_follow)
    if cfg.get("toon"):
        toon(char_mats | {s.material.name for o, _ in _PAIRS for s in o.material_slots if s.material})
    print("POLISH", preset, "outlined", len(_PAIRS))
