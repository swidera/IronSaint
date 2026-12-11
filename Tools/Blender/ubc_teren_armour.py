# Teren's tunic-and-gladiator armour, cut from the base body so every piece is already skinned.
# Run via ubc_teren_build.py (exec'd there; uses its names: arm, body, BVH, U, np, save_np, ...).
import bpy, bmesh, math, os, sys
from mathutils import Vector

GI = {g.name: g.index for g in body.vertex_groups}


def bone_head(n):
    return arm.matrix_world @ arm.data.bones[n].head_local


PELV = bone_head("pelvis"); NECK = bone_head("neck_01")
THIGH_L = bone_head("thigh_l"); CALF_L = bone_head("calf_l"); FOOT_L = bone_head("foot_l")
UA_L = bone_head("upperarm_l"); LA_L = bone_head("lowerarm_l"); HAND_L = bone_head("hand_l")
CLAV_L = bone_head("clavicle_l"); BALL_L = bone_head("ball_l")
print("BONES pelvis", PELV, "neck", NECK, "thigh", THIGH_L, "calf", CALF_L, "foot", FOOT_L,
      "ua", UA_L, "la", LA_L, "hand", HAND_L)
WAIST = PELV.z + 0.10          # belt line, a hand above the hip joint


def wsum(v, names):
    s = 0.0
    for g in v.groups:
        n = body.vertex_groups[g.group].name
        if n in names:
            s += g.weight
    return s


def cut(name, face_ok, offset, thick, mat):
    """Copy the body, keep faces where face_ok(center, verts) is True, push out along normals, solidify."""
    o = body.copy(); o.data = body.data.copy(); o.name = name; o.data.name = name
    bpy.context.scene.collection.objects.link(o)
    o.parent = arm
    me = o.data
    mw = o.matrix_world
    keep = set()
    for p in me.polygons:
        vs = [me.vertices[i] for i in p.vertices]
        c = mw @ p.center
        if face_ok(c, vs, p):
            keep.add(p.index)
    bm = bmesh.new(); bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    # straighten the saw-tooth edge left by whole-face selection: smooth along the boundary, re-snap to skin
    bnd = [v for v in bm.verts if any(e.is_boundary for e in v.link_edges)]
    for _ in range(14):
        new = {}
        for v in bnd:
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2:
                new[v] = v.co * 0.4 + (nb[0].co + nb[1].co) * 0.3
        for v, co in new.items():
            v.co = co
        for v in bnd:
            loc = BVH.find_nearest(mw @ v.co)[0]
            if loc is not None:
                v.co = mw.inverted() @ loc
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * offset
    bm.to_mesh(me); bm.free()
    me.materials.clear(); me.materials.append(mat)
    if thick:
        s = o.modifiers.new("Solid", "SOLIDIFY"); s.thickness = thick; s.offset = 1.0; s.use_rim = True
        bpy.context.view_layer.objects.active = o
        # solidify first, armature last
        while o.modifiers[0].name != "Solid":
            bpy.ops.object.modifier_move_up(modifier="Solid")
    for m in o.modifiers:
        if m.type == "ARMATURE":
            m.object = arm
    return o


def tex_material(name, base, rough, mottle=0.18, metal=0.0, size=512, seed=1, streak=False):
    rng = np.random.default_rng(seed)
    n = rng.random((size, size))
    for k in (1, 2, 4):
        n = (n + np.roll(n, k, 0) + np.roll(n, k, 1) + np.roll(np.roll(n, k, 0), k, 1)) / 4.0
    n = (n - n.min()) / (n.max() - n.min())
    if streak:
        n = 0.6 * n + 0.4 * np.tile(np.random.default_rng(seed + 5).random((1, size)), (size, 1))
    col = np.array(base)[None, None, :] * (1.0 - mottle + 2 * mottle * n[..., None])
    img = save_np(np.clip(col, 0, 1), "T_" + name[3:])
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img
    nt.links.new(t.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    return m


LEATHER = tex_material("MI_Teren_Leather", (0.20, 0.095, 0.045), 0.72, seed=11)
LEATHER_DK = tex_material("MI_Teren_LeatherDark", (0.075, 0.04, 0.022), 0.6, seed=12)
TUNIC = tex_material("MI_Teren_Tunic", (0.33, 0.045, 0.035), 0.85, mottle=0.12, seed=13, streak=True)
BRONZE = tex_material("MI_Teren_Bronze", (0.42, 0.27, 0.13), 0.5, mottle=0.1, metal=1.0, seed=14)

torso = {"pelvis", "spine_01", "spine_02", "spine_03"}
armL = {"clavicle_l", "upperarm_l"}; armR = {"clavicle_r", "upperarm_r"}
neckhead = {"neck_01", "Head"}
legs = {"thigh_l", "thigh_r"}

# tunic: a red layer over hips and upper thighs, and short sleeves
cut("Teren_Tunic",
    lambda c, vs, p: all(wsum(v, torso | legs) > 0.6 for v in vs) and THIGH_L.z - 0.22 < c.z < WAIST + 0.06,
    0.006, 0.0, TUNIC)
cut("Teren_Sleeves",
    lambda c, vs, p: all(wsum(v, armL | armR | {"spine_03"}) > 0.5 for v in vs) and
    abs(c.x) < UA_L.x + 0.13 and abs(c.x) > CLAV_L.x + 0.06 and c.z > UA_L.z - 0.2,
    0.005, 0.0, TUNIC)
# leather cuirass over the chest and back
cuir = cut("Teren_Cuirass",
           lambda c, vs, p: all(wsum(v, torso | armL | armR) > 0.55 and wsum(v, neckhead) < 0.25 for v in vs) and
           WAIST < c.z < NECK.z - 0.05 and abs(c.x) < UA_L.x + 0.02,
           0.014, 0.006, LEATHER)
# belt
cut("Teren_Belt",
    lambda c, vs, p: all(wsum(v, torso) > 0.6 for v in vs) and WAIST - 0.06 < c.z < WAIST + 0.015,
    0.022, 0.008, LEATHER_DK)
# shoulder guard: three overlapping lames on the left shoulder
for i, (off, lo) in enumerate(((0.030, 0.00), (0.040, 0.045), (0.050, 0.09))):
    cut(f"Teren_Pauldron_{i}",
        lambda c, vs, p, lo=lo: c.x > CLAV_L.x + 0.03 + lo and c.x < UA_L.x + 0.11 + lo * 0.6 and
        c.z > UA_L.z - 0.015 and all(wsum(v, armL | {"spine_03"}) > 0.4 for v in vs),
        off, 0.006, BRONZE if i == 0 else LEATHER)
# bracers on both forearms
cut("Teren_Bracers",
    lambda c, vs, p: all(wsum(v, {"lowerarm_l", "lowerarm_r", "hand_l", "hand_r"}) > 0.7 for v in vs) and
    abs(c.x) > (LA_L.x + HAND_L.x) * 0.5 - 0.04 and abs(c.x) < HAND_L.x - 0.02,
    0.008, 0.004, LEATHER_DK)
# boots / sandal wraps from mid-shin down
cut("Teren_Boots",
    lambda c, vs, p: all(wsum(v, {"calf_l", "calf_r", "foot_l", "foot_r", "ball_l", "ball_r"}) > 0.7 for v in vs) and
    c.y > BALL_L.y + 0.015 and
    c.z < CALF_L.z - 0.14,
    0.007, 0.004, LEATHER_DK)

# pteruges: leather strips hanging from the belt over the tunic
bm = bmesh.new()
N = 20
z0, z1 = WAIST - 0.04, THIGH_L.z - 0.31
cen = Vector((0, PELV.y, 0))
rows = 5
for k in range(N):
    a = (k + 0.5) / N * 2 * math.pi
    d = Vector((math.sin(a), -math.cos(a), 0))
    side = Vector((math.cos(a), math.sin(a), 0))
    prev = None
    for r in range(rows + 1):
        t = r / rows
        z = z0 + (z1 - z0) * t
        o = Vector((cen.x, cen.y, z))
        hit = BVH.ray_cast(o + d * 0.6, -d)      # from outside inward: first hit is the outer skin
        rad = (hit[0] - o).length if hit[0] else 0.16
        rad += 0.028 + 0.03 * t            # flare a little outward toward the hem
        p = o + d * rad
        w = 0.064 * (1.0 - 0.12 * t)
        a1 = bm.verts.new(p - side * w * 0.5); a2 = bm.verts.new(p + side * w * 0.5)
        if prev:
            bm.faces.new((prev[0], prev[1], a2, a1))
        prev = (a1, a2)
me = bpy.data.meshes.new("Teren_Pteruges"); bm.to_mesh(me); bm.free()
pt = bpy.data.objects.new("Teren_Pteruges", me); bpy.context.scene.collection.objects.link(pt)
pt.parent = arm
me.materials.append(LEATHER)
me.uv_layers.new(name="UVMap")
for poly in me.polygons:
    for li in poly.loop_indices:
        co = me.vertices[me.loops[li].vertex_index].co
        me.uv_layers[0].data[li].uv = (math.atan2(co.x, -co.y) / (2 * math.pi) * 3.0, co.z * 3.0)
# weights: copy from the nearest body skin, then blend the top of each strip to the pelvis
for g in body.vertex_groups:
    pt.vertex_groups.new(name=g.name)
dt = pt.modifiers.new("DT", "DATA_TRANSFER"); dt.object = body
dt.use_vert_data = True; dt.data_types_verts = {"VGROUP_WEIGHTS"}
dt.vert_mapping = "POLYINTERP_NEAREST"
bpy.context.view_layer.objects.active = pt
bpy.ops.object.datalayer_transfer(modifier="DT") if False else None
bpy.ops.object.modifier_apply(modifier="DT")
pel = pt.vertex_groups["pelvis"]
for v in me.vertices:
    t = min(max((z0 - v.co.z) / (z0 - z1), 0.0), 1.0)
    keep = 0.15 + 0.6 * t                 # how much the strip follows the thigh
    tot = 0.0
    for g in list(v.groups):
        g.weight *= keep
        tot += g.weight
    pel.add([v.index], 1.0 - tot, "ADD")
s = pt.modifiers.new("Solid", "SOLIDIFY"); s.thickness = 0.005; s.offset = 1.0
am = pt.modifiers.new("Armature", "ARMATURE"); am.object = arm

# ---------- gladius in the right hand, skinned fully to hand_r ----------
HAND_R = bone_head("hand_r")
GRIP = Vector((HAND_R.x - 0.085, HAND_R.y - 0.0, HAND_R.z - 0.03))
bm = bmesh.new()
def box(c, size, mat_i):
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r["verts"]:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) + c
    for f in {f for v in r["verts"] for f in v.link_faces}:
        f.material_index = mat_i
box(GRIP, (0.028, 0.11, 0.028), 0)                                  # grip (leather)
box(GRIP + Vector((0, -0.065, 0)), (0.03, 0.022, 0.085), 1)          # guard (bronze)
box(GRIP + Vector((0, 0.065, 0)), (0.04, 0.03, 0.04), 1)             # pommel
r = bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.034, radius2=0.006, depth=0.48)
for v in r["verts"]:
    v.co = Vector((v.co.x * 0.25, -v.co.z, v.co.y)) + GRIP + Vector((0, -0.076 - 0.24, 0))
for f in {f for v in r["verts"] for f in v.link_faces}:
    f.material_index = 2
STEEL = tex_material("MI_Teren_Steel", (0.62, 0.62, 0.6), 0.3, mottle=0.05, metal=1.0, seed=15)
me = bpy.data.meshes.new("Teren_Gladius"); bm.to_mesh(me); bm.free()
for m in (LEATHER_DK, BRONZE, STEEL):
    me.materials.append(m)
me.uv_layers.new(name="UVMap")
gl = bpy.data.objects.new("Teren_Gladius", me); bpy.context.scene.collection.objects.link(gl)
gl.parent = arm
vg = gl.vertex_groups.new(name="hand_r"); vg.add(list(range(len(me.vertices))), 1.0, "REPLACE")
am = gl.modifiers.new("Armature", "ARMATURE"); am.object = arm

# ---------- save, render, export ----------
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(U.OUT, "Teren_UBC.blend"))
HZ = HC.z
for nm, az, tgt, dist, res in (("full_front", 0, 0.95, 3.6, (900, 1350)), ("full_34", 35, 0.95, 3.6, (900, 1350)),
                                ("full_back", 180, 0.95, 3.6, (900, 1350)), ("face_34", 25, HZ + 0.07, 0.85, (900, 1350))):
    U.studio(target=(0, 0, tgt), dist=dist, lens=60 if "face" in nm else 50, res=res, az=math.radians(az))
    U.render(os.path.join(U.OUT, "_preview", f"{nm}.png"))

# glTF for Unreal (the pack's readme: glTF, not FBX, to keep the scale right).
# One skinned mesh: apply the shell modifiers, then join every piece into the body.
parts = [o for o in bpy.data.objects if o.type == "MESH" and o.parent == arm]
for o in parts:
    bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers):
        if m.type != "ARMATURE":
            bpy.ops.object.modifier_apply(modifier=m.name)
bpy.ops.object.select_all(action="DESELECT")
for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
body.name = "SKM_Teren_UBC"; body.data.name = "SKM_Teren_UBC"
arm.name = "Teren_UBC"
for o in bpy.data.objects:
    o.select_set(o == arm or o.parent == arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(filepath=os.path.join(U.OUT, "Teren_UBC.glb"), export_format="GLB",
                          use_selection=True, export_apply=True, export_animations=False,
                          export_skins=True, export_yup=True)
print("EXPORTED")
