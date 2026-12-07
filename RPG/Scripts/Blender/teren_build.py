"""Teren (RPG / Godot pipeline): MakeHuman base via MPFB2, refined in Blender.
Builds the body + face from teren_face.json, adds CC0 pack eyes/brows/lashes,
grows strand hair (messy fauxhawk, sides NOT shaved) and light stubble, gives him
simple trousers + boots, and renders three EEVEE stills (no ray tracing).

Usage:  blender -b --factory-startup --python teren_build.py -- [face|all] [tag]
  face  -> only the two face close-ups (fast iteration)
  all   -> face close-ups + full body + saves the .blend
'all' also fits and skins the Mixamo-compatible rig (teren_rig.py) and keeps the Manual_Face shape key."""
import bpy, bmesh, os, sys, math, random, json, importlib, addon_utils
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'Art', 'Characters', 'Teren')
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MODE = ARGS[0] if ARGS else 'all'
TAG = ARGS[1] if len(ARGS) > 1 else ''
CFG = json.load(open(os.path.join(HERE, 'teren_face.json')))
random.seed(11)

MOD = 'bl_ext.blender_org.mpfb'
addon_utils.enable(MOD, default_set=True, persistent=False)
HumanService = importlib.import_module(MOD + '.services.humanservice').HumanService
TargetService = importlib.import_module(MOD + '.services.targetservice').TargetService
MPFB_DATA = os.path.join(os.path.dirname(importlib.import_module(MOD).__file__), 'data')
USER_DATA = importlib.import_module(MOD + '.services.locationservice').LocationService.get_user_data()

# ------------------------------------------------------------------ scene reset
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable(MOD, default_set=True, persistent=False)
sc = bpy.context.scene
# rig + manual-face helpers; manual face offsets are read back from the last .blend before anything is built
exec(open(os.path.join(HERE, 'teren_rig.py'), encoding='utf-8').read())
MF = manual_face_load()
RIG_ON = MODE == 'all' and CFG.get('rig', 'mixamo') != 'none'

def asset(kind, folder):
    d = os.path.join(USER_DATA, kind, folder)
    return os.path.join(d, [f for f in os.listdir(d) if f.endswith('.mhclo')][0])

# ------------------------------------------------------------------ body + face targets
md = TargetService.get_default_macro_info_dict()
for k, v in CFG['macro'].items():
    if k == 'race':
        md['race'].update(v)
    else:
        md[k] = v
body = HumanService.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True,
                                 feet_on_ground=True, scale=0.1, macro_detail_dict=md)
body.name = 'Teren_Body'
missing = []
for t, w in CFG['targets'].items():
    p = os.path.join(MPFB_DATA, 'targets', t + '.target.gz')
    if not os.path.exists(p):
        missing.append(t)
        continue
    TargetService.load_target(body, p, weight=w, name=os.path.basename(t))
if missing:
    print('MISSING TARGETS', missing)
bpy.context.view_layer.update()

assets = {}
for key, (kind, folder, atype) in {'Eyes': ('eyes', 'high-poly', 'Eyes'),
                                   'Eyebrows': ('eyebrows', CFG['brows'], 'Eyebrows'),
                                   'Eyelashes': ('eyelashes', CFG['lashes'], 'Eyelashes'),
                                   'Teeth': ('teeth', 'teeth_base', 'Teeth'),
                                   **({'Boots': ('clothes', CFG.get('boots', 'shoes03'), 'Clothes')} if MODE == 'all' and not CFG.get('outfit') else {})}.items():
    bpy.ops.object.select_all(action='DESELECT')
    try:
        ob = HumanService.add_mhclo_asset(asset(kind, folder), body, asset_type=atype, subdiv_levels=0,
                                          material_type='MAKESKIN')
    except Exception as e:
        print('asset fail', key, e)
        continue
    ob.name = 'Teren_' + key
    assets[key] = ob
bpy.context.view_layer.update()

# eye centres from helper eyeballs, then bake shape keys and drop helpers
eyes = {}
for s_, gname in (('l', 'helper-l-eye'), ('r', 'helper-r-eye')):
    g = body.vertex_groups.get(gname)
    pts = [v.co for v in body.data.vertices if any(e.group == g.index and e.weight > 0.5 for e in v.groups)]
    # shape keys not baked yet: use the evaluated key mix
    eyes[s_] = gname
bpy.context.view_layer.objects.active = body
if body.data.shape_keys:
    body.shape_key_add(name='__mix', from_mix=True)
    co = [v.co.copy() for v in body.data.shape_keys.key_blocks['__mix'].data]
    body.shape_key_clear()
    for v, c in zip(body.data.vertices, co):
        v.co = c
# v30: jaw sculpt pass (back of the jaw forward, smoother angle); settings in teren_face.json "jaw_sculpt"
_tj = {}
exec(open(os.path.join(HERE, 'teren_jaw.py'), encoding='utf-8').read(), _tj)
print('JAW SCULPT verts', _tj['jaw_sculpt'](body, CFG.get('jaw_sculpt')))
manual_face_apply(body, MF)     # hand edits from the Manual_Face shape key (teren_rig.py)
ARM = add_rig(body) if RIG_ON else None   # fitted to the joint helpers, so before they are masked away
J = {}   # joint centres (helper cubes) for fitting the outfit; helpers are removed below
for g in body.vertex_groups:
    if g.name.startswith('joint-'):
        pts = [v.co.copy() for v in body.data.vertices if any(e.group == g.index and e.weight > 0.5 for e in v.groups)]
        if pts:
            J[g.name[6:]] = sum(pts, Vector()) / len(pts)
print('JOINTS', {k: tuple(round(c, 3) for c in J[k]) for k in ('l-shoulder', 'r-shoulder', 'l-elbow', 'l-hand', 'neck', 'pelvis', 'l-knee', 'l-ankle', 'l-foot-2') if k in J})
for s_, gname in list(eyes.items()):
    g = body.vertex_groups.get(gname)
    pts = [v.co.copy() for v in body.data.vertices if any(e.group == g.index and e.weight > 0.5 for e in v.groups)]
    c = sum(pts, Vector()) / len(pts)
    eyes[s_] = (c, max((p - c).length for p in pts))
for m in list(body.modifiers):
    if m.type == 'MASK':
        bpy.ops.object.select_all(action='DESELECT')
        body.select_set(True)
        bpy.context.view_layer.objects.active = body
        bpy.ops.object.modifier_move_to_index(modifier=m.name, index=0)
        bpy.ops.object.modifier_apply(modifier=m.name)
# MPFB may parent assets to the body; keep world transforms identity
for o in [body] + list(assets.values()):
    o.matrix_world = o.matrix_world  # no-op, keeps API symmetric

EC = (eyes['l'][0] + eyes['r'][0]) / 2          # eye midpoint (m)
ER = eyes['l'][1]                               # eyeball radius (~0.012 m)
IPD = abs(eyes['l'][0].x - eyes['r'][0].x)
print('EYES', EC, ER, IPD)

GI = {g.index: g.name for g in body.vertex_groups}
print("VGROUPS", sorted(GI.values()))
def groups(v):
    return {GI[e.group]: e.weight for e in v.groups if e.group in GI}

me = body.data
zs = [v.co.z for v in me.vertices]
HEIGHT = max(zs)
TOP = HEIGHT
print('HEIGHT', HEIGHT)

# head-local coordinates in "eye units": u = x/IPD, h = (z-EC.z)/IPD, d = (y-EC.y)/IPD (back is +)
def hc(co):
    return (co.x / IPD, (co.z - EC.z) / IPD, (co.y - EC.y) / IPD)

# ------------------------------------------------------------------ materials
def nt(m):
    m.use_nodes = True
    t = m.node_tree
    for n in list(t.nodes):
        t.nodes.remove(n)
    return t

def principled(name, color=(0.5, 0.5, 0.5), rough=0.5, metal=0.0, sss=0.0, spec=0.5):
    m = bpy.data.materials.new(name)
    t = nt(m)
    b = t.nodes.new('ShaderNodeBsdfPrincipled')
    o = t.nodes.new('ShaderNodeOutputMaterial')
    t.links.new(b.outputs[0], o.inputs['Surface'])
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2)
        b.inputs['Subsurface Scale'].default_value = 0.012
    return m, t, b

S = CFG['skin']
skin, t, b = principled('M_Teren_Skin', rough=S['rough'], sss=S['sss'], spec=S['spec'])
tex = t.nodes.new('ShaderNodeTexImage')
tex.image = bpy.data.images.load(os.path.join(USER_DATA, 'skins', S['skin'][0], S['skin'][1]))
# stylised: soften the texture (no pores) by blurring via a low-res mip -> sample a smoothed copy
tex.interpolation = 'Cubic'
tint = t.nodes.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
tint.inputs['Factor'].default_value = 1.0
tint.inputs[7].default_value = (*S['tint'], 1)
sat = t.nodes.new('ShaderNodeHueSaturation'); sat.inputs['Saturation'].default_value = S.get('sat', 1.0)
t.links.new(tex.outputs['Color'], sat.inputs['Color'])
t.links.new(sat.outputs[0], tint.inputs[6])
# stubble / scalp shadow from a per-vertex attribute
attr = t.nodes.new('ShaderNodeAttribute'); attr.attribute_name = 'stubble'
mixs = t.nodes.new('ShaderNodeMix'); mixs.data_type = 'RGBA'; mixs.blend_type = 'MULTIPLY'
mixs.inputs[7].default_value = (*S['stubble_color'], 1)
mm = t.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = S['stubble_amount']
grain = t.nodes.new('ShaderNodeTexNoise'); grain.inputs['Scale'].default_value = S.get('stubble_grain_scale', 900.0)
grain.inputs['Detail'].default_value = 1.0
gtc = t.nodes.new('ShaderNodeTexCoord'); t.links.new(gtc.outputs['Object'], grain.inputs['Vector'])
gmr = t.nodes.new('ShaderNodeMapRange'); gmr.inputs['From Min'].default_value = 0.35; gmr.inputs['From Max'].default_value = 0.65
gmr.inputs['To Min'].default_value = 1.0 - S.get('stubble_grain', 0.0); gmr.inputs['To Max'].default_value = 1.0
t.links.new(grain.outputs['Fac'], gmr.inputs['Value'])
gmul = t.nodes.new('ShaderNodeMath'); gmul.operation = 'MULTIPLY'
t.links.new(attr.outputs['Fac'], gmul.inputs[0]); t.links.new(gmr.outputs[0], gmul.inputs[1])
t.links.new(gmul.outputs[0], mm.inputs[0])
t.links.new(mm.outputs[0], mixs.inputs['Factor'])
t.links.new(tint.outputs[2], mixs.inputs[6])
attr2 = t.nodes.new('ShaderNodeAttribute'); attr2.attribute_name = 'scalp_paint'
mixh = t.nodes.new('ShaderNodeMix'); mixh.data_type = 'RGBA'
mixh.inputs[7].default_value = (*CFG['hair']['scalp_color'], 1)
if CFG['hair'].get('scalp_gamma'):
    # partly painted vertices still read as hair (solid temples/sideburns), the very edge stays soft
    sgp = t.nodes.new('ShaderNodeMath'); sgp.operation = 'POWER'; sgp.inputs[1].default_value = CFG['hair']['scalp_gamma']
    t.links.new(attr2.outputs['Fac'], sgp.inputs[0]); t.links.new(sgp.outputs[0], mixh.inputs['Factor'])
else:
    t.links.new(attr2.outputs['Fac'], mixh.inputs['Factor'])
if CFG['hair'].get('scalp_streaks'):
    # hair-like base under the cards: fine streaks running down the head, so any gap still reads as hair
    stc = t.nodes.new('ShaderNodeTexCoord'); smp = t.nodes.new('ShaderNodeMapping')
    smp.inputs['Scale'].default_value = tuple(CFG['hair']['scalp_streaks'])
    t.links.new(stc.outputs['Object'], smp.inputs['Vector'])
    snz = t.nodes.new('ShaderNodeTexNoise'); snz.inputs['Scale'].default_value = 1.0; snz.inputs['Detail'].default_value = 4.0
    t.links.new(smp.outputs[0], snz.inputs['Vector'])
    scr = t.nodes.new('ShaderNodeValToRGB')
    scr.color_ramp.elements[0].position = 0.35; scr.color_ramp.elements[1].position = 0.65
    scr.color_ramp.elements[0].color = (*CFG['hair']['scalp_color'], 1)
    scr.color_ramp.elements[1].color = (*CFG['hair'].get('scalp_color2', CFG['hair']['scalp_color']), 1)
    t.links.new(snz.outputs['Fac'], scr.inputs[0]); t.links.new(scr.outputs[0], mixh.inputs[7])
    # and matte there, not shiny skin
    # matte where there is hair or stubble (stubble kills the skin's sheen, so no shiny bald patch on the cheek)
    smk = t.nodes.new('ShaderNodeMath'); smk.operation = 'MULTIPLY'; smk.inputs[1].default_value = S.get('stubble_matte', 0.0)
    t.links.new(attr.outputs['Fac'], smk.inputs[0])
    smx = t.nodes.new('ShaderNodeMath'); smx.operation = 'MAXIMUM'
    t.links.new(attr2.outputs['Fac'], smx.inputs[0]); t.links.new(smk.outputs[0], smx.inputs[1])
    srr = t.nodes.new('ShaderNodeMapRange'); srr.inputs['To Min'].default_value = S['rough']; srr.inputs['To Max'].default_value = 0.9
    t.links.new(smx.outputs[0], srr.inputs['Value']); t.links.new(srr.outputs[0], b.inputs['Roughness'])
    ssp = t.nodes.new('ShaderNodeMapRange'); ssp.inputs['To Min'].default_value = S['spec']; ssp.inputs['To Max'].default_value = 0.08
    t.links.new(smx.outputs[0], ssp.inputs['Value']); t.links.new(ssp.outputs[0], b.inputs['Specular IOR Level'])
t.links.new(mixs.outputs[2], mixh.inputs[6])
t.links.new(mixh.outputs[2], b.inputs['Base Color'])
t.links.new(mixh.outputs[2], b.inputs['Subsurface Radius']) if False else None
# very soft large-scale variation (no pores): slight redness on cheeks/nose via noise
me.materials.clear()
me.materials.append(skin)
for p in me.polygons:
    p.use_smooth = True
sub = body.modifiers.new('Subdiv', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2

# eyes: keep MPFB's mesh, our material (blue iris texture, glossy cornea look)
if 'Eyes' in assets:
    em, et, eb = principled('M_Teren_Eye', rough=0.06, spec=0.7)
    etx = et.nodes.new('ShaderNodeTexImage')
    etx.image = bpy.data.images.load(os.path.join(USER_DATA, 'eyes', 'materials', CFG['iris'] + '_eye.png'))
    hsv = et.nodes.new('ShaderNodeHueSaturation')
    hsv.inputs['Saturation'].default_value = CFG.get('iris_sat', 1.15)
    hsv.inputs['Value'].default_value = CFG.get('iris_val', 1.0)
    hsv.inputs['Hue'].default_value = CFG.get('iris_hue', 0.5)
    et.links.new(etx.outputs['Color'], hsv.inputs['Color'])
    et.links.new(hsv.outputs[0], eb.inputs['Base Color'])
    eb.inputs['Coat Weight'].default_value = 0.6
    eb.inputs['Coat Roughness'].default_value = 0.03
    # transparent cornea (texture alpha = 0) that still shows a wet highlight
    out_ = [n for n in et.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    tr = et.nodes.new('ShaderNodeBsdfTransparent')
    gl = et.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.03
    gl.inputs['Color'].default_value = (0.35, 0.35, 0.35, 1)
    ad = et.nodes.new('ShaderNodeAddShader')
    et.links.new(tr.outputs[0], ad.inputs[0]); et.links.new(gl.outputs[0], ad.inputs[1])
    mx = et.nodes.new('ShaderNodeMixShader')
    et.links.new(etx.outputs['Alpha'], mx.inputs[0])
    et.links.new(ad.outputs[0], mx.inputs[1]); et.links.new(eb.outputs[0], mx.inputs[2])
    et.links.new(mx.outputs[0], out_.inputs['Surface'])
    try:
        em.surface_render_method = 'BLENDED'
    except Exception:
        pass
    assets['Eyes'].data.materials.clear(); assets['Eyes'].data.materials.append(em)
    for p in assets['Eyes'].data.polygons:
        p.use_smooth = True
BROW = tuple(CFG['hair']['brow_color'])
for key in ('Eyebrows', 'Eyelashes'):
    if key not in assets:
        continue
    ob = assets[key]
    # keep the pack's alpha texture, recolour
    src = None
    for m_ in ob.data.materials:
        if m_ and m_.node_tree:
            for n in m_.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image:
                    src = n.image
                    break
    bm_, bt, bb = principled('M_Teren_' + key, BROW, rough=0.6, spec=0.3)
    if src:
        it = bt.nodes.new('ShaderNodeTexImage'); it.image = src
        am = bt.nodes.new('ShaderNodeMath'); am.operation = 'MULTIPLY'; am.use_clamp = True
        am.inputs[1].default_value = CFG.get('brow_alpha', 1.0) if key == 'Eyebrows' else 1.0
        bt.links.new(it.outputs['Alpha'], am.inputs[0]); bt.links.new(am.outputs[0], bb.inputs['Alpha'])
        bm_.blend_method = 'HASHED' if hasattr(bm_, 'blend_method') else None
        try:
            bm_.surface_render_method = 'DITHERED'
        except Exception:
            pass
    ob.data.materials.clear(); ob.data.materials.append(bm_)
if 'Teeth' in assets:
    tm, _, _ = principled('M_Teren_Teeth', (0.85, 0.82, 0.75), rough=0.3)
    assets['Teeth'].data.materials.clear(); assets['Teeth'].data.materials.append(tm)

# ------------------------------------------------------------------ regions as vertex attributes
H = CFG['hair']
scalp_g = body.vertex_groups.get('scalp')
def low_h(d):
    """lower hair edge (eye units): ear/temple line at the sides, dropping to a natural nape at the back"""
    k = min(1.0, max(0.0, (d - H.get('nape_d0', 1.3)) / 0.8))
    return H['side_low'] + (H.get('nape_low', H['side_low']) - H['side_low']) * k

def hairline_h(co, u):
    """hairline height (eye units) with an irregular, feathered edge"""
    return (H['hairline'] + H['temple_recede'] * min(1.0, abs(u)) ** 2
            + H.get('hairline_noise', 0.0) * (noise.noise(co * 140.0) + 0.5 * noise.noise(co * 420.0)))

def in_scalp(co, g):
    u, h, d = hc(co)
    if h < low_h(d):         # below the temple/ear line
        return False
    if g.get('ears', 0) > 0.05:
        return False
    # sideburns: a solid strip in front of the ear, down to about mid-ear
    SB = H.get('sideburn')
    if SB and abs(u) > SB['u'] and SB['d0'] < d < SB['d1'] and SB['low'] < h < SB.get('high', 0.6):
        return True
    # hairline first (the scalp group dips into the forehead at the mid-line)
    front = hairline_h(co, u)
    if d < H['front_d'] and h < front and abs(u) < H.get('hairline_u', 0.45):
        return False
    if g.get('scalp', 0) > 0.3:
        return True
    if d < H['front_d'] and h < front:
        return False
    # around/behind the ears down to the nape
    if abs(u) > 1.05 and d < 0.25 and h < H.get('sideburn_h', 0.55):
        return False     # keep sideburn zone small
    return h > low_h(d) and (d > -0.6 or h > front)

def stubble_w(co, g):
    """beard area in eye units: cheek line from mouth corner up to the sideburn,
    a light moustache band, down under the jaw with a soft fade on the neck"""
    B = CFG['beard']
    u, h, d = hc(co)
    au = abs(u)
    if g.get('lips', 0) > 0.05 or g.get('ears', 0) > 0.05 or d > B['back_d']:
        return 0.0
    if au < B['mo_half']:
        top = B['mo_top']
    else:
        k = min(1.0, (au - B['mo_half']) / (B['side_u'] - B['mo_half']))
        top = B['corner_h'] + (B['side_h'] - B['corner_h']) * k ** 1.3
    top += B.get('edge_noise', 0.0) * noise.noise(co * 90.0)
    w = min(1.0, max(0.0, (top - h) / B['edge']))
    w *= min(1.0, max(0.0, (h - B['neck_h']) / B['neck_fade']))
    return w

stub_a = me.attributes.new('stubble', 'FLOAT', 'POINT')
scalp_a = me.attributes.new('scalp_paint', 'FLOAT', 'POINT')  # not 'scalp': that name is the MakeHuman vertex group, which shaders would read instead
head_z = EC.z - 4.0 * IPD
for v in me.vertices:
    if v.co.z < head_z:
        continue
    g = groups(v)
    stub_a.data[v.index].value = stubble_w(v.co, g)
    if in_scalp(v.co, g):
        u, h, d = hc(v.co)
        front = hairline_h(v.co, u)
        # paint fades in behind the hairline so the forehead edge stays skin-coloured
        # front hairline fade only across the forehead; temples/sideburns get full paint (solid, not speckled)
        tw = min(1.0, max(0.0, (abs(u) - H.get('hairline_u', 0.45)) / H.get('temple_blend', 0.0001))) if H.get('temple_full') else 0.0
        fr = max(0.02, min(1.0, (h - front) / H.get('paint_fade', 0.5)))
        scalp_a.data[v.index].value = (1.0 if (d > H['front_d'] + 0.2) else fr + (1.0 - fr) * tw) * max(0.0, min(1.0, (h - low_h(d)) / H.get('nape_fade', 0.7)))
        SB = H.get('sideburn')
        if SB and abs(u) > SB['u'] and SB['d0'] < d < SB['d1'] and SB['low'] < h < SB.get('high', 0.6):
            # sideburn: solid, softened only at its lower tip and front edge
            sb = min(1.0, (h - SB['low']) / SB.get('fade', 0.25)) * min(1.0, (d - SB['d0']) / SB.get('front_fade', 0.12))
            scalp_a.data[v.index].value = max(scalp_a.data[v.index].value, sb)
    else:
        scalp_a.data[v.index].value = 0.0

if os.environ.get('TEREN_BOXDBG'):
    for v in me.vertices:
        u_, h_, d_ = hc(v.co)
        scalp_a.data[v.index].value = 1.0 if (u_ < -0.9 and -0.5 < h_ < 0.3 and 0.6 < d_ < 1.06) else 0.0
if os.environ.get('TEREN_SCALPDBG'):
    for v in me.vertices:
        u_, h_, d_ = hc(v.co)
        if u_ < -0.9 and -0.9 < h_ < 0.4 and 0.55 < d_ < 1.3:
            print('SC u%.2f h%.2f d%.2f s%.2f low%.2f front%.2f' % (u_, h_, d_, scalp_a.data[v.index].value, low_h(d_), hairline_h(v.co, u_)), {k: round(x, 2) for k, x in groups(v).items()})
    raise SystemExit(0)
if os.environ.get('TEREN_STUBDBG'):
    for v in me.vertices:
        u_, h_, d_ = hc(v.co)
        if 0.6 < u_ < 1.2 and -1.6 < h_ < -0.6 and d_ < 1.0:
            print('STUB u%.2f h%.2f d%.2f w%.2f' % (u_, h_, d_, stub_a.data[v.index].value), {k: round(x, 2) for k, x in groups(v).items()})
    raise SystemExit(0)
# ------------------------------------------------------------------ strand hair
bm = bmesh.new(); bm.from_mesh(me); bm.normal_update()
BVH = BVHTree.FromBMesh(bm)

def hair_material(name, base, tip, rough):
    m = bpy.data.materials.new(name)
    t = nt(m)
    o = t.nodes.new('ShaderNodeOutputMaterial')
    b = t.nodes.new('ShaderNodeBsdfPrincipled')
    info = t.nodes.new('ShaderNodeHairInfo')
    ramp = t.nodes.new('ShaderNodeMix'); ramp.data_type = 'RGBA'
    ramp.inputs[6].default_value = (*base, 1)
    ramp.inputs[7].default_value = (*tip, 1)
    t.links.new(info.outputs['Intercept'], ramp.inputs['Factor'])
    # per-strand variation
    var = t.nodes.new('ShaderNodeMix'); var.data_type = 'RGBA'; var.blend_type = 'MULTIPLY'
    mr = t.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = 1.0 - CFG['hair'].get('var', 0.2); mr.inputs['To Max'].default_value = 1.0 + CFG['hair'].get('var', 0.2) * 0.7
    t.links.new(info.outputs['Random'], mr.inputs['Value'])
    cmb = t.nodes.new('ShaderNodeCombineColor')
    for i in range(3):
        t.links.new(mr.outputs[0], cmb.inputs[i])
    var.inputs['Factor'].default_value = 1.0
    t.links.new(ramp.outputs[2], var.inputs[6])
    t.links.new(cmb.outputs[0], var.inputs[7])
    t.links.new(var.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = CFG['hair'].get('spec', 0.6)
    b.inputs['Coat Weight'].default_value = 0.0
    t.links.new(b.outputs[0], o.inputs['Surface'])
    return m

def sample_faces(pred, density, partial=None):
    """partial(co) -> bool: faces with only some verts inside are sampled too, each root tested by partial"""
    roots = []
    for f in bm.faces:
        cos = [v.co for v in f.verts]
        ws = [pred(v) for v in f.verts]
        part = False
        if min(ws) <= 0:
            if partial is None or max(ws) <= 0:
                continue
            part = True
            ws = [1.0] * len(ws)
        n = f.calc_area() * density * (sum(ws) / len(ws))
        k = int(n) + (1 if random.random() < n - int(n) else 0)
        tris = [(cos[0], cos[i], cos[i + 1]) for i in range(1, len(cos) - 1)]
        for _ in range(k):
            a, b_, c = random.choice(tris)
            r1, r2 = random.random(), random.random()
            if r1 + r2 > 1:
                r1, r2 = 1 - r1, 1 - r2
            pt = a + (b_ - a) * r1 + (c - a) * r2
            if part and not partial(pt):
                continue
            roots.append((pt, f.normal.copy()))
    return roots

def make_curves(name, strands, radius_root, radius_tip, mat):
    """strands: list of point lists"""
    cv = bpy.data.hair_curves.new(name)
    cv.add_curves([len(s) for s in strands])
    i = 0
    rad = cv.attributes.get('radius') or cv.attributes.new('radius', 'FLOAT', 'POINT')
    for s in strands:
        n = len(s)
        for j, p in enumerate(s):
            cv.position_data[i].vector = p
            rad.data[i].value = radius_root + (radius_tip - radius_root) * (j / (n - 1))
            i += 1
    cv.materials.append(mat)
    ob = bpy.data.objects.new(name, cv)
    sc.collection.objects.link(ob)
    print('curves', name, len(strands))
    return ob

def push_out(p, minh):
    loc, n, _i, _d = BVH.find_nearest(p)
    if loc is not None and (p - loc).dot(n) < minh:
        p = loc + n * minh
    return p

hair_mat = hair_material('M_Teren_Hair', tuple(H['root_color']), tuple(H['tip_color']), H['rough'])
CROWN = Vector((0, EC.y + H['crown_d'] * IPD, EC.z + H['crown_h'] * IPD))

# clumps: random scalp points; each strand follows its clump's direction (messy, textured)
scalp_vs = [v for v in bm.verts if scalp_a.data[v.index].value > 0.0]
clumps = []
for v in random.sample(scalp_vs, min(len(scalp_vs), H['clumps'])):
    clumps.append(v.co.copy())
CL_BVH = BVHTree.FromPolygons(clumps, [], all_triangles=False) if False else None
from mathutils.kdtree import KDTree
kd = KDTree(len(clumps))
for i, c in enumerate(clumps):
    kd.insert(c, i)
kd.balance()
clump_rand = [Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) for _ in clumps]
clump_len = [random.uniform(0.75, 1.15) for _ in clumps]

def zone(co):
    """0 = sides/back (short, lying down), 1 = top strip (long, up and in)"""
    u, h, d = hc(co)
    w = H['top_halfwidth']
    t = 1.0 - min(1.0, max(0.0, (abs(u) - w) / H['top_blend']))
    t *= min(1.0, max(0.0, (h - H['top_low']) / 0.5))
    return t

def strand_dir(co, n, z):
    u, h, d = hc(co)
    # sides/back: comb backwards and down along the skull
    back = (co - CROWN)
    back = back - n * back.dot(n)
    side = (Vector((0, H['side_back'], -1.0)) + back.normalized() * 0.8)
    side = (side - n * side.dot(n)).normalized()
    # top: up and toward the mid-line ridge, a bit forward at the front
    inward = Vector((-math.copysign(1, co.x) * min(1.0, abs(u) * 1.3), 0, 0))
    inward *= min(1.0, max(H.get('front_inward', 0.15), (d - H['front_d'] + 0.3) / 1.2))
    fwd = H['top_forward'] * max(0.0, -d + 0.6)
    nn = Vector((n.x, max(n.y, -H.get('max_fwd', 0.15)), n.z))
    top = (nn * H['top_lift'] + Vector((0, -fwd, 1.0)) + inward * H['top_inward']).normalized()
    if 'top_normal' in H:   # leave the scalp at a shallow angle: tangent flow + a set amount of lift
        tg = top - n * top.dot(n)
        if tg.length > 1e-4:
            top = (tg.normalized() + n * H['top_normal']).normalized()
    r = (side * (1 - z) + top * z).normalized()
    if z > 0.5 and r.z < 0.35:
        r.z = 0.35
        r.normalize()
    return r

strands = []
def front_ok(co):
    u, h, d = hc(co)
    if d >= H['front_d'] + 0.3 or abs(u) > H.get('hairline_u', 0.45) + H.get('partial_margin', 0.1):
        return False                     # partial faces only along the front hairline
    front = hairline_h(co, u)
    return h >= front
roots = sample_faces(lambda v: 1.0 if scalp_a.data[v.index].value > 0 else 0.0, H['density'] * (0.08 if os.environ.get('TEREN_FAST') else 1.0), partial=front_ok) if H.get('mode', 'strands') in ('strands', 'both') else []
NP = H['points']
for co, n in roots:
    z = zone(co)
    _, ci, _ = kd.find(co)
    L = (H['side_len'] * (1 - z) + H['top_len'] * z) * clump_len[ci] * random.uniform(0.8, 1.05)
    u, h, d = hc(co)
    if z > 0.3:
        L *= H['front_gain'] + (1 - H['front_gain']) * min(1.0, max(0.0, (d + 0.5) / 2.0)) if d < 1.5 else H['crown_gain']
    if d < H['front_d'] + 0.3:   # shorter hairs right at the front hairline
        front_ = hairline_h(co, u)
        L *= H.get('edge_min', 0.45) + (1 - H.get('edge_min', 0.45)) * min(1.0, max(0.0, (h - front_) / H.get('edge_fade', 0.35)))
    if z > 0.3:   # fauxhawk ridge: tallest along the mid-line
        L *= 1.0 - H.get('ridge', 0.0) * min(1.0, abs(u) / H['top_halfwidth'])
    if z < 0.5:   # sides: taper length toward the lower edge (soft sideburns, no hard block)
        L *= 0.1 + 0.9 * min(1.0, max(0.0, (h - low_h(d)) / H.get('side_fade', 0.5)))
    dir0 = strand_dir(co, n, z)
    cdir = strand_dir(clumps[ci], n, zone(clumps[ci]))
    jitter = clump_rand[ci] * H['messy'] * (0.15 + z)
    # clump tip target: tips converge toward the clump's own tip
    ctip = clumps[ci] + (cdir + jitter).normalized() * L
    pts = [co - n * 0.0005]
    p = co.copy()
    lift = H['side_lift'] * (1 - z) + H['top_root_lift'] * z
    step = L / (NP - 1)
    for j in range(1, NP):
        f = j / (NP - 1)
        d_ = (dir0 + jitter * f).normalized()
        if z > 0.5 and d_.z < 0.25:
            d_.z = 0.25; d_.normalize()
        nz = noise.noise_vector(p * 180.0) * H['frizz']
        p = p + (d_ + nz).normalized() * step
        # pull toward the clump tip (strong near the tip)
        tip_j = co + (ctip - co) * f
        p = p.lerp(tip_j, H['clump_pull'] * (0.15 + 0.85 * z) * f * f)
        if z < 0.5:
            # sides lie close to the skull
            p = push_out(p, lift * (0.4 + 0.6 * f))
            loc, nn, _i, dist = BVH.find_nearest(p)
            if loc is not None and (p - loc).dot(nn) > lift * 1.6 + 0.004 * f:
                p = loc + nn * (lift * 1.6)
        else:
            p = push_out(p, 0.002)
        pts.append(p.copy())
    strands.append(pts)
if os.environ.get('TEREN_DBG'):
    cnt = {}
    for v in me.vertices:
        u, h, d = hc(v.co)
        if 0.45 < abs(u) < 0.9 and 1.1 < h < 1.6:
            k = (round(abs(u), 1), round(h, 1), round(d, 1), round(scalp_a.data[v.index].value, 2), round(groups(v).get('scalp', 0), 2))
            cnt[k] = cnt.get(k, 0) + 1
    for k in sorted(cnt)[:40]:
        print('DBGV u h d paint scalpgrp', k)
    for pts in strands:
        u, h, d = hc(pts[0])
        if 0.45 < abs(hc(pts[0])[0]) < 0.9 and 1.1 < hc(pts[0])[1] < 1.6:
            print('DBG root u%.2f h%.2f d%.2f' % (u, h, d), 'tip', ['%.2f,%.2f,%.2f' % hc(q) for q in pts[1::3]])
if strands:
    hair = make_curves('Teren_Hair', strands, H['radius'], H['radius'] * 0.25, hair_mat)
if H.get('mode', 'strands') in ('pack', 'both'):
    P = H['pack']
    bpy.ops.object.select_all(action='DESELECT')
    ph = HumanService.add_mhclo_asset(asset('hair', P['name']), body, asset_type='Hair', subdiv_levels=0,
                                      material_type='MAKESKIN')
    ph.name = 'Teren_HairMesh'
    src = {}
    for m_ in ph.data.materials:
        for n in (m_.node_tree.nodes if m_ and m_.node_tree else []):
            if n.type == 'TEX_IMAGE' and n.image:
                k = 'normal' if 'norm' in n.image.name.lower() else 'diffuse'
                src.setdefault(k, n.image)
    hm, ht, hb = principled('M_Teren_HairMesh', rough=P['rough'], spec=0.5)
    dt = ht.nodes.new('ShaderNodeTexImage'); dt.image = src['diffuse']
    bw = ht.nodes.new('ShaderNodeRGBToBW'); ht.links.new(dt.outputs['Color'], bw.inputs[0])
    cr = ht.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (*P['dark'], 1); cr.color_ramp.elements[1].color = (*P['light'], 1)
    ht.links.new(bw.outputs[0], cr.inputs[0])
    ht.links.new(cr.outputs[0], hb.inputs['Base Color'])
    ht.links.new(dt.outputs['Alpha'], hb.inputs['Alpha'])
    if 'normal' in src:
        nt_ = ht.nodes.new('ShaderNodeTexImage'); nt_.image = src['normal']; nt_.image.colorspace_settings.name = 'Non-Color'
        nm = ht.nodes.new('ShaderNodeNormalMap'); nm.space = 'OBJECT' if 'objnorm' in src['normal'].name.lower() else 'TANGENT'
        nm.inputs['Strength'].default_value = 0.6
        ht.links.new(nt_.outputs['Color'], nm.inputs['Color']); ht.links.new(nm.outputs[0], hb.inputs['Normal'])
    hb.inputs['Coat Weight'].default_value = 0.0
    hb.inputs['Anisotropic'].default_value = 0.0
    try:
        hm.surface_render_method = 'DITHERED'
    except Exception:
        pass
    hm.use_backface_culling = False
    ph.data.materials.clear(); ph.data.materials.append(hm)
    for p_ in ph.data.polygons:
        p_.use_smooth = True
    # fauxhawk: lift the middle strip of the top, gather it toward the mid-line; sides stay as they are
    mw = ph.matrix_world.copy(); mwi = mw.inverted()
    for v in ph.data.vertices:
        co = mw @ v.co
        u, h, d = hc(co)
        if h < P['lift_low']:
            continue
        fx = max(0.0, 1.0 - abs(u) / P['lift_half']) ** 1.5
        fh = min(1.0, (h - P['lift_low']) / P['lift_ramp'])
        fd = 1.0 - min(1.0, max(0.0, (d - P['lift_back']) / 1.5)) * 0.6
        a = fx * fh * fd
        co = co + Vector((-co.x * P['gather'] * a, -P['forward'] * a * IPD, P['lift'] * a * IPD))
        v.co = mwi @ co
    sol = ph.modifiers.new('Sub', 'SUBSURF'); sol.levels = 1; sol.render_levels = 1

if H.get('mode', 'strands') == 'cards':
    exec(open(os.path.join(HERE, 'teren_haircards.py'), encoding='utf-8').read())

# stubble strands (very short) on top of the skin tint
if CFG['stubble_strands']['density'] > 0:
    st = CFG['stubble_strands']
    smat = hair_material('M_Teren_Stubble', tuple(st['color']), tuple(st['color']), 0.55)
    # even density across the beard (weight saturates fast); the edge fades through length, not sparseness
    sat_ = st.get('saturate', 1.0)
    sroots = sample_faces(lambda v: min(1.0, stub_a.data[v.index].value * sat_), st['density'])
    from mathutils.kdtree import KDTree as _KD
    skd = _KD(len(me.vertices))
    for v in me.vertices:
        skd.insert(v.co, v.index)
    skd.balance()
    ss = []
    for co, n in sroots:
        wsum = 0.0; wt_ = 0.0
        for (_c, vi, dist) in skd.find_n(co, 3):
            k_ = 1.0 / (dist + 1e-4); wsum += stub_a.data[vi].value * k_; wt_ += k_
        wl = min(1.0, (wsum / wt_) * st.get('len_sat', 1.0))
        if wl < st.get('cut', 0.05):
            continue
        if 'BVH_S' in globals():
            # root on the rendered (subdivided) skin: in hollows it sits above the cage and would bury the stubble
            co, n, _i, _d = BVH_S.find_nearest(co)
        dn = (n * 0.5 + Vector((0, 0, -1)) * 0.5).normalized()
        L = st['len'] * random.uniform(0.6, 1.0) * (0.35 + 0.65 * wl)
        ss.append([co - n * 0.0003, co + dn * L * 0.5 + n * L * 0.2, co + dn * L])
    make_curves('Teren_Stubble', ss, st['radius'], st['radius'] * 0.4, smat)

# ------------------------------------------------------------------ clothes: trousers, belt, boots (extracted shells)
def extract(name, pred, off, mat, smooth=2, solid=0.0):
    bmx = bmesh.new(); bmx.from_mesh(me); bmx.normal_update()
    bmx.verts.ensure_lookup_table()
    keep = [pred(v.co) for v in me.vertices]
    nrm = [v.normal.copy() for v in bmx.verts]
    for v in bmx.verts:
        v.co = v.co + nrm[v.index] * off
    bmesh.ops.delete(bmx, geom=[v for v in bmx.verts if not keep[v.index]], context='VERTS')
    for _ in range(smooth):
        bmesh.ops.smooth_vert(bmx, verts=[v for v in bmx.verts if not v.is_boundary], factor=0.5,
                              use_axis_x=True, use_axis_y=True, use_axis_z=True)
    m2 = bpy.data.meshes.new(name)
    bmx.to_mesh(m2); bmx.free()
    for a in list(m2.attributes):
        if a.name in ('stubble', 'scalp_paint'):
            m2.attributes.remove(a)
    m2.materials.append(mat)
    for p in m2.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, m2)
    sc.collection.objects.link(ob)
    if solid:
        sd = ob.modifiers.new('Thick', 'SOLIDIFY'); sd.thickness = solid; sd.offset = 1
    s2 = ob.modifiers.new('Subdiv', 'SUBSURF'); s2.levels = 1; s2.render_levels = 2
    return ob

# landmarks from the mesh
leg_x = [v.co for v in me.vertices if 0.85 < v.co.z < 0.95]
hip_w = max(abs(c.x) for c in leg_x if abs(c.x) < 0.25)
Z_ANK = 0.10
Z_WAIST = 1.0 * HEIGHT * 0.555
cloth, _, cb = principled('M_Teren_Trousers', tuple(CFG.get('trousers', (0.06, 0.05, 0.045))), rough=0.85, spec=0.3)
cb.inputs['Sheen Weight'].default_value = 0.15
leather, _, lb = principled('M_Teren_Leather', (0.23, 0.15, 0.09), rough=0.5, spec=0.4)
lb.inputs['Coat Weight'].default_value = 0.15
dleather, _, _ = principled('M_Teren_LeatherDark', (0.08, 0.06, 0.05), rough=0.45, spec=0.4)
buckle, _, _ = principled('M_Teren_Iron', (0.55, 0.55, 0.56), rough=0.35, metal=1.0)
if MODE == 'all' and CFG.get('outfit') == 'gladiator':
    exec(open(os.path.join(HERE, 'teren_outfit.py')).read())
elif MODE == 'all':
    def legs(c):
        return Z_ANK + CFG.get('trouser_hem', 0.12) < c.z < Z_WAIST and abs(c.x) < hip_w + (0.04 if c.z > 0.8 else 0.2)
    extract('Teren_Trousers', legs, 0.011, cloth, smooth=2)
    extract('Teren_Belt', lambda c: Z_WAIST - 0.055 < c.z < Z_WAIST + 0.005 and abs(c.x) < hip_w + 0.04, 0.011, leather,
            smooth=1, solid=0.004)
    if 'Boots' in assets:      # CC0 MakeHuman boots, re-materialled as dark leather
        assets['Boots'].data.materials.clear(); assets['Boots'].data.materials.append(dleather)
        for p_ in assets['Boots'].data.polygons:
            p_.use_smooth = True
        sb = assets['Boots'].modifiers.new('Subdiv', 'SUBSURF'); sb.levels = 1; sb.render_levels = 1
    # hide skin under clothes
    bmh = bmesh.new(); bmh.from_mesh(me); bmh.faces.ensure_lookup_table()
    dead = [f for f in bmh.faces if all((Z_ANK + CFG.get('trouser_hem', 0.12) + 0.02 < v.co.z < Z_WAIST - 0.01 and abs(v.co.x) < hip_w + (0.04 if v.co.z > 0.8 else 0.2)) or v.co.z < Z_ANK + 0.06 for v in f.verts)]
    bmesh.ops.delete(bmh, geom=dead, context='FACES_ONLY')
    bmh.to_mesh(me); bmh.free()

# ------------------------------------------------------------------ render setup: EEVEE, no ray tracing
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items} else 'BLENDER_EEVEE_NEXT'
ee = sc.eevee
for attr_, val in (('use_raytracing', False), ('taa_render_samples', 64), ('use_shadows', True),
                   ('shadow_ray_count', 2), ('shadow_step_count', 8), ('use_gtao', True)):
    try:
        setattr(ee, attr_, val)
    except Exception as e:
        print('eevee', attr_, e)
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.film_transparent = False
sc.view_settings.view_transform = 'AgX'
try:
    sc.view_settings.look = CFG['render'].get('look', 'AgX - Medium High Contrast')
except Exception:
    pass
sc.view_settings.exposure = CFG['render'].get('exposure', 0.0)
sc.render.image_settings.file_format = 'PNG'
sc.render.hair_type = 'STRIP' if False else sc.render.hair_type
try:
    sc.render.hair_type = 'STRAND'
    sc.render.hair_subdiv = 1
except Exception:
    pass

w = bpy.data.worlds.new('World'); sc.world = w
wt = nt(w)
bg = wt.nodes.new('ShaderNodeBackground'); bg.inputs['Color'].default_value = (*CFG['render']['bg'], 1)
bg.inputs['Strength'].default_value = CFG['render']['world']
wo = wt.nodes.new('ShaderNodeOutputWorld')
bgc = wt.nodes.new('ShaderNodeBackground'); bgc.inputs['Color'].default_value = (*CFG['render'].get('bg_cam', CFG['render']['bg']), 1)
lp = wt.nodes.new('ShaderNodeLightPath'); mxw = wt.nodes.new('ShaderNodeMixShader')
wt.links.new(lp.outputs['Is Camera Ray'], mxw.inputs[0])
wt.links.new(bg.outputs[0], mxw.inputs[1]); wt.links.new(bgc.outputs[0], mxw.inputs[2])
wt.links.new(mxw.outputs[0], wo.inputs['Surface'])

def area(name, loc, target, energy, color, size):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.color = color
    ld.shape = 'DISK'; ld.size = size
    try:
        ld.use_soft_falloff = True
    except Exception:
        pass
    ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return ob

def light_rig(tgt, dist, scale):
    """warm key front-left high, cool fill right, warm-neutral rim behind (soft, big sources)"""
    L = CFG['render']
    lights = [
        area('Key', tgt + Vector(L.get('key_dir', (-0.75, -1.0, 0.55))) * dist, tgt, L['key'] * scale, tuple(L.get('key_color', (1.0, 0.84, 0.68))), dist * L.get('key_size', 0.9)),
        area('Fill', tgt + Vector(L.get('fill_dir', (1.0, -0.75, 0.05))) * dist, tgt, L['fill'] * scale, tuple(L.get('fill_color', (0.70, 0.80, 1.0))), dist * 1.2),
        area('Rim', tgt + Vector(L.get('rim_dir', (0.55, 1.0, 0.45))) * dist, tgt, L['rim'] * scale, tuple(L.get('rim_color', (1.0, 0.9, 0.8))), dist * 0.6),
        area('Rim2', tgt + Vector(L.get('rim2_dir', (-0.7, 0.9, 0.3))) * dist, tgt, L['rim'] * L.get('rim2', 0.6) * scale, tuple(L.get('rim2_color', (0.75, 0.85, 1.0))), dist * 0.6),
    ]
    return lights

def camera(name, tgt, yaw, pitch, dist, lens):
    cd = bpy.data.cameras.new(name); cd.lens = lens
    cd.clip_start = 0.01
    cam = bpy.data.objects.new(name, cd); sc.collection.objects.link(cam)
    a, p = math.radians(yaw), math.radians(pitch)
    off = Vector((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p))) * dist
    cam.location = tgt + off
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    return cam

def render(path):
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print('RENDERED', path)

os.makedirs(OUT, exist_ok=True)
R_ = CFG['render']
sfx = ('_' + TAG) if TAG else ''
head_c = EC + Vector((0, 0.2 * IPD, R_['face_h'] * IPD))
lt = light_rig(head_c, 1.6, 1.0)
R = CFG['render']
if os.environ.get('TEREN_CLOSE'):
    camera('Cam_Close', head_c + Vector((0.07, 0.03, 0.04)), -80, 10, R['face_dist'] * 0.45, R['face_lens'])
    render(os.path.join(OUT, 'Teren_Close%s.png' % sfx))
    camera('Cam_Close2', head_c + Vector((0.0, 0.0, 0.08)), -20, 35, R['face_dist'] * 0.55, R['face_lens'])
    render(os.path.join(OUT, 'Teren_Close2%s.png' % sfx))
    raise SystemExit(0)
camera('Cam_Face', head_c, 0, 1.5, R['face_dist'], R['face_lens'])
render(os.path.join(OUT, 'Teren_Face_Front%s.png' % sfx))
camera('Cam_Face34', head_c + Vector((0.004, 0, 0)), -35, 3, R['face_dist'], R['face_lens'])
render(os.path.join(OUT, 'Teren_Face_34%s.png' % sfx))
camera('Cam_FaceSide', head_c, -90, 1.5, R['face_dist'], R['face_lens'])
render(os.path.join(OUT, 'Teren_Face_Side%s.png' % sfx))
if MODE == 'all':
    for o in lt:
        bpy.data.objects.remove(o)
    body_c = Vector((0, EC.y, HEIGHT * 0.52))
    light_rig(body_c, 4.0, 6.0)
    camera('Cam_Body', body_c, 0, 2, R['body_dist'], R['body_lens'])
    render(os.path.join(OUT, 'Teren_Body_Front%s.png' % sfx))
    camera('Cam_Body34', body_c, -35, 2, R['body_dist'], R['body_lens'])
    render(os.path.join(OUT, 'Teren_Body_34%s.png' % sfx))
    if ARM is not None:
        skin_all(body, ARM)
    manual_face_keys(body, MF)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'Teren_MPFB.blend'))
print('DONE')
