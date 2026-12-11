"""Kest forge yard, Brannoc (M1 "The Forge at Dawn"): models the pieces the free kits lack, composes the stone house
from Medieval Village MegaKit walls, lays out the whole yard, exports one glb per custom piece to Art/Env/KestForge and
the placements to Art/Env/KestForge/layout.json for Tools/Editor/kf_build_level.py. Renders Eevee previews.

Run: blender -b --factory-startup --python Tools/Blender/kf_build.py [-- --no-export] [-- --no-render]
Coordinates: Blender metres, Z up. Unreal = (x, -y, z) * 100, yaw_ue = -yaw_blender.
Material slots named KF_* (our materials, built in Unreal by kf_materials.py) or the kit's own MI_* names."""
import bpy
import bmesh
import json
import math
import os
import random
import sys
from mathutils import Vector, Matrix, noise

ROOT = "C:/Users/alext/IronSaint"
OUT = ROOT + "/Art/Env/KestForge"
PREV = OUT + "/_preview"
TP = ROOT + "/ThirdParty"
KIT = {
    "Village": TP + "/Quaternius_MedievalVillageMegaKit/Medieval Village MegaKit[Standard]/glTF/",
    "Props": TP + "/Quaternius_FantasyPropsMegaKit/Exports/glTF/",
    "Nature": TP + "/Quaternius_StylizedNatureMegaKit/glTF/",
}
VTEX = KIT["Village"]
NTEX = TP + "/Quaternius_StylizedNatureMegaKit/Textures/"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
EXPORT = "--no-export" not in ARGS
RENDER = "--no-render" not in ARGS
os.makedirs(PREV, exist_ok=True)
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
LIB = bpy.data.collections.new("_lib"); SC.collection.children.link(LIB)
LIB.hide_render = True  # visible in the view layer so modifier and boolean ops can run
WORLD = bpy.data.collections.new("World"); SC.collection.children.link(WORLD)
LAYOUT = []          # placements for Unreal
PIECES = {}          # custom piece name -> object (at origin, in _lib)


# ------------------------------------------------------------------ materials (Blender preview; Unreal rebuilds KF_*)
def _img(path):
    return bpy.data.images.load(path, check_existing=True)


def mat(name, color=(0.5, 0.5, 0.5), tex=None, tile=None, rough=0.8, emit=None, metal=0.0, nrm=None):
    """tex + tile (metres) = world box projection like the Unreal world-aligned material; tex alone = mesh UV0."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if tex:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = _img(tex)
        if tile:
            g = nt.nodes.new("ShaderNodeNewGeometry")
            s = nt.nodes.new("ShaderNodeVectorMath"); s.operation = "SCALE"; s.inputs["Scale"].default_value = 1.0 / tile
            nt.links.new(g.outputs["Position"], s.inputs[0]); nt.links.new(s.outputs[0], t.inputs["Vector"])
            t.projection = "BOX"; t.projection_blend = 0.25
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        nt.links.new(t.outputs["Color"], mix.inputs[6]); mix.inputs[7].default_value = (*color, 1)
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    if emit:
        b.inputs["Emission Color"].default_value = (*emit[0], 1)
        b.inputs["Emission Strength"].default_value = emit[1]
    return m


M = {
    "KF_Stone": mat("KF_Stone", (0.92, 0.92, 0.9), VTEX + "T_UnevenBrick_BaseColor.png", 2.0),
    "KF_Wood": mat("KF_Wood", (1, 1, 1), VTEX + "T_WoodTrim_BaseColor.png"),
    "KF_Sod": mat("KF_Sod", (0.3, 0.38, 0.16), rough=0.95),
    "KF_SodEdge": mat("KF_SodEdge", (0.27, 0.21, 0.15), rough=1.0),
    "KF_Leather": mat("KF_Leather", (0.25, 0.15, 0.09), rough=0.6),
    "KF_Iron": mat("KF_Iron", (0.12, 0.12, 0.13), rough=0.55, metal=0.9),
    "KF_Water": mat("KF_Water", (0.02, 0.025, 0.03), rough=0.05),
    "KF_Coals": mat("KF_Coals", (0.03, 0.02, 0.02), rough=0.9, emit=((1.0, 0.3, 0.05), 8.0)),
    "KF_HotIron": mat("KF_HotIron", (0.2, 0.05, 0.02), rough=0.5, emit=((1.0, 0.42, 0.1), 12.0)),
    "KF_RockStone": mat("KF_RockStone", (0.85, 0.85, 0.82), NTEX + "Rocks_Diffuse.png", 1.2),
    "KF_Limestone": mat("KF_Limestone", (0.95, 0.92, 0.85), VTEX + "T_Plaster_BaseColor.png", 1.5),
    "KF_Yard": mat("KF_Yard", (0.33, 0.27, 0.2), NTEX + "PathRocks_Diffuse.png", 3.0, rough=0.7),
    "KF_Grass": mat("KF_Grass", (0.24, 0.33, 0.13), rough=0.95),
    "KF_Hill": mat("KF_Hill", (0.28, 0.36, 0.2), rough=1.0),
    "KF_LogEnd": mat("KF_LogEnd", (1, 1, 1), VTEX + "T_WoodTrim_BaseColor.png"),
    "KF_Groove": mat("KF_Groove", (0.05, 0.045, 0.04), rough=1.0),
}

# WoodTrim sheet strips (UV v, Blender convention: 1 = top of image)
STRIP_LIGHT = (0.71, 0.99)      # light planks
STRIP_DARK = (0.42, 0.69)       # dark planks
LOGEND = (0.06, 0.24, 0.19, 0.37)  # u0, v0, u1, v1 of a sawn end square


# ------------------------------------------------------------------ mesh helpers
def new_obj(name, bm, mats, coll=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for m_ in mats:
        me.materials.append(M[m_] if isinstance(m_, str) else m_)
    ob = bpy.data.objects.new(name, me)
    (coll or LIB).objects.link(ob)
    return ob


def uvl(bm):
    return bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")


def add_box(bm, c, s, mi=0, strip=None, rep=1.5, rot=None):
    """Axis-aligned box centred at c, size s; optional strip UVs (wood grain along the longest axis). rot: Matrix 3x3."""
    uv = uvl(bm)
    hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
    vs = []
    for z in (-hz, hz):
        for y in (-hy, hy):
            for x in (-hx, hx):
                p = Vector((x, y, z))
                vs.append(p)
    R = rot or Matrix.Identity(3)
    bv = [bm.verts.new(R @ p + Vector(c)) for p in vs]
    idx = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    L = max(range(3), key=lambda i: s[i])
    for f_i in idx:
        f = bm.faces.new([bv[i] for i in f_i]); f.material_index = mi
        if strip:
            n = (vs[f_i[1]] - vs[f_i[0]]).cross(vs[f_i[2]] - vs[f_i[0]])
            na = max(range(3), key=lambda i: abs(n[i]))
            for lp, vi in zip(f.loops, f_i):
                p = vs[vi]
                if na == L:      # end grain: small patch
                    a, b = [i for i in range(3) if i != L]
                    lp[uv].uv = (0.5 + p[a] / (rep * 2), strip[0] + (p[b] + s[b] / 2) / max(s[b], 1e-4) * (strip[1] - strip[0]) * 0.3)
                else:
                    o = [i for i in range(3) if i not in (L, na)][0]
                    lp[uv].uv = ((p[L] + s[L] / 2) / rep, strip[0] + (p[o] + s[o] / 2) / max(s[o], 1e-4) * (strip[1] - strip[0]))
    return bv


def beam(bm, p0, p1, w, h, mi=0, strip=STRIP_DARK, up=Vector((0, 0, 1))):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    x = d.normalized()
    if abs(x.dot(up)) > 0.95:
        up = Vector((1, 0, 0))
    y = up.cross(x).normalized()
    z = x.cross(y)
    R = Matrix((x, y, z)).transposed()
    add_box(bm, (p0 + p1) / 2, (L, w, h), mi, strip, rep=1.6, rot=R)


def cylinder(bm, c, r, h, seg=16, mi=0, mi_cap=None, uv_strip=None, rep_u=1.0, taper=1.0, cap=True):
    uv = uvl(bm)
    c = Vector(c)
    bot = [bm.verts.new(c + Vector((r * math.cos(a), r * math.sin(a), 0))) for a in [2 * math.pi * i / seg for i in range(seg)]]
    top = [bm.verts.new(c + Vector((r * taper * math.cos(a), r * taper * math.sin(a), h))) for a in [2 * math.pi * i / seg for i in range(seg)]]
    for i in range(seg):
        j = (i + 1) % seg
        f = bm.faces.new((bot[i], bot[j], top[j], top[i])); f.material_index = mi
        if uv_strip:
            u0, u1 = i / seg * rep_u, (i + 1) / seg * rep_u
            for lp, (u, v) in zip(f.loops, ((u0, 0), (u1, 0), (u1, 1), (u0, 1))):
                lp[uv].uv = (u, uv_strip[0] + v * (uv_strip[1] - uv_strip[0]))
    if cap:
        for ring, rev in ((bot, True), (top, False)):
            f = bm.faces.new(list(reversed(ring)) if rev else ring)
            f.material_index = mi if mi_cap is None else mi_cap
            for lp in f.loops:
                p = lp.vert.co - c
                lp[uv].uv = (LOGEND[0] + (p.x / (2 * r) + 0.5) * (LOGEND[2] - LOGEND[0]),
                             LOGEND[1] + (p.y / (2 * r) + 0.5) * (LOGEND[3] - LOGEND[1]))
    return bot, top


def smart_uv(ob, margin=0.02):
    """UV0 for world-aligned pieces (needed so Unreal has something sane) when the mesh has none."""
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=margin)
    bpy.ops.object.mode_set(mode="OBJECT")


def lightmap_uv(ob):
    """UV1: non-overlapping lightmap layout (Unreal uses coordinate index 1, no generated lightmaps)."""
    me = ob.data
    while len(me.uv_layers) < 1:
        me.uv_layers.new(name="UVMap")
    if "Lightmap" not in me.uv_layers:
        me.uv_layers.new(name="Lightmap")
    me.uv_layers.active = me.uv_layers["Lightmap"]
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0)
    bpy.ops.uv.pack_islands(margin=0.01, rotate=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    me.uv_layers.active = me.uv_layers[0]
    me.uv_layers[0].active_render = True


def apply_mods(ob):
    """Bake the modifier stack through the depsgraph (works for objects outside the view layer too)."""
    if not ob.modifiers:
        return
    n0 = len(ob.data.polygons)
    for c in (WORLD, SC.collection):
        pass
    tmp_link = ob.name not in SC.collection.objects
    if tmp_link:
        SC.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    me.name = old.name
    if old.users == 0:
        bpy.data.meshes.remove(old)
    if tmp_link:
        SC.collection.objects.unlink(ob)
    print(f"apply_mods {ob.name}: {n0} -> {len(me.polygons)} faces")


def displace(ob, scale, strength, seed=0, axis_mask=(1, 1, 1), only=None):
    for v in ob.data.vertices:
        if only and not only(v.co):
            continue
        n = noise.noise_vector(v.co * scale + Vector((seed * 13.1, seed * 7.7, seed * 3.3)))
        v.co += Vector((n.x * axis_mask[0], n.y * axis_mask[1], n.z * axis_mask[2])) * strength


def piece(name, ob):
    ob.name = name
    PIECES[name] = ob
    return ob


# ------------------------------------------------------------------ kit library (collection per kit mesh)
KITCACHE = {}


def kit(kitname, n):
    key = (kitname, n)
    if key in KITCACHE:
        return KITCACHE[key]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=KIT[kitname] + n + ".gltf")
    new = [o for o in bpy.data.objects if o not in before]
    c = bpy.data.collections.new(f"{kitname}_{n}")
    LIB.children.link(c)
    for o in new:
        for uc in list(o.users_collection):
            uc.objects.unlink(o)
        c.objects.link(o)
    KITCACHE[key] = c
    return c


def place_kit(kitname, n, loc, yaw=0.0, scale=1.0, tilt=(0.0, 0.0), coll=None, ue=True):
    c = kit(kitname, n)
    e = bpy.data.objects.new(f"{n}", None)
    e.instance_type = "COLLECTION"; e.instance_collection = c
    e.location = loc; e.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(yaw))
    s = scale if isinstance(scale, (tuple, list)) else (scale, scale, scale)
    e.scale = s
    (coll or WORLD).objects.link(e)
    if ue:
        LAYOUT.append({"kind": "kit", "kit": kitname, "name": n, "loc": ue_loc(loc), "rot": ue_rot(yaw, tilt), "scale": list(s)})
    return e


def place_piece(name, loc, yaw=0.0, scale=1.0, tilt=(0.0, 0.0), extra=None):
    ob = PIECES[name]
    inst = bpy.data.objects.new(name + "_i", ob.data)
    inst.location = loc; inst.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(yaw))
    s = scale if isinstance(scale, (tuple, list)) else (scale, scale, scale)
    inst.scale = s
    WORLD.objects.link(inst)
    rec = {"kind": "piece", "name": name, "loc": ue_loc(loc), "rot": ue_rot(yaw, tilt), "scale": list(s)}
    if extra:
        rec.update(extra)
    LAYOUT.append(rec)
    return inst


def ue_loc(p):
    return [round(p[0] * 100, 2), round(-p[1] * 100, 2), round(p[2] * 100, 2)]


def ue_rot(yaw, tilt=(0.0, 0.0)):
    return {"roll": round(tilt[0], 2), "pitch": round(-tilt[1], 2), "yaw": round(-yaw, 2)}


# ------------------------------------------------------------------ terrain
YARD = (-9.6, 9.6, -7.0, 12.2)       # x0, x1, y0, y1: flat packed earth inside the walls
LANE = [(2.0, -7.0), (3.0, -12.0), (6.0, -20.0), (12.0, -32.0), (20.0, -50.0), (30.0, -75.0)]


def lane_dist(x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(LANE, LANE[1:]):
        abx, aby = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * abx + (y - ay) * aby) / (abx * abx + aby * aby)))
        best = min(best, math.hypot(x - (ax + t * abx), y - (ay + t * aby)))
    return best


def yard_out(x, y):
    """0 inside the yard, rising to 1 two metres outside it."""
    dx = max(YARD[0] - x, 0, x - YARD[1]); dy = max(YARD[2] - y, 0, y - YARD[3])
    d = math.hypot(dx, dy)
    return min(d / 2.5, 1.0)


def height(x, y):
    o = yard_out(x, y)
    slope = 0.07 * (y - 4.0) - 0.03 * (x)          # rises to the north-west, falls to the south-east lane
    n = noise.noise(Vector((x * 0.045, y * 0.045, 1.3))) * 1.6 + noise.noise(Vector((x * 0.16, y * 0.16, 4.2))) * 0.25
    h = o * (slope + n)
    ld = lane_dist(x, y)
    if ld < 4.0 and y < YARD[2]:
        k = max(0.0, 1 - ld / 4.0)
        h = h * (1 - 0.85 * k) - 0.08 * k
    return h


def build_terrain():
    size, step = 110.0, 0.5
    n = int(size / step)
    bm = bmesh.new()
    uv = uvl(bm)
    vv = {}
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = -size / 2 + i * step, -size / 2 + 8 + j * step
            vv[i, j] = bm.verts.new((x, y, height(x, y)))
    near_flags = []
    for j in range(n):
        for i in range(n):
            q = [vv[i, j], vv[i + 1, j], vv[i + 1, j + 1], vv[i, j + 1]]
            f = bm.faces.new(q)
            cx = sum(v.co.x for v in q) / 4; cy = sum(v.co.y for v in q) / 4
            edge_n = noise.noise(Vector((cx * 0.5, cy * 0.5, 9.0))) * 0.9
            inyard = YARD[0] - 0.3 + edge_n < cx < YARD[1] + 0.3 - edge_n and YARD[2] - 0.3 + edge_n < cy < YARD[3] + 0.3 - edge_n
            inlane = lane_dist(cx, cy) < 1.5 + edge_n * 0.6 and cy < YARD[2] + 0.5
            f.material_index = 0 if (inyard or inlane) else 1
            for lp in f.loops:
                lp[uv].uv = (lp.vert.co.x / 4.0, lp.vert.co.y / 4.0)
            near_flags.append(-14 < cx < 14 and -12 < cy < 16)
    # split into the near yard piece (high lightmap density) and the surrounding terrain
    bm2 = bm.copy()
    bmesh.ops.delete(bm, geom=[f for f, nf in zip(list(bm.faces), near_flags) if not nf], context="FACES")
    yard = new_obj("SM_KF_Yard", bm, ["KF_Yard", "KF_Grass"])
    bmesh.ops.delete(bm2, geom=[f for f, nf in zip(list(bm2.faces), near_flags) if nf], context="FACES")
    terr = new_obj("SM_KF_Terrain", bm2, ["KF_Yard", "KF_Grass"])
    for ob in (yard, terr):
        for p in ob.data.polygons:
            p.use_smooth = True
    piece("SM_KF_Yard", yard); piece("SM_KF_Terrain", terr)


def build_hills():
    bm = bmesh.new()
    uv = uvl(bm)
    rings, seg = 26, 120
    vv = {}
    for r in range(rings + 1):
        rad = 52 + (r / rings) ** 1.6 * 520
        for s in range(seg):
            a = 2 * math.pi * s / seg
            x, y = rad * math.cos(a), 8 + rad * math.sin(a)
            # valley opening to the south-east where the lane runs down
            dirx, diry = math.cos(a), math.sin(a)
            valley = max(0.0, (dirx * 0.55 - diry * 0.83)) ** 3
            f = (r / rings)
            h = (noise.noise(Vector((x * 0.006, y * 0.006, 2.0))) * 0.5 + 0.55) * (25 + 150 * f) * (1 - 0.8 * valley)
            h += noise.noise(Vector((x * 0.02, y * 0.02, 5.0))) * 8 * f
            k = min(1.0, f * 4.0) ** 1.5          # inner edge meets the terrain, then rises
            vv[r, s] = bm.verts.new((x, y, height(x, y) - 0.4 + k * max(h, 0.0)))
    for r in range(rings):
        for s in range(seg):
            q = [vv[r, s], vv[r, (s + 1) % seg], vv[r + 1, (s + 1) % seg], vv[r + 1, s]]
            f = bm.faces.new(q)
            for lp in f.loops:
                lp[uv].uv = (lp.vert.co.x / 50, lp.vert.co.y / 50)
    ob = new_obj("SM_KF_Hills", bm, ["KF_Hill"])
    for p in ob.data.polygons:
        p.use_smooth = True
    piece("SM_KF_Hills", ob)


# ------------------------------------------------------------------ smithy: open-sided, timber, sod roof
SM = (-8.2, -1.8, 0.4, 5.2)     # x0 x1 y0 y1 of the post grid
H_FRONT, H_BACK = 2.75, 2.25


def build_smithy():
    bm = bmesh.new()
    x0, x1, y0, y1 = SM
    xs = [x0, (x0 + x1) / 2, x1]
    for x in xs:
        for y, h in ((y0, H_FRONT), (y1, H_BACK)):
            beam(bm, (x, y, 0), (x, y, h + 0.05), 0.24, 0.24, strip=STRIP_DARK)
            # knee braces toward the neighbours along x
            for sx in (-1, 1):
                if x0 <= x + sx * 0.7 <= x1:
                    beam(bm, (x, y, h - 0.75), (x + sx * 0.7, y, h - 0.08), 0.12, 0.12, strip=STRIP_DARK)
    # wall plates
    beam(bm, (x0 - 0.4, y0, H_FRONT + 0.12), (x1 + 0.4, y0, H_FRONT + 0.12), 0.26, 0.24, strip=STRIP_DARK)
    beam(bm, (x0 - 0.4, y1, H_BACK + 0.12), (x1 + 0.4, y1, H_BACK + 0.12), 0.26, 0.24, strip=STRIP_DARK)
    # rafters, sloping back, overhanging both sides
    slope = (H_BACK - H_FRONT) / (y1 - y0)
    n = 9
    for i in range(n):
        x = x0 - 0.3 + i * (x1 - x0 + 0.6) / (n - 1)
        ya, yb = y0 - 0.7, y1 + 0.6
        za, zb = H_FRONT + 0.3 + slope * (ya - y0), H_FRONT + 0.3 + slope * (yb - y0)
        beam(bm, (x, ya, za), (x, yb, zb), 0.12, 0.16, strip=STRIP_DARK)
    ob = new_obj("SM_KF_Smithy", bm, ["KF_Wood"])
    piece("SM_KF_Smithy", ob)

    # sod roof slab on the rafters: bumpy turf top, earth edges, ragged overhang
    bm = bmesh.new()
    uv = uvl(bm)
    ax0, ax1, ay0, ay1 = x0 - 0.55, x1 + 0.55, y0 - 0.9, y1 + 0.8
    nx, ny = 26, 22
    T = 0.26
    top, bot = {}, {}
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = ax0 + (ax1 - ax0) * i / nx; y = ay0 + (ay1 - ay0) * j / ny
            z = H_FRONT + 0.38 + slope * (y - y0)
            edge = min(i, nx - i, j, ny - j)
            bump = noise.noise(Vector((x * 1.3, y * 1.3, 3.0))) * 0.06 + noise.noise(Vector((x * 4, y * 4, 1.0))) * 0.02
            sag = 0.05 * math.sin(math.pi * i / nx) * math.sin(math.pi * j / ny)
            droop = 0.06 if edge == 0 else 0.0
            jx = noise.noise(Vector((x * 3, y * 3, 7.0))) * 0.08 if edge == 0 else 0
            top[i, j] = bm.verts.new((x + jx, y + jx, z + T + bump - sag - droop))
            bot[i, j] = bm.verts.new((x + jx, y + jx, z - sag))
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new([top[i, j], top[i + 1, j], top[i + 1, j + 1], top[i, j + 1]]); f.material_index = 0
            f = bm.faces.new([bot[i, j + 1], bot[i + 1, j + 1], bot[i + 1, j], bot[i, j]]); f.material_index = 1
    ring = [(i, 0) for i in range(nx)] + [(nx, j) for j in range(ny)] + [(i, ny) for i in range(nx, 0, -1)] + [(0, j) for j in range(ny, 0, -1)]
    for k in range(len(ring)):
        a, b = ring[k], ring[(k + 1) % len(ring)]
        f = bm.faces.new([bot[a], bot[b], top[b], top[a]]); f.material_index = 1
    for f in bm.faces:
        for lp in f.loops:
            lp[uv].uv = (lp.vert.co.x / 2, lp.vert.co.y / 2)
    ob = new_obj("SM_KF_SodRoof", bm, ["KF_Sod", "KF_SodEdge"])
    for p in ob.data.polygons:
        p.use_smooth = True
    piece("SM_KF_SodRoof", ob)


# ------------------------------------------------------------------ hearth with hood and chimney
HEARTH_C = (-7.35, 2.8)


def build_hearth():
    bm = bmesh.new()
    # base block: (local origin at floor centre of the block) 1.5 x 2.2 x 0.85, fire bed recessed in the top
    add_box(bm, (0, 0, 0.36), (1.5, 2.2, 0.72), 0)
    add_box(bm, (-0.55, 0, 0.79), (0.4, 2.2, 0.14), 0)
    add_box(bm, (0.55, 0, 0.79), (0.4, 2.2, 0.14), 0)
    add_box(bm, (0, -0.85, 0.79), (0.7, 0.5, 0.14), 0)
    add_box(bm, (0, 0.85, 0.79), (0.7, 0.5, 0.14), 0)
    add_box(bm, (0, 0, 0.74), (0.72, 1.22, 0.06), 1)            # coal bed
    # back wall and hood
    add_box(bm, (-0.6, 0, 1.6), (0.5, 2.2, 1.6), 0)
    add_box(bm, (-0.15, 0, 2.25), (1.2, 1.9, 0.5), 0)
    add_box(bm, (0.05, 0, 1.95), (0.9, 1.7, 0.12), 0)
    # chimney stack up through the sod roof
    add_box(bm, (-0.45, 0, 3.4), (0.9, 1.0, 2.0), 0)
    add_box(bm, (-0.45, 0, 4.45), (1.05, 1.15, 0.12), 0)
    ob = new_obj("SM_KF_Hearth", bm, ["KF_Stone", "KF_Coals"])
    bev = ob.modifiers.new("b", "BEVEL"); bev.width = 0.035; bev.segments = 2; bev.limit_method = "ANGLE"
    apply_mods(ob)
    displace(ob, 3.0, 0.02, 3)
    smart_uv(ob)
    piece("SM_KF_Hearth", ob)

    # hot coals mound (separate so its emissive and light can be tuned) and a glowing ploughshare on the anvil
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=0.3)
    for v in bm.verts:
        v.co.x *= 1.0; v.co.y *= 1.6; v.co.z = max(v.co.z, 0) * 0.35
        v.co += noise.noise_vector(v.co * 6) * 0.03
    ob = new_obj("SM_KF_Coals", bm, ["KF_Coals"]); smart_uv(ob)
    piece("SM_KF_Coals", ob)

    bm = bmesh.new()
    pts = [(-0.16, -0.07), (0.12, -0.09), (0.2, 0.0), (0.12, 0.09), (-0.16, 0.07)]
    vb = [bm.verts.new((x, y, 0)) for x, y in pts]
    vt = [bm.verts.new((x, y, 0.022)) for x, y in pts]
    bm.faces.new(list(reversed(vb))); bm.faces.new(vt)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
    for v in bm.verts:
        v.co.z += 0.12 * (v.co.x + 0.16) ** 2
    add_box(bm, (-0.34, 0, 0.011), (0.36, 0.025, 0.02), 1)       # cooler tang
    ob = new_obj("SM_KF_Ploughshare", bm, ["KF_HotIron", "KF_Iron"]); smart_uv(ob)
    piece("SM_KF_Ploughshare", ob)


# ------------------------------------------------------------------ bellows
def build_bellows():
    bm = bmesh.new()
    # pear outline, nozzle toward -X
    def outline(scale, z):
        out = []
        for k in range(20):
            a = 2 * math.pi * k / 20
            r = 0.36 + 0.14 * math.cos(a)
            x = r * math.cos(a) * scale + 0.2; y = r * math.sin(a) * 0.75 * scale
            out.append(bm.verts.new((x, y, z)))
        return out
    b0 = outline(1.0, 0.0); b1 = outline(1.0, 0.035)
    m0 = outline(0.88, 0.17)
    t0 = outline(1.0, 0.30); t1 = outline(1.0, 0.335)
    for ring_a, ring_b, mi in ((b0, b1, 1), (b1, m0, 0), (m0, t0, 0), (t0, t1, 1)):
        for k in range(20):
            j = (k + 1) % 20
            f = bm.faces.new((ring_a[k], ring_a[j], ring_b[j], ring_b[k])); f.material_index = mi
    f = bm.faces.new(list(reversed(b0))); f.material_index = 1
    f = bm.faces.new(t1); f.material_index = 1
    for v in t0 + t1:              # top board hinged at the nozzle end, lifted at the back
        v.co.z += (v.co.x - 0.0) * 0.12
    bt = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.06, radius2=0.025, depth=0.45)
    for v in bt["verts"]:
        v.co = Matrix.Rotation(math.radians(-90), 3, "Y") @ v.co + Vector((-0.42, 0, 0.17))
    for f in {f for v in bt["verts"] for f in v.link_faces}:
        f.material_index = 2
    # stand
    add_box(bm, (0.15, -0.28, -0.3), (0.08, 0.08, 0.6), 1, STRIP_DARK)
    add_box(bm, (0.15, 0.28, -0.3), (0.08, 0.08, 0.6), 1, STRIP_DARK)
    add_box(bm, (0.15, 0, -0.04), (0.9, 0.66, 0.05), 1, STRIP_DARK)
    # lever pole
    beam(bm, (0.68, 0, 0.42), (1.6, 0, 1.35), 0.05, 0.05, 1)
    ob = new_obj("SM_KF_Bellows", bm, ["KF_Leather", "KF_Wood", "KF_Iron"])
    for f in ob.data.polygons:
        if f.material_index == 2:
            pass
    for p in ob.data.polygons:
        p.use_smooth = p.material_index == 0
    piece("SM_KF_Bellows", ob)


# ------------------------------------------------------------------ quench tub
def build_tub():
    bm = bmesh.new()
    cylinder(bm, (0, 0, 0), 0.48, 0.62, seg=24, mi=0, uv_strip=STRIP_LIGHT, rep_u=3.0, taper=1.06, cap=False)
    cylinder(bm, (0, 0, 0.04), 0.44, 0.58, seg=24, mi=0, uv_strip=STRIP_LIGHT, rep_u=3.0, taper=1.06, cap=False)
    # rim, bottom, water, bands
    bot = cylinder(bm, (0, 0, 0), 0.48, 0.04, seg=24, mi=0, cap=True)
    w = cylinder(bm, (0, 0, 0.5), 0.455, 0.001, seg=24, mi=1, cap=True)
    for z in (0.1, 0.5):
        rr = 0.48 * (1 + 0.06 * z / 0.62) + 0.006
        cylinder(bm, (0, 0, z), rr, 0.05, seg=24, mi=2, cap=False)
    ob = new_obj("SM_KF_QuenchTub", bm, ["KF_Wood", "KF_Water", "KF_Iron"])
    bm2 = bmesh.new(); bm2.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces)
    bm2.to_mesh(ob.data); bm2.free()
    for p in ob.data.polygons:
        p.use_smooth = True
    piece("SM_KF_QuenchTub", ob)


# ------------------------------------------------------------------ Halden's memorial stone with the forge mark
def inlay(ob, mark):
    """Join a thin mark mesh onto a surface with the dark groove material (reads as a cut line; no booleans)."""
    mark.data.materials.clear(); mark.data.materials.append(M["KF_Groove"])
    for p in mark.data.polygons:
        p.material_index = 0
    for o in bpy.context.selected_objects:
        o.select_set(False)
    if mark.name not in SC.collection.objects:
        SC.collection.objects.link(mark)
    if ob.name not in SC.collection.objects:
        SC.collection.objects.link(ob)
    mark.select_set(True); ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.join()
    SC.collection.objects.unlink(ob)


def cutter_from(bm, name="cut"):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); LIB.objects.link(ob)
    return ob


def forge_mark_cutter(center, size, depth, facing_y=-1):
    """Hammer through a ring, three sparks above it (M1 script). Built in the XZ plane, cut into a face at -Y."""
    bm = bmesh.new()
    cx, cy, cz = center
    s = size
    # ring
    R, r = 0.32 * s, 0.05 * s
    seg = 32
    outer = [Vector((cx + (R + r) * math.cos(a), cy, cz + (R + r) * math.sin(a))) for a in [2 * math.pi * k / seg for k in range(seg)]]
    inner = [Vector((cx + (R - r) * math.cos(a), cy, cz + (R - r) * math.sin(a))) for a in [2 * math.pi * k / seg for k in range(seg)]]
    d = Vector((0, depth * 2, 0))
    vo = [bm.verts.new(p - d) for p in outer] + [bm.verts.new(p + d) for p in outer]
    vi = [bm.verts.new(p - d) for p in inner] + [bm.verts.new(p + d) for p in inner]
    for k in range(seg):
        j = (k + 1) % seg
        bm.faces.new((vo[k], vo[j], vo[seg + j], vo[seg + k]))
        bm.faces.new((vi[seg + k], vi[seg + j], vi[j], vi[k]))
        bm.faces.new((vo[j], vo[k], vi[k], vi[j]))
        bm.faces.new((vo[seg + k], vo[seg + j], vi[seg + j], vi[seg + k]))
    # hammer: diagonal handle through the ring + head
    rot = Matrix.Rotation(math.radians(-38), 3, "Y")
    add_box(bm, (cx, cy, cz - 0.05 * s), (0.07 * s, depth * 4, 0.95 * s), 0, rot=rot)
    hc = Vector((cx, cy, cz - 0.05 * s)) + rot @ Vector((0, 0, 0.47 * s))
    add_box(bm, tuple(hc), (0.36 * s, depth * 4, 0.16 * s), 0, rot=rot)
    # three sparks (small diamonds) above
    for k, (ox, oz) in enumerate(((-0.28, 0.62), (0.0, 0.72), (0.28, 0.62))):
        c = Vector((cx + ox * s, cy, cz + oz * s))
        e = 0.06 * s
        ring = [bm.verts.new(c + Vector(v)) for v in ((e, 0, 0), (0, 0, e * 1.4), (-e, 0, 0), (0, 0, -e * 1.4))]
        ring2 = [bm.verts.new(v.co + d * 1.5) for v in ring]
        for v in ring:
            v.co -= d
        bm.faces.new(ring); bm.faces.new(list(reversed(ring2)))
        for a in range(4):
            b = (a + 1) % 4
            bm.faces.new((ring[b], ring[a], ring2[a], ring2[b]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return cutter_from(bm)


def build_memorial():
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= 0.52; v.co.y *= 0.3; v.co.z = (v.co.z + 0.5) * 1.15
    ob = new_obj("SM_KF_MemorialStone", bm, ["KF_RockStone"])
    sub = ob.modifiers.new("s", "SUBSURF"); sub.levels = 3; sub.render_levels = 3
    apply_mods(ob)
    for v in ob.data.vertices:               # taper and round the top, lean slightly
        t = v.co.z / 1.15
        v.co.x *= 1.0 - 0.18 * t; v.co.y *= 1.0 - 0.1 * t
        v.co.x += 0.03 * t
    displace(ob, 2.2, 0.045, 11)
    displace(ob, 7.0, 0.012, 12)
    for v in ob.data.vertices:
        v.co.z = max(v.co.z, -0.12)
    # dress a flat face where the mark is cut
    for v in ob.data.vertices:
        if v.co.y < -0.1 and 0.3 < v.co.z < 1.02:
            v.co.y = -0.1
    inlay(ob, forge_mark_cutter((0.03, -0.1, 0.7), 0.25, 0.0007))
    for p in ob.data.polygons:
        p.use_smooth = True
    smart_uv(ob)
    piece("SM_KF_MemorialStone", ob)


# ------------------------------------------------------------------ Roman milestone by the lane
def text_cutter(body, size, loc, depth, font=None):
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = body; cu.size = size; cu.extrude = depth
    cu.align_x = "CENTER"; cu.align_y = "CENTER"
    if font:
        cu.font = font
    ob = bpy.data.objects.new("txt", cu); LIB.objects.link(ob)
    ob.location = loc; ob.rotation_euler = (math.radians(90), 0, 0)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    m_ob = bpy.data.objects.new("txtm", me); LIB.objects.link(m_ob)
    m_ob.matrix_world = ob.matrix_world
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.context.view_layer.objects.active = m_ob
    for o in bpy.context.selected_objects:
        o.select_set(False)
    m_ob.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return m_ob


def build_milestone():
    font = None
    ttf = TP + "/Cinzel/Cinzel-VariableFont_wght.ttf"
    try:
        font = bpy.data.fonts.load(ttf, check_existing=True)
    except Exception as ex:
        print("font load failed", ex)
    bm = bmesh.new()
    add_box(bm, (0, 0, 0.17), (0.72, 0.72, 0.34), 0)
    add_box(bm, (0, 0, 0.37), (0.6, 0.6, 0.06), 0)
    cylinder(bm, (0, 0, 0.4), 0.26, 1.25, seg=32, mi=0, taper=0.92, cap=True)
    ob = new_obj("SM_KF_Milestone", bm, ["KF_Limestone"])
    bev = ob.modifiers.new("b", "BEVEL"); bev.width = 0.02; bev.segments = 2; bev.limit_method = "ANGLE"
    apply_mods(ob)
    # dress a flat inscription face on the column, then inlay the letters
    displace(ob, 4.0, 0.004, 21)
    for v in ob.data.vertices:
        if v.co.y < -0.2 and v.co.z > 0.42:
            v.co.y = -0.2
    for body, z, sz in (("IMP CAES", 1.26, 0.06), ("BRANNOC", 1.11, 0.068), ("M P XII", 0.95, 0.068)):
        inlay(ob, text_cutter(body, sz, (0, -0.2008, z), 0.0008, font))
    for body, z, sz in (("VIA", 0.2, 0.08),):
        inlay(ob, text_cutter(body, sz, (0, -0.3608, z), 0.0008, font))
    for p in ob.data.polygons:
        p.use_smooth = False
    smart_uv(ob)
    piece("SM_KF_Milestone", ob)


# ------------------------------------------------------------------ dry-stone walls, gateposts, log pile
def build_walls():
    for k, name in enumerate(("SM_KF_DryWall_A", "SM_KF_DryWall_B")):
        bm = bmesh.new()
        bm = bmesh.new()
        nx, nz = 32, 8
        L, H = 4.0, 1.05
        rows = {}
        for side in (-1, 1):
            for j in range(nz + 1):
                for i in range(nx + 1):
                    x = -L / 2 + L * i / nx
                    t = j / nz
                    w = 0.34 - 0.12 * t
                    top = H + 0.07 * noise.noise(Vector((x * 1.7, k * 9.0, 0.0)))
                    rows[side, i, j] = bm.verts.new((x, side * w, top * t))
        for side in (-1, 1):
            for j in range(nz):
                for i in range(nx):
                    q = [rows[side, i, j], rows[side, i + 1, j], rows[side, i + 1, j + 1], rows[side, i, j + 1]]
                    bm.faces.new(q if side > 0 else list(reversed(q)))
        for i in range(nx):
            bm.faces.new([rows[-1, i, nz], rows[-1, i + 1, nz], rows[1, i + 1, nz], rows[1, i, nz]][::-1])
        for i_end in (0, nx):
            ring = [rows[-1, i_end, j] for j in range(nz + 1)] + [rows[1, i_end, j] for j in range(nz, -1, -1)]
            f = bm.faces.new(ring if i_end == 0 else list(reversed(ring)))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        # cap stones: upright slabs along the top (the Brannoc style)
        n_cap = 13
        for c in range(n_cap):
            x = -L / 2 + (c + 0.5) * L / n_cap
            h = 0.22 + 0.06 * random.random()
            r = Matrix.Rotation(math.radians(random.uniform(-14, 14)), 3, "Y") @ Matrix.Rotation(math.radians(random.uniform(-6, 6)), 3, "X")
            add_box(bm, (x, 0, H + h / 2 - 0.04), (L / n_cap * 0.8, 0.36, h), 0, rot=r)
        ob = new_obj(name, bm, ["KF_Stone"])
        displace(ob, 2.5, 0.035, 30 + k)
        smart_uv(ob)
        piece(name, ob)

    bm = bmesh.new()
    add_box(bm, (0, 0, 0.8), (0.62, 0.62, 1.6), 0)
    add_box(bm, (0, 0, 1.66), (0.74, 0.74, 0.14), 0)
    ob = new_obj("SM_KF_Gatepost", bm, ["KF_Stone"])
    bev = ob.modifiers.new("b", "BEVEL"); bev.width = 0.03; bev.segments = 2
    apply_mods(ob); displace(ob, 3.0, 0.02, 41); smart_uv(ob)
    piece("SM_KF_Gatepost", ob)

    # log pile under the smithy eaves
    bm = bmesh.new()
    k = 0
    for row, n in enumerate((6, 5, 4, 3)):
        for i in range(n):
            y = (i - (n - 1) / 2) * 0.23
            z = 0.11 + row * 0.19
            r = 0.1 + 0.02 * random.random()
            L = 1.1 + 0.2 * random.random()
            bot, top = cylinder(bm, (0, 0, 0), r, L, seg=9, mi=0, mi_cap=1, uv_strip=STRIP_DARK, rep_u=1.0)
            vs = bot + top
            Rm = Matrix.Rotation(math.radians(90), 3, "Y")
            for v in vs:
                v.co = Rm @ v.co + Vector((-L / 2 + random.uniform(-0.08, 0.08), y, z))
            k += 1
    ob = new_obj("SM_KF_LogPile", bm, ["KF_Wood", "KF_LogEnd"])
    piece("SM_KF_LogPile", ob)


# ------------------------------------------------------------------ the Kest house: kit walls composed into one mesh
def build_house():
    coll = bpy.data.collections.new("_house"); SC.collection.children.link(coll)
    parts = []

    def add(n, loc, yaw):
        c = kit("Village", n)
        for o in c.all_objects:
            if o.type != "MESH":
                continue
            d = o.copy(); d.data = o.data.copy()
            coll.objects.link(d)
            d.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ o.matrix_world
            parts.append(d)
    W, D = 6.0, 4.0
    hx, hy = W / 2, D / 2
    # front (faces -Y, the yard): window, door, window
    add("Wall_UnevenBrick_Window_Wide_Round", Vector((-2, -hy, 0)), 0)
    add("Wall_UnevenBrick_Door_Round", Vector((0, -hy, 0)), 0)
    add("Wall_UnevenBrick_Window_Thin_Round", Vector((2, -hy, 0)), 0)
    add("Window_Wide_Round1", Vector((-2, -hy, 0)), 0)
    add("Window_Thin_Round1", Vector((2, -hy, 0)), 0)
    add("WindowShutters_Wide_Round_Open", Vector((-2, -hy, 0)), 0)
    add("Door_2_Round", Vector((-0.53, -hy + 0.04, 0)), 0)
    # back
    for x in (-2, 0, 2):
        add("Wall_UnevenBrick_Straight" if x else "Wall_UnevenBrick_Window_Thin_Round", Vector((x, hy, 0)), 180)
    add("Window_Thin_Round1", Vector((0, hy, 0)), 180)
    # gable sides
    for sx in (-1, 1):
        for y in (-1, 1):
            add("Wall_UnevenBrick_Straight", Vector((sx * hx, y, 0)), -90 * sx * -1 if sx > 0 else -90)
        add("Roof_Front_Brick4", Vector((sx * hx, 0, 3.12)), 90 if sx > 0 else -90)
    # corners
    for sx in (-1, 1):
        for sy in (-1, 1):
            yaw = {(-1, -1): 0, (1, -1): 90, (1, 1): 180, (-1, 1): -90}[(sx, sy)]
            add("Corner_Exterior_Brick", Vector((sx * hx, sy * hy, 0)), yaw)
    add("Roof_RoundTiles_4x6", Vector((0, 0, 3.12)), 90)
    add("Prop_Chimney", Vector((2.0, 0.9, 4.2)), 0)
    # join
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    ob.name = "SM_KF_House"
    # merge the kit's duplicated material slots (MI_Plaster.001 -> MI_Plaster)
    me = ob.data
    names = [m.name.split(".")[0] for m in me.materials]
    uniq = list(dict.fromkeys(names))
    remap = [uniq.index(n) for n in names]
    idx = [p.material_index for p in me.polygons]
    keep = [bpy.data.materials.get(u) or me.materials[names.index(u)] for u in uniq]
    me.materials.clear()
    for m_ in keep:
        me.materials.append(m_)
    for p, i in zip(me.polygons, idx):
        p.material_index = remap[i]
    for uc in list(ob.users_collection):
        uc.objects.unlink(ob)
    LIB.objects.link(ob)
    piece("SM_KF_House", ob)


# ------------------------------------------------------------------ build everything
build_terrain(); build_hills(); build_smithy(); build_hearth(); build_bellows(); build_tub()
build_memorial(); build_milestone(); build_walls(); build_house()

# ---- placements
place_piece("SM_KF_Yard", (0, 0, 0))
place_piece("SM_KF_Terrain", (0, 0, 0))
place_piece("SM_KF_Hills", (0, 0, 0), extra={"shadow": False, "far": True})
place_piece("SM_KF_Smithy", (0, 0, 0))
place_piece("SM_KF_SodRoof", (0, 0, 0))
place_piece("SM_KF_Hearth", (HEARTH_C[0], HEARTH_C[1], 0))
place_piece("SM_KF_Coals", (HEARTH_C[0] + 0.05, HEARTH_C[1], 0.74), extra={"tag": "coals"})
HOUSE = (0.8, 9.6)
place_piece("SM_KF_House", (HOUSE[0], HOUSE[1], 0))
place_piece("SM_KF_Bellows", (HEARTH_C[0] + 0.55, HEARTH_C[1] + 1.55, 0.62), yaw=72)
ANVIL = (-4.6, 2.6)
place_kit("Props", "Anvil_Log", (ANVIL[0], ANVIL[1], 0), yaw=8)
place_piece("SM_KF_Ploughshare", (ANVIL[0] + 0.12, ANVIL[1] - 0.02, 1.075), yaw=20, extra={"tag": "hotiron"})
place_piece("SM_KF_QuenchTub", (ANVIL[0] + 1.25, ANVIL[1] - 0.95, 0))
place_kit("Props", "Workbench", (-4.3, 4.6, 0), yaw=180)
place_kit("Props", "Chain_Coil", (-2.7, 4.5, 0), yaw=40)
place_kit("Props", "Bucket_Metal", (-6.0, 1.1, 0), yaw=20)
place_kit("Props", "Whetstone", (-2.6, 1.3, 0), yaw=-70)
place_kit("Props", "Barrel", (-1.4, 4.7, 0), yaw=10)
place_kit("Props", "Barrel", (-1.3, 5.55, 0), yaw=70)
place_kit("Props", "Crate_Wooden", (-8.7, 4.9, 0), yaw=12)
place_piece("SM_KF_LogPile", (-8.8, 2.3, 0), yaw=90)
place_kit("Props", "Stool", (-3.2, 3.7, 0), yaw=30)
place_kit("Props", "Pickaxe_Bronze", (-2.2, 5.1, 0.02), yaw=80, tilt=(90, 0))
# house front: the shield "sign, not a shield" over the door, a lantern, a bench, barrels
place_kit("Props", "Shield_Wooden", (HOUSE[0], HOUSE[1] - 2.1, 2.78), yaw=0, scale=1.1)
place_kit("Props", "Bench", (HOUSE[0] - 2.0, HOUSE[1] - 2.65, 0), yaw=180)
place_kit("Props", "Bucket_Wooden_1", (HOUSE[0] + 1.3, HOUSE[1] - 2.6, 0), yaw=40)
place_kit("Props", "FarmCrate_Apple", (HOUSE[0] + 2.4, HOUSE[1] - 2.7, 0), yaw=-15)
place_kit("Village", "Prop_Vine2", (HOUSE[0] - 3.05, HOUSE[1] - 1.0, 2.3), yaw=-90)
# practice corner: dummy, weapon stand
place_kit("Props", "Dummy", (3.2, -2.4, 0), yaw=-30)
place_kit("Props", "WeaponStand", (5.2, -3.9, 0), yaw=-60)
place_kit("Props", "Sword_Bronze", (5.0, -3.7, 0.55), yaw=-60, tilt=(0, 70))
place_kit("Props", "Axe_Bronze", (5.45, -4.05, 0.55), yaw=-60, tilt=(0, 70))
# wagon by the east wall, sacks
place_kit("Village", "Prop_Wagon", (7.6, -0.8, 0), yaw=-12)
place_kit("Props", "Bag", (6.3, 1.6, 0), yaw=30)
place_kit("Props", "Pouch_Large", (6.7, 2.1, 0), yaw=-20)
# Halden's stone with heather at its foot
STONE = (6.7, 7.4)
place_piece("SM_KF_MemorialStone", (STONE[0], STONE[1], 0), yaw=-40)
place_kit("Nature", "Flower_4_Group", (STONE[0] + 0.2, STONE[1] - 0.35, 0), yaw=30, scale=0.35)
place_kit("Nature", "Clover_1", (STONE[0] - 0.4, STONE[1] - 0.1, 0), yaw=60, scale=0.5)

# dry-stone wall around the yard, gate gap at x 1..3 on the south side
def wall_run(p0, p1, gap=None):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    n = max(1, round(d.length / 4.0))
    yaw = math.degrees(math.atan2(d.y, d.x))
    for i in range(n):
        c = p0 + d * ((i + 0.5) / n)
        if gap and gap[0] < c.x < gap[1] and abs(c.y - p0.y) < 0.5:
            continue
        sx = d.length / n / 4.0
        place_piece(random.choice(("SM_KF_DryWall_A", "SM_KF_DryWall_B")), (c.x, c.y, height(c.x, c.y)), yaw=yaw + random.choice((0, 180)), scale=(sx * 1.02, 1, 1))


wall_run((-10, -7.4), (0.6, -7.4))
wall_run((3.4, -7.4), (10.0, -7.4))
wall_run((10.0, -7.4), (10.0, 6.6))
wall_run((10.0, 6.6), (6.0, 12.6))
wall_run((-10, -7.4), (-10, 8.4))
wall_run((-10, 8.4), (-2.6, 8.4))
place_piece("SM_KF_Gatepost", (0.55, -7.4, 0))
place_piece("SM_KF_Gatepost", (3.45, -7.4, 0))
place_kit("Village", "Prop_WoodenFence_Single", (1.1, -7.9, 0), yaw=-65)
place_piece("SM_KF_Milestone", (5.0, -9.6, height(5.0, -9.6)), yaw=-25)
place_kit("Village", "Prop_WoodenFence_Single", (-12.5, 9.5, height(-12.5, 9.5)), yaw=10)
place_kit("Village", "Prop_WoodenFence_Extension1", (-14.5, 9.8, height(-14.5, 9.8)), yaw=10)

# stepping stones from the gate to the house door
for i, t in enumerate([k / 9 for k in range(10)]):
    x = 2.0 + (HOUSE[0] - 2.0) * t + 0.25 * math.sin(i * 1.7)
    y = -6.6 + (HOUSE[1] - 2.6 + 6.6) * t
    place_kit("Nature", random.choice(("RockPath_Round_Small_1", "RockPath_Round_Small_2", "RockPath_Round_Small_3")),
              (x, y, -0.02), yaw=random.uniform(0, 360), scale=0.9)

# trees: a twisted tree beside the house, common trees outside the walls, pines up the slopes
place_kit("Nature", "TwistedTree_1", (12.5, 14.0, height(12.5, 14.0)), yaw=200, scale=0.6)
for (x, y, s, n) in ((-13.5, 2.0, 0.9, "CommonTree_2"), (-15.0, 12.0, 1.0, "CommonTree_1"), (13.5, -2.0, 0.85, "CommonTree_3"),
                     (14.0, 9.0, 1.0, "CommonTree_1"), (-12.0, -11.0, 0.8, "DeadTree_1"), (9.5, 16.0, 0.95, "CommonTree_2")):
    place_kit("Nature", n, (x, y, height(x, y) - 0.1), yaw=random.uniform(0, 360), scale=s)
pines = 0
tries = 0
while pines < 70 and tries < 3000:
    tries += 1
    a = random.uniform(0, 2 * math.pi)
    r = random.uniform(19, 52)
    x, y = r * math.cos(a), 8 + r * math.sin(a)
    if lane_dist(x, y) < 6 or (x > 6 and y < -6 and r < 30):
        continue
    if noise.noise(Vector((x * 0.05, y * 0.05, 3.0))) < -0.05:
        continue
    place_kit("Nature", random.choice(("Pine_1", "Pine_2", "Pine_3", "Pine_4", "Pine_5")), (x, y, height(x, y) - 0.15),
              yaw=random.uniform(0, 360), scale=random.uniform(0.9, 1.5))
    pines += 1

# grass: along wall bases, yard edges, around the stone, on the sod roof, and outside
def grass(x, y, z=None, s=0.32, kinds=("Grass_Common_Short", "Grass_Wispy_Short")):
    place_kit("Nature", random.choice(kinds), (x, y, height(x, y) if z is None else z), yaw=random.uniform(0, 360), scale=s * random.uniform(0.8, 1.25))


for _ in range(120):            # inside the wall foot
    side = random.choice(("s", "e", "w"))
    if side == "s":
        x, y = random.uniform(-9.4, 9.4), random.uniform(-7.0, -6.4)
        if 0.3 < x < 3.7:
            continue
    elif side == "e":
        x, y = random.uniform(9.1, 9.6), random.uniform(-7, 6)
    else:
        x, y = random.uniform(-9.6, -9.1), random.uniform(-7, 8)
    grass(x, y, s=0.28)
for _ in range(240):            # outside the walls
    a = random.uniform(0, 2 * math.pi); r = random.uniform(12, 26)
    x, y = r * math.cos(a), 3 + r * math.sin(a) * 0.9
    if lane_dist(x, y) < 1.8:
        continue
    grass(x, y, s=0.4, kinds=("Grass_Common_Short", "Grass_Common_Tall", "Grass_Wispy_Tall", "Grass_Wispy_Short"))
for _ in range(14):
    a = random.uniform(0, 2 * math.pi); r = random.uniform(0.3, 1.1)
    grass(STONE[0] + r * math.cos(a), STONE[1] + r * math.sin(a), s=0.22)
slope = (H_BACK - H_FRONT) / (SM[3] - SM[2])
for _ in range(90):             # sod roof turf
    x = random.uniform(SM[0] - 0.4, SM[1] + 0.4); y = random.uniform(SM[2] - 0.8, SM[3] + 0.7)
    z = H_FRONT + 0.38 + slope * (y - SM[2]) + 0.24
    grass(x, y, z=z, s=0.2, kinds=("Grass_Wispy_Short", "Grass_Common_Short", "Clover_1"))
for (x, y) in ((-1.2, -6.2), (8.8, -6.4), (9.2, 5.2), (-9.2, 6.0), (-6.0, -6.5), (5.6, 10.2)):
    place_kit("Nature", random.choice(("Bush_Common", "Fern_1", "Plant_7")), (x, y, height(x, y)), yaw=random.uniform(0, 360), scale=0.45)
for _ in range(26):             # pebbles and rocks scattered in the yard and lane
    x, y = random.uniform(-9, 9), random.uniform(-7, 7)
    if abs(x - ANVIL[0]) < 2 and abs(y - ANVIL[1]) < 2:
        continue
    place_kit("Nature", random.choice(("Pebble_Round_1", "Pebble_Round_2", "Pebble_Square_1", "Pebble_Square_2")), (x, y, 0), yaw=random.uniform(0, 360), scale=0.35)
for (x, y, s) in ((-11.0, -6.0, 0.8), (11.5, 3.0, 1.0), (-11.5, 9.5, 0.9), (7.0, -12.0, 0.9), (-6.0, -12.5, 1.2)):
    place_kit("Nature", random.choice(("Rock_Medium_1", "Rock_Medium_2", "Rock_Medium_3")), (x, y, height(x, y) - 0.2), yaw=random.uniform(0, 360), scale=s)

# markers for Unreal (lights, Teren, cameras)
MARKERS = {
    "anvil": ue_loc((ANVIL[0], ANVIL[1], 0)), "hearth_fire": ue_loc((HEARTH_C[0] + 0.05, HEARTH_C[1], 1.0)),
    "teren_anvil": ue_loc((ANVIL[0] + 0.05, ANVIL[1] - 0.85, 0)), "dummy": ue_loc((3.2, -2.4, 0)),
    "house_door": ue_loc((HOUSE[0], HOUSE[1] - 2.3, 0)), "stone": ue_loc((STONE[0], STONE[1], 0)), "gate": ue_loc((2.0, -7.4, 0)),
    "milestone": ue_loc((5.0, -9.6, height(5.0, -9.6))), "smithy_lamp": ue_loc((-4.6, 2.6, 2.4)),
}

# ------------------------------------------------------------------ export
if EXPORT:
    os.makedirs(OUT, exist_ok=True)
    for name, ob in PIECES.items():
        if name not in ("SM_KF_Hills", "SM_KF_Terrain"):
            lightmap_uv(ob)
        else:
            ob.data.uv_layers.new(name="Lightmap") if "Lightmap" not in ob.data.uv_layers else None
        tmp = bpy.data.collections.new("_exp"); SC.collection.children.link(tmp)
        ob.name = name + "_src"
        ob.data.name = name
        d = bpy.data.objects.new(name, ob.data); tmp.objects.link(d)
        for o in bpy.context.selected_objects:
            o.select_set(False)
        d.select_set(True); bpy.context.view_layer.objects.active = d
        bpy.ops.export_scene.gltf(filepath=f"{OUT}/{name}.glb", export_format="GLB", use_selection=True,
                                  export_image_format="NONE", export_texcoords=True, export_normals=True,
                                  export_apply=False, export_yup=True)
        bpy.data.objects.remove(d); bpy.data.collections.remove(tmp)
    with open(f"{OUT}/layout.json", "w") as f:
        json.dump({"markers": MARKERS, "items": LAYOUT, "note": "made by Tools/Blender/kf_build.py; Unreal units (cm), UE axes"}, f, indent=0)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=ROOT + "/Saved/KestForge_Layout.blend")  # 120 MB, rebuilt by this script, not committed

# ------------------------------------------------------------------ preview renders (Eevee, dawn sun from the north-east)
if RENDER:
    w = bpy.data.worlds.new("w"); SC.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.42, 0.48, 0.6, 1); bg.inputs[1].default_value = 0.9
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); WORLD.objects.link(sun)
    sun.data.energy = 4.0; sun.data.color = (1.0, 0.78, 0.55); sun.data.angle = math.radians(1.5)
    sun.rotation_euler = (math.radians(78), 0, math.radians(215))
    fire = bpy.data.objects.new("fire", bpy.data.lights.new("fire", "POINT")); WORLD.objects.link(fire)
    fire.data.energy = 600; fire.data.color = (1.0, 0.45, 0.15); fire.location = (HEARTH_C[0] + 0.3, HEARTH_C[1], 1.2)
    SC.render.engine = "BLENDER_EEVEE"
    SC.render.resolution_x = 1600; SC.render.resolution_y = 900
    shots = {
        "hero": ((7.5, -9.0, 2.2), (-3.5, 3.0, 1.2), 28),
        "smithy": ((-1.0, -2.6, 1.7), (-5.6, 3.2, 1.3), 24),
        "house": ((-2.0, -4.5, 1.8), (2.0, 9.0, 2.2), 30),
        "wide": ((18, -22, 9), (0, 2, 1), 35),
        "top": ((0, 2, 60), (0, 2.01, 0), 50),
        "stone": ((5.4, 5.9, 1.0), (6.7, 7.4, 0.75), 50),
        "milestone": ((4.1, -11.2, 0.4), (5.0, -9.6, 0.2), 50),
    }
    for nm, (loc, tgt, fl) in shots.items():
        cam = bpy.data.objects.new("cam_" + nm, bpy.data.cameras.new("cam_" + nm)); WORLD.objects.link(cam)
        cam.location = loc; cam.data.lens = fl; cam.data.clip_end = 2000
        d = Vector(tgt) - Vector(loc)
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        SC.camera = cam
        SC.render.filepath = f"{PREV}/layout_{nm}.png"
        bpy.ops.render.render(write_still=True)
print("KF_BUILD_DONE", len(PIECES), "pieces,", len(LAYOUT), "placements")
