"""Deformation check: poses the rigged Teren_MPFB.blend and renders each pose (front + 3/4).
Usage: blender -b Teren_MPFB.blend --python teren_posetest.py -- [tag]
Writes Art/Characters/Teren/Teren_Pose_<pose>_<view>[_tag].png. Does not save the .blend."""
import bpy, os, sys, math
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..', '..', 'Art', 'Characters', 'Teren'))
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
TAG = ('_' + ARGS[0]) if ARGS else ''
ONLY = ARGS[1].split(',') if len(ARGS) > 1 else None
arm = bpy.data.objects['Teren_Rig']
P = arm.pose.bones
sc = bpy.context.scene
B = 'mixamorig:'


def upd():
    bpy.context.view_layer.update()


def reset():
    for pb in P:
        pb.matrix_basis = Matrix.Identity(4)
    upd()


def rot(name, axis, deg):
    """rotate a bone about a world axis through its head"""
    pb = P[B + name]
    h = pb.matrix.translation.copy()
    R = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, Vector(axis).normalized()) @ Matrix.Translation(-h)
    pb.matrix = R @ pb.matrix
    upd()


def aim(name, direction):
    """turn a bone so it points along a world direction"""
    pb = P[B + name]
    cur = (pb.tail - pb.head).normalized()
    q = cur.rotation_difference(Vector(direction).normalized())
    h = pb.matrix.translation.copy()
    pb.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ pb.matrix
    upd()


def drop_hips_to_feet():
    rest = {s: arm.data.bones[B + s + 'Foot'].head_local.z for s in ('Left', 'Right')}
    now = min(P[B + s + 'Foot'].head.z - rest[s] for s in ('Left', 'Right'))
    hp = P[B + 'Hips']
    m = hp.matrix.copy(); m.translation.z -= now
    hp.matrix = m
    upd()


def pose_arms_up():
    for s, x in (('Left', 1), ('Right', -1)):
        aim(s + 'Arm', (0.35 * x, 0.05, 1))
        aim(s + 'ForeArm', (0.25 * x, 0.0, 1))


def pose_squat():
    for s, x in (('Left', 1), ('Right', -1)):
        aim(s + 'UpLeg', (0.25 * x, -0.85, -0.45))
        aim(s + 'Leg', (0.05 * x, 0.35, -1))
        aim(s + 'Foot', (0.05 * x, -1, -0.35))
        aim(s + 'Arm', (0.25 * x, -1, -0.15))
        aim(s + 'ForeArm', (0.1 * x, -1, 0.0))
    rot('Spine', (1, 0, 0), 15)
    drop_hips_to_feet()


def pose_twist():
    for b in ('Spine', 'Spine1', 'Spine2'):
        rot(b, (0, 0, 1), 18)
    rot('Neck', (0, 0, 1), -15)
    for s, x in (('Left', 1), ('Right', -1)):
        aim(s + 'Arm', (0.9 * x, -0.2, -0.5))


def pose_punch():
    for b in ('Spine', 'Spine1'):
        rot(b, (0, 0, 1), 12)
    aim('RightArm', (-0.15, -1, 0.05))
    aim('RightForeArm', (-0.05, -1, 0.05))
    aim('LeftArm', (0.45, -0.35, -0.8))
    aim('LeftForeArm', (-0.35, -0.55, 0.75))
    aim('LeftUpLeg', (0.15, -0.35, -1))
    aim('LeftLeg', (0.1, 0.1, -1))
    aim('RightUpLeg', (-0.12, 0.3, -1))
    drop_hips_to_feet()


POSES = {'ArmsUp': pose_arms_up, 'Squat': pose_squat, 'Twist': pose_twist, 'Punch': pose_punch}
for name, fn in POSES.items():
    if ONLY and name not in ONLY:
        continue
    reset()
    fn()
    for cam, view in (('Cam_Body', 'Front'), ('Cam_Body34', '34')):
        sc.camera = bpy.data.objects[cam]
        sc.render.filepath = os.path.join(OUT, 'Teren_Pose_%s_%s%s.png' % (name, view, TAG))
        bpy.ops.render.render(write_still=True)
reset()
print('POSES DONE')
