"""MPFB (MakeHuman for Blender) wrapper for the v3 realistic characters.
Creates a CC0 MakeHuman base mesh with macro + detail targets, fits MPFB's
built-in 'game_engine' rig (UE mannequin bone names), converts to the project's
cm scale and adds the attachment sockets weapon_r, weapon_l and shield_l."""
import bpy, os, math, addon_utils
from mathutils import Vector, Matrix

MOD = 'bl_ext.blender_org.mpfb'

def enable():
    try:
        addon_utils.enable(MOD, default_set=True, persistent=False)
    except Exception as e:
        print('MPFB enable failed', e)
        raise
    global HumanService, TargetService
    import importlib
    HumanService = importlib.import_module(MOD + '.services.humanservice').HumanService
    TargetService = importlib.import_module(MOD + '.services.targetservice').TargetService
    return HumanService

def data_dir():
    import importlib
    m = importlib.import_module(MOD)
    return os.path.join(os.path.dirname(m.__file__), 'data')

def target_path(name):
    """name like 'head/head-square' -> full .target.gz path"""
    return os.path.join(data_dir(), 'targets', name + '.target.gz')

def user_data():
    """MPFB user data dir (asset packs are unpacked here)."""
    return os.path.join(bpy.utils.resource_path('USER'), 'mpfb', 'data')

def asset(kind, folder, fname=None):
    d = os.path.join(user_data(), kind, folder)
    if fname is None:
        fname = [f for f in os.listdir(d) if f.endswith('.mhclo')][0]
    return os.path.join(d, fname)

def make_human(name, macro, targets=None, rig='game_engine', assets=None):
    """macro: dict with gender, age, muscle, weight, proportions, height (0..1)
    and race dict. targets: {'folder/target-name': weight}. Returns (mesh, armature)
    in cm (1 BU = 1 cm), facing -Y, feet on Z=0."""
    md = TargetService.get_default_macro_info_dict()
    for k, v in macro.items():
        if k == 'race':
            md['race'].update(v)
        else:
            md[k] = v
    body = HumanService.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True,
                                     feet_on_ground=True, scale=0.1, macro_detail_dict=md)
    body.name = name + '_Body'
    for t, w in (targets or {}).items():
        p = target_path(t)
        if not os.path.exists(p):
            print('  missing target', t)
            continue
        TargetService.load_target(body, p, weight=w, name=os.path.basename(t))
    bpy.context.view_layer.update()
    HumanService.add_builtin_rig(body, rig, import_weights=True)
    arm = body.parent
    arm.name = name + '_Rig'
    if 'Root' in arm.data.bones:
        arm.data.bones['Root'].name = 'root'
    # pack assets (eyes, brows, lashes, hair) fitted + rigged before the bake
    extra = {}
    for key, (path, atype, sub) in (assets or {}).items():
        bpy.ops.object.select_all(action='DESELECT')
        ob = HumanService.add_mhclo_asset(path, body, asset_type=atype, subdiv_levels=sub, material_type='MAKESKIN')
        ob.name = name + '_' + key
        extra[key] = ob
    bpy.context.view_layer.update()
    # bake shape keys into the mesh so modifiers/outlines are cheap and exact
    bpy.context.view_layer.objects.active = body
    if body.data.shape_keys:
        body.shape_key_add(name='__mix', from_mix=True)
        mix = body.data.shape_keys.key_blocks['__mix']
        co = [v.co.copy() for v in mix.data]
        body.shape_key_clear()
        for v, c in zip(body.data.vertices, co):
            v.co = c
    # eye centres from the helper eyeballs (before the helpers are dropped)
    eyes = {}
    for s_, gname in (('l', 'helper-l-eye'), ('r', 'helper-r-eye')):
        g = body.vertex_groups.get(gname)
        if g:
            pts = [v.co for v in body.data.vertices if any(e.group == g.index and e.weight > 0.5 for e in v.groups)]
            if pts:
                c = sum(pts, Vector()) / len(pts)
                r = max((p - c).length for p in pts)
                eyes[s_] = (c * 100, r * 100)
    body['eyes'] = str({k: (tuple(v[0]), v[1]) for k, v in eyes.items()})
    # apply the mask (drop helper geometry)
    for md_ in list(body.modifiers):
        if md_.type == 'MASK':
            bpy.ops.object.select_all(action='DESELECT')
            body.select_set(True)
            bpy.context.view_layer.objects.active = body
            bpy.ops.object.modifier_apply(modifier=md_.name)
    # metres -> cm
    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True)
    body.select_set(True)
    for o in extra.values():
        o.select_set(True)
    bpy.context.view_layer.objects.active = arm
    arm.scale = (100, 100, 100)
    bpy.context.view_layer.update()
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=True)
    arm['eyes'] = body['eyes']
    add_sockets(arm)
    if assets is not None:
        return body, arm, extra
    return body, arm

def add_sockets(arm):
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.data.edit_bones
    for nm, par in (('weapon_r', 'hand_r'), ('weapon_l', 'hand_l'), ('shield_l', 'lowerarm_l')):
        if nm in eb:
            continue
        p = eb[par]
        b = eb.new(nm)
        if nm == 'shield_l':
            b.head = p.head.lerp(p.tail, 0.7)
        else:
            # palm centre: between hand head and the middle knuckle
            mk = eb['middle_01_' + par[-1]].head
            b.head = p.head.lerp(mk, 0.75)
        b.tail = b.head + (p.tail - p.head).normalized() * 8
        b.roll = p.roll
        b.parent = p
        b.use_deform = False
    bpy.ops.object.mode_set(mode='OBJECT')

def bone_head(arm, name):
    return arm.matrix_world @ arm.data.bones[name].head_local

def bone_tail(arm, name):
    return arm.matrix_world @ arm.data.bones[name].tail_local
