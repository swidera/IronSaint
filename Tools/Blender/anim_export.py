"""W10 pipeline proof: takes the skinned Teren from Art/Characters/Teren.blend
(SK_Varrum_Base skeleton + IK control rig), authors A_Varrum_Idle_Sword and
A_Varrum_Walk_Fwd_Sword, saves Art/Characters/SK_Varrum_Base.blend and exports:
  Art/Export/SK_Varrum_Base.fbx            skinned mesh + skeleton (no anim)
  Art/Export/A_Varrum_Idle_Sword.fbx       skeleton-only anim, 0-75 @30fps
  Art/Export/A_Varrum_Walk_Fwd_Sword.fbx   skeleton-only anim, 0-32 @30fps (in place)
Usage: blender -b --factory-startup --python anim_export.py"""
import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vr_common as V

EXP = V.ART + r"\Export"
PREV = EXP + r"\Preview"
os.makedirs(PREV, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=V.ART + r"\Characters\Teren.blend")
sc = bpy.context.scene
sc.render.fps = 30
arm = bpy.data.objects['Armature']
pb = arm.pose.bones
CT = V.CTRL_PREFIX
J = V.joints()

# sockets must survive "deform bones only" export
for nm in ('weapon_r', 'shield_l'):
    arm.data.bones[nm].use_deform = True

def reset_pose():
    for b in pb:
        b.location = (0, 0, 0)
        b.rotation_quaternion = (1, 0, 0, 0)
        b.scale = (1, 1, 1)

def new_action(name):
    reset_pose()
    if arm.animation_data:
        arm.animation_data.action = None
    return name

def finish_action(name):
    act = arm.animation_data.action
    act.name = name
    act.use_fake_user = True
    return act

def key_all(f):
    # key every control we touch each frame (baked-style keys, loop-safe)
    pass

def sword_q(tdir):
    tdir = Vector(tdir).normalized()
    ddir = (Vector((0, 0, -1)) - tdir * Vector((0, 0, -1)).dot(tdir)).normalized()
    return V.q_from_pairs(Vector((0, -1, 0)), tdir, J['_dir_r'], ddir)

Q_OFF = V.q_from_pairs(J['_dir_l'], Vector((-0.1, -0.75, -0.65)), Vector((0, -1, 0)), Vector((-0.6, -0.3, 0.7)))

# ---------------------------------------------------------------- idle
IDLE_N = 75
new_action('A_Varrum_Idle_Sword')
for f in range(IDLE_N + 1):
    ph = 2 * math.pi * f / IDLE_N
    s, s2 = math.sin(ph), math.sin(ph + 0.9)
    V.set_world_loc(pb['pelvis'], (0.8 * s, 1.5, -5.5 + 0.5 * math.sin(2 * ph)), f)
    V.set_world_rot(pb['pelvis'], V.qrot((0, 0, 1), 14 + 1.0 * s), f)
    V.set_world_rot(pb['spine_02'], V.qrot((1, 0, 0), 4 + 1.2 * s2) @ V.qrot((0, 0, 1), -6), f)
    V.set_world_rot(pb['spine_03'], V.qrot((1, 0, 0), 3 + 1.6 * s2) @ V.qrot((0, 0, 1), -6 - 0.8 * s), f)
    V.set_world_rot(pb['head'], V.qrot((1, 0, 0), 5 - 1.2 * s2) @ V.qrot((0, 0, 1), -6 + 1.5 * math.sin(ph + 2)), f)
    V.set_world_loc(pb[CT + 'foot_l'], (3, -15, 0), f)
    V.set_world_rot(pb[CT + 'foot_l'], V.qrot((0, 0, 1), 10), f)
    V.set_world_loc(pb[CT + 'foot_r'], (-5, 15, 0), f)
    V.set_world_rot(pb[CT + 'foot_r'], V.qrot((0, 0, 1), -35), f)
    V.set_world_loc(pb[CT + 'knee_l'], (10, 0, 0), f)
    V.set_world_loc(pb[CT + 'knee_r'], (-25, 10, 0), f)
    V.pose_hand(arm, 'r', (-31 + 0.6 * s, -13, 99 + 0.9 * s2), sword_q((-0.25, -0.86, 0.45 + 0.03 * s2)), f)
    V.set_world_loc(pb[CT + 'elbow_r'], (-35, 20, -5), f)
    V.pose_hand(arm, 'l', (24 + 0.6 * s, -12, 106 + 1.1 * s2), Q_OFF, f)
    V.set_world_loc(pb[CT + 'elbow_l'], (25, -10, -15), f)
    V.curl_fingers(arm, 'r', 80, 30, f)
    V.curl_fingers(arm, 'l', 55, 20, f)
idle = finish_action('A_Varrum_Idle_Sword')

# ---------------------------------------------------------------- walk
WALK_N = 32
STEP = 22.0  # half stride (cm); planted foot travels 2*STEP in WALK_N/2 frames

def smooth(t):
    return t * t * (3 - 2 * t)

def foot(ph):
    """returns (dy, dz, pitch_deg) of the ankle control for phase 0..1 (0 = heel strike)."""
    if ph < 0.5:
        s = ph / 0.5
        y = -STEP + 2 * STEP * s
        if s < 0.15:
            pitch = -14 * (1 - s / 0.15)
        elif s > 0.7:
            pitch = 28 * ((s - 0.7) / 0.3) ** 1.5
        else:
            pitch = 0.0
        z = 13.5 * math.sin(math.radians(max(pitch, 0)))
        return y, z, pitch
    s = (ph - 0.5) / 0.5
    y = STEP - 2 * STEP * smooth(s)
    pitch = 28 * (1 - s) - 14 * smooth(s)
    z = 13.5 * math.sin(math.radians(28)) * (1 - s) ** 2 + 11 * math.sin(math.pi * s)
    return y, z, pitch

new_action('A_Varrum_Walk_Fwd_Sword')
for f in range(WALK_N + 1):
    p = f / WALK_N
    c = math.cos(2 * math.pi * p)
    V.set_world_loc(pb['pelvis'], (1.4 * math.sin(2 * math.pi * p), 0, -4.0 - 2.0 * math.cos(4 * math.pi * p)), f)
    V.set_world_rot(pb['pelvis'], V.qrot((0, 0, 1), -6 * c) @ V.qrot((0, 1, 0), 2.5 * math.sin(2 * math.pi * p)), f)
    V.set_world_rot(pb['spine_01'], V.qrot((1, 0, 0), 3), f)
    V.set_world_rot(pb['spine_03'], V.qrot((0, 0, 1), 9 * c), f)
    V.set_world_rot(pb['head'], V.qrot((0, 0, 1), -2.5 * c) @ V.qrot((1, 0, 0), 2), f)
    for s, ph in (('l', p), ('r', (p + 0.5) % 1.0)):
        dy, dz, pitch = foot(ph)
        V.set_world_loc(pb[CT + 'foot_' + s], (0, dy, dz), f)
        V.set_world_rot(pb[CT + 'foot_' + s], V.qrot((1, 0, 0), pitch), f)
        V.set_world_loc(pb[CT + 'knee_' + s], (0, 0, 0), f)
    # arms swing against the legs; sword carried low, point forward-down
    fr = -c          # +1 when right arm is forward (left foot forward at p=0)
    V.pose_hand(arm, 'r', (-29, -6 - 13 * (-fr), 100 + 3 * max(-fr, 0)), sword_q((-0.12, -0.9, -0.35 + 0.15 * (-fr))), f)
    V.pose_hand(arm, 'l', (27, 2 + 14 * (-c) * -1, 99 + 3 * max(c, 0)), Q_OFF, f)
    V.set_world_loc(pb[CT + 'elbow_r'], (-15, 10, 0), f)
    V.set_world_loc(pb[CT + 'elbow_l'], (15, 10, 0), f)
    V.curl_fingers(arm, 'r', 80, 30, f)
    V.curl_fingers(arm, 'l', 60, 20, f)
walk = finish_action('A_Varrum_Walk_Fwd_Sword')

# ---------------------------------------------------------------- checks + previews
def foot_world(s):
    bpy.context.view_layer.update()
    return arm.matrix_world @ pb['ball_' + s].head

arm.animation_data.action = walk
slide = 0.0
for f in range(3, 10):       # left foot flat on ground frames: ball should only move at walk speed
    sc.frame_set(f)
    a = foot_world('l')
    sc.frame_set(f + 1)
    b = foot_world('l')
    slide = max(slide, abs((b - a).y - 2 * STEP / (WALK_N / 2)), abs((b - a).z))
print('WALK planted-foot deviation from treadmill speed (cm/frame):', round(slide, 3))
sc.frame_set(0)
f0 = [pb[n].matrix.copy() for n in ('pelvis', 'hand_r', 'foot_l')]
sc.frame_set(WALK_N)
f1 = [pb[n].matrix.copy() for n in ('pelvis', 'hand_r', 'foot_l')]
print('WALK loop seam error:', max((a.translation - b.translation).length for a, b in zip(f0, f1)))

key = [o for o in bpy.data.objects if o.type == 'LIGHT']
V.setup_render(520, 640, samples=16)
sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.35
cam = V.camera((0, 0, 96), yaw=-90, pitch=4, frame_h=215, lens=120, name='SideCam')
for f in (0, 8, 16, 24):
    sc.frame_set(f)
    V.render(PREV + r"\walk_side_%02d.png" % f)
arm.animation_data.action = idle
sc.camera = bpy.data.objects['Cam']
for f in (0, 37):
    sc.frame_set(f)
    V.render(PREV + r"\idle_%02d.png" % f)

arm.animation_data.action = None
reset_pose()
sc.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=V.ART + r"\Characters\SK_Varrum_Base.blend")

# ---------------------------------------------------------------- FBX export
FBX = dict(global_scale=1.0, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE',
           axis_forward='-Z', axis_up='Y', add_leaf_bones=False, use_armature_deform_only=True,
           primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL',
           mesh_smooth_type='FACE', use_mesh_modifiers=True, use_tspace=False)

def select(objs):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]

def export_anim(act, n, path):
    arm.animation_data.action = act
    sc.frame_start, sc.frame_end = 0, n
    select([arm])
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'ARMATURE'}, bake_anim=True,
                             bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
                             bake_anim_force_startend_keying=True, bake_anim_step=1.0, bake_anim_simplify_factor=0.0, **FBX)
    print('EXPORTED', path)

export_anim(idle, IDLE_N, EXP + r"\A_Varrum_Idle_Sword.fbx")
export_anim(walk, WALK_N, EXP + r"\A_Varrum_Walk_Fwd_Sword.fbx")
arm.animation_data.action = None
reset_pose()
sc.frame_set(0)

# skinned mesh: bake subdivision, drop outline hulls and props, join into one mesh
dg = bpy.context.evaluated_depsgraph_get()
parts = []
for o in list(bpy.data.objects):
    if o.type != 'MESH':
        continue
    if o.parent_type == 'BONE' or o.name.startswith('SM_'):
        bpy.data.objects.remove(o)
        continue
    for m in list(o.modifiers):
        if m.name == 'Outline':
            o.modifiers.remove(m)
    am = o.modifiers.get('Armature')
    if am:
        am.show_viewport = False
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.clear()
    o.data = me
    # drop the outline material slot if it is now unused
    parts.append(o)
select(parts)
bpy.ops.object.join()
sk = bpy.context.view_layer.objects.active
sk.name = 'SK_Varrum_Base_Teren'
sk.data.name = 'SK_Varrum_Base_Teren'
md = sk.modifiers.new('Armature', 'ARMATURE')
md.object = arm
ol = [i for i, m in enumerate(sk.data.materials) if m and m.name.startswith('M_Varrum_Outline')]
tris = sum(len(p.vertices) - 2 for p in sk.data.polygons)
print('SK mesh verts', len(sk.data.vertices), 'tris', tris, 'materials', len(sk.data.materials), 'groups', len(sk.vertex_groups))
select([arm, sk])
bpy.ops.export_scene.fbx(filepath=EXP + r"\SK_Varrum_Base.fbx", use_selection=True, object_types={'ARMATURE', 'MESH'},
                         bake_anim=False, **FBX)
print('EXPORTED SK')
print('BONES', [b.name for b in arm.data.bones if b.use_deform])
