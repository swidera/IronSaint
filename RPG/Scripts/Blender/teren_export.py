"""Game-ready export of the rigged Teren (run on the .blend that teren_build.py saved; it does not re-save it).

Usage: blender -b RPG/Art/Characters/Teren/Teren_MPFB.blend --python teren_export.py
Writes to RPG/Art/Characters/Teren/Export/:
  Teren.glb            skinned mesh + Mixamo-compatible skeleton + Manual_Face blend shape, textures embedded (Godot)
  Teren_Mixamo.fbx     the same character for a Mixamo upload (textures embedded)
  Textures/*.png       the baked textures (also embedded in both files)

What it does to make him game-ready:
- body: no subdivision (about 13k verts); its procedural skin shader (skin map, tan, scalp paint, stubble shadow)
  is baked in Cycles to a 2K colour map on the MakeHuman UVs.
- outfit: modifiers applied at their viewport level, pieces joined into one mesh with one 2K atlas
  (colour + roughness baked from the procedural leather/linen/bronze materials).
- hair cards: one 1K RGBA texture (strand colour + alpha) plus per-vertex colour (card tint, edge/root fades).
- stubble strands (curves) are not exported: games can't draw them; the baked stubble shadow stays on the skin.
- eyes, brows, lashes, teeth keep their MakeHuman image textures."""
import bpy, os, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..', '..', 'Art', 'Characters', 'Teren'))
EXP = os.path.join(OUT, 'Export')
TEX = os.path.join(EXP, 'Textures')
os.makedirs(TEX, exist_ok=True)
sc = bpy.context.scene
arm = bpy.data.objects['Teren_Rig']
body = bpy.data.objects['Teren_Body']
import json
GAME = json.load(open(os.path.join(HERE, 'teren_face.json'))).get('game_export', {})
OUTFIT = ['Teren_Armor', 'Teren_TunicSkirt', 'Teren_Belt', 'Teren_Bronze', 'Teren_Pteruges',
          'Teren_Manica', 'Teren_WristWrap', 'Teren_Caligae']

# rest pose, nothing else in the scene
for pb in arm.pose.bones:
    pb.matrix_basis.identity()
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT', 'CURVES'):
        bpy.data.objects.remove(o)
bpy.context.view_layer.update()


def select_only(obs, active=None):
    bpy.ops.object.mode_set(mode='OBJECT') if bpy.context.object and bpy.context.object.mode != 'OBJECT' else None
    for o in sc.objects:
        o.select_set(False)
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active or obs[0]


def apply_non_armature(ob):
    select_only([ob])
    for m in list(ob.modifiers):
        if m.type == 'ARMATURE':
            continue
        if m.type == 'SUBSURF':     # game mesh: no subdivision (the ring meshes are already dense)
            ob.modifiers.remove(m)
            continue
        bpy.ops.object.modifier_apply(modifier=m.name)


def decimate(ob, ratio):
    select_only([ob])
    d = ob.modifiers.new('Decimate', 'DECIMATE')
    d.ratio = ratio
    d.use_collapse_triangulate = False
    bpy.ops.object.modifier_move_to_index(modifier=d.name, index=0)
    bpy.ops.object.modifier_apply(modifier=d.name)


def new_image(name, size, alpha=False, color=True):
    img = bpy.data.images.new(name, size, size, alpha=alpha)
    img.colorspace_settings.name = 'sRGB' if color else 'Non-Color'
    img.filepath_raw = os.path.join(TEX, name + '.png')
    img.file_format = 'PNG'
    return img


def bake(obs, img, kind, uv=None):
    """bake one pass of every material on obs into img (shared image node set active in each material)"""
    added = []
    for ob in obs:
        if uv:
            ob.data.uv_layers.active = ob.data.uv_layers[uv]
        for slot in ob.material_slots:
            m = slot.material
            if m is None or not m.use_nodes:
                continue
            n = m.node_tree.nodes.new('ShaderNodeTexImage')
            n.image = img
            m.node_tree.nodes.active = n
            added.append((m, n))
    select_only(obs)
    if kind == 'DIFFUSE':
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, use_clear=True, margin=8)
    else:
        bpy.ops.object.bake(type=kind, use_clear=True, margin=8)
    for m, n in added:
        m.node_tree.nodes.remove(n)
    img.save()
    print('BAKED', img.name, kind)


def game_material(name, base_img, rough=0.6, rough_img=None, uv=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = base_img
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    if uv:
        u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = uv
        nt.links.new(u.outputs['UV'], t.inputs['Vector'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = 0.0
    b.inputs['Specular IOR Level'].default_value = 0.4
    if rough_img is not None:
        rt = nt.nodes.new('ShaderNodeTexImage'); rt.image = rough_img
        sp = nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(rt.outputs['Color'], sp.inputs['Color'])
        nt.links.new(sp.outputs['Green'], b.inputs['Roughness'])
        if uv:
            nt.links.new(u.outputs['UV'], rt.inputs['Vector'])
    return m


sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 4
sc.render.bake.margin = 8

# ------------------------------------------------------------------ body: drop subdivision, bake the skin colour
for m in list(body.modifiers):
    if m.type == 'SUBSURF':
        body.modifiers.remove(m)
skin_img = new_image('Teren_Skin_BaseColor', 2048)
uvb = body.data.uv_layers.active.name
bake([body], skin_img, 'DIFFUSE', uv=uvb)
skin_m = game_material('M_Teren_Skin', skin_img, rough=0.55)
body.data.materials.clear(); body.data.materials.append(skin_m)

# ------------------------------------------------------------------ outfit: apply, join, atlas, bake
pieces = [bpy.data.objects[n] for n in OUTFIT if n in bpy.data.objects]
for p in pieces:
    apply_non_armature(p)
select_only(pieces, pieces[0])
bpy.ops.object.join()
outfit = bpy.context.view_layer.objects.active
outfit.name = outfit.data.name = 'Teren_Outfit'
decimate(outfit, GAME.get('outfit_ratio', 0.45))
for n_, r_ in (('Teren_Eyebrows', GAME.get('brow_ratio', 0.3)), ('Teren_Eyelashes', GAME.get('lash_ratio', 0.4))):
    if n_ in bpy.data.objects:
        decimate(bpy.data.objects[n_], r_)
for uvl in list(outfit.data.uv_layers):
    outfit.data.uv_layers.remove(uvl)
outfit.data.uv_layers.new(name='UVMap')
select_only([outfit])
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.003, area_weight=0.0, scale_to_bounds=False)
bpy.ops.uv.pack_islands(rotate=True, margin=0.003)
bpy.ops.object.mode_set(mode='OBJECT')
out_img = new_image('Teren_Outfit_BaseColor', 2048)
out_rough = new_image('Teren_Outfit_Roughness', 2048, color=False)
bake([outfit], out_img, 'DIFFUSE', uv='UVMap')
bake([outfit], out_rough, 'ROUGHNESS', uv='UVMap')
om = game_material('M_Teren_Outfit', out_img, rough_img=out_rough)
outfit.data.materials.clear(); outfit.data.materials.append(om)
for p_ in outfit.data.polygons:
    p_.material_index = 0

# ------------------------------------------------------------------ hair cards: game texture + vertex colours
hc_ob = bpy.data.objects.get('Teren_HairCards')
if hc_ob is not None:
    cm = hc_ob.data.materials[0]
    nt = cm.node_tree
    src = next(n for n in nt.nodes if n.type == 'TEX_IMAGE')
    grad = next(n for n in nt.nodes if n.type == 'MIX' and n.inputs['Factor'].is_linked
                and n.inputs['Factor'].links[0].from_node.type == 'SEPXYZ')
    gain = [n for n in nt.nodes if n.type == 'MIX' and n.blend_type == 'MULTIPLY' and not n.inputs[7].is_linked]
    gcol = np.array(gain[0].inputs[7].default_value[:3]) if gain else np.ones(3)
    c0 = np.array(grad.inputs[6].default_value[:3]); c1 = np.array(grad.inputs[7].default_value[:3])
    amul = next((n for n in nt.nodes if n.type == 'MATH' and n.operation == 'MULTIPLY' and n.use_clamp), None)
    again = amul.inputs[1].default_value if amul else 1.0
    W, H = src.image.size
    px = np.array(src.image.pixels[:], dtype=np.float32).reshape(H, W, 4)
    y = (np.arange(H, dtype=np.float32) / (H - 1))[:, None, None]
    lin = (c0 * (1 - y) + c1 * y) * px[..., :3] * gcol
    lin = np.clip(lin, 0, 1)
    srgb = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(lin, 1 / 2.4) - 0.055)
    a = np.clip(px[..., 3:4] * again, 0, 1)
    gimg = bpy.data.images.new('Teren_HairCard_Game', W, H, alpha=True)
    gimg.pixels[:] = np.concatenate([srgb, a], axis=2).ravel()
    gimg.filepath_raw = os.path.join(TEX, 'Teren_HairCard_Game.png'); gimg.file_format = 'PNG'
    gimg.save()
    if W > 1024:
        gimg.scale(1024, 1024); gimg.save()
    # per-corner colour: card tint (card_val) and alpha = edge mask x side fade x root fade
    me = hc_ob.data
    cv = me.attributes.get('card_val'); ed = me.attributes.get('edge'); cuv = me.uv_layers.get('CardUV')
    col = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')

    def sstep(e0, e1, x):
        t = min(1.0, max(0.0, (x - e0) / (e1 - e0))) if e1 != e0 else (1.0 if x >= e1 else 0.0)
        return t * t * (3 - 2 * t)
    mr = [n for n in nt.nodes if n.type == 'MAP_RANGE']
    def mr_eval(n, x):
        lo, hi = n.inputs['From Min'].default_value, n.inputs['From Max'].default_value
        o0, o1 = n.inputs['To Min'].default_value, n.inputs['To Max'].default_value
        return o0 + (o1 - o0) * sstep(lo, hi, x) if hi > lo else o1 + (o0 - o1) * sstep(hi, lo, x)
    for poly in me.polygons:
        v = (cv.data[poly.index].color[0] if hasattr(cv.data[poly.index], 'color') else cv.data[poly.index].value) if cv is not None and cv.domain == 'FACE' else 1.0
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            e = ed.data[vi].value if ed is not None else 1.0
            if cuv is not None and len(mr) >= 2:
                cu, cvv = cuv.data[li].uv
                fx = mr_eval(mr[0], abs(cu * 2 - 1)); fy = mr_eval(mr[1], cvv)
            else:
                fx = fy = 1.0
            vv = min(1.0, v)
            col.data[li].color = (vv, vv, vv, max(0.0, min(1.0, e * fx * fy)))
    hm = bpy.data.materials.new('M_Teren_Hair')
    hm.use_nodes = True
    hn = hm.node_tree
    hb = hn.nodes['Principled BSDF']
    ht = hn.nodes.new('ShaderNodeTexImage'); ht.image = gimg
    hu = hn.nodes.new('ShaderNodeUVMap'); hu.uv_map = 'UVMap'
    hn.links.new(hu.outputs['UV'], ht.inputs['Vector'])
    hca = hn.nodes.new('ShaderNodeVertexColor'); hca.layer_name = 'Col'
    mx = hn.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    hn.links.new(ht.outputs['Color'], mx.inputs[6]); hn.links.new(hca.outputs['Color'], mx.inputs[7])
    hn.links.new(mx.outputs[2], hb.inputs['Base Color'])
    am_ = hn.nodes.new('ShaderNodeMath'); am_.operation = 'MULTIPLY'
    hn.links.new(ht.outputs['Alpha'], am_.inputs[0]); hn.links.new(hca.outputs['Alpha'], am_.inputs[1])
    hn.links.new(am_.outputs[0], hb.inputs['Alpha'])
    hb.inputs['Roughness'].default_value = 0.75
    hb.inputs['Specular IOR Level'].default_value = 0.2
    hm.surface_render_method = 'DITHERED'
    me.materials.clear(); me.materials.append(hm)
    for uvl in list(me.uv_layers):
        if uvl.name != 'UVMap':
            me.uv_layers.remove(uvl)

# ------------------------------------------------------------------ eyes: bake the lavender hue shift into the iris texture
eo = bpy.data.objects.get('Teren_Eyes')
if eo is not None:
    em = eo.data.materials[0]
    etx = next(n for n in em.node_tree.nodes if n.type == 'TEX_IMAGE')
    hs = next((n for n in em.node_tree.nodes if n.type == 'HUE_SAT'), None)
    W, H = etx.image.size
    px = np.array(etx.image.pixels[:], dtype=np.float32).reshape(H, W, 4)
    if hs is not None:
        rgb = np.clip(px[..., :3], 0, None)
        mx_, mn_ = rgb.max(-1), rgb.min(-1)
        d = mx_ - mn_
        h = np.zeros_like(mx_)
        nz = d > 1e-6
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        hr = (mx_ == r) & nz; hg = (mx_ == g) & nz & ~hr; hb = nz & ~hr & ~hg
        h[hr] = ((g - b)[hr] / d[hr]) % 6
        h[hg] = (b - r)[hg] / d[hg] + 2
        h[hb] = (r - g)[hb] / d[hb] + 4
        h = (h / 6 + hs.inputs['Hue'].default_value - 0.5) % 1.0
        sat = np.where(mx_ > 0, d / np.maximum(mx_, 1e-6), 0) * hs.inputs['Saturation'].default_value
        sat = np.clip(sat, 0, 1)
        val = mx_ * hs.inputs['Value'].default_value
        i = np.floor(h * 6).astype(int) % 6
        f = h * 6 - np.floor(h * 6)
        p_, q_, t_ = val * (1 - sat), val * (1 - sat * f), val * (1 - sat * (1 - f))
        out = np.stack([np.choose(i, [val, q_, p_, p_, t_, val]), np.choose(i, [t_, val, val, q_, p_, p_]),
                        np.choose(i, [p_, p_, t_, val, val, q_])], -1)
        px = np.concatenate([np.clip(out, 0, 1), px[..., 3:4]], -1)
    eimg = bpy.data.images.new('Teren_Eye_BaseColor', W, H, alpha=True)
    eimg.pixels[:] = px.ravel()
    eimg.filepath_raw = os.path.join(TEX, 'Teren_Eye_BaseColor.png'); eimg.file_format = 'PNG'
    eimg.save()
    gm = game_material('M_Teren_Eye', eimg, rough=0.08)
    gt = next(n for n in gm.node_tree.nodes if n.type == 'TEX_IMAGE')
    gm.node_tree.links.new(gt.outputs['Alpha'], gm.node_tree.nodes['Principled BSDF'].inputs['Alpha'])
    gm.surface_render_method = 'BLENDED'
    eo.data.materials.clear(); eo.data.materials.append(gm)

# ------------------------------------------------------------------ export
keep = [arm, body, outfit] + [bpy.data.objects[n] for n in ('Teren_HairCards', 'Teren_Eyes', 'Teren_Eyebrows',
                                                            'Teren_Eyelashes', 'Teren_Teeth') if n in bpy.data.objects]
for o in list(sc.objects):
    if o not in keep:
        bpy.data.objects.remove(o)
for o in keep:
    if o.type == 'MESH':
        for m in list(o.modifiers):
            if m.type != 'ARMATURE':
                select_only([o]); bpy.ops.object.modifier_apply(modifier=m.name)
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in keep if o.type == 'MESH')
print('EXPORT TRIS', tris, {o.name: len(o.data.vertices) for o in keep if o.type == 'MESH'})

select_only(keep, arm)
glb = os.path.join(EXP, 'Teren.glb')
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True, export_skins=True,
                          export_morph=True, export_animations=False, export_apply=False,
                          export_yup=True, export_image_format='AUTO', export_vertex_color='MATERIAL')
print('GLB', glb, os.path.getsize(glb))
GODOT_GLB = os.path.abspath(os.path.join(HERE, '..', '..', 'Godot', 'Characters', 'Teren', 'Teren.glb'))
if os.path.isdir(os.path.dirname(GODOT_GLB)):
    import shutil
    shutil.copyfile(glb, GODOT_GLB)
    print('COPIED to Godot project', GODOT_GLB)
fbx = os.path.join(EXP, 'Teren_Mixamo.fbx')
bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, add_leaf_bones=False, path_mode='COPY', embed_textures=True,
                         object_types={'ARMATURE', 'MESH'}, use_armature_deform_only=True, bake_anim=False,
                         mesh_smooth_type='FACE', axis_forward='-Z', axis_up='Y')
print('FBX', fbx, os.path.getsize(fbx))
print('EXPORT DONE')
