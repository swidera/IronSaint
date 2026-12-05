"""Style sheet v4: realism first (Alex ref 02: AAA open-world realism 'with our
artistic flair'). MPFB (MakeHuman, CC0) bodies with the CC0 asset packs: textured
skins, fitted hair, strand eyebrows/eyelashes, textured eyes; real hair curves for
beards/stubble; PBR cloth/leather/iron/bronze with cloth folds; Cycles daylight.
The flair: the Varrum palette, a warm accent back-rim and a thin ink outline.
Usage: run_blender.ps1 build_characters_v4.py teren|legionary|halden|wenna [face]"""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Quaternion, Euler, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vr_common as V
import vr_ink as I
import vr_pbr as PB
import vr_props as P
import vr_human as HU

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['teren']
WHO = ARGS[0]
FACE_ONLY = 'face' in ARGS[1:]
HAND = 'hand' in ARGS[1:]
OUT = V.ART + r"\StyleSheet\Renders_v4"
os.makedirs(OUT, exist_ok=True)
BLOOD = (0.88, 0.06, 0.04)
EMBER = (0.95, 0.42, 0.08)
ACC = EMBER if WHO in ('halden', 'wenna') else BLOOD
T, LEG = WHO == 'teren', WHO == 'legionary'
FULL = WHO in ('teren', 'legionary')
random.seed(7)

V.reset_scene()
PB.install()
_add_ol = V.add_outline
V.add_outline = lambda ob, t: _add_ol(ob, t * 0.2)     # ink line is now a light accent
HU.enable()
coll = V.collection('CH_' + WHO.capitalize())

def hsh(*a):
    return (math.sin(a[0] * 12.9898 + (a[1] if len(a) > 1 else 0) * 78.233 + (a[2] if len(a) > 2 else 0) * 37.719) * 43758.5453) % 1.0

def ink(name, c, metal=False, grime=0.4, grime_scale=1.0, base=None, glow=False, **k):
    """v3 call sites -> PBR materials."""
    nm = name.replace('M_Ink_', 'M_') + '_' + WHO
    if glow:
        return I.ink_mat(nm, c, glow=True)
    if metal:
        return PB.pbr_mat(nm, c, base=base, metal=1.0, rough=0.38, rough_var=0.18, bump='hammered', bump_strength=0.25,
                          grime=grime * 0.8, var=0.15, wear=0.6)
    return PB.pbr_mat(nm, c, base=base, rough=0.7, grime=grime * 0.6, var=0.12)

# ---------------------------------------------------------------- body + pack assets
CAUC = {'caucasian': 0.85, 'african': 0.08, 'asian': 0.07}
GRIM = {'breast/nipple-point-decr': 1.0, 'breast/nipple-size-decr': 0.8, 'stomach/stomach-navel-in': 0.5,
        'expression/units/caucasian/eyebrows-left-down': 0.45, 'expression/units/caucasian/eyebrows-right-down': 0.45,
        'expression/units/caucasian/mouth-depression': 0.2, 'expression/units/caucasian/eye-left-slit': 0.08,
        'expression/units/caucasian/eye-right-slit': 0.08}
SPECS = {   # macro, detail targets, skin, hair, brows, lashes, eyes, hair tint/desat
    'teren': ({'gender': 1.0, 'age': 0.42, 'muscle': 0.80, 'weight': 0.36, 'height': 0.72, 'proportions': 0.95, 'race': CAUC},
              dict(GRIM, **{'head/head-square': 0.45, 'chin/chin-prominent-incr': 0.4, 'cheek/l-cheek-bones-incr': 0.4,
                            'cheek/r-cheek-bones-incr': 0.4, 'cheek/l-cheek-inner-decr': 0.4, 'cheek/r-cheek-inner-decr': 0.4}),
              ('young_caucasian_male', 'young_lightskinned_male_diffuse.png'), 'short02', 'mindfront_eyebrows_03',
              'mindfront_eyelashes_01', 'brown', ((0.62, 0.46, 0.34), 0.0)),
    'legionary': ({'gender': 1.0, 'age': 0.68, 'muscle': 0.75, 'weight': 0.55, 'height': 0.62, 'proportions': 0.8, 'race': CAUC},
                  dict(GRIM, **{'head/head-square': 0.7, 'head/head-age-incr': 0.5, 'nose/nose-hump-incr': 0.5,
                                'chin/chin-prominent-incr': 0.3}),
                  ('middleage_caucasian_male', 'middleage_lightskinned_male_diffuse.png'), 'short01', 'mindfront_eyebrows_05',
                  'mindfront_eyelashes_01', 'bluegreen', ((0.5, 0.45, 0.42), 0.2)),
    'halden': ({'gender': 1.0, 'age': 0.70, 'muscle': 0.85, 'weight': 0.80, 'height': 0.85, 'proportions': 0.8, 'race': CAUC},
               dict(GRIM, **{'head/head-square': 0.8, 'head/head-fat-incr': 0.3, 'head/head-age-incr': 0.4,
                             'nose/nose-scale-horiz-incr': 0.3}),
               ('middleage_caucasian_male', 'middleage_lightskinned_male_diffuse.png'), 'short03', 'mindfront_eyebrows_08',
               'mindfront_eyelashes_01', 'brownlight', ((0.62, 0.42, 0.28), 0.0)),
    'wenna': ({'gender': 0.0, 'age': 0.80, 'muscle': 0.45, 'weight': 0.22, 'height': 0.55, 'proportions': 0.7, 'race': CAUC},
              dict(GRIM, **{'head/head-age-incr': 0.7, 'expression/units/caucasian/mouth-compression': 0.3}),
              ('onlytheghosts_old_eurasian_female', 'old_eurasian_female_diffuse.png'), 'elvs_reverse_french_braid_bun',
              'mindfront_eyebrows_02', 'mindfront_eyelashes_03', 'bluegreen', ((0.95, 0.93, 0.9), 0.85)),
}
macro, targets, SKINT, HAIR, BROWS, LASHES, IRIS, (HAIR_TINT, HAIR_DESAT) = SPECS[WHO]
assets = {
    'Eyes': (HU.asset('eyes', 'high-poly'), 'Eyes', 1),
    'Eyebrows': (HU.asset('eyebrows', BROWS), 'Eyebrows', 0),
    'Eyelashes': (HU.asset('eyelashes', LASHES), 'Eyelashes', 0),
    'Hair': (HU.asset('hair', HAIR), 'Hair', 0),
}
if WHO in ('teren', 'legionary'):
    assets['Boots'] = (HU.asset('clothes', 'shoes03'), 'Clothes', 0)   # CC0 MakeHuman boots, re-materialled as leather
body, arm, XA = HU.make_human(WHO.capitalize(), macro, targets, assets=assets)
for o in [body, arm] + list(XA.values()):
    for c in o.users_collection:
        c.objects.unlink(o)
    coll.objects.link(o)
EYES = {k: (Vector(c), r) for k, (c, r) in eval(arm['eyes']).items()}
bd = arm.data.bones
def jh(n):
    return bd[n].head_local.copy()
def jt(n):
    return bd[n].tail_local.copy()
HEADC = (EYES['l'][0] + EYES['r'][0]) / 2 + Vector((0, 4.5, 2.0))
ER = EYES['l'][1]

def asset_images(ob):
    """diffuse / normal images MPFB loaded for a pack asset (from its MAKESKIN material)"""
    d = {}
    for m in ob.data.materials:
        if not m or not m.node_tree:
            continue
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image:
                fp = bpy.path.abspath(n.image.filepath)
                low = os.path.basename(fp).lower()
                if 'norm' in low or 'nrm' in low:
                    d.setdefault('normal', fp)
                elif 'bump' in low:
                    continue
                else:
                    d.setdefault('diffuse', fp)
    return d

SKIN_TEX = os.path.join(HU.user_data(), 'skins', SKINT[0], SKINT[1])
SKIN_TINT = {'teren': (0.97, 0.86, 0.76), 'legionary': (0.97, 0.9, 0.84), 'halden': (1.0, 0.92, 0.86), 'wenna': (1.0, 0.97, 0.95)}[WHO]
HAIRC = HAIR_TINT
M = {
    'skin': PB.pbr_mat('M_Skin_' + WHO, tex=SKIN_TEX, tint=SKIN_TINT, rough=0.48, rough_var=0.12, sss=0.25,
                       sss_radius=(1.0, 0.4, 0.25), sss_scale=0.3, bump='pores', bump_strength=0.22, var=0.06,
                       var_scale=0.4, grime=0.12, ao_grime=False, spec=0.45),
    'leather': PB.pbr_mat('M_Leather_' + WHO, (0.36, 0.25, 0.17), rough=0.55, bump='leather', bump_strength=0.3, coat=0.15,
                          coat_rough=0.35, grime=0.4, var=0.25, var_scale=0.3),
    'leather_d': PB.pbr_mat('M_LeatherDark_' + WHO, (0.20, 0.14, 0.10), rough=0.5, bump='leather', bump_strength=0.3,
                            coat=0.12, coat_rough=0.35, grime=0.35, var=0.2),
    'cloth': PB.pbr_mat('M_Cloth_' + WHO, {'teren': (0.55, 0.49, 0.40), 'legionary': (0.55, 0.12, 0.08), 'halden': (0.40, 0.37, 0.31),
                                           'wenna': (0.34, 0.37, 0.40)}[WHO], rough=0.9, rough_var=0.05, sheen=0.6, bump='weave',
                        bump_strength=0.25, bump_scale=1.0, grime=0.5, var=0.18, var_scale=0.2),
    'cloth2': PB.pbr_mat('M_Cloth2_' + WHO, (0.30, 0.28, 0.25), rough=0.9, sheen=0.6, bump='weave', bump_strength=0.25,
                         grime=0.5, var=0.18),
    'iron': PB.pbr_mat('M_Iron_' + WHO, (0.50, 0.50, 0.51), metal=1.0, rough=0.4, rough_var=0.2, bump='hammered',
                       bump_strength=0.3, grime=0.45, var=0.2, wear=0.6),
    'bronze': PB.pbr_mat('M_Bronze_' + WHO, (0.72, 0.50, 0.30), metal=1.0, rough=0.35, bump='hammered', bump_strength=0.2,
                         grime=0.5, var=0.25, wear=0.4),
    'hide': PB.pbr_mat('M_Hide_' + WHO, (0.40, 0.31, 0.22), rough=0.92, sheen=1.0, bump='fur', bump_strength=0.5, grime=0.3,
                       var=0.3, var_scale=0.5),
    'wood': PB.pbr_mat('M_Wood_' + WHO, (0.30, 0.20, 0.13), rough=0.65, bump='wood', bump_strength=0.25, grime=0.4, var=0.2),
    'shield': PB.pbr_mat('M_ShieldPaint_' + WHO, (0.50, 0.08, 0.05), rough=0.6, bump='leather', bump_strength=0.1, grime=0.6,
                         var=0.25, var_scale=0.3),
    'emblem': PB.pbr_mat('M_Emblem_' + WHO, (0.75, 0.58, 0.32), metal=1.0, rough=0.3, bump='hammered', bump_strength=0.15,
                         grime=0.5, wear=0.5),
    'scar': PB.pbr_mat('M_Scar_' + WHO, (0.66, 0.50, 0.46), rough=0.4, sss=0.2, grime=0.0, var=0.05),
}
body.data.materials.clear()
body.data.materials.append(M['skin'])
for p in body.data.polygons:
    p.use_smooth = True
    p.material_index = 0
V.finish(body, 1, 0.5)

# pack assets: textured eyes (wet), hair cards, strand brows and lashes
eye_png = os.path.join(HU.user_data(), 'eyes', 'materials', IRIS + '_eye.png')
M['eye'] = PB.eye_mat('M_Eye_' + WHO, eye_png)
im = asset_images(XA['Hair'])
M['hair'] = PB.pbr_mat('M_Hair_' + WHO, tex=im.get('diffuse'), tint=HAIR_TINT, desat=HAIR_DESAT, normal_tex=im.get('normal'),
                       alpha_tex=True, rough=0.62, rough_var=0.12, var=0.0, grime=0.0, spec=0.3, sheen=0.4)
M['brow'] = PB.pbr_mat('M_Brow_' + WHO, (0.12, 0.09, 0.07) if WHO != 'wenna' else (0.55, 0.52, 0.5), rough=0.45, var=0.0,
                       grime=0.0)
for key, mat in (('Eyes', M['eye']), ('Hair', M['hair']), ('Eyebrows', M['brow']), ('Eyelashes', M['brow'])):
    ob = XA[key]
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    ob.visible_shadow = key in ('Hair',)
if 'Boots' in XA:
    XA['Boots'].data.materials.clear()
    XA['Boots'].data.materials.append(M['leather_d'] if LEG else M['leather'])
    for p_ in XA['Boots'].data.polygons:
        p_.use_smooth = True
    V.finish(XA['Boots'], 1, 0.35)

# ---------------------------------------------------------------- gear extracted from the body surface
GI = {g.index: g.name for g in body.vertex_groups}
def wmap(v):
    return {GI[e.group]: e.weight for e in v.groups if e.group in GI}

from mathutils.bvhtree import BVHTree
_bbm = bmesh.new(); _bbm.from_mesh(body.data); _bbm.normal_update()
BODY_BVH = BVHTree.FromBMesh(_bbm)
for _ in range(20):    # relaxed skin (no nipples/toes/abs grooves) for draped cloth
    bmesh.ops.smooth_vert(_bbm, verts=_bbm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
_bbm.normal_update()
BODY_BVH_S = BVHTree.FromBMesh(_bbm)
def extract(name, pred, off, mat, outline=0.45, sub=1, jitter=0.0, solid=0.0, smooth=0, min_frac=0.8):
    """gear from the body surface: offset, then relaxed (smoothed) so it drapes over
    anatomy instead of shrink-wrapping it, then pushed out to stay >= off above skin."""
    me = body.data.copy()
    me.materials.clear()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    for g in body.vertex_groups:
        ob.vertex_groups.new(name=g.name)
    keep = []
    for v in me.vertices:
        keep.append(pred(v.co, wmap(v)))
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.normal_update()
    nrm = [v.normal.copy() for v in bm.verts]
    bm.verts.ensure_lookup_table()
    offs = {}
    for v in bm.verts:
        j = 1.0 + jitter * (hsh(v.co.x * 0.7, v.co.y * 0.7, v.co.z * 0.7) - 0.5)
        offs[v] = off * j
        v.co = v.co + nrm[v.index] * off * j
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep[v.index]], context='VERTS')
    for _ in range(smooth * (3 if smooth >= 15 else 1)):
        inner = [v for v in bm.verts if not v.is_boundary]
        bmesh.ops.smooth_vert(bm, verts=inner, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    for v in bm.verts:
        loc, n_, i_, d_ = (BODY_BVH_VIS if smooth >= 15 else BODY_BVH).find_nearest(v.co)
        if loc is None or (smooth >= 15 and d_ > offs[v] + 1.5):
            continue
        h = (v.co - loc).dot(n_)
        lim = 0.3 if smooth >= 15 else offs[v]   # draped cloth only has to clear the skin
        if h < lim:
            v.co = loc + n_ * lim
    for f in bm.faces:
        f.material_index = 0
    bm.to_mesh(me)
    bm.free()
    if len(me.vertices) == 0:
        bpy.data.objects.remove(ob)
        return None
    if solid:
        sd = ob.modifiers.new('Thick', 'SOLIDIFY')
        sd.thickness = solid
        sd.offset = 1.0
    md = ob.modifiers.new('Armature', 'ARMATURE')
    md.object = arm
    ob.parent = arm
    V.finish(ob, sub, outline * 1.5 if outline > 0.2 else outline)
    return ob

def W(w, *names):
    return sum(w.get(n, 0.0) for n in names)

def dent(ob, amt=0.5, freq=0.35):
    for v in ob.data.vertices:
        p = v.co * freq
        d = math.sin(p.x * 1.7 + 0.3) * math.sin(p.y * 2.3 + 1.1) * math.sin(p.z * 1.9 + 2.0)
        d += 0.6 * (hsh(round(p.x, 0), round(p.y, 0), round(p.z, 0)) - 0.5)
        v.co -= v.normal * amt * d
    return ob

def along(co, a, b):
    """0..1 position of co along bone a->b (rest)."""
    d = b - a
    return (co - a).dot(d) / d.length_squared

Z_HIP = jh('pelvis').z
Z_WAIST = jh('spine_02').z - 3
Z_CHEST = jh('spine_03').z
Z_NECK = jh('neck_01').z
Z_KNEE = (jh('calf_l').z)
Z_ANKLE = jh('foot_l').z

# ---------------------------------------------------------------- strand hair (beard / stubble) as real hair curves
ex = EYES['l'][0]
nose_z = ex.z - ER * 3.0
sg_ = body.vertex_groups['scalp'].index
spts = [(v.co.copy(), v.normal.copy()) for v in body.data.vertices if any(e.group == sg_ and e.weight > 0.6 for e in v.groups)]

def hair_mat(name, melanin, redness=0.3, rough=0.35, grey=0.0):
    m = V.new_mat(name)
    g = V.NT(m)
    hb = g.node('ShaderNodeBsdfHairPrincipled')
    try:
        hb.parametrization = 'MELANIN'
    except Exception:
        pass
    hb.inputs['Melanin'].default_value = melanin
    hb.inputs['Melanin Redness'].default_value = redness
    hb.inputs['Roughness'].default_value = rough
    try:
        hb.inputs['Random Color'].default_value = 0.15
        hb.inputs['Random Roughness'].default_value = 0.2
    except Exception:
        pass
    if grey:
        # white strands mixed in (age)
        inf = g.node('ShaderNodeHairInfo')
        wh = g.node('ShaderNodeBsdfHairPrincipled')
        try:
            wh.parametrization = 'MELANIN'
        except Exception:
            pass
        wh.inputs['Melanin'].default_value = 0.05
        wh.inputs['Roughness'].default_value = rough
        mx = g.node('ShaderNodeMixShader')
        g.link(g.math('LESS_THAN', inf.outputs['Random'], grey), mx.inputs[0])
        g.link(hb.outputs[0], mx.inputs[1])
        g.link(wh.outputs[0], mx.inputs[2])
        sh = mx.outputs[0]
    else:
        sh = hb.outputs[0]
    out = g.node('ShaderNodeOutputMaterial')
    g.link(sh, out.inputs['Surface'])
    return m

def strands(name, pred, density, length, radius, mat, droop=0.6, curl=0.15, pts_n=5, len_var=0.4, bone='head', dirf=None, lift=0.0, lenf=None, src=None, follow=None):
    """grow hair curves from body (or src mesh) faces whose verts all pass pred(co, w)."""
    me = (src or body).data
    roots = []
    for p in me.polygons:
        vs = [me.vertices[i] for i in p.vertices]
        if not all(pred(v.co, wmap(v)) for v in vs):
            continue
        n_ = int(p.area * density + random.random())
        for _ in range(n_):
            a, b = random.random(), random.random()
            if a + b > 1:
                a, b = 1 - a, 1 - b
            v0, v1, v2 = vs[0].co, vs[1].co, vs[2].co
            co = v0 + (v1 - v0) * a + (v2 - v0) * b
            if len(vs) == 4 and random.random() < 0.5:
                v3 = vs[3].co
                co = v0 + (v2 - v0) * a + (v3 - v0) * b
            roots.append((co, p.normal.copy()))
    if not roots:
        return None
    cv = bpy.data.hair_curves.new(name)
    cv.add_curves([pts_n] * len(roots))
    pos = []
    for k, (co, n) in enumerate(roots):
        L = length * (1 - len_var * random.random()) * (lenf(co) if lenf else 1.0)
        d = dirf(co, n) if dirf else (n * (1 - droop) + Vector((0, 0, -1)) * droop).normalized()
        q = Vector((random.random() - 0.5, random.random() - 0.5, random.random() - 0.5)) * curl
        p_ = co - n * 0.03
        for i in range(pts_n):
            t = i / (pts_n - 1)
            pos.append(p_.copy())
            nz = noise.noise_vector(co * 0.7 + Vector((0, 0, t * 2.0))) * curl
            # lift fades along the strand so hair arcs off the scalp then lies down
            if follow is not None:      # lie along the skull: re-aim each step on the sphere's tangent plane
                r0 = (co - follow).length + lift
                nn = (p_ - follow).normalized()
                d = dirf(p_, nn)
                p_ = p_ + (d + nz * 0.5).normalized() * (L / (pts_n - 1))
                hl = lift * (0.6 + 0.8 * t)
                loc, n2, _i, _d = BODY_BVH.find_nearest(p_)
                if loc is not None and (p_ - loc).dot(n2) < hl:
                    p_ = loc + n2 * hl
                continue
            p_ = p_ + (d + q * t + nz + n * lift * (1 - t)).normalized() * (L / (pts_n - 1))
    for i, p in enumerate(pos):
        cv.position_data[i].vector = p
    try:
        ra = cv.attributes.get('radius') or cv.attributes.new('radius', 'FLOAT', 'POINT')
        for k in range(len(roots)):
            for i in range(pts_n):
                ra.data[k * pts_n + i].value = radius * (1.0 - 0.8 * i / (pts_n - 1))
    except Exception as e:
        print('radius attr', e)
    cv.materials.append(mat)
    ob = bpy.data.objects.new(name, cv)
    coll.objects.link(ob)
    ob.parent = arm
    ob.parent_type = 'BONE'
    ob.parent_bone = bone
    bpy.context.view_layer.update()
    ob.matrix_world = Matrix.Identity(4)
    print('strands', name, len(roots))
    return ob

MEL = {'teren': (0.92, 0.2), 'legionary': (0.6, 0.3), 'halden': (0.9, 0.25), 'wenna': (0.6, 0.1)}[WHO]
if WHO != 'wenna':
    beard = WHO == 'halden'
    def stub(co, w):
        if W(w, 'head') < 0.5 or W(w, 'lips') > 0.3:
            return False
        if co.y > HEADC.y + (0.5 if beard else 0.2):
            return False
        top = nose_z + (1.0 if beard else -0.8)
        if abs(co.x) < ER * 1.3:
            top = nose_z - 0.5
        return co.z < top and co.z > jh('neck_01').z - (2.0 if beard else 0.5)
    hm_ = hair_mat('M_BeardHair_' + WHO, MEL[0], MEL[1], 0.4, grey=0.25 if WHO in ('halden', 'legionary') else 0.0)
    if beard:
        strands('Beard', stub, 85, 2.3, 0.009, hm_, droop=0.85, curl=0.7, pts_n=8, len_var=0.5)
    else:
        strands('Stubble', stub, 140 if LEG else 110, 0.12 if T else 0.18, 0.006, hm_, droop=0.3, curl=0.3, pts_n=3)

# scalp hair as real strands for the renders (the fitted pack hair cards stay for UE)
SCALP = {'teren': (120, 3.6, 0.55, 0.0), 'halden': (90, 3.0, 0.45, 0.3)}.get(WHO)
if SCALP:
    crown = HEADC + Vector((0, 7.0, 8.0))
    def flow(co, n):
        f = co - crown
        f = f - n * f.dot(n)
        if f.length < 1e-3:
            f = Vector((0, 1, 0))
        f = (f.normalized() + Vector((0, 0, -0.2))).normalized()
        return f
    hm2 = hair_mat('M_ScalpHair_' + WHO, MEL[0], MEL[1], 0.35, grey=SCALP[3])
    hs_ = strands('ScalpHair', lambda co, w: W(w, 'scalp') > 0.3 or (W(w, 'head') > 0.5 and co.z > ex.z + ER * 2.6 and co.y > ex.y),
                  SCALP[0], SCALP[1], 0.0045, hm2, curl=0.25, pts_n=7, len_var=0.5, dirf=flow, lift=SCALP[2],
                  lenf=lambda co: 0.3 + 0.7 * max(0.0, min(1.0, (co.z - ex.z - ER * 1.5) / (ER * 4.0))))
    if hs_:
        XA['Hair'].hide_render = True
if LEG:
    XA['Hair'].hide_render = True       # under the galea
if WHO == 'wenna':   # grey hair drawn back into a knot: strands converge on the bun, bun wound from strands
    knot = HEADC + Vector((0, 9.0, 4.5))
    def toknot(co, n):
        f = knot - co
        f = f - n * f.dot(n)
        return f.normalized() if f.length > 1e-3 else n
    hmw = hair_mat('M_ScalpHair_wenna', MEL[0], MEL[1], 0.3, grey=0.6)
    strands('ScalpHair', lambda co, w: W(w, 'scalp') > 0.3 or (W(w, 'head') > 0.5 and co.z > ex.z + ER * 2.8 and co.y > ex.y),
            140, 1.0, 0.004, hmw, curl=0.12, pts_n=12, len_var=0.05, dirf=toknot, lift=0.35, follow=HEADC + Vector((0, 1.5, 0)),
            lenf=lambda co: max(3.0, min(16.0, (knot - co).length * 1.02)))
    bun = V.ellipsoid('HairBun', knot, (4.3, 3.6, 3.9), mat=PB.pbr_mat('M_BunCore', (0.42, 0.40, 0.38), rough=0.6, grime=0.0, var=0.0),
                      coll=coll, u=20, v=14)
    V.rigid(bun, arm, 'head')
    strands('BunHair', lambda co, w: True, 70, 3.0, 0.004, hmw, curl=0.2, pts_n=6, len_var=0.3,
            dirf=lambda co, n: n.cross((co - knot).cross(Vector((0, 1, 0))) + Vector((0, 0, 0.001))).normalized() * 0.0 + (co - knot).cross(Vector((0.3, 1, 0.2))).normalized(),
            lift=0.15, src=bun)
    XA['Hair'].hide_render = True

# a scar as a raised welt (no ink strokes on faces any more: realism first)
bpy.context.view_layer.update()
def on_face(x, z):
    ok, loc, nrm, _ = body.ray_cast(Vector((x, -80, z)), Vector((0, 1, 0)))
    return loc, nrm.normalized()
def stroke(name, x, z, length, roll, w=0.11, mat=None, lift=0.08):
    loc, n = on_face(x, z)
    t = Vector((0, 0, 1)).cross(n).normalized()
    if t.x < 0:
        t = -t
    bv = n.cross(t).normalized()
    if bv.z < 0:
        bv = -bv
    a_ = math.radians(90 - roll)
    d = (t * math.cos(a_) + bv * math.sin(a_)).normalized()
    xa = n.cross(d).normalized()
    R = Matrix((xa, n, d)).transposed()
    ob = V.ellipsoid(name, (0, 0, 0), (w, 0.06, length), mat=mat, coll=coll, u=10, v=8)
    for vt in ob.data.vertices:
        vt.co = loc + n * lift + R @ vt.co
    V.rigid(ob, arm, 'head')
    return ob
if False:
    sx = {'teren': (ER * 1.3, ex.z - ER * 1.0, 14), 'legionary': (-ER * 2.4, ex.z + ER * 0.3, -32), 'halden': (-ER * 0.3, ex.z + ER * 2.6, 70)}[WHO]
    stroke('Scar', sx[0], sx[1], ER * 1.1, sx[2], w=0.2, mat=M['scar'], lift=-0.04)

# ---------------------------------------------------------------- cloth folds (sculpted displacement)
def folds(ob, amp=0.8, sx=0.22, sz=0.06, seed=0.0, hang=True):
    """vertical hanging folds + horizontal compression ripples, displaced along normals"""
    if ob is None:
        return
    me = ob.data
    me.update()
    zs = [v.co.z for v in me.vertices]
    z0, z1 = min(zs), max(zs)
    for v in me.vertices:
        c = v.co
        h = (z1 - c.z) / max(1e-3, z1 - z0)
        f = noise.noise(Vector((c.x * sx + seed, c.y * sx, c.z * sz)))
        f = 1.0 - 2.0 * abs(f)                     # ridged: sharp crests, soft troughs
        r = noise.noise(Vector((c.x * 0.1, c.y * 0.1 + seed, c.z * 0.5))) * 0.35
        k = (0.35 + 0.65 * h) if hang else 1.0
        v.co = c + v.normal * amp * max(0.0, 0.5 * (f + 1.0) * k + 0.5 * r)
    me.update()

# clothing and armour ---------------------------------------------------------
def torso(co, w, sleeve=0.35, top=None):
    if co.z < Z_HIP - 2:
        return False
    if W(w, 'head', 'neck_01') > 0.4:
        return False
    if top and co.z > top:
        return False
    t = W(w, 'pelvis', 'spine_01', 'spine_02', 'spine_03', 'clavicle_l', 'clavicle_r')
    if t > 0.45:
        return True
    for s in ('l', 'r'):
        if W(w, 'upperarm_' + s) > 0.3 and along(co, jh('upperarm_' + s), jh('lowerarm_' + s)) < sleeve:
            return True
    return False

def skirt(name, z0, z1, flare, mat, rag=4.0):
    pts = [v.co for v in body.data.vertices if abs(v.co.z - z0) < 2.0 and abs(v.co.x) < 30]
    rx = max(abs(p.x) for p in pts) + 3.0
    ry = (max(p.y for p in pts) - min(p.y for p in pts)) / 2 + 1.5
    cy = (max(p.y for p in pts) + min(p.y for p in pts)) / 2
    rings = []
    n = 6
    for i in range(n + 1):
        t = i / n
        z = z0 + (z1 - z0) * t
        rings.append(((0, cy, z), rx * (1 + flare * t ** 1.2), ry * (1 + flare * 1.3 * t ** 1.2),
                      (lambda a, t=t: 1 + 0.03 * t * math.sin(9 * a) + 0.02 * t * math.sin(23 * a + 1))))
    ob = V.loft(name, rings, segs=40, mat=mat, coll=coll, caps=False)
    for v in ob.data.vertices:
        if v.co.z < z1 + 1:
            v.co.z -= rag * hsh(round(v.co.x, 0), round(v.co.y, 0))
    sd = ob.modifiers.new('Thick', 'SOLIDIFY'); sd.thickness = 0.6
    V.skin(ob, arm, ['pelvis', 'thigh_l', 'thigh_r'], power=3, keep=3)
    V.finish(ob, 1, 0.35)
    return ob

def band(name, z, h, mat, off=1.2, outline=0.3):
    return extract(name, lambda co, w: abs(co.z - z) < h / 2 and W(w, 'pelvis', 'spine_01', 'spine_02') > 0.3, off, mat, outline)

def limb(name, bone, nxt, a0, a1, off, mat, outline=0.3, stripes=None, front=None):
    A, B = jh(bone), jh(nxt)
    def pr(co, w):
        if W(w, bone) < 0.35:
            return False
        t = along(co, A, B)
        if not (a0 < t < a1):
            return False
        if front is not None and co.y > A.y + front:
            return False
        if stripes:
            return (t * stripes) % 1.0 < 0.82
        return True
    return extract(name, pr, off, mat, outline)

def boots(mat, h=16):
    for s in ('l', 'r'):
        extract('Boot_' + s, lambda co, w, s=s: (W(w, 'foot_' + s, 'ball_' + s) > 0.4 or (W(w, 'calf_' + s) > 0.4 and co.z < Z_ANKLE + h)),
                1.3, mat, 0.35, jitter=0.3)
        # leather wraps
        for i in range(3):
            z = Z_ANKLE + 4 + i * 4.5
            extract('BootWrap_%s%d' % (s, i), lambda co, w, s=s, z=z: W(w, 'calf_' + s) > 0.4 and abs(co.z - z - 0.1 * co.y) < 0.9,
                    1.25, M['leather_d'], 0.15, sub=0)

def hide_body(pred):
    me = body.data
    ok = [pred(v.co, wmap(v)) for v in me.vertices]
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    dead = [f for f in bm.faces if all(ok[v.index] for v in f.verts)]
    bmesh.ops.delete(bm, geom=dead, context='FACES_ONLY')
    bm.to_mesh(me); bm.free()
    print('hid', len(dead), 'body faces')
def under(co, w):
    if W(w, 'head', 'neck_01') > 0.05:
        return False
    if WHO != 'legionary' and torso(co, w, 0.2) and co.z > Z_HIP:
        return True
    for s in ('l', 'r'):
        if W(w, 'foot_' + s, 'ball_' + s) > 0.2 or (W(w, 'calf_' + s) > 0.5 and co.z < Z_ANKLE + 9):
            return True
        if T and W(w, 'thigh_' + s, 'calf_' + s) > 0.9 and Z_ANKLE + 13 < co.z < Z_KNEE + 13:
            return True
    return False
_vis = bmesh.new(); _vis.from_mesh(body.data)
_okv = [under(v.co, wmap(v)) for v in body.data.vertices]
bmesh.ops.delete(_vis, geom=[f for f in _vis.faces if all(_okv[v.index] for v in f.verts)], context='FACES_ONLY')
BODY_BVH_VIS = BVHTree.FromBMesh(_vis)
if WHO in ('teren', 'halden', 'wenna'):
    extract('Tunic', lambda co, w: torso(co, w, 0.42 if WHO == 'wenna' else 0.3), 1.5, M['cloth'], 0.32, jitter=0.25)
if WHO == 'halden':
    # leather smith's apron with shoulder straps
    extract('Apron', lambda co, w: co.y < jh('spine_03').y - 2 and Z_HIP - 4 < co.z < Z_CHEST + 6 and abs(co.x) < 15 and torso(co, w), 1.3,
            M['leather'], 0.35, jitter=0.3)
    for s in (1, -1):
        extract('ApronStrap_%d' % s, lambda co, w, s=s: torso(co, w, 0.0) and abs(co.x - s * 9) < 2.2 and co.z > Z_CHEST, 1.5, M['leather_d'], 0.2)
if WHO == 'wenna':
    extract('Shawl', lambda co, w: torso(co, w, 0.2) and co.z > Z_CHEST - 6, 1.6, M['cloth2'], 0.35, jitter=0.5)

if T:
    skirt('TunicSkirt', Z_HIP + 4, Z_KNEE + 15, 0.32, M['cloth'])
    band('Belt', Z_HIP + 6, 6.5, M['leather'], 1.4)
    for s in ('l', 'r'):
        extract('Trousers_' + s, lambda co, w, s=s: W(w, 'thigh_' + s, 'calf_' + s) > 0.45 and Z_ANKLE + 10 < co.z < Z_KNEE + 16, 1.3, M['cloth2'], 0.3)
    sp = jh('upperarm_l')
    for k in range(3):
        pl = V.ellipsoid('Pauldron_l%d' % k, sp + Vector((-(4 - k * 2.6), 0.5, 4.8 - k * 3.4)),
                         (9.8 - k * 0.6, 9.2, 4.4), rot=(0, 22 + k * 15, 0), mat=M['iron'], coll=coll, u=24, v=12)
        bm = bmesh.new(); bm.from_mesh(pl.data); bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < sp.z - 3 - k * 3.4], context='VERTS')
        bm.to_mesh(pl.data); bm.free()
        sd = pl.modifiers.new('Thick', 'SOLIDIFY'); sd.thickness = 0.35
        V.rigid(pl, arm, 'upperarm_l' if k > 0 else 'clavicle_l')
        dent(pl, 0.25, 0.5)
        V.finish(pl, 1, 0.4)
    # leather strap holding the pauldron across the chest
    extract('PauldronStrap', lambda co, w: torso(co, w, 0.0) and abs((co.z - Z_CHEST - 4) + (co.x - 4) * 0.9) < 1.6 and co.x > -6, 1.9, M['leather_d'], 0.2)
    mn = limb('Manica_r', 'lowerarm_r', 'hand_r', 0.08, 0.92, 1.1, M['iron'], stripes=7)
    dent(mn, 0.3, 0.5)
    limb('Wrap_l', 'lowerarm_l', 'hand_l', 0.35, 0.98, 0.5, M['cloth2'], stripes=11)
    extract('Baldric', lambda co, w: torso(co, w, 0.0) and abs((co.z - Z_HIP) - (co.x + 14) * 1.15) < 2.4 and co.z > Z_HIP + 8, 1.0, M['leather_d'], 0.25)
    gr = limb('Greave_l', 'calf_l', 'foot_l', 0.18, 0.78, 2.1, M['iron'], front=-1.0)
    dent(gr, 0.3, 0.5)
    kc = V.ellipsoid('KneeCop_l', jh('calf_l') + Vector((0, -6.2, 0.5)), (4.6, 2.2, 5.0), mat=M['iron'], coll=coll)
    V.rigid(kc, arm, 'thigh_l'); dent(kc, 0.3, 0.6); V.finish(kc, 1, 0.3)
    # smith's hammer at the left hip
    hp = jh('thigh_l') + Vector((9, -2, -4))
    hh = V.cylinder('HammerHaft', hp + Vector((0, 0, 8)), hp + Vector((1.5, 1, -24)), 1.1, mat=M['wood'], coll=coll)
    hd = V.box('HammerHead', hp + Vector((0, 0, 10)), (3.2, 9.5, 3.4), mat=M['iron'], coll=coll, bevel=0.5)
    for o in (hh, hd):
        V.rigid(o, arm, 'pelvis'); V.finish(o, 0, 0.25)

if LEG:
    extract('Tunic', lambda co, w: torso(co, w, 0.42), 0.9, M['cloth'], 0.32, jitter=0.2)
    skirt('TunicSkirt', Z_HIP + 4, Z_KNEE + 14, 0.22, M['cloth'])
    z_arm = jh('upperarm_l').z
    TORSO = ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'clavicle_l', 'clavicle_r')
    tpts = [(v.co.copy(), W(wmap(v), *TORSO)) for v in body.data.vertices]
    def section(z, dz=1.6, n=36):
        pts = [c for c, t in tpts if abs(c.z - z) < dz and t > 0.4]
        cx = sum(p.x for p in pts) / len(pts); cy = sum(p.y for p in pts) / len(pts)
        rad = [0.0] * n
        for p in pts:
            a_ = math.atan2(p.y - cy, p.x - cx) % (2 * math.pi)
            i = int(a_ / (2 * math.pi) * n) % n
            rad[i] = max(rad[i], math.hypot(p.x - cx, p.y - cy))
        for _ in range(2):
            rad = [max(rad[i], 0.5 * (rad[i - 1] + rad[(i + 1) % n])) for i in range(n)]
        return Vector((cx, cy, z)), rad
    def hoop(name, z, h, off, mat, bones):
        bm = bmesh.new()
        rows = []
        for zz in (z, z + h):
            c, rad = section(zz)
            n = len(rad)
            row = []
            for i in range(n):
                a_ = 2 * math.pi * (i + 0.5) / n
                r = rad[i] + off
                row.append(bm.verts.new((c.x + r * math.cos(a_), c.y + r * math.sin(a_), zz)))
            rows.append(row)
        n = len(rows[0])
        for i in range(n):
            bm.faces.new((rows[0][i], rows[0][(i + 1) % n], rows[1][(i + 1) % n], rows[1][i]))
        ob = V.bm_to_obj(name, bm, mat, coll)
        sd = ob.modifiers.new('Thick', 'SOLIDIFY'); sd.thickness = 0.5
        V.skin(ob, arm, bones, power=3, keep=2)
        dent(ob, 0.25, 0.5)
        V.finish(ob, 1, 0.4)
        return ob
    zz = Z_WAIST - 4
    i = 0
    while zz < z_arm - 6:
        hoop('LoricaHoop_%d' % i, zz, 5.0, 2.4 + 0.25 * (i % 2), M['iron'], ['spine_01', 'spine_02', 'spine_03'])
        zz += 5.6
        i += 1
    for s in ('l', 'r'):
        sg = 1 if s == 'l' else -1
        sp = jh('upperarm_' + s)
        for k in range(4):
            pl = V.ellipsoid('ShoulderPlate_%s%d' % (s, k), sp + Vector((-sg * (5 - k * 2.6), 0.5, 4.5 - k * 3.2)),
                             (9.5 - k * 0.6, 9.0, 4.2), rot=(0, sg * (20 + k * 14), 0), mat=M['iron'], coll=coll, u=20, v=10)
            cut_ = [v for v in pl.data.vertices if v.co.z < sp.z - 3 - k * 3.4]
            bm = bmesh.new(); bm.from_mesh(pl.data)
            bm.verts.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.verts[v.index] for v in cut_], context='VERTS')
            bm.to_mesh(pl.data); bm.free()
            V.rigid(pl, arm, 'upperarm_' + s if k > 1 else 'clavicle_' + s)
            dent(pl, 0.3, 0.5)
            V.finish(pl, 1, 0.4)
    band('Cingulum', Z_HIP + 5, 5.0, M['leather_d'], 2.6)
    for i in range(5):
        x = -6 + i * 3
        ap = V.box('ApronStrap', (x, jh('pelvis').y - 12.5, Z_HIP - 6), (1.6, 0.5, 20), mat=M['leather_d'], coll=coll)
        V.rigid(ap, arm, 'pelvis'); V.finish(ap, 0, 0.12)
    # galea: dome, brow band, neck guard, cheek guards, ragged crest
    hel = extract('Galea', lambda co, w: W(w, 'head') > 0.5 and co.z > ex.z + ER * 1.9 and co.y > ex.y - 3, 1.7, M['iron'], 0.35)
    dent(hel, 0.35, 0.4)
    extract('GaleaBand', lambda co, w: W(w, 'head') > 0.5 and abs(co.z - (ex.z + ER * 2.3)) < 0.9, 2.3, M['bronze'], 0.2)
    ng = extract('NeckGuard', lambda co, w: W(w, 'head', 'neck_01') > 0.5 and co.y > HEADC.y + 2 and ex.z - ER * 3 < co.z < ex.z + ER * 2.4,
                 2.4, M['iron'], 0.35)
    for s in (1, -1):
        extract('CheekGuard_%d' % s, lambda co, w, s=s: W(w, 'head') > 0.5 and co.x * s > ER * 2.9 and ex.z - ER * 4.6 < co.z < ex.z - ER * 0.6
                and ex.y + 2.5 < co.y < HEADC.y + 2, 1.4, M['bronze'], 0.3)
    top = max(c.z for c, n in spts)
    cr = V.box('Crest', Vector((0, HEADC.y + 1.0, top + 3.2)), (1.8, 16, 8), mat=M['leather_d'], coll=coll, bevel=0.6)
    for v in cr.data.vertices:
        if v.co.z > top + 6:
            v.co.z += 2.5 * hsh(round(v.co.y, 0), 1) - 1.0
    V.rigid(cr, arm, 'head'); V.finish(cr, 1, 0.3)

# ---------------------------------------------------------------- hide skin under clothing (no poke-through; fewer tris in UE)
hide_body(under)

# ---------------------------------------------------------------- rig + pose
err = 0.0
pb = arm.pose.bones
CT = V.CTRL_PREFIX
DIR = {s: (jt('hand_' + s) - jh('hand_' + s)).normalized() for s in ('l', 'r')}
if FULL:
    err = V.build_control_rig(arm)
for b in pb:
    b.rotation_mode = 'QUATERNION'

def curl(s, deg=50, thumb=0.6):
    """close a hand: flex each finger about the axis across its knuckles toward the palm
    (pose rotations accumulate down the chain)."""
    sg = 1 if s == 'r' else -1
    side = (jh('index_01_' + s) - jh('pinky_01_' + s)).normalized()
    for f in ('index', 'middle', 'ring', 'pinky'):
        fd = (jt('%s_01_%s' % (f, s)) - jh('%s_01_%s' % (f, s))).normalized()
        n = side.cross(fd).normalized() * sg            # palm normal
        ax = fd.cross(n).normalized()
        for i, k in ((1, 0.85), (2, 1.0), (3, 0.7)):
            V.set_world_rot(pb['%s_0%d_%s' % (f, i, s)], V.qrot(ax, deg * k))
    td = (jt('thumb_02_' + s) - jh('thumb_02_' + s)).normalized()
    fd = (jt('middle_01_' + s) - jh('middle_01_' + s)).normalized()
    n = side.cross(fd).normalized() * sg
    for nm in ('thumb_02_', 'thumb_03_'):
        V.set_world_rot(pb[nm + s], V.qrot(td.cross(n).normalized(), deg * thumb))

def hand_q(s, tdir, up_hint):
    """orient the hand so its length axis points along tdir"""
    return V.q_from_pairs(DIR[s], Vector(tdir).normalized(), Vector((0, -1, 0)), Vector(up_hint).normalized())

SWORD = {}
if T:
    V.set_world_loc(pb['pelvis'], (2, -6, -12))
    V.set_world_rot(pb['pelvis'], V.qrot((0, 0, 1), -16) @ V.qrot((0, 1, 0), -4))
    V.set_world_rot(pb['spine_01'], V.qrot((1, 0, 0), 6))
    V.set_world_rot(pb['spine_02'], V.qrot((1, 0, 0), 5) @ V.qrot((0, 0, 1), -10))
    V.set_world_rot(pb['spine_03'], V.qrot((1, 0, 0), 4) @ V.qrot((0, 0, 1), -12))
    V.set_world_rot(pb['head'], V.qrot((0, 0, 1), 22) @ V.qrot((1, 0, 0), -6))
    V.set_world_loc(pb[CT + 'foot_l'], (8, -36, 0))
    V.set_world_rot(pb[CT + 'foot_l'], V.qrot((0, 0, 1), 18))
    V.set_world_loc(pb[CT + 'foot_r'], (-14, 30, 4))
    V.set_world_rot(pb[CT + 'foot_r'], V.qrot((0, 0, 1), -40) @ V.qrot((1, 0, 0), 22))
    V.set_world_loc(pb[CT + 'knee_l'], (12, -15, 0))
    V.set_world_loc(pb[CT + 'knee_r'], (-30, 5, 0))
    wr = Vector((-30, 12, 156))
    V.pose_hand(arm, 'r', wr, hand_q('r', (-0.3, 0.2, 0.93), (-0.4, -0.9, 0)))
    V.set_world_loc(pb[CT + 'elbow_r'], (-35, 20, 30))
    V.pose_hand(arm, 'l', (28, -44, 124), hand_q('l', (0.2, -0.9, 0.35), (0.3, 0.2, 0.9)))
    V.set_world_loc(pb[CT + 'elbow_l'], (25, 0, -30))
    curl('r', 52); curl('l', 18, 0.2)
    SWORD = dict(dir=Vector((0.28, 0.55, 0.79)))
elif LEG:
    V.set_world_loc(pb['pelvis'], (0, -2, -12))
    V.set_world_rot(pb['pelvis'], V.qrot((0, 0, 1), -18))
    V.set_world_rot(pb['spine_01'], V.qrot((1, 0, 0), 7))
    V.set_world_rot(pb['spine_02'], V.qrot((1, 0, 0), 6) @ V.qrot((0, 0, 1), 4))
    V.set_world_rot(pb['spine_03'], V.qrot((1, 0, 0), 4) @ V.qrot((0, 0, 1), 6))
    V.set_world_rot(pb['head'], V.qrot((0, 0, 1), 10) @ V.qrot((1, 0, 0), -8))
    V.set_world_loc(pb[CT + 'foot_l'], (6, -32, 0))
    V.set_world_rot(pb[CT + 'foot_l'], V.qrot((0, 0, 1), 20))
    V.set_world_loc(pb[CT + 'foot_r'], (-10, 28, 3))
    V.set_world_rot(pb[CT + 'foot_r'], V.qrot((0, 0, 1), -35) @ V.qrot((1, 0, 0), 16))
    V.set_world_loc(pb[CT + 'knee_l'], (12, -10, 0))
    V.set_world_loc(pb[CT + 'knee_r'], (-30, 5, 0))
    V.pose_hand(arm, 'r', (-30, 4, 106), hand_q('r', (-0.5, -0.6, 0.2), (0, 0, 1)))
    V.set_world_loc(pb[CT + 'elbow_r'], (-30, 35, 0))
    V.pose_hand(arm, 'l', (26, -36, 88), hand_q('l', (0.1, -1, 0.1), (-1, 0, 0.2)))
    V.set_world_loc(pb[CT + 'elbow_l'], (35, -10, -25))
    curl('r', 52); curl('l', 50)
    SWORD = dict(dir=Vector((-0.7, 0.45, 0.55)))
else:
    # bust portraits: relaxed arms, a slight turn and a hard look
    for s, sg in (('l', 1), ('r', -1)):
        V.set_world_rot(pb['upperarm_' + s], V.qrot((0, 1, 0), 22 * sg))
    V.set_world_rot(pb['neck_01'], V.qrot((0, 0, 1), -6))
    V.set_world_rot(pb['head'], V.qrot((0, 0, 1), -10) @ V.qrot((1, 0, 0), -4))
bpy.context.view_layer.update()

def palm(s):
    m = arm.matrix_world @ pb['weapon_' + s].matrix
    return m.translation, m.to_3x3()

if FULL:
    gm = {
        'blade': ink('M_Ink_Gladius_Blade', (0.62, 0.64, 0.65), base=P.blade_base, metal=True, grime=0.55, grime_scale=4.0),
        'wood': ink('M_Ink_Gladius_Walnut', (0.30, 0.20, 0.14), grime=0.4, grime_scale=4.0),
        'bone': ink('M_Ink_Gladius_Bone', (0.66, 0.60, 0.50), grime=0.7, grime_scale=4.0),
        'bronze': ink('M_Ink_Gladius_Bronze', (0.48, 0.40, 0.27), metal=True, grime=0.4, grime_scale=4.0),
        'mark': I.ink_mat('M_Ink_ForgeMark_' + WHO, EMBER, glow=True) if T else V.flat_mat('M_Ink_Mark', I.INK),
    }
    gl = P.build_gladius(coll, gm, prefix='SM_Gladius_Father' if T else 'SM_Gladius_Legion', outline=0.25)
    # grip runs through the closed fist: centre of the finger ring, axis pinky -> index
    def P_(n, tail=False):
        b = pb[n]
        return arm.matrix_world @ (b.tail if tail else b.head)
    pos = (P_('weapon_r') + P_('middle_02_r') + P_('middle_03_r') + P_('middle_03_r', True) + P_('index_02_r') + P_('ring_02_r')) / 6
    bd_ = (P_('index_01_r') - P_('pinky_01_r')).normalized()
    side = (P_('middle_01_r') - P_('hand_r'))
    side = (side - bd_ * side.dot(bd_)).normalized()
    fwd = bd_.cross(side).normalized()
    Mw = Matrix.Translation(pos - bd_ * 0.6) @ Matrix((side, fwd, bd_)).transposed().to_4x4()
    for o in gl:
        if not T and 'Forge' in o.name:
            bpy.data.objects.remove(o)
            continue
        o.matrix_world = Mw
        bpy.context.view_layer.update()
        mw = o.matrix_world.copy()
        o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = 'weapon_r'
        bpy.context.view_layer.update()
        o.matrix_world = mw
if LEG:
    sh_parts = P.build_scutum(coll, {'wood': M['wood'], 'bronze': M['bronze'], 'iron': M['iron'], 'shield': M['shield'],
                                     'emblem': M['emblem']}, outline=0.5)
    for o in sh_parts:
        if o.name.startswith('SM_Scutum_Board'):
            dent(o, 0.4, 0.25)
    pos, _ = palm('l')
    Wm = Matrix.Translation(pos + Vector((0, -7, 0))) @ Matrix.Rotation(math.radians(-14), 4, 'Z')
    for o in sh_parts:
        o.matrix_world = Wm
        bpy.context.view_layer.update()
        mw = o.matrix_world.copy()
        o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = 'shield_l'
        bpy.context.view_layer.update()
        o.matrix_world = mw

# ---------------------------------------------------------------- loose torso drape: fill pec/abs valleys from the body's slice hulls
_TORSO = ('pelvis', 'spine_01', 'spine_02', 'spine_03')
_tp = [v.co.copy() for v in body.data.vertices if W(wmap(v), *_TORSO) > 0.4]
_SEC = {}
def slice_hull(z, n=48):
    k = int(round(z / 2.0))
    if k in _SEC:
        return _SEC[k]
    pts = [p for p in _tp if abs(p.z - k * 2.0) < 1.6]
    if len(pts) < 8:
        _SEC[k] = None
        return None
    cx = sum(p.x for p in pts) / len(pts); cy = sum(p.y for p in pts) / len(pts)
    rad = [0.0] * n
    for p in pts:
        i = int((math.atan2(p.y - cy, p.x - cx) % (2 * math.pi)) / (2 * math.pi) * n) % n
        rad[i] = max(rad[i], math.hypot(p.x - cx, p.y - cy))
    for _ in range(3):
        rad = [max(rad[i], 0.5 * (rad[i - 1] + rad[(i + 1) % n])) for i in range(n)]
    rad = [sum(rad[(i + d) % n] for d in range(-3, 4)) / 7.0 for i in range(n)]
    _SEC[k] = (cx, cy, rad)
    return _SEC[k]
def hull_drape(ob, z0, z1, off):
    if ob is None:
        return
    for v in ob.data.vertices:
        if not (z0 < v.co.z < z1):
            continue
        h = slice_hull(v.co.z)
        if not h:
            continue
        cx, cy, rad = h
        n = len(rad)
        a_ = math.atan2(v.co.y - cy, v.co.x - cx) % (2 * math.pi)
        f = a_ / (2 * math.pi) * n - 0.5
        i0 = int(math.floor(f)) % n
        t = f - math.floor(f)
        rh = rad[i0] * (1 - t) + rad[(i0 + 1) % n] * t + off
        d = math.hypot(v.co.x - cx, v.co.y - cy)
        if d < rh:
            v.co.x = cx + (v.co.x - cx) * rh / max(d, 1e-3)
            v.co.y = cy + (v.co.y - cy) * rh / max(d, 1e-3)
    ob.data.update()
_arm_z = min(jh('upperarm_l').z, jh('upperarm_r').z) + 1
_DR = (('TunicSkirt', None), ('Tunic', 1.4), ('Belt', 3.2), ('Baldric', 3.0), ('PauldronStrap', 3.4), ('ApronStrap', 3.4),
       ('Apron', 2.9), ('Shawl', 3.0), ('Cingulum', 3.4))
for o in list(coll.objects):
    if o.type != 'MESH':
        continue
    for pre, off_ in _DR:
        if o.name.startswith(pre):
            if off_:
                hull_drape(o, Z_HIP - 3, _arm_z, off_)
            break

# ---------------------------------------------------------------- sculpted folds on the cloth
for o in list(coll.objects):
    if o.type != 'MESH':
        continue
    if o.name.startswith(('Tunic', 'Shawl')) and not o.name.startswith('TunicSkirt'):
        folds(o, 1.1, 0.12, 0.035, seed=1.0)
    elif o.name.startswith('TunicSkirt'):
        folds(o, 1.8, 0.14, 0.025, seed=2.0)
    elif o.name.startswith(('Trousers', 'Wrap')):
        folds(o, 1.3, 0.2, 0.1, seed=3.0, hang=False)
    elif o.name.startswith('Mantle'):
        folds(o, 0.6, 0.3, 0.15, seed=4.0, hang=False)

# ---------------------------------------------------------------- render: Cycles daylight + warm accent rim
def sun_dir(yaw, pitch):
    e = Euler((math.radians(90 - pitch), 0, math.radians(yaw)), 'XYZ')
    return -(e.to_matrix() @ Vector((0, 0, -1)))
KEY = (-40, 36)
I.KEY_TO_LIGHT = sun_dir(*KEY).normalized()
RIMC = (1.0, 0.42, 0.22) if ACC == BLOOD else (1.0, 0.58, 0.25)

tag = WHO.capitalize()
bpy.context.view_layer.update()
hm = arm.matrix_world @ pb['head'].matrix
hb = bd['head'].matrix_local.to_3x3()
fwd = (hm.to_3x3() @ (hb.inverted() @ Vector((0, -1, 0)))).normalized()
fyaw = math.degrees(math.atan2(fwd.x, -fwd.y))
fpitch = math.degrees(math.asin(max(-1, min(1, fwd.z))))
hc = arm.matrix_world @ (pb['head'].matrix @ (pb['head'].bone.matrix_local.inverted() @ HEADC))
print('FACE yaw %.1f pitch %.1f' % (fyaw, fpitch))
if FULL and not FACE_ONLY:
    RW, RH = 1200, 1650
    PB.setup_cycles(RW, RH, samples=96)
    sun, rim = PB.daylight(sun_yaw=KEY[0], sun_pitch=KEY[1], strength=4.5, rim=RIMC, rim_strength=1.6, rim_yaw=150, sky_strength=1.3)
    tgt = Vector((-6 if LEG else 0, -8, 100))
    cam = V.camera(tgt, yaw=-30 if T else -40, pitch=-4, frame_h=236, lens=70)
    V.render(OUT + '\\%s_34.png' % tag)
    for o in coll.all_objects:
        if o.name.startswith('SM_Scutum'):
            o.hide_render = True
    if HAND:
        bpy.context.scene.camera = V.camera(arm.matrix_world @ pb['hand_r'].tail, yaw=-30, pitch=0, frame_h=22, lens=110, name='HandCam')
        V.render(OUT + '\\%s_hand.png' % tag)
    for o in (sun, rim):
        bpy.data.objects.remove(o)
PB.setup_cycles(900, 900, samples=128)
sun, rim = PB.daylight(sun_yaw=fyaw - 38, sun_pitch=30, strength=4.5, rim=RIMC, rim_strength=1.3, rim_yaw=fyaw + 145, rim_pitch=20)
bpy.context.scene.camera = V.camera(hc + Vector((0, 0, -1.5)), yaw=fyaw - 22, pitch=fpitch + 2, frame_h=36, lens=110, name='FaceCam')
V.render(OUT + '\\%s_face.png' % tag)
if not FACE_ONLY:
    bpy.ops.wm.save_as_mainfile(filepath=V.ART + r"\Characters\%s_v4.blend" % tag)
print('DONE', WHO, 'rig err', err)
