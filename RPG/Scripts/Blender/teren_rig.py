"""Rigging + manual-face support for Teren, exec'd inside teren_build.py (shares its globals).

Rig: MPFB's built-in Mixamo-compatible skeleton ("mixamorig:" bone names, 52 bones with fingers),
fitted to the generated body every build, so any shape change in teren_face.json re-fits the rig.
- Body weights: MPFB's hand-made MakeHuman weights for that rig.
- Everything else (outfit, hair cards, brows, lashes): weights copied from the nearest body surface.
- Eyes and teeth: 100% on the head bone. Stubble curves: parented to the head bone.
Mixamo names retarget cleanly to Godot's SkeletonProfileHumanoid (its auto bone map knows them).

Manual face edits (see README): sculpt the body's "Manual_Face" shape key in Teren_MPFB.blend.
On every rebuild the difference Manual_Face - Basis is read back (from the .blend, else from
Art/Characters/Teren/Teren_ManualFace.json), applied before hair/stubble/outfit are generated,
and stored again as the Manual_Face key (value 1) so you can keep editing it."""
import bpy, os, json
from mathutils import Vector

RIG_NAME = CFG.get('rig', 'mixamo')
MXP = 'mixamorig:'
HEAD_BONE = MXP + 'Head'
MF_PATH = os.path.join(OUT, 'Teren_ManualFace.json')
MF_BLEND = os.path.join(OUT, 'Teren_MPFB.blend')


def manual_face_load():
    """{vertex index: delta} from the last .blend's Manual_Face key, else from the json sidecar"""
    deltas, src = {}, None
    if os.path.exists(MF_BLEND):
        try:
            with bpy.data.libraries.load(MF_BLEND, link=False) as (df, dt):
                dt.objects = [n for n in df.objects if n == 'Teren_Body']
            ob = dt.objects[0] if dt.objects else None
            sk = ob.data.shape_keys if ob is not None else None
            if sk and 'Manual_Face' in sk.key_blocks:
                mk = sk.key_blocks['Manual_Face']
                ref = mk.relative_key
                for i, (a, b) in enumerate(zip(ref.data, mk.data)):
                    d = b.co - a.co
                    if d.length > 1e-6:
                        deltas[i] = d.copy()
                src = 'blend'
        except Exception as e:
            print('MANUAL_FACE could not read the old .blend:', e)
        # drop everything the library load brought in (scene is still empty at this point)
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o)
        bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
        for lib in list(bpy.data.libraries):
            bpy.data.libraries.remove(lib)
    if src == 'blend':
        json.dump({'about': 'Manual_Face shape-key offsets (metres) per Teren_Body vertex; '
                            'written by teren_build.py from Teren_MPFB.blend, re-applied on every rebuild',
                   'deltas': {str(i): [round(c, 6) for c in d] for i, d in sorted(deltas.items())}},
                  open(MF_PATH, 'w'), indent=0)
    elif os.path.exists(MF_PATH):
        deltas = {int(k): Vector(v) for k, v in json.load(open(MF_PATH))['deltas'].items()}
        src = 'json'
    print('MANUAL_FACE', src, len(deltas), 'verts')
    return deltas


def manual_face_apply(body, deltas):
    n = len(body.data.vertices)
    for i, d in deltas.items():
        if i < n:
            body.data.vertices[i].co += d
    body.data.update()


def manual_face_keys(body, deltas):
    """Basis = generated shape, Manual_Face = generated + manual offsets (value 1)"""
    bpy.context.view_layer.objects.active = body
    body.shape_key_add(name='Basis', from_mix=False)
    mk = body.shape_key_add(name='Manual_Face', from_mix=False)
    kb = body.data.shape_keys.key_blocks['Basis']
    for i, d in deltas.items():
        if i < len(kb.data):
            kb.data[i].co -= d
            body.data.vertices[i].co -= d
    mk.value = 1.0
    body.active_shape_key_index = 1
    body.data.update()


def add_rig(body):
    """fit MPFB's Mixamo skeleton to the body (needs the joint helpers, so call before the MASK apply)"""
    arm = HumanService.add_builtin_rig(body, RIG_NAME, import_weights=True)
    arm.name = arm.data.name = 'Teren_Rig'
    print('RIG', RIG_NAME, len(arm.data.bones), 'bones')
    return arm


def _to_top(ob, mod):
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_move_to_index(modifier=mod.name, index=0)


def _bind(ob, arm):
    mw = ob.matrix_world.copy()
    ob.parent = arm
    ob.parent_type = 'OBJECT'
    ob.matrix_world = mw
    am = ob.modifiers.new('Armature', 'ARMATURE')
    am.object = arm
    _to_top(ob, am)


_BW = {}
def _body_weights(body, deform):
    """per body vertex: {bone: weight}, plus a BVH of the body surface (cached)"""
    if 'w' not in _BW:
        from mathutils.bvhtree import BVHTree
        names = {g.index: g.name for g in body.vertex_groups if g.name in deform}
        _BW['w'] = [{names[e.group]: e.weight for e in v.groups if e.group in names and e.weight > 1e-5}
                    for v in body.data.vertices]
        _BW['bvh'] = BVHTree.FromPolygons([v.co for v in body.data.vertices], [p.vertices[:] for p in body.data.polygons])
    return _BW['w'], _BW['bvh']


def _copy_weights(ob, body, deform):
    """weights from the nearest point of the body surface, interpolated over that face"""
    from mathutils.interpolate import poly_3d_calc
    W, bvh = _body_weights(body, deform)
    polys = body.data.polygons
    bv = body.data.vertices
    to_body = body.matrix_world.inverted() @ ob.matrix_world
    groups = {}
    for v in ob.data.vertices:
        co, _n, fi, _d = bvh.find_nearest(to_body @ v.co)
        if fi is None:
            continue
        vids = polys[fi].vertices[:]
        bary = poly_3d_calc([bv[k].co for k in vids], co)
        acc = {}
        for k, b in zip(vids, bary):
            for name, w in W[k].items():
                acc[name] = acc.get(name, 0.0) + w * b
        for name, w in acc.items():
            if w > 1e-4:
                if name not in groups:
                    groups[name] = ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name)
                groups[name].add([v.index], w, 'REPLACE')


# per-piece corrections after the weight copy (overridable as "skin_rules" in teren_face.json):
#   keep:  only these bones may move the piece (the cuirass rides the torso, not the arms)
#   scale: soften the influence of these bones (skirts follow the hips more than the thighs)
TORSO = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'LeftShoulder', 'RightShoulder']
LEGS = ['LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg']
SKIN_RULES = CFG.get('skin_rules', {
    'Teren_Armor': {'keep': TORSO},
    'Teren_TunicSkirt': {'scale': {b: 0.45 for b in LEGS}},
    'Teren_Pteruges': {'scale': {b: 0.35 for b in LEGS}},
    'Teren_Belt': {'keep': ['Hips', 'Spine']},
    # arm guard + pauldron: ride the right arm chain only (spine weights made the pauldron flap)
    'Teren_Manica': {'keep': ['RightShoulder', 'RightArm', 'RightForeArm', 'RightHand'],
                     # the pauldron (plates over the shoulder) moves as one piece between clavicle and upper arm
                     'rigid': {'near': 'RightArm', 'radius': 0.13, 'above': -0.05,
                               'weights': {'RightShoulder': 0.45, 'RightArm': 0.55}}},
})


def _skin_rules(ob):
    r = SKIN_RULES.get(ob.name)
    if not r:
        return
    keep = set(MXP + b for b in r.get('keep', [])) if r.get('keep') else None
    scale = {MXP + b: f for b, f in r.get('scale', {}).items()}
    gi = {g.index: g for g in ob.vertex_groups}
    rg = r.get('rigid')
    if rg:
        arm_ = bpy.data.objects['Teren_Rig']
        rc = arm_.matrix_world @ arm_.data.bones[MXP + rg['near']].head_local
        to_w = ob.matrix_world
    for v in ob.data.vertices:
        ws = {gi[e.group].name: e.weight for e in v.groups}
        if rg:
            pw = to_w @ v.co
            dd = (pw - rc).length
            if pw.z > rc.z + rg['above'] and dd < rg['radius'] * 1.3:
                t = min(1.0, max(0.0, (rg['radius'] * 1.3 - dd) / (rg['radius'] * 0.3)))
                fixed = {MXP + b: w for b, w in rg['weights'].items()}
                ws = {n: ws.get(n, 0.0) * (1 - t) + fixed.get(n, 0.0) * t for n in set(ws) | set(fixed)}
        if keep is not None:
            ws = {n: w for n, w in ws.items() if n in keep}
        ws = {n: w * scale.get(n, 1.0) for n, w in ws.items()}
        tot = sum(ws.values())
        for gidx in [e.group for e in v.groups]:   # indices first: the live list shifts while removing
            gi[gidx].remove([v.index])
        if tot <= 0:
            # nothing left: nearest allowed bone would be better, the hips are a safe default
            ws, tot = {MXP + 'Hips': 1.0}, 1.0
        for n, w in ws.items():
            g = ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)
            g.add([v.index], w / tot, 'REPLACE')
        gi = {g.index: g for g in ob.vertex_groups}


def skin_all(body, arm):
    """weights for every other piece, then bind it to the rig"""
    deform = [b.name for b in arm.data.bones if b.use_deform]
    for ob in list(sc.objects):
        if ob in (body, arm) or ob.type not in ('MESH', 'CURVES'):
            continue
        bpy.ops.object.select_all(action='DESELECT')
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        if ob.type == 'CURVES' or ob.name in ('Teren_Eyes', 'Teren_Teeth'):
            mw = ob.matrix_world.copy()
            if ob.type == 'CURVES':   # stubble / strand hair: rigid on the head bone
                ob.parent = arm; ob.parent_type = 'BONE'; ob.parent_bone = HEAD_BONE
                ob.matrix_world = mw
                continue
            for g in list(ob.vertex_groups):
                ob.vertex_groups.remove(g)
            g = ob.vertex_groups.new(name=HEAD_BONE)
            g.add([v.index for v in ob.data.vertices], 1.0, 'REPLACE')
            _bind(ob, arm)
            continue
        for g in list(ob.vertex_groups):
            ob.vertex_groups.remove(g)
        _copy_weights(ob, body, deform)
        _skin_rules(ob)
        used = set()
        for v in ob.data.vertices:
            for e in v.groups:
                if e.weight > 1e-4:
                    used.add(ob.vertex_groups[e.group].name)
        for name in [g.name for g in ob.vertex_groups]:   # by name: removing a group re-indexes the rest
            if name not in deform or name not in used:
                ob.vertex_groups.remove(ob.vertex_groups[name])
        if ob.vertex_groups:
            bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
            bpy.ops.object.vertex_group_normalize_all(lock_active=False)
        _bind(ob, arm)
        print('SKIN', ob.name, len(ob.vertex_groups), 'groups')
    # the body: max 4 influences per vertex (game engines), normalized
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = body
    body.select_set(True)
    bpy.ops.object.vertex_group_limit_total(group_select_mode='BONE_DEFORM', limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode='BONE_DEFORM', lock_active=False)
