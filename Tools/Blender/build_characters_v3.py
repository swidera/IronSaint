"""Style sheet v3: realistic MPFB (MakeHuman, CC0) bodies and faces on MPFB's
game_engine rig (UE mannequin names + weapon_r / weapon_l / shield_l sockets),
dressed with gear extracted from the body surface, rendered in the lighter
M_Varrum_Ink 'lit panel' look.
Usage: run_blender.ps1 build_characters_v3.py teren|legionary|halden|wenna"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix, Quaternion, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vr_common as V
import vr_ink as I
import vr_props as P
import vr_human as HU
I.install()

WHO = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'teren'
OUT = V.ART + r"\StyleSheet\Renders_v3"
os.makedirs(OUT, exist_ok=True)
BLOOD = (0.88, 0.06, 0.04)
EMBER = (0.95, 0.42, 0.08)
ACC = EMBER if WHO in ('halden', 'wenna') else BLOOD
CORE = 0.07
T, LEG = WHO == 'teren', WHO == 'legionary'
FULL = WHO in ('teren', 'legionary')

V.reset_scene()
HU.enable()
coll = V.collection('CH_' + WHO.capitalize())

def hsh(*a):
    return (math.sin(a[0] * 12.9898 + (a[1] if len(a) > 1 else 0) * 78.233 + (a[2] if len(a) > 2 else 0) * 37.719) * 43758.5453) % 1.0

def ink(name, c, **k):
    k.setdefault('accent', ACC)
    k.setdefault('core', CORE)
    k.setdefault('t1', 0.22)
    k.setdefault('t2', 0.52)
    return I.ink_mat(name + '_' + WHO, c, **k)

# ---------------------------------------------------------------- body
CAUC = {'caucasian': 0.85, 'african': 0.08, 'asian': 0.07}
GRIM = {'expression/units/caucasian/eyebrows-left-down': 0.55, 'expression/units/caucasian/eyebrows-right-down': 0.55,
        'expression/units/caucasian/mouth-depression': 0.25, 'expression/units/caucasian/eye-left-slit': 0.25,
        'expression/units/caucasian/eye-right-slit': 0.25}
SPECS = {
    'teren': ({'gender': 1.0, 'age': 0.40, 'muscle': 0.72, 'weight': 0.40, 'height': 0.70, 'proportions': 0.9, 'race': CAUC},
              dict(GRIM, **{'head/head-square': 0.45})),
    'legionary': ({'gender': 1.0, 'age': 0.62, 'muscle': 0.70, 'weight': 0.55, 'height': 0.60, 'proportions': 0.8, 'race': CAUC},
                  dict(GRIM, **{'head/head-square': 0.7, 'head/head-age-incr': 0.4})),
    'halden': ({'gender': 1.0, 'age': 0.66, 'muscle': 0.90, 'weight': 0.72, 'height': 0.85, 'proportions': 0.8, 'race': CAUC},
               dict(GRIM, **{'head/head-square': 0.8, 'head/head-fat-incr': 0.3})),
    'wenna': ({'gender': 0.0, 'age': 0.76, 'muscle': 0.45, 'weight': 0.25, 'height': 0.55, 'proportions': 0.7, 'race': CAUC},
              dict(GRIM, **{'head/head-age-incr': 0.6, 'expression/units/caucasian/mouth-compression': 0.3})),
}
macro, targets = SPECS[WHO]
body, arm = HU.make_human(WHO.capitalize(), macro, targets)
for o in (body, arm):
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

def streaked(g, tc):
    wv = g.node('ShaderNodeTexWave', wave_type='BANDS', bands_direction='X')
    g.link(tc.outputs['Object'], wv.inputs['Vector'])
    wv.inputs['Scale'].default_value = 0.32
    wv.inputs['Distortion'].default_value = 3.0
    wv.inputs['Detail'].default_value = 4.0
    nz = g.node('ShaderNodeTexNoise')
    g.link(tc.outputs['Object'], nz.inputs['Vector'])
    nz.inputs['Scale'].default_value = 0.25
    f = g.math('MULTIPLY', g.maprange(wv.outputs['Fac'], 0.66, 0.74), g.maprange(nz.outputs['Fac'], 0.45, 0.6))
    return g.mix('MIX', f, g.rgb(V.srgb((0.30, 0.27, 0.25))), g.rgb(V.srgb((0.62, 0.60, 0.57))))

SKIN = {'teren': (0.70, 0.55, 0.46), 'legionary': (0.64, 0.49, 0.40), 'halden': (0.66, 0.50, 0.42), 'wenna': (0.70, 0.58, 0.52)}[WHO]
M = {
    'skin': ink('M_Ink_Skin', SKIN, grime=0.35, grime_scale=2.0, mid=(0.80, 0.72, 0.70), shade=(0.50, 0.42, 0.46), hatch=0.8),
    'lip': ink('M_Ink_Lip', (0.60, 0.44, 0.39), grime=0.2, grime_scale=2.0, shade=(0.5, 0.42, 0.46)),
    'stub': ink('M_Ink_Stubble', (0.44, 0.36, 0.32), grime=0.9, grime_scale=9.0),
    'white': ink('M_Ink_EyeWhite', (0.80, 0.77, 0.72), grime=0.0, hatch=0.0, rim=0.0),
    'iris': V.flat_mat('M_Ink_Iris_' + WHO, {'teren': (0.30, 0.22, 0.14), 'legionary': (0.33, 0.34, 0.28),
                                            'halden': (0.28, 0.24, 0.18), 'wenna': (0.36, 0.40, 0.42)}[WHO]),
    'dark': V.flat_mat('M_Ink_FaceLine_' + WHO, I.INK),
    'hair': ink('M_Ink_Hair', {'teren': (0.24, 0.20, 0.17), 'legionary': (0.22, 0.20, 0.19),
                               'halden': (0.26, 0.20, 0.15), 'wenna': (0.30, 0.27, 0.25)}[WHO], grime=0.15, grime_scale=4, hatch=0.7,
                base=streaked if WHO == 'wenna' else None),
    'hair2': ink('M_Ink_HairStreak', (0.74, 0.72, 0.68) if WHO == 'wenna' else (0.45, 0.42, 0.40), grime=0.1, grime_scale=4),
    'leather': ink('M_Ink_Leather', (0.36, 0.27, 0.20), grime=0.6, grime_scale=3.0),
    'leather_d': ink('M_Ink_LeatherDark', (0.22, 0.17, 0.14), grime=0.5, grime_scale=3.0),
    'cloth': ink('M_Ink_Cloth', {'teren': (0.52, 0.48, 0.41), 'legionary': (0.50, 0.17, 0.13), 'halden': (0.40, 0.38, 0.33),
                                 'wenna': (0.36, 0.38, 0.40)}[WHO], grime=0.6, grime_scale=2.0),
    'cloth2': ink('M_Ink_Cloth2', (0.30, 0.29, 0.27), grime=0.6, grime_scale=2.0),
    'iron': ink('M_Ink_Iron', (0.46, 0.47, 0.49), metal=True, grime=0.5, grime_scale=2.0),
    'bronze': ink('M_Ink_Bronze', (0.48, 0.40, 0.27), metal=True, grime=0.5, grime_scale=2.0),
    'hide': ink('M_Ink_Hide', (0.42, 0.34, 0.26), grime=0.7, grime_scale=3.0),
    'wood': ink('M_Ink_Wood', (0.32, 0.23, 0.16), grime=0.5, grime_scale=3.0),
    'shield': ink('M_Ink_Shield', (0.52, 0.12, 0.09), grime=0.7, grime_scale=1.5),
    'emblem': ink('M_Ink_Emblem', (0.62, 0.55, 0.40), metal=True, grime=0.6, grime_scale=1.5),
}
body.data.materials.append(M['skin'])
body.data.materials.append(M['lip'])
lg = body.vertex_groups.get('lips')
if lg:
    lips = {v.index for v in body.data.vertices if any(e.group == lg.index and e.weight > 0.5 for e in v.groups)}
    for p in body.data.polygons:
        if all(i in lips for i in p.vertices):
            p.material_index = 1
for p in body.data.polygons:
    p.use_smooth = True
V.finish(body, 1, 0.6)

# ---------------------------------------------------------------- gear extracted from the body surface
GI = {g.index: g.name for g in body.vertex_groups}
def wmap(v):
    return {GI[e.group]: e.weight for e in v.groups if e.group in GI}

def extract(name, pred, off, mat, outline=0.45, sub=1, jitter=0.0, solid=0.0):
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
    for v in bm.verts:
        j = 1.0 + jitter * (hsh(v.co.x * 0.7, v.co.y * 0.7, v.co.z * 0.7) - 0.5)
        v.co = v.co + nrm[v.index] * off * j
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep[v.index]], context='VERTS')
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

# eyes, brows, stubble, hair --------------------------------------------------------
for s in ('l', 'r'):
    c, r = EYES[s]
    e = V.ellipsoid('Eye_' + s, c, (r * 0.98, r * 0.98, r * 0.98), mat=M['white'], coll=coll, u=16, v=12)
    V.rigid(e, arm, 'head')
    ir = V.ellipsoid('Iris_' + s, c + Vector((0, -r * 0.9, 0.02 * r)), (r * 0.48, r * 0.2, r * 0.48), mat=M['iris'], coll=coll, u=12, v=8)
    V.rigid(ir, arm, 'head')
    pu = V.ellipsoid('Pupil_' + s, c + Vector((0, -r * 1.02, 0.02 * r)), (r * 0.2, r * 0.1, r * 0.2), mat=M['dark'], coll=coll, u=8, v=6)
    V.rigid(pu, arm, 'head')
def brow(co, w):
    for s in ('l', 'r'):
        c, r = EYES[s]
        dx = co.x - c.x
        lo = c.z + r * 0.95 - 0.22 * abs(dx) * (1 if (dx * (1 if s == 'l' else -1)) > 0 else -0.5)
        if lo < co.z < lo + r * (0.45 if WHO == 'wenna' else 0.6) and abs(dx) < r * 1.6 and co.y < c.y:
            return True
    return False
nose_z = EYES['l'][0].z - ER * 3.0
if WHO != 'wenna':
    beard = WHO == 'halden'
    def stub(co, w):
        if W(w, 'head') < 0.5 or W(w, 'lips') > 0.3:
            return False
        if co.y > HEADC.y + (0.5 if beard else 1.0):
            return False
        top = nose_z + (1.0 if beard else -0.6)
        if abs(co.x) < ER * 1.3:
            top = nose_z - 0.5
        return co.z < top and co.z > jh('neck_01').z - (2.0 if beard else 0.0)
    st = extract('Beard' if beard else 'Stubble', stub, 0.9 if beard else 0.06, M['stub'] if not beard else M['hair'],
                 outline=0.12 if beard else 0.0, jitter=0.8 if beard else 0.0)
def scalp(co, w):
    if WHO == 'wenna' and W(w, 'head') > 0.5 and co.z > ex0.z + ER * 3.1 and co.y < HEADC.y:
        return True
    return W(w, 'scalp') > 0.4
ex0 = EYES['l'][0]
hair_off = {'teren': 0.7, 'legionary': 0.25, 'halden': 0.4, 'wenna': 1.9}[WHO]
hs = extract('HairCap', scalp, hair_off, M['hair'], outline=0.25, jitter=0.4)
# tapered locks over the scalp, flowing from the crown
crown = HEADC + Vector((0, 2.0, 9.0))
sg = body.vertex_groups['scalp'].index
spts = [(v.co.copy(), v.normal.copy()) for v in body.data.vertices if any(e.group == sg and e.weight > 0.6 for e in v.groups)]
LOCKS = {'teren': (230, 3.2, 0.8), 'legionary': (0, 0, 0), 'halden': (160, 2.4, 0.75), 'wenna': (0, 0, 0)}[WHO]
step = max(1, len(spts) // max(1, LOCKS[0]))
def taper(p, u):
    t = max(0.0, u.z)
    return Vector((p.x * (1 - 0.9 * t), p.y * (1 - 0.7 * t), p.z))
for k, (co, n) in enumerate(spts[::step] if LOCKS[0] else []):
    flow = (co - crown) if WHO != 'wenna' else (HEADC + Vector((0, 9.5, 1.5)) - co)
    flow = flow - n * flow.dot(n)
    if flow.length < 1e-3:
        flow = Vector((0, 1, 0))
    flow = (flow.normalized() + Vector((0.3 * (hsh(k, 2.0) - 0.5), 0, -0.25 if WHO != 'wenna' else 0.0))).normalized()
    xa = flow.cross(n).normalized()
    ya = xa.cross(flow).normalized()
    R = Matrix((xa, ya, flow)).transposed()
    L_ = LOCKS[1] * (0.75 + 0.5 * hsh(k, 7.0))
    mat = M['hair2'] if hsh(k, 3.3) < (0.35 if WHO == 'wenna' else 0.08 if WHO == 'halden' else 0.0) else M['hair']
    lk = V.ellipsoid('HairLock_%d' % k, (0, 0, 0), (1.3 * LOCKS[2], 0.55, L_), mat=mat, coll=coll, u=8, v=6, deform=taper)
    for vt in lk.data.vertices:
        vt.co = co + n * (hair_off + 0.25) + flow * (L_ * 0.5) + R @ vt.co
    V.rigid(lk, arm, 'head')
    V.finish(lk, 0, 0.12)
    lk.visible_shadow = False
if WHO == 'wenna':   # grey-streaked hair gathered in a knot
    extract('HairStreaks', lambda co, w: W(w, 'scalp') > 0.4 and (math.atan2(co.x, co.y - HEADC.y + 12) * 7.0 + 0.3 * math.sin(co.z)) % 1.0 < 0.32,
            hair_off + 0.4, M['hair2'], outline=0.0)
    kn = V.ellipsoid('HairKnot', HEADC + Vector((0, 8.0, 5.5)), (4.8, 4.0, 4.3), mat=M['hair'], coll=coll, u=14, v=10)
    V.rigid(kn, arm, 'head'); V.finish(kn, 1, 0.25)
    # a long braid over the left shoulder
    p0 = HEADC + Vector((6.5, 5.0, -5.0))
    p1 = jh('clavicle_l') + Vector((5.0, -9.0, -16.0))
    for i in range(15):
        t = i / 14.0
        c = p0.lerp(p1, t) + Vector((0, -6.0 * math.sin(t * math.pi) , 0))
        seg = V.ellipsoid('Braid_%d' % i, c, (1.7 - 0.7 * t, 1.4 - 0.5 * t, 2.2), rot=(0, (-1) ** i * 28, 0), mat=M['hair'], coll=coll, u=10, v=8)
        V.rigid(seg, arm, 'head' if t < 0.3 else 'spine_03')
        V.finish(seg, 1, 0.2)
for o in coll.objects:
    if o.name.startswith(('Brows', 'HairCap')):
        o.visible_shadow = False

# scars and a few ink creases, raycast onto the face --------------------------------
bpy.context.view_layer.update()
def on_face(x, z):
    ok, loc, nrm, _ = body.ray_cast(Vector((x, -80, z)), Vector((0, 1, 0)))
    return loc, nrm.normalized()
def stroke(name, x, z, length, roll, w=0.11, mat=None, lift=0.08):
    """ink stroke on the face; roll 90 = horizontal, 0 = vertical"""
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
    ob = V.ellipsoid(name, (0, 0, 0), (w, 0.12, length), mat=mat or M['dark'], coll=coll, u=8, v=6)
    for vt in ob.data.vertices:
        vt.co = loc + n * lift + R @ vt.co
    V.rigid(ob, arm, 'head')
    return ob
ex = EYES['l'][0]
BROW_M = M['hair'] if WHO != 'wenna' else M['cloth2']
for s in ('l', 'r'):
    c, r = EYES[s]
    sg = 1 if s == 'l' else -1
    tilt = {'teren': 12, 'legionary': 16, 'halden': 18, 'wenna': 8}[WHO]
    # two overlapping tapered strokes per brow: heavy inner, thinner outer
    stroke('BrowIn_' + s, c.x - sg * r * 0.15, c.z + r * 1.32, r * 0.95, 90 + sg * tilt, w=r * 0.28, mat=BROW_M, lift=0.15)
    stroke('BrowOut_' + s, c.x + sg * r * 0.85, c.z + r * 1.25 - r * 0.12, r * 0.8, 90 - sg * 4, w=r * 0.2, mat=BROW_M, lift=0.15)
age_lines = {'teren': 0, 'legionary': 2, 'halden': 2, 'wenna': 3}[WHO]
for i in range(age_lines):
    stroke('Forehead_%d' % i, 0, ex.z + ER * (3.0 + 0.9 * i), 2.6 - 0.3 * i, 90, w=0.07)
for s in (1, -1):
    stroke('Nasolabial_%d' % s, s * ER * 1.55, nose_z - ER * 1.4, ER * 1.1, 20 * s, w=0.08)
if WHO in ('teren', 'legionary', 'halden'):
    sx = {'teren': (ER * 1.3, ex.z - ER * 1.0, 14), 'legionary': (-ER * 2.4, ex.z + ER * 0.3, -32), 'halden': (-ER * 0.3, ex.z + ER * 2.6, 70)}[WHO]
    stroke('Scar', sx[0], sx[1], ER * 1.6, sx[2], w=0.13)
    stroke('ScarWelt', sx[0] + 0.15, sx[1], ER * 1.5, sx[2], w=0.09, mat=ink('M_Ink_Scar', (0.78, 0.62, 0.56), grime=0.0), lift=0.12)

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
                0.8, mat, 0.35, jitter=0.3)
        # leather wraps
        for i in range(3):
            z = Z_ANKLE + 4 + i * 4.5
            extract('BootWrap_%s%d' % (s, i), lambda co, w, s=s, z=z: W(w, 'calf_' + s) > 0.4 and abs(co.z - z - 0.1 * co.y) < 0.9,
                    1.25, M['leather_d'], 0.15, sub=0)

if WHO in ('teren', 'halden', 'wenna'):
    extract('Tunic', lambda co, w: torso(co, w, 0.42 if WHO == 'wenna' else 0.3), 0.55, M['cloth'], 0.32, jitter=0.25)
if WHO == 'halden':
    # leather smith's apron with shoulder straps
    extract('Apron', lambda co, w: co.y < jh('spine_03').y - 2 and Z_HIP - 4 < co.z < Z_CHEST + 6 and abs(co.x) < 15 and torso(co, w), 1.3,
            M['leather'], 0.35, jitter=0.3)
    for s in (1, -1):
        extract('ApronStrap_%d' % s, lambda co, w, s=s: torso(co, w, 0.0) and abs(co.x - s * 9) < 2.2 and co.z > Z_CHEST, 1.5, M['leather_d'], 0.2)
if WHO == 'wenna':
    extract('Shawl', lambda co, w: torso(co, w, 0.2) and co.z > Z_CHEST - 6, 1.4, M['cloth2'], 0.35, jitter=0.5)

if T:
    skirt('TunicSkirt', Z_HIP + 4, Z_KNEE + 12, 0.55, M['cloth'])
    band('Belt', Z_HIP + 6, 6.5, M['leather'], 1.4)
    for s in ('l', 'r'):
        extract('Trousers_' + s, lambda co, w, s=s: W(w, 'thigh_' + s, 'calf_' + s) > 0.45 and Z_ANKLE + 10 < co.z < Z_KNEE + 16, 0.35, M['cloth2'], 0.3)
    boots(M['leather'])
    pa = extract('Pauldron_l', lambda co, w: W(w, 'clavicle_l', 'upperarm_l') > 0.4 and co.z > jh('upperarm_l').z - 9 and co.x > 9,
                 2.4, M['iron'], 0.35)
    dent(pa, 0.5, 0.4)
    mn = limb('Manica_r', 'lowerarm_r', 'hand_r', 0.08, 0.92, 1.1, M['iron'], stripes=7)
    dent(mn, 0.3, 0.5)
    limb('Wrap_l', 'lowerarm_l', 'hand_l', 0.35, 0.98, 0.5, M['cloth2'], stripes=11)
    extract('Mantle', lambda co, w: torso(co, w, 0.3) and co.x > 3 and co.z > Z_CHEST + 3, 1.9, M['hide'], 0.5, jitter=1.2)
    extract('Baldric', lambda co, w: torso(co, w, 0.0) and abs((co.z - Z_HIP) - (co.x + 14) * 1.15) < 2.4 and co.z > Z_HIP + 8, 1.0, M['leather_d'], 0.25)
    gr = limb('Greave_l', 'calf_l', 'foot_l', 0.18, 0.78, 1.2, M['iron'], front=-1.0)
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
    extract('Tunic', lambda co, w: torso(co, w, 0.42), 0.5, M['cloth'], 0.32, jitter=0.2)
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
    boots(M['leather_d'], h=12)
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

# ---------------------------------------------------------------- rig + pose
err = 0.0
pb = arm.pose.bones
CT = V.CTRL_PREFIX
DIR = {s: (jt('hand_' + s) - jh('hand_' + s)).normalized() for s in ('l', 'r')}
if FULL:
    err = V.build_control_rig(arm)
for b in pb:
    b.rotation_mode = 'QUATERNION'

def curl(s, deg=80):
    d = DIR[s]
    sg = 1 if s == 'l' else -1
    palm = Vector((-0.5 * sg, -0.3, -0.8)).normalized()
    ax = d.cross(palm).normalized()
    for f in ('index', 'middle', 'ring', 'pinky'):
        for i, k in ((1, 0.7), (2, 1.0), (3, 0.8)):
            V.set_world_rot(pb['%s_0%d_%s' % (f, i, s)], V.qrot(ax, deg * k))
    V.set_world_rot(pb['thumb_02_' + s], V.qrot(ax, deg * 0.3))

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
    curl('r', 85); curl('l', 25)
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
    curl('r', 85); curl('l', 85)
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
    pos, R3 = palm('r')
    bd_ = SWORD['dir'].normalized()
    side = R3 @ Vector((1, 0, 0))
    side = (side - bd_ * side.dot(bd_)).normalized()
    fwd = bd_.cross(side).normalized()
    Mw = Matrix.Translation(pos) @ Matrix((side, fwd, bd_)).transposed().to_4x4()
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

# ---------------------------------------------------------------- render (lighter 'lit panel' setup)
def sun_dir(yaw, pitch):
    e = Euler((math.radians(90 - pitch), 0, math.radians(yaw)), 'XYZ')
    return -(e.to_matrix() @ Vector((0, 0, -1)))
KEY = (-40, 34)
I.KEY_TO_LIGHT = sun_dir(*KEY).normalized()
I.RIM_DIR = Vector((0.7, 0.55, 0.45)).normalized()

def lights(world=0.9):
    sc = bpy.context.scene
    sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value = world
    sc.world.node_tree.nodes['Background'].inputs['Color'].default_value = V.srgb((0.42, 0.42, 0.46))
    try:
        sc.eevee.use_shadows = True
    except Exception:
        pass

tag = WHO.capitalize()
bpy.context.view_layer.update()
hm = arm.matrix_world @ pb['head'].matrix
hb = bd['head'].matrix_local.to_3x3()
fwd = (hm.to_3x3() @ (hb.inverted() @ Vector((0, -1, 0)))).normalized()
fyaw = math.degrees(math.atan2(fwd.x, -fwd.y))
fpitch = math.degrees(math.asin(max(-1, min(1, fwd.z))))
hc = arm.matrix_world @ (pb['head'].matrix @ (pb['head'].bone.matrix_local.inverted() @ HEADC))
print('FACE yaw %.1f pitch %.1f' % (fyaw, fpitch))
key = None
if FULL:
    RW, RH = 1200, 1650
    V.setup_render(RW, RH, samples=32)
    lights()
    key = V.key_light(yaw=KEY[0], pitch=KEY[1], strength=3.2, color=(1.0, 0.96, 0.9))
    key.data.use_shadow = True
    key.data.angle = math.radians(1.0)
    I.set_hatch(RW / RH, RH / 14.0)
    I.set_rim(I.RIM_DIR)
    tgt = Vector((-6 if LEG else 0, -8, 100))
    cam = V.camera(tgt, yaw=-30 if T else -40, pitch=-4, frame_h=236, lens=70)
    V.render(OUT + '\\%s_34.png' % tag)
    V.render_silhouette(OUT + '\\%s_sil.png' % tag)
    for o in coll.all_objects:
        if o.name.startswith('SM_Scutum'):
            o.hide_render = True
V.setup_render(900, 900, samples=32)
lights()
if key is None:
    key = V.key_light(yaw=0, pitch=30, strength=3.2, color=(1.0, 0.96, 0.9))
    key.data.use_shadow = True
    key.data.angle = math.radians(1.0)
key.rotation_euler = Euler((math.radians(90 - 26), 0, math.radians(fyaw - 35)), 'XYZ')
I.set_hatch(1.0, 900 / 13.0)
I.set_rim(I.RIM_DIR)
bpy.context.scene.camera = V.camera(hc + Vector((0, 0, -1.5)), yaw=fyaw - 22, pitch=fpitch + 2, frame_h=36, lens=110, name='FaceCam')
V.render(OUT + '\\%s_face.png' % tag)
bpy.ops.wm.save_as_mainfile(filepath=V.ART + r"\Characters\%s_v3.blend" % tag)
print('DONE', WHO, 'rig err', err)
