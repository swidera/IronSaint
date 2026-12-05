"""UE export of the v4 Teren: SK_Teren_v4.fbx (MPFB game_engine skeleton, UE mannequin
names + weapon_r/weapon_l/shield_l sockets) with PBR texture sets at 2K max.
  Body : T_Teren_Skin_BC / _N / _ORM          (2048, MakeHuman CC0 skin + baked pores)
  Gear : T_Teren_Gear_BC / _N / _ORM          (2048, all cloth/leather/iron/boots in one atlas)
  Hair : T_Teren_Hair_BC (RGBA, alpha=opacity) / _N   (2048, CC0 pack hair cards)
  Eyes : T_Teren_Eye_BC (RGBA, alpha=cornea)  (1024)
ORM = R ambient occlusion, G roughness, B metallic. Strand hair/stubble are render-only.
Usage: run_blender.ps1 export_teren_v4.py"""
import bpy, bmesh, os, sys, shutil
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vr_common as V
import vr_pbr as PB

SRC = V.ART + r"\Characters\Teren_v4.blend"
OUT = V.ART + r"\Export\Characters\Teren"
TEX = OUT + r"\Textures"
os.makedirs(TEX, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
arm = bpy.data.objects['Teren_Rig']

# ---------------------------------------------------------------- rest pose, strip the Blender-only control rig
for pb in arm.pose.bones:
    pb.location = (0, 0, 0)
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = (1, 0, 0, 0)
    pb.scale = (1, 1, 1)
    for c in list(pb.constraints):
        pb.constraints.remove(c)
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active = arm
arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for eb in list(arm.data.edit_bones):
    if eb.name.startswith(V.CTRL_PREFIX):
        arm.data.edit_bones.remove(eb)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.context.view_layer.update()

# ---------------------------------------------------------------- gather skinned meshes
def skinned(o):
    return o.type == 'MESH' and any(m.type == 'ARMATURE' and m.object == arm for m in o.modifiers)
objs = [o for o in bpy.data.objects if skinned(o) and not o.hide_render or (skinned(o) and o.name.endswith('_Hair'))]
for o in bpy.data.objects:
    if o.type in ('CURVES', 'LIGHT', 'CAMERA') or (o.type == 'MESH' and o not in objs and o.parent == arm):
        bpy.data.objects.remove(o)      # strand hair, lights, cameras, the posed sword (separate prop)
body = bpy.data.objects['Teren_Body']
eyes = bpy.data.objects['Teren_Eyes']
hair = bpy.data.objects['Teren_Hair']
brows = [bpy.data.objects[n] for n in ('Teren_Eyebrows', 'Teren_Eyelashes')]
gear = [o for o in objs if o not in [body, eyes, hair] + brows]
hair.hide_render = False

def ctx(o):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o

for o in objs:
    # preview-only ink outline + subdivision off (in-game LOD0 is the base mesh); bake solidify
    for m in list(o.modifiers):
        if m.name == 'Outline' or m.type == 'SUBSURF':
            o.modifiers.remove(m)
    names = [m.name if m else '' for m in o.data.materials]
    if 'M_Varrum_InkLine' in names:
        o.data.materials.pop(index=names.index('M_Varrum_InkLine'))
    for m in list(o.modifiers):
        if m.type not in ('ARMATURE',):
            ctx(o)
            bpy.ops.object.modifier_apply(modifier=m.name)

# one gear mesh with its own atlas UV
ctx(gear[0])
for o in gear:
    o.select_set(True)
bpy.ops.object.join()
G = bpy.context.view_layer.objects.active
G.name = 'Teren_Gear'
me = G.data
for uv in list(me.uv_layers):
    me.uv_layers.remove(uv)
me.uv_layers.new(name='UVMap')
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.004, scale_to_bounds=False)
bpy.ops.uv.pack_islands(margin=0.004)
bpy.ops.object.mode_set(mode='OBJECT')
print('gear verts', len(me.vertices), 'mats', len(me.materials))

# ---------------------------------------------------------------- bakes
PB.setup_cycles(64, 64, samples=32)
sc.render.bake.margin = 16
sc.render.bake.use_clear = True

def new_img(name, size, data=False, alpha=False):
    im = bpy.data.images.get(name)
    if im:
        bpy.data.images.remove(im)
    im = bpy.data.images.new(name, size, size, alpha=alpha, float_buffer=False)
    im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    return im

def principled(m):
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            return n
    return None

def target(o, im):
    for m in o.data.materials:
        if not m:
            continue
        nt = m.node_tree
        t = nt.nodes.get('__bake') or nt.nodes.new('ShaderNodeTexImage')
        t.name = '__bake'
        t.image = im
        t.select = True
        nt.nodes.active = t

def bake_socket(o, sock, im):
    """bake whatever feeds a Principled input by routing it through an Emission shader"""
    saved = []
    for m in o.data.materials:
        if not m:
            continue
        nt = m.node_tree
        bs = principled(m)
        out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
        old = out.inputs['Surface'].links[0].from_socket if out.inputs['Surface'].links else None
        em = nt.nodes.new('ShaderNodeEmission')
        em.name = '__em'
        if bs:
            inp = bs.inputs[sock]
            if inp.links:
                nt.links.new(inp.links[0].from_socket, em.inputs['Color'])
            else:
                v = inp.default_value
                em.inputs['Color'].default_value = tuple(v) if hasattr(v, '__len__') else (v, v, v, 1)
        nt.links.new(em.outputs[0], out.inputs['Surface'])
        saved.append((nt, out, old, em))
    target(o, im)
    ctx(o)
    bpy.ops.object.bake(type='EMIT')
    for nt, out, old, em in saved:
        nt.nodes.remove(em)
        if old:
            nt.links.new(old, out.inputs['Surface'])

def bake_pass(o, kind, im):
    target(o, im)
    ctx(o)
    if kind == 'NORMAL':
        bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT')
    else:
        bpy.ops.object.bake(type=kind)

def save(im, name):
    im.filepath_raw = TEX + '\\' + name + '.png'
    im.file_format = 'PNG'
    im.save()
    print('saved', name)
    return im

def orm(name, size, ao, rough, metal):
    im = new_img(name, size, data=True)
    px = np.zeros((size * size, 4), np.float32)
    px[:, 0] = np.array(ao.pixels[:]).reshape(-1, 4)[:, 0]
    px[:, 1] = np.array(rough.pixels[:]).reshape(-1, 4)[:, 0]
    px[:, 2] = np.array(metal.pixels[:]).reshape(-1, 4)[:, 0] if metal else 0.0
    px[:, 3] = 1.0
    im.pixels[:] = px.ravel()
    return save(im, name)

def bake_set(o, tag, size, metal=True):
    bc = new_img('T_Teren_%s_BC' % tag, size)
    bake_socket(o, 'Base Color', bc); save(bc, bc.name)
    n = new_img('T_Teren_%s_N' % tag, size, data=True)
    bake_pass(o, 'NORMAL', n); save(n, n.name)
    r = new_img('__r', size, data=True); bake_socket(o, 'Roughness', r)
    a = new_img('__ao', size, data=True); bake_pass(o, 'AO', a)
    mt = None
    if metal:
        mt = new_img('__m', size, data=True); bake_socket(o, 'Metallic', mt)
    orm('T_Teren_%s_ORM' % tag, size, a, r, mt)
    return bc, n

skin = bake_set(body, 'Skin', 2048, metal=False)
gearset = bake_set(G, 'Gear', 2048)

# hair cards: the pack texture with Teren's tint (alpha kept), normal copied
def hair_tex():
    src = PB  # noqa
    m = hair.data.materials[0]
    imgs = [n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and n.name != '__bake']
    d = [i for i in imgs if i.colorspace_settings.name != 'Non-Color']
    nn = [i for i in imgs if i.colorspace_settings.name == 'Non-Color']
    out = {}
    if d:
        im = d[0]
        im.scale(min(2048, im.size[0]), min(2048, im.size[1]))
        px = np.array(im.pixels[:], np.float32).reshape(-1, 4)
        px[:, :3] *= np.array((0.62, 0.46, 0.34), np.float32) ** (1 / 2.2) * 0.9
        h = new_img('T_Teren_Hair_BC', im.size[0], alpha=True)
        h.pixels[:] = px.ravel()
        out['bc'] = save(h, h.name)
    if nn:
        shutil.copyfile(bpy.path.abspath(nn[0].filepath), TEX + r'\T_Teren_Hair_N.png')
        out['n'] = bpy.data.images.load(TEX + r'\T_Teren_Hair_N.png')
    return out
HT = hair_tex()
eye_src = [n.image for n in eyes.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and n.image][0]
shutil.copyfile(bpy.path.abspath(eye_src.filepath), TEX + r'\T_Teren_Eye_BC.png')

# ---------------------------------------------------------------- game materials (what UE imports)
def game_mat(name, bc=None, n=None, ormi=None, rough=0.5, alpha=False, color=None):
    m = V.new_mat(name)
    g = V.NT(m)
    bs = g.node('ShaderNodeBsdfPrincipled')
    if bc:
        t = g.node('ShaderNodeTexImage'); t.image = bc
        g.link(t.outputs['Color'], bs.inputs['Base Color'])
        if alpha:
            g.link(t.outputs['Alpha'], bs.inputs['Alpha'])
    elif color:
        bs.inputs['Base Color'].default_value = V.srgb(color)
    if n:
        t = g.node('ShaderNodeTexImage'); t.image = n; n.colorspace_settings.name = 'Non-Color'
        nm = g.node('ShaderNodeNormalMap')
        g.link(t.outputs['Color'], nm.inputs['Color'])
        g.link(nm.outputs['Normal'], bs.inputs['Normal'])
    if ormi:
        t = g.node('ShaderNodeTexImage'); t.image = ormi; ormi.colorspace_settings.name = 'Non-Color'
        sp = g.node('ShaderNodeSeparateColor')
        g.link(t.outputs['Color'], sp.inputs['Color'])
        g.link(sp.outputs['Green'], bs.inputs['Roughness'])
        g.link(sp.outputs['Blue'], bs.inputs['Metallic'])
    else:
        bs.inputs['Roughness'].default_value = rough
    out = g.node('ShaderNodeOutputMaterial')
    g.link(bs.outputs[0], out.inputs['Surface'])
    return m

def assign(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.material_index = 0

L = lambda nm: bpy.data.images.get(nm)
assign(body, game_mat('M_Teren_Skin', L('T_Teren_Skin_BC'), L('T_Teren_Skin_N'), L('T_Teren_Skin_ORM')))
assign(G, game_mat('M_Teren_Gear', L('T_Teren_Gear_BC'), L('T_Teren_Gear_N'), L('T_Teren_Gear_ORM')))
assign(hair, game_mat('M_Teren_Hair', HT.get('bc'), HT.get('n'), rough=0.55, alpha=True))
assign(eyes, game_mat('M_Teren_Eye', bpy.data.images.load(TEX + r'\T_Teren_Eye_BC.png'), rough=0.1, alpha=True))
for o in brows:
    assign(o, game_mat('M_Teren_Brow', color=(0.12, 0.09, 0.07), rough=0.5))

# ---------------------------------------------------------------- FBX (same settings as anim_export.py, sockets kept)
arm.name = 'Armature'
sc.unit_settings.system = 'METRIC'
sc.unit_settings.scale_length = 0.01
bpy.ops.object.select_all(action='DESELECT')
keep = [arm, body, G, hair, eyes] + brows
for o in keep:
    o.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.fbx(filepath=OUT + r'\SK_Teren_v4.fbx', use_selection=True, object_types={'ARMATURE', 'MESH'},
                         global_scale=1.0, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE',
                         axis_forward='-Z', axis_up='Y', add_leaf_bones=False, use_armature_deform_only=False,
                         primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL',
                         mesh_smooth_type='FACE', use_mesh_modifiers=True, use_tspace=True, bake_anim=False,
                         path_mode='STRIP', embed_textures=False)
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in keep if o.type == 'MESH')
print('EXPORTED', OUT + r'\SK_Teren_v4.fbx', 'tris', tris, 'bones', len(arm.data.bones))
bpy.ops.wm.save_as_mainfile(filepath=V.ART + r"\Characters\SK_Teren_v4.blend")
