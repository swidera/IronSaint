"""Varrum: refit Teren's v4 gear (tunic, belt, bracers, shoulder guard, boots: one atlas mesh) onto the MetaHuman Teren body.
Inputs : Art/Characters/SK_Teren_v4.blend (MPFB game_engine rig + Teren_Body + Teren_Gear)
         Art/Export/Characters/Teren/MH/SKM_Teren_MH_Body.fbx (exported from UE by Tools/Editor/mh_teren_post.py)
Output : Art/Export/Characters/Teren/MH/SK_Teren_MH_Gear.fbx (gear skinned to the MetaHuman body skeleton, main bones only)
         Art/Characters/SK_Teren_MH_Gear.blend, previews Art/Export/Characters/Teren/MH/gear_fit_front.png / _side.png
Method : 1. pose the MPFB rig so its limbs point like the MetaHuman A-pose (scaled to the same height), deform body + gear;
         2. move every gear vertex along the MetaHuman body normal so it keeps its original offset from the MPFB body
            (at least CLEAR cm outside), smooth the correction, push out anything still inside;
         3. transfer skin weights from the MetaHuman body (twist/corrective bones folded into their parents).
Usage  : run_blender.ps1 mh_fit_gear.py"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = r"C:\Users\alext\IronSaint"
SRC = ROOT + r"\Art\Characters\SK_Teren_v4.blend"
MHFBX = ROOT + r"\Art\Export\Characters\Teren\MH\SKM_Teren_MH_Body.fbx"
OUT = ROOT + r"\Art\Export\Characters\Teren\MH\SK_Teren_MH_Gear.fbx"
BLEND = ROOT + r"\Art\Characters\SK_Teren_MH_Gear.blend"
PREV = ROOT + r"\Art\Export\Characters\Teren\MH\gear_fit"
CLEAR = float(os.environ.get("GEAR_CLEAR", "0.6"))     # cm minimum gap between gear and the MetaHuman skin
SMOOTH = int(os.environ.get("GEAR_SMOOTH", "12"))


def say(*a):
    print("FIT", *a); sys.stdout.flush()


bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
mp_arm = bpy.data.objects["Armature"]
mp_body = bpy.data.objects["Teren_Body"]
gear = bpy.data.objects["Teren_Gear"]
for o in list(bpy.data.objects):
    if o not in (mp_arm, mp_body, gear):
        bpy.data.objects.remove(o)

# ---------------------------------------------------------------- import the MetaHuman body
before = set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=MHFBX, use_anim=False, ignore_leaf_bones=False, automatic_bone_orientation=False)
new = [o for o in bpy.data.objects if o not in before]
mh_arm = [o for o in new if o.type == "ARMATURE"][0]
mh_body = [o for o in new if o.type == "MESH"][0]
for o in new:
    if o not in (mh_arm, mh_body):
        bpy.data.objects.remove(o)
bpy.context.view_layer.update()


def wbox(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))), Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))


lo, hi = wbox(mh_body)
say("MH body bbox", tuple(lo), tuple(hi))
h = hi.z - lo.z
if h < 10:  # imported in metres: bring to the scene's cm convention
    s = 100.0
    mh_arm.scale *= s
    bpy.context.view_layer.update()
    lo, hi = wbox(mh_body)
    say("rescaled MH x100 ->", tuple(lo), tuple(hi))


def bhead(arm, name):
    return arm.matrix_world @ arm.pose.bones[name].head


# facing: MetaHuman toes vs MPFB toes
fw_mh = (bhead(mh_arm, "ball_l") - bhead(mh_arm, "foot_l")); fw_mh.z = 0
fw_mp = (bhead(mp_arm, "ball_l") - bhead(mp_arm, "foot_l")); fw_mp.z = 0
ang = math.atan2(fw_mp.y, fw_mp.x) - math.atan2(fw_mh.y, fw_mh.x)
if abs(ang) > 0.2:
    mh_arm.rotation_euler.z += ang
    bpy.context.view_layer.update()
    say(f"rotated MH by {math.degrees(ang):.1f} deg to face like MPFB")

# scale + place the MPFB rig to the MetaHuman height (head bone height above the feet)
mh_hh = bhead(mh_arm, "head").z - min(bhead(mh_arm, "ball_l").z, bhead(mh_arm, "ball_r").z)
mp_hh = bhead(mp_arm, "head").z - min(bhead(mp_arm, "ball_l").z, bhead(mp_arm, "ball_r").z)
k = mh_hh / mp_hh
mp_arm.scale *= k
bpy.context.view_layer.update()
d = bhead(mh_arm, "pelvis") - bhead(mp_arm, "pelvis")
mp_arm.location += Vector((d.x, d.y, d.z))
bpy.context.view_layer.update()
say(f"MPFB scaled {k:.3f}, moved {tuple(round(c, 2) for c in d)}")

# ---------------------------------------------------------------- pose MPFB limbs to the MetaHuman directions
CHAINS = [("spine_01", "neck_01", "neck_01"), ("neck_01", "head", "head"),
          ("clavicle_l", "upperarm_l", "upperarm_l"), ("upperarm_l", "lowerarm_l", "lowerarm_l"), ("lowerarm_l", "hand_l", "hand_l"),
          ("hand_l", "middle_01_l", "middle_01_l"),
          ("clavicle_r", "upperarm_r", "upperarm_r"), ("upperarm_r", "lowerarm_r", "lowerarm_r"), ("lowerarm_r", "hand_r", "hand_r"),
          ("hand_r", "middle_01_r", "middle_01_r"),
          ("thigh_l", "calf_l", "calf_l"), ("calf_l", "foot_l", "foot_l"), ("foot_l", "ball_l", "ball_l"),
          ("thigh_r", "calf_r", "calf_r"), ("calf_r", "foot_r", "foot_r"), ("foot_r", "ball_r", "ball_r")]
bpy.context.view_layer.objects.active = mp_arm
bpy.ops.object.mode_set(mode="POSE")
for bone, mp_child, mh_child in CHAINS:
    if bone not in mp_arm.pose.bones or bone not in mh_arm.pose.bones:
        say("skip", bone); continue
    cur = (bhead(mp_arm, mp_child) - bhead(mp_arm, bone)).normalized()
    tgt = (bhead(mh_arm, mh_child) - bhead(mh_arm, bone)).normalized()
    if bone == "spine_01":  # MPFB spine is 3 bones, MetaHuman 5: align the whole column
        pass
    rot = cur.rotation_difference(tgt)            # world-space delta
    pb = mp_arm.pose.bones[bone]
    M = mp_arm.matrix_world @ pb.matrix           # bone world matrix
    loc = M.to_translation()
    newM = Matrix.Translation(loc) @ rot.to_matrix().to_4x4() @ Matrix.Translation(-loc) @ M
    pb.matrix = mp_arm.matrix_world.inverted() @ newM
    bpy.context.view_layer.update()
    say(f"posed {bone}: {math.degrees(cur.angle(tgt)):.1f} deg")
bpy.ops.object.mode_set(mode="OBJECT")


def baked(o, name):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    me.transform(o.matrix_world)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    return ob


bodyP = baked(mp_body, "MPFB_Posed")
gearP = baked(gear, "Gear_Fit")
mhB = baked(mh_body, "MH_Rest")
for m in gear.data.materials:
    gearP.data.materials.append(m) if m and m.name not in [x.name for x in gearP.data.materials if x] else None


def bvh(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.normal_update()
    t = BVHTree.FromBMesh(bm)
    return t, bm


t_mp, bm_mp = bvh(bodyP)
t_mh, bm_mh = bvh(mhB)
me = gearP.data
n = len(me.vertices)
delta = [Vector()] * n
for i, v in enumerate(me.vertices):
    g = v.co.copy()
    p0, n0, _, _ = t_mp.find_nearest(g)
    p1, n1, _, _ = t_mh.find_nearest(g)
    if p0 is None or p1 is None:
        continue
    d0 = (g - p0).dot(n0)               # offset from the MPFB body (negative = inside)
    d1 = (g - p1).dot(n1)               # offset from the MetaHuman body
    want = max(d0, CLEAR)
    delta[i] = n1 * (want - d1)

# smooth the correction field along the gear topology (keeps folds and rigid pieces coherent)
nbr = [[] for _ in range(n)]
for e in me.edges:
    a, b = e.vertices
    nbr[a].append(b); nbr[b].append(a)
for _ in range(SMOOTH):
    delta = [(delta[i] * 0.5 + sum((delta[j] for j in nbr[i]), Vector()) * (0.5 / len(nbr[i]))) if nbr[i] else delta[i] for i in range(n)]
for i, v in enumerate(me.vertices):
    v.co += delta[i]
# push-out pass: nothing inside the MetaHuman skin
pushed = 0
for it in range(3):
    for v in me.vertices:
        p1, n1, _, _ = t_mh.find_nearest(v.co)
        if p1 is None:
            continue
        d1 = (v.co - p1).dot(n1)
        if d1 < CLEAR * 0.75:
            v.co += n1 * (CLEAR - d1); pushed += 1
me.update()
say(f"gear verts {n}, pushed out {pushed}")

# ---------------------------------------------------------------- weights from the MetaHuman body
gearP.vertex_groups.clear()
gearP.parent = None
mod = gearP.modifiers.new("dt", "DATA_TRANSFER")
mod.object = mhB
mhB.vertex_groups.clear()
for vg in mh_body.vertex_groups:
    mhB.vertex_groups.new(name=vg.name)
for i, v in enumerate(mh_body.data.vertices):
    for g in v.groups:
        mhB.vertex_groups[g.group].add([i], g.weight, "REPLACE")
mod.use_vert_data = True
mod.data_types_verts = {"VGROUP_WEIGHTS"}
mod.vert_mapping = "POLYINTERP_NEAREST"
mod.layers_vgroup_select_src = "ALL"
mod.layers_vgroup_select_dst = "NAME"
bpy.context.view_layer.objects.active = gearP
bpy.ops.object.datalayout_transfer(modifier="dt")
bpy.ops.object.modifier_apply(modifier="dt")


def parent_bone(name):
    """fold helper bones (twist, corrective, metacarpal slides) into their main parent"""
    b = mh_arm.data.bones.get(name)
    while b and any(t in b.name for t in ("twist", "corrective", "slide", "_correct")):
        b = b.parent
    return b.name if b else None


fold = {}
for vg in list(gearP.vertex_groups):
    tgt = parent_bone(vg.name)
    if tgt and tgt != vg.name:
        fold[vg.name] = tgt
for v in me.vertices:
    acc = {}
    for g in v.groups:
        nm = gearP.vertex_groups[g.group].name
        nm = fold.get(nm, nm)
        acc[nm] = acc.get(nm, 0.0) + g.weight
    top = sorted(acc.items(), key=lambda x: -x[1])[:4]
    s = sum(w for _, w in top) or 1.0
    for g in list(v.groups):
        gearP.vertex_groups[g.group].remove([v.index])
    for nm, w in top:
        vg = gearP.vertex_groups.get(nm) or gearP.vertex_groups.new(name=nm)
        vg.add([v.index], w / s, "REPLACE")
for vg in list(gearP.vertex_groups):
    if vg.name in fold:
        gearP.vertex_groups.remove(vg)
say(f"weights: {len(gearP.vertex_groups)} groups, folded {len(fold)} helper bones")

# ---------------------------------------------------------------- previews (workbench)
for o in (mp_body, gear, bodyP):
    o.hide_render = True; o.hide_set(True)
mh_body.hide_render = True
mhB.hide_render = False
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "MATERIAL"
sc.render.resolution_x, sc.render.resolution_y = 900, 1400
lo, hi = wbox(mhB)
c = (lo + hi) / 2
cam_data = bpy.data.cameras.new("cam"); cam_data.type = "ORTHO"; cam_data.ortho_scale = (hi.z - lo.z) * 1.05
cam = bpy.data.objects.new("cam", cam_data); sc.collection.objects.link(cam); sc.camera = cam
mat_skin = bpy.data.materials.new("prev_skin"); mat_skin.diffuse_color = (0.75, 0.55, 0.42, 1)
mhB.data.materials.clear(); mhB.data.materials.append(mat_skin)
for tag, dirv in (("front", Vector((0, -1, 0))), ("side", Vector((1, 0, 0))), ("back", Vector((0, 1, 0)))):
    cam.location = c + dirv * 400
    cam.rotation_euler = (-dirv).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"{PREV}_{tag}.png"
    bpy.ops.render.render(write_still=True)
say("previews written")

# ---------------------------------------------------------------- export: gear on the MetaHuman skeleton
mhB.hide_render = True
# Blender turned the UE "root" joint into the armature object (parented to a 0.01 empty). Bake that transform into the
# armature and export the object itself as the FBX root joint named "root", so UE merges onto metahuman_base_skel.
mw = mh_arm.matrix_world.copy()
mh_arm.parent = None
mh_arm.matrix_world = mw
bpy.ops.object.select_all(action="DESELECT")
mh_arm.hide_set(False); mh_arm.select_set(True)
bpy.context.view_layer.objects.active = mh_arm
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
gearP.name = "SK_Teren_MH_Gear"
gearP.parent = mh_arm
gearP.matrix_parent_inverse = mh_arm.matrix_world.inverted()
am = gearP.modifiers.new("Armature", "ARMATURE"); am.object = mh_arm
mh_arm.name = "root"
say("export root bones", [b.name for b in mh_arm.data.bones if not b.parent], "arm matrix identity:", mh_arm.matrix_world == Matrix.Identity(4))
bpy.ops.object.select_all(action="DESELECT")
mh_arm.select_set(True); gearP.select_set(True)
bpy.context.view_layer.objects.active = mh_arm
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False,
                         use_armature_deform_only=False, primary_bone_axis="Y", secondary_bone_axis="X",
                         armature_nodetype="ROOT", bake_anim=False, mesh_smooth_type="FACE", use_mesh_modifiers=False,
                         apply_unit_scale=True, global_scale=1.0)
say("exported", OUT)
