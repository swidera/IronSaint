"""Builds the shared base body on SK_Varrum_Base, dresses it as Teren Kest or
the imperial legionary, skins it, adds the IK control rig, poses it and renders
the style-sheet views.
Usage: blender -b --factory-startup --python build_characters.py -- teren|legionary"""
import bpy, bmesh, sys, os, math, importlib
from mathutils import Vector, Matrix, Quaternion, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vr_common as V
import vr_props as P
importlib.reload(V); importlib.reload(P)

WHO = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'teren'
OUT = V.ART + r"\StyleSheet\Renders"
os.makedirs(OUT, exist_ok=True)
os.makedirs(V.ART + r"\Characters", exist_ok=True)

V.reset_scene()
coll = V.collection('CH_' + WHO.capitalize())
J = V.joints()
arm = V.build_armature(J, coll)

def side(s):
    return 1 if s == 'l' else -1

def lerp(a, b, t):
    return a + (b - a) * t

# ---------------------------------------------------------------- materials
if WHO == 'teren':
    SKIN = (0.80, 0.58, 0.44)
else:
    SKIN = (0.72, 0.50, 0.38)
M = {
    'skin': V.paint_mat('M_Skin_' + WHO, SKIN, shadow=(0.72, 0.50, 0.62), hi=0.3, var=0.12, cavity=0.4, rim=0.3),
    'white': V.paint_mat('M_EyeWhite', (0.93, 0.90, 0.84), hi=0.0, rim=0.0, cavity=0.2, var=0.0, grad=0.0, stroke=0.05),
    'iris': V.flat_mat('M_Iris_' + WHO, (0.24, 0.15, 0.08) if WHO == 'teren' else (0.25, 0.27, 0.20)),
    'dark': V.flat_mat('M_FaceLine', (0.12, 0.07, 0.05)),
    'spec': V.flat_mat('M_EyeSpec', (1, 1, 0.96)),
    'lip': V.paint_mat('M_Lip_' + WHO, (0.66, 0.38, 0.32), hi=0.2, rim=0.1),
    'brow': V.paint_mat('M_Brow_' + WHO, (0.17, 0.11, 0.08), hi=0.1, rim=0.1, var=0.1),
    'hair': V.paint_mat('M_Hair_' + WHO, (0.20, 0.13, 0.09), hi=0.6, rim=0.35, var=0.2, var_scale=0.2, stroke=0.35),
    'leather': V.paint_mat('M_Leather', (0.45, 0.29, 0.17), var=0.3, var_scale=0.08, hi=0.4),
    'leather_d': V.paint_mat('M_LeatherDark', (0.27, 0.17, 0.11), var=0.25, hi=0.35),
}
if WHO == 'teren':
    M.update({
        'cloth': V.paint_mat('M_Tunic_Teren', (0.72, 0.65, 0.50), var=0.25, var_scale=0.05, hi=0.25, stroke=0.3),
        'band': V.paint_mat('M_TunicBand_Teren', (0.56, 0.30, 0.20), var=0.2),
        'iron': V.paint_mat('M_Iron_Brannoc', (0.52, 0.54, 0.49), metal=True, shadow=(0.60, 0.64, 0.66), var=0.3, var_scale=0.12),
    })
else:
    M.update({
        'cloth': V.paint_mat('M_Tunic_Legion', (0.66, 0.25, 0.16), var=0.22, var_scale=0.05, hi=0.25, stroke=0.3),
        'band': V.paint_mat('M_Focale', (0.88, 0.83, 0.71), var=0.15),
        'iron': V.paint_mat('M_Iron_Imperial', (0.63, 0.63, 0.62), metal=True, shadow=(0.60, 0.62, 0.68), var=0.2, var_scale=0.1),
        'bronze': V.paint_mat('M_Bronze_Imperial', (0.66, 0.52, 0.32), metal=True, var=0.2),
        'crest': V.paint_mat('M_Crest', (0.72, 0.22, 0.13), var=0.3, var_scale=0.3, stroke=0.4, hi=0.4),
        'shield': V.paint_mat('M_Scutum', (0.68, 0.26, 0.15), var=0.3, var_scale=0.04, hi=0.3, stroke=0.3),
        'emblem': V.paint_mat('M_ScutumEmblem', (0.84, 0.70, 0.46), var=0.15),
        'wood': V.paint_mat('M_Wood', (0.50, 0.35, 0.21), var=0.3, var_scale=0.2),
    })

PARTS = []  # (obj, candidate bones or single bone str)

def add(ob, bones, sub=1, outline=0.35, bias=None):
    PARTS.append((ob, bones, sub, outline, bias))
    return ob

# ---------------------------------------------------------------- base body
bulk = 1.0 if WHO == 'teren' else 1.06
def torso_rings(scale=1.0, extra=0.0, zmin=84):
    R = [(84, 12, 9.5, 0), (89, 15.5, 11, 0), (96, 16.5, 11.5, 0), (104, 14.2, 10.2, 0),
         (114, 15.6, 10.8, -0.3), (124, 18.6, 11.9, -1.0), (133, 20.6, 12.3, -1.0), (140, 21.0, 11.6, -0.4),
         (146.5, 18.0, 10.0, 0.2), (152.0, 11.5, 8.0, 0.8)]
    out = []
    for z, rx, ry, dy in R:
        if z < zmin:
            continue
        b = bulk if z > 110 else 1.0
        out.append(((0, dy, z), rx * scale * b + extra, ry * scale * b + extra))
    return out

def body():
    S = M['skin']
    add(V.loft('Body_Torso', torso_rings(), segs=16, mat=S, coll=coll),
        ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'clavicle_l', 'clavicle_r', 'thigh_l', 'thigh_r'])
    add(V.loft('Body_Neck', [((0, 1.0, 146), 8.6 * bulk, 7.4), ((0, 0.6, 152), 7.0 * bulk, 6.4), ((0, -0.2, 159), 5.9, 5.9)],
               segs=12, mat=S, coll=coll), ['spine_03', 'neck_01', 'head'])
    for s in ('l', 'r'):
        sg = side(s)
        d = J['_dir_' + s]
        sh, el, wr = J['upperarm_' + s], J['lowerarm_' + s], J['hand_' + s]
        add(V.ellipsoid('Body_Delt_' + s, sh + Vector((0.3 * sg, 0, -0.5)), (7.4 * bulk, 7.2, 7.0 * bulk), rot=(0, 40 * sg, 0), mat=S, coll=coll),
            ['clavicle_' + s, 'upperarm_' + s, 'spine_03'])
        if False:
            add(V.ellipsoid('Body_Pec_r', (-8.5, -9.8, 132), (8.6, 2.6, 6.0), rot=(0, 12, -10), mat=S, coll=coll),
                ['spine_03', 'spine_02', 'clavicle_r'], 1, 0.0)
        k = bulk * 1.1
        add(V.loft('Body_UpperArm_' + s, [(lerp(sh, el, -0.05), 6.6 * k, 6.4 * k), (lerp(sh, el, 0.35), 6.3 * k, 6.1 * k),
                                         (lerp(sh, el, 0.75), 5.0 * k, 4.9 * k), (lerp(sh, el, 1.05), 4.3, 4.2)],
                   segs=12, mat=S, coll=coll), ['clavicle_' + s, 'upperarm_' + s, 'lowerarm_' + s])
        add(V.loft('Body_Forearm_' + s, [(lerp(el, wr, -0.06), 4.5, 4.4), (lerp(el, wr, 0.25), 4.7 * k, 5.4 * k),
                                        (lerp(el, wr, 0.7), 3.4, 4.0), (lerp(el, wr, 1.02), 2.6, 3.4)],
                   segs=12, mat=S, coll=coll), ['upperarm_' + s, 'lowerarm_' + s, 'hand_' + s])
        kn = J['index_01_' + s]
        add(V.loft('Body_Palm_' + s, [(lerp(wr, kn, -0.05), 2.3, 3.4), (lerp(wr, kn, 0.5), 2.2, 4.4), (lerp(wr, kn, 1.05), 1.9, 4.5)],
                   segs=10, mat=S, coll=coll), ['lowerarm_' + s, 'hand_' + s])
        f1, f2, fe = J['index_01_' + s], J['index_02_' + s], J['index_end_' + s]
        # four separate fingers on one simplified chain (index_01/02 drive all four)
        for fi, (off, ln) in enumerate(((-3.0, 0.93), (-1.0, 1.0), (1.0, 0.95), (2.9, 0.78))):
            o = Vector((0, off, 0))
            a, b_, c_ = f1 + o - d * 0.6, lerp(f1, f2, ln) + o, f1 + (fe - f1) * ln + o
            add(V.loft('Body_Finger%d_%s' % (fi, s), [(a, 1.35, 1.05), (lerp(a, b_, 0.6), 1.25, 1.0), (b_, 1.15, 0.95),
                                                     (lerp(b_, c_, 0.6), 1.05, 0.9), (c_, 0.9, 0.8)],
                       segs=8, mat=S, coll=coll), ['hand_' + s, 'index_01_' + s, 'index_02_' + s], 1, 0.12)
        t1, t2, te = J['thumb_01_' + s], J['thumb_02_' + s], J['thumb_end_' + s]
        add(V.loft('Body_Thumb_' + s, [(lerp(wr, t1, 0.3), 1.9, 2.0), (t2, 1.5, 1.5), (te, 1.15, 1.2)], segs=8, mat=S, coll=coll),
            ['hand_' + s, 'thumb_01_' + s, 'thumb_02_' + s], 1, 0.25)
        th, kn2, an = J['thigh_' + s], J['calf_' + s], J['foot_' + s]
        add(V.loft('Body_Thigh_' + s, [(lerp(th, kn2, -0.05) + Vector((0, 0, 0)), 9.4, 9.6), (lerp(th, kn2, 0.3), 8.9, 9.2),
                                       (lerp(th, kn2, 0.72), 7.0, 7.1), (lerp(th, kn2, 1.04), 5.6, 5.8)],
                   segs=12, mat=S, coll=coll), ['pelvis', 'thigh_' + s, 'calf_' + s])
        add(V.loft('Body_Calf_' + s, [(lerp(kn2, an, -0.04), 5.5, 5.6), (lerp(kn2, an, 0.25) + Vector((0, 1.0, 0)), 5.9, 6.5),
                                      (lerp(kn2, an, 0.7), 4.2, 4.4), (lerp(kn2, an, 1.0), 3.6, 3.8)],
                   segs=12, mat=S, coll=coll), ['thigh_' + s, 'calf_' + s, 'foot_' + s])

def boots(color='leather'):
    for s in ('l', 'r'):
        x = J['foot_' + s].x
        L = M[color]
        add(V.loft('Boot_Shaft_' + s, [((x, 1.2, 27), 5.4, 5.6), ((x, 1.4, 18), 4.9, 5.1), ((x, 1.6, 10), 4.7, 5.0), ((x, 2.0, 6), 4.8, 5.2)],
                   segs=12, mat=L, coll=coll, cap_ext=0.1), ['calf_' + s, 'foot_' + s])
        add(V.loft('Boot_Foot_' + s, [((x, 5.0, 6.5), 4.9, 4.8), ((x, 0.5, 5.0), 5.3, 4.2), ((x, -6, 4.0), 5.6, 3.4),
                                      ((x, -12, 3.2), 5.5, 2.9), ((x, -18.5, 3.0), 4.4, 2.3)],
                   segs=12, mat=L, coll=coll), ['foot_' + s, 'ball_' + s])
        for z in (14, 21):
            add(V.loft('Boot_Wrap_' + s, [((x, 1.4, z - 0.9), 5.25 - (z - 14) * 0.03, 5.5), ((x, 1.4, z + 0.9), 5.3, 5.55)],
                       segs=12, mat=M['leather_d'], coll=coll, cap_ext=0), ['calf_' + s, 'foot_' + s], 1, 0.15)

# ---------------------------------------------------------------- head & face
HC = Vector((0, -1.2, 167.4))
HR = Vector((7.7, 9.5, 11.8))

def head_deform(p, u):
    x, y, z = u.x, u.y, u.z
    f = max(0.0, min(1.0, (0.15 - z) / 1.15))
    x *= 1 - 0.30 * f ** 1.1
    if y > 0:
        y *= 1 - 0.45 * f
        if z > -0.1:
            y *= 1.06
    else:
        y = y * (1 - 0.10 * f) - 0.07 * f
    if y < -0.62:
        y = -0.62 + (y + 0.62) * 0.55
    if -0.05 < z < 0.45 and y < -0.4:
        y -= 0.035 * (1 - abs(z - 0.25) / 0.25)   # brow ridge
    if -0.4 < z < 0.1:
        x *= 1.03                               # cheekbones
    return Vector((x * HR.x, y * HR.y, z * HR.z))

def head(hair=True, brow_tilt=12, brow_h=3.5):
    S = M['skin']
    h = V.ellipsoid('Head', HC, (1, 1, 1), mat=S, coll=coll, u=28, v=18, deform=head_deform)
    add(h, 'head', 1, 0.3)
    bpy.context.view_layer.update()

    def fp(x, z):
        ok, loc, nrm, _ = h.ray_cast(Vector((x, -60, HC.z + z)), Vector((0, 1, 0)))
        return loc, nrm.normalized()

    def orient(n):
        return Vector((0, -1, 0)).rotation_difference(n)

    def feat(name, loc, n, radii, mat, extra_rot=None, outline=0.0, u=14, v=8):
        q = orient(n)
        if extra_rot:
            q = q @ extra_rot
        ob = V.ellipsoid(name, (0, 0, 0), radii, mat=mat, coll=coll, u=u, v=v)
        for vt in ob.data.vertices:
            vt.co = loc + q @ vt.co
        add(ob, 'head', 1 if outline else 0, outline)
        return ob

    for s in ('l', 'r'):
        sg = side(s)
        loc, n = fp(3.35 * sg, 0.6)
        n = (n + Vector((0.12 * sg, 0, 0))).normalized()
        feat('Eye_' + s, loc + n * -0.15, n, (1.85, 0.75, 1.25), M['white'], outline=0.08)
        feat('Iris_' + s, loc + n * 0.42 + Vector((-0.25 * sg, 0, -0.05)), n, (0.95, 0.36, 1.05), M['iris'])
        feat('EyeSpec_' + s, loc + n * 0.72 + Vector((-0.55 * sg, 0, 0.38)), n, (0.26, 0.12, 0.26), M['spec'], u=8, v=5)
        feat('Lash_' + s, loc + n * 0.28 + Vector((0, 0, 1.0)), n, (2.15, 0.45, 0.42), M['dark'],
             Quaternion((0, 1, 0), math.radians(-6 * sg)))
        bl, bn = fp(3.7 * sg, brow_h)
        feat('Brow_' + s, bl + bn * 0.35, bn, (2.6, 0.75, 0.62), M['brow'],
             Quaternion((0, 1, 0), math.radians(-brow_tilt * sg)), outline=0.06)
        ear = V.ellipsoid('Ear_' + s, (7.35 * sg, HC.y + 1.2, HC.z - 0.6), (1.1, 2.2, 3.1), rot=(0, 0, 14 * sg), mat=S, coll=coll)
        add(ear, 'head', 1, 0.15)
    nl, nn = fp(0, -1.6)
    feat('Nose', nl + nn * 0.45 + Vector((0, 0, -0.2)), nn, (1.05, 1.25, 2.4), S, Quaternion((1, 0, 0), math.radians(-14)), outline=0.05)
    ml, mn = fp(0, -5.7)
    feat('Mouth', ml + mn * 0.12, mn, (2.1, 0.35, 0.3), M['dark'])
    ll, ln = fp(0, -6.6)
    feat('LowerLip', ll + ln * 0.05, ln, (1.6, 0.5, 0.55), M['lip'])
    if hair:
        # hair shell from the head surface with a clean hairline
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=1.0)
        kill = []
        for vt in bm.verts:
            u = vt.co.copy()
            th = 0.58 if u.y < -0.35 else (0.12 if u.y < 0.25 else -0.62)
            if u.z < th:
                kill.append(vt)
            p = head_deform(None, u)
            k = 1.09 + 0.05 * max(0, u.z)
            vt.co = HC + p * k + Vector((0, 0.3, 0.4))
        bmesh.ops.delete(bm, geom=kill, context='VERTS')
        hs = V.bm_to_obj('Hair', bm, M['hair'], coll)
        sd = hs.modifiers.new('Thick', 'SOLIDIFY')
        sd.thickness = 1.2
        sd.offset = -1
        add(hs, 'head', 1, 0.3)
        # chunky locks swept to his right and back
        locks = [((-1.0, -8.8, 6.6), (-50, 0, 25), 5.5), ((2.8, -8.2, 6.2), (-55, 0, 10), 5.0),
                 ((-4.6, -7.0, 6.0), (-35, 0, 40), 5.2), ((5.4, -5.5, 6.8), (-40, 0, -10), 4.6),
                 ((0.5, -4.0, 10.5), (-65, 0, 20), 5.5), ((-6.4, -3.0, 6.5), (-15, 0, 60), 4.6),
                 ((-3, 2, 11.5), (-80, 0, 30), 5.0), ((4, 3, 11), (-90, 0, -20), 4.5),
                 ((-7.4, 4, 6), (5, 0, 80), 4.5), ((7.2, 4, 5), (10, 0, -80), 4.0)]
        for i, (pos, rot, ln_) in enumerate(locks):
            def taper(p, u):
                t = max(0.0, u.z)
                return Vector((p.x * (1 - 0.85 * t), p.y * (1 - 0.6 * t), p.z))
            lk = V.ellipsoid('HairLock_%d' % i, HC + Vector(pos), (2.6, 1.5, ln_), rot=rot, mat=M['hair'], coll=coll,
                             u=10, v=8, deform=taper)
            add(lk, 'head', 1, 0.25)
    return h

# ---------------------------------------------------------------- outfits
def cut(ob, pred):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if pred(v.co)], context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()

def folds(amp, n=7, ph=0.0):
    return lambda a: 1 + amp * math.sin(n * a + ph) + amp * 0.5 * math.sin(3 * a + 1.3)

def tunic(hem_z, legion=False):
    C = M['cloth']
    R = [(150.5, 12.3, 9.0, None), (145.5, 18.6, 11.2, None), (140, 22.4, 13.0, None), (133, 22.0, 13.6, None),
         (124, 20.0, 13.2, None), (114, 17.0, 12.0, None), (105, 16.0, 11.6, None), (96, 19.0, 14.0, folds(0.02)),
         (84, 22.6, 17.0, folds(0.04)), (73, 25.0, 19.0, folds(0.07, ph=0.7)), (hem_z, 26.4, 20.0, folds(0.09, ph=1.1))]
    rings = []
    for z, rx, ry, pf in R:
        if z < hem_z:
            continue
        b = bulk if z > 110 else 1.0
        r = ((0, -0.4 if 120 < z < 140 else 0, z), rx * b, ry * b)
        rings.append(r + ((pf,) if pf else ()))
    last = rings.pop()
    for dz, k in ((6.0, 0.975), (4.8, 0.98)):
        rings.append(((0, 0, hem_z + dz), last[1] * k, last[2] * k, folds(0.09, ph=1.1)))
    rings.append(last)
    t = V.loft('Tunic', rings, segs=24, mat=C, coll=coll, caps=False)
    t.data.materials.append(M['band'] if not legion else M['leather_d'])
    for p in t.data.polygons:
        if max(t.data.vertices[i].co.z for i in p.vertices) < hem_z + 5.0:
            p.material_index = 1
    if not legion:
        # exomis: worker's tunic pinned on the left shoulder, right shoulder bare
        cut(t, lambda co: co.z > 124 + 0.75 * (co.x + 10) and co.x < 6)
    SKB = {'pelvis': 3.0, 'spine_01': 2.0}
    add(t, ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'clavicle_l', 'clavicle_r', 'thigh_l', 'thigh_r'], 1, 0.35, SKB)
    sleeves = ('l', 'r') if legion else ('l',)
    for s in sleeves:
        sh, el = J['upperarm_' + s], J['lowerarm_' + s]
        sl = V.loft('Sleeve_' + s, [(lerp(sh, el, -0.15) + Vector((0, 0, 1.5)), 8.3 * bulk, 8.0), (lerp(sh, el, 0.2), 7.6 * bulk, 7.4),
                                    (lerp(sh, el, 0.42), 7.4 * bulk, 7.2, folds(0.05, 5))], segs=14, mat=C, coll=coll, caps=False)
        add(sl, ['clavicle_' + side_name(s), 'upperarm_' + s, 'spine_03'], 1, 0.3)

def side_name(s):
    return s

def belt(z0, z1, rx, ry, mat, name='Belt'):
    b = V.loft(name, [((0, 0, z0), rx, ry), ((0, 0, (z0 + z1) / 2), rx + 0.4, ry + 0.4), ((0, 0, z1), rx, ry)], segs=20, mat=mat, coll=coll, caps=False)
    sd = b.modifiers.new('Thick', 'SOLIDIFY')
    sd.thickness = 0.9
    add(b, ['pelvis', 'spine_01'], 1, 0.3)
    return b

def bands_on(seg_a, seg_b, ts, r, name, mat, cand, h=2.6):
    for i, t in enumerate(ts):
        c = lerp(seg_a, seg_b, t)
        d = (seg_b - seg_a).normalized()
        rr = r(t)
        ob = V.loft('%s_%d' % (name, i), [(c - d * h / 2, rr, rr * 1.05), (c, rr + 0.2, rr * 1.05 + 0.2), (c + d * h / 2, rr * 0.97, rr * 1.02)],
                    segs=14, mat=mat, coll=coll, caps=False)
        sd = ob.modifiers.new('Thick', 'SOLIDIFY')
        sd.thickness = 0.6
        add(ob, cand, 1, 0.2)

def teren():
    body()
    head(hair=True, brow_tilt=11, brow_h=3.4)
    tunic(65)
    belt(99, 109, 17.6, 12.9, M['leather'])
    add(V.box('BeltPlate', (0, -13.6, 104), (8.0, 1.2, 7.0), mat=M['iron'], coll=coll, bevel=0.6), 'pelvis', 0, 0.25)
    for x in (-11, -5.5, 5.5, 11):
        add(V.ellipsoid('BeltStud', (x, -12.9 - abs(x) * 0.0 + (abs(x) / 17.6) ** 2 * 4.5, 104), (0.9, 0.6, 0.9),
                        mat=M['iron'], coll=coll, u=8, v=6), 'pelvis', 0, 0.1)
    # pinned shoulder knot of the exomis (left)
    add(V.ellipsoid('TunicKnot', (12, -8.5, 143), (3.4, 2.6, 2.6), rot=(0, 30, 0), mat=M['cloth'], coll=coll),
        ['clavicle_l', 'spine_03'], 1, 0.25)
    # left shoulder guard (galerus-like plate with raised flange)
    sh = J['upperarm_l']
    def dish(p, u):  # curved plate that wraps the shoulder, raised rim toward the neck
        r2 = (u.x ** 2 + u.y ** 2)
        lip = 2.2 * max(0.0, -u.x - 0.55) / 0.45
        return Vector((p.x, p.y, p.z - 5.5 * r2 + lip))
    add(V.ellipsoid('ShoulderPlate_l', sh + Vector((2.0, 0.3, 7.0)), (12.5, 11.0, 1.6), rot=(0, 30, 0), mat=M['iron'], coll=coll,
                    u=20, v=10, deform=dish), ['clavicle_l', 'upperarm_l'], 1, 0.3, {'upperarm_l': 2.0})
    add(V.loft('ShoulderStrap_l', [((7, -9.8, 128), 2.2, 0.6), ((13, -8, 140), 2.2, 0.6), ((17, -2, 146.5), 2.2, 0.6),
                                   ((15, 7, 140), 2.2, 0.6), ((9, 10.8, 128), 2.2, 0.6)], segs=6, mat=M['leather_d'], coll=coll),
        ['spine_03', 'clavicle_l', 'spine_02'], 1, 0.2)
    # manica on the sword arm (right)
    bands_on(J['upperarm_r'], J['lowerarm_r'], [0.16, 0.3, 0.44, 0.58, 0.72, 0.86], lambda t: 8.5 - t * 2.6, 'Manica_Upper', M['iron'],
             ['clavicle_r', 'upperarm_r', 'lowerarm_r'], h=5.2)
    bands_on(J['lowerarm_r'], J['hand_r'], [0.1, 0.25, 0.4, 0.55, 0.7, 0.85], lambda t: 7.0 - t * 2.8, 'Manica_Lower', M['iron'],
             ['upperarm_r', 'lowerarm_r', 'hand_r'], h=4.6)
    add(V.ellipsoid('ElbowCop_r', J['lowerarm_r'] + Vector((0, 3.0, 0)), (4.6, 2.6, 4.6), mat=M['iron'], coll=coll),
        ['upperarm_r', 'lowerarm_r'], 1, 0.25)
    # leather bracer (left forearm)
    el, wr = J['lowerarm_l'], J['hand_l']
    add(V.loft('Bracer_l', [(lerp(el, wr, 0.45), 5.0, 5.3), (lerp(el, wr, 0.95), 4.0, 4.3)], segs=12, mat=M['leather'], coll=coll, cap_ext=0.05),
        ['lowerarm_l', 'hand_l'], 1, 0.25)
    # greave on the lead (left) leg
    x = J['calf_l'].x
    add(V.loft('Greave_l', [((x, -0.4, 47), 6.8, 7.0), ((x, 0.2, 39), 7.1, 7.6), ((x, 0.8, 28), 6.0, 6.4), ((x, 1.0, 20), 5.6, 5.9)],
               segs=14, mat=M['iron'], coll=coll, cap_ext=0.05), ['calf_l', 'thigh_l', 'foot_l'], 1, 0.3)
    add(V.ellipsoid('KneeCop_l', J['calf_l'] + Vector((0, -5.0, 1.0)), (5.0, 2.8, 5.6), mat=M['iron'], coll=coll),
        ['thigh_l', 'calf_l'], 1, 0.25)
    boots()

def legionary():
    body()
    head(hair=False, brow_tilt=17, brow_h=3.1)
    tunic(57, legion=True)
    # lorica segmentata: torso hoops
    zs = [107, 112, 117, 122, 127, 132]
    for i, z in enumerate(zs):
        rx = {107: 18.6, 112: 19.2, 117: 20.4, 122: 21.8, 127: 22.9, 132: 23.8}[z] * bulk
        ry = {107: 13.6, 112: 13.8, 117: 14.2, 122: 14.8, 127: 15.2, 132: 15.2}[z] * bulk
        ob = V.loft('Lorica_Hoop_%d' % i, [((0, -0.3, z - 2.7), rx - 0.6, ry - 0.6), ((0, -0.4, z + 0.6), rx, ry), ((0, -0.4, z + 3.0), rx - 0.2, ry - 0.2)],
                    segs=20, mat=M['iron'], coll=coll, caps=False)
        sd = ob.modifiers.new('Thick', 'SOLIDIFY')
        sd.thickness = 0.7
        add(ob, ['spine_01', 'spine_02', 'spine_03'], 1, 0.3)
    add(V.loft('Lorica_Chest', [((0, -0.4, 135), 24.0 * bulk, 15.0 * bulk), ((0, -0.2, 141), 22.6 * bulk, 13.6 * bulk), ((0, 0.4, 148), 14.5, 10.0)],
               segs=20, mat=M['iron'], coll=coll, caps=False), ['spine_03', 'clavicle_l', 'clavicle_r', 'neck_01'], 1, 0.3)
    for s in ('l', 'r'):
        sg = side(s)
        sh = J['upperarm_' + s]
        for i in range(4):
            c = sh + Vector((sg * (-3.0 + i * 3.0), 0.2, 7.0 - i * 3.0))
            add(V.ellipsoid('Lorica_Shoulder_%s_%d' % (s, i), c, (8.5, 11.0, 2.0), rot=(0, sg * (18 + i * 17), 0), mat=M['iron'], coll=coll),
                ['clavicle_' + s, 'upperarm_' + s], 1, 0.25)
    belt(99, 105, 17.9, 13.3, M['leather'], 'Cingulum')
    for i, x in enumerate((-6, -2, 2, 6)):
        add(V.box('Apron_%d' % i, (x, -14.2 - abs(x) * 0.12, 90), (2.2, 0.5, 22), mat=M['leather_d'], coll=coll, bevel=0.3),
            ['pelvis', 'thigh_l', 'thigh_r'], 0, 0.15)
        for z in (97, 91, 85):
            add(V.ellipsoid('ApronStud', (x, -14.8 - abs(x) * 0.12, z), (1.0, 0.5, 1.0), mat=M['bronze'], coll=coll, u=8, v=5), 'pelvis', 0, 0.08)
        add(V.box('ApronTip_%d' % i, (x, -14.6 - abs(x) * 0.12, 78.5), (2.6, 0.7, 2.6), mat=M['bronze'], coll=coll, bevel=0.3), 'pelvis', 0, 0.1)
    add(V.loft('Focale', [((0, 0.5, 146), 10.5 * bulk, 8.6, folds(0.06, 5)), ((0, 0.3, 150), 9.2 * bulk, 8.0, folds(0.06, 5))],
               segs=16, mat=M['band'], coll=coll), ['spine_03', 'neck_01'], 1, 0.25)
    # galea helmet
    H = M['iron']
    def dome(p, u):
        return Vector((p.x, p.y, p.z if u.z > 0 else p.z * 0.25))
    add(V.ellipsoid('Helmet_Dome', HC + Vector((0, 0.6, 3.4)), (9.4, 11.2, 9.6), mat=H, coll=coll, u=24, v=14, deform=dome), 'head', 1, 0.35)
    add(V.loft('Helmet_Brow', [(HC + Vector((0, 0.6, 2.2)), 9.9, 11.7), (HC + Vector((0, 0.6, 4.0)), 9.9, 11.7)], segs=24, mat=M['bronze'], coll=coll, caps=False), 'head', 1, 0.25)
    add(V.ellipsoid('Helmet_NeckGuard', HC + Vector((0, 10.5, -2.5)), (11.5, 6.0, 1.4), rot=(-35, 0, 0), mat=H, coll=coll), 'head', 1, 0.3)
    for s in ('l', 'r'):
        sg = side(s)
        add(V.ellipsoid('Helmet_Cheek_' + s, HC + Vector((sg * 8.4, -3.8, -4.8)), (0.9, 4.2, 7.4), rot=(14, 0, -sg * 16), mat=M['iron'], coll=coll), 'head', 1, 0.25)
    add(V.ellipsoid('Helmet_CrestHolder', HC + Vector((0, 0.6, 12.6)), (1.3, 3.0, 1.4), mat=M['bronze'], coll=coll), 'head', 1, 0.2)
    add(V.ellipsoid('Helmet_Crest', HC + Vector((0, 3.0, 14.0)), (2.2, 15.0, 11.0), rot=(-6, 0, 0), mat=M['crest'], coll=coll, u=16, v=10), 'head', 1, 0.3)
    boots('leather')

if WHO == 'teren':
    teren()
else:
    legionary()

# ---------------------------------------------------------------- skin
for ob, bones, sub, ol, bias in PARTS:
    if isinstance(bones, str):
        V.rigid(ob, arm, bones)
    else:
        V.skin(ob, arm, bones, bias=bias)
    V.finish(ob, sub, ol)

# weapons attached to sockets (rest pose)
if WHO == 'teren':
    gl = P.build_gladius(coll)
    for o in gl:
        V.attach_to_bone(o, arm, 'weapon_r', Matrix.Rotation(math.radians(-90), 4, 'X'))
else:
    pm = {'wood': M['wood'], 'bronze': M['bronze'], 'iron': M['iron'], 'shield': M['shield'], 'emblem': M['emblem']}
    pil = P.build_pilum(coll, pm)
    for o in pil:
        V.attach_to_bone(o, arm, 'weapon_r', Matrix.Rotation(math.radians(-90), 4, 'X') @ Matrix.Translation((0, 0, -92)))
    # gladius in scabbard on the right hip
    gmat = P.gladius_mats()
    sc = V.loft('Scabbard', [((0, 0, 7), 3.4, 1.6), ((0, 0, 40), 3.1, 1.5), ((0, 0, 58), 2.4, 1.3), ((0, 0, 66), 0.9, 0.9)], segs=10,
                mat=M['leather_d'], coll=coll)
    V.finish(sc, 1, 0.25)
    for z in (9, 26, 60):
        r = V.loft('ScabbardRing', [((0, 0, z - 0.8), 3.6, 1.8), ((0, 0, z + 0.8), 3.6, 1.8)], segs=10, mat=M['bronze'], coll=coll)
        V.finish(r, 1, 0.15)
    hilt = [o for o in P.build_gladius(coll, gmat, prefix='SM_Gladius_Legion') if 'Blade' not in o.name and 'Forge' not in o.name]
    for o in [o for o in bpy.data.objects if o.name.startswith(('Scabbard', 'SM_Gladius_Legion'))]:
        if o.name.startswith('SM_Gladius_Legion') and ('Blade' in o.name or 'Forge' in o.name):
            bpy.data.objects.remove(o)
            continue
        M_ = Matrix.Translation((-21, 4, 95)) @ Matrix.Rotation(math.radians(160), 4, 'Y') @ Matrix.Rotation(math.radians(-10), 4, 'X')
        for v in o.data.vertices:
            v.co = M_ @ v.co
        o.parent = arm
        o.vertex_groups.new(name='pelvis').add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        md = o.modifiers.new('Armature', 'ARMATURE')
        md.object = arm
        while o.modifiers.find('Armature') > 0:
            with bpy.context.temp_override(object=o):
                bpy.ops.object.modifier_move_up(modifier='Armature')

# ---------------------------------------------------------------- rig + pose
err = V.build_control_rig(arm)
pb = arm.pose.bones
CT = V.CTRL_PREFIX

def stance_teren():
    V.set_world_loc(pb['pelvis'], (0, 1.5, -5.5))
    V.set_world_rot(pb['pelvis'], V.qrot((0, 0, 1), 14))
    V.set_world_rot(pb['spine_02'], V.qrot((1, 0, 0), 4) @ V.qrot((0, 0, 1), -6))
    V.set_world_rot(pb['spine_03'], V.qrot((1, 0, 0), 3) @ V.qrot((0, 0, 1), -6))
    V.set_world_rot(pb['head'], V.qrot((1, 0, 0), 5) @ V.qrot((0, 0, 1), -6))
    V.set_world_loc(pb[CT + 'foot_l'], (3, -15, 0))
    V.set_world_rot(pb[CT + 'foot_l'], V.qrot((0, 0, 1), 10))
    V.set_world_loc(pb[CT + 'foot_r'], (-5, 15, 0))
    V.set_world_rot(pb[CT + 'foot_r'], V.qrot((0, 0, 1), -35))
    V.set_world_loc(pb[CT + 'knee_l'], (10, 0, 0))
    V.set_world_loc(pb[CT + 'knee_r'], (-25, 10, 0))
    # sword hand: low and forward, blade rising forward
    tdir = Vector((-0.25, -0.86, 0.45)).normalized()
    ddir = (Vector((0, 0, -1)) - tdir * Vector((0, 0, -1)).dot(tdir)).normalized()
    q = V.q_from_pairs(Vector((0, -1, 0)), tdir, J['_dir_r'], ddir)
    V.pose_hand(arm, 'r', (-31, -13, 99), q)
    V.set_world_loc(pb[CT + 'elbow_r'], (-35, 20, -5))
    V.curl_fingers(arm, 'r', 80, 30)
    # off hand: loose fist, forward guard
    q2 = V.q_from_pairs(J['_dir_l'], Vector((-0.1, -0.75, -0.65)), Vector((0, -1, 0)), Vector((-0.6, -0.3, 0.7)))
    V.pose_hand(arm, 'l', (24, -12, 106), q2)
    V.set_world_loc(pb[CT + 'elbow_l'], (25, -10, -15))
    V.curl_fingers(arm, 'l', 55, 20)

def stance_legion():
    V.set_world_loc(pb['pelvis'], (0, 0, -2.0))
    V.set_world_rot(pb['spine_03'], V.qrot((0, 0, 1), -4))
    V.set_world_rot(pb['head'], V.qrot((0, 0, 1), -8) @ V.qrot((1, 0, 0), -2))
    V.set_world_loc(pb[CT + 'foot_l'], (2, -6, 0))
    V.set_world_rot(pb[CT + 'foot_l'], V.qrot((0, 0, 1), 12))
    V.set_world_loc(pb[CT + 'foot_r'], (-3, 6, 0))
    V.set_world_rot(pb[CT + 'foot_r'], V.qrot((0, 0, 1), -18))
    # pilum hand: vertical shaft, knuckles forward
    q = V.q_from_pairs(Vector((0, -1, 0)), Vector((0, 0, 1)), J['_dir_r'], Vector((0, -1, 0)))
    gp_rest = V.grip_point(J, 'r')
    wr = Vector((-33, -14, 0)) + Vector((0, 0, 92)) - q @ (gp_rest - J['hand_r'])
    V.pose_hand(arm, 'r', wr, q)
    V.set_world_loc(pb[CT + 'elbow_r'], (-25, 0, -5))
    V.curl_fingers(arm, 'r', 85, 35)
    # shield hand: fist forward, thumb inward
    q2 = V.q_from_pairs(J['_dir_l'], Vector((0.1, -1, 0)), Vector((0, -1, 0)), Vector((-1, 0, 0.2)))
    V.pose_hand(arm, 'l', (19, -27, 110), q2)
    V.set_world_loc(pb[CT + 'elbow_l'], (35, -10, -25))
    V.curl_fingers(arm, 'l', 85, 35)

if WHO == 'teren':
    stance_teren()
else:
    stance_legion()
bpy.context.view_layer.update()

if WHO == 'legionary':
    pm = {'wood': M['wood'], 'bronze': M['bronze'], 'iron': M['iron'], 'shield': M['shield'], 'emblem': M['emblem']}
    sh_parts = P.build_scutum(coll, pm)
    bpy.context.view_layer.update()
    hand_m = arm.matrix_world @ pb['shield_l'].matrix
    centre = hand_m.translation + Vector((0, -6.5, 0))
    W = Matrix.Translation(centre) @ Matrix.Rotation(math.radians(12), 4, 'Z')
    for o in sh_parts:
        o.matrix_world = W
        bpy.context.view_layer.update()
        mw = o.matrix_world.copy()
        o.parent = arm
        o.parent_type = 'BONE'
        o.parent_bone = 'shield_l'
        bpy.context.view_layer.update()
        o.matrix_world = mw

# ---------------------------------------------------------------- render
V.setup_render(1100, 1650)
key = V.key_light(yaw=-5, pitch=42)
key.data.use_shadow = True
fill = V.key_light(yaw=-150, pitch=20, strength=0.5, color=(0.7, 0.78, 1.0), name='Fill')
fill.data.use_shadow = False
for o in coll.objects:
    pass
if WHO == 'teren':
    cam = V.camera((0, 0, 97), yaw=-35, pitch=6, frame_h=212, lens=120)
else:
    cam = V.camera((0, 0, 106), yaw=-35, pitch=6, frame_h=230, lens=120)
tag = 'Teren' if WHO == 'teren' else 'Legionary'
V.render(OUT + '\\%s_34.png' % tag)
V.render_silhouette(OUT + '\\%s_sil.png' % tag)
# face close-up
bpy.context.view_layer.update()
hm = arm.matrix_world @ pb['head'].matrix
hc = hm @ Vector((0, 12.5, 0)) if False else hm.translation + (hm.to_3x3() @ Vector((0, 12.0, 0)))
V.setup_render(800, 800)
bpy.context.scene.camera = V.camera(hc, yaw=-28, pitch=4, frame_h=38, lens=120, name='FaceCam')
V.render(OUT + '\\%s_face.png' % tag)
bpy.context.scene.camera = cam
bpy.ops.wm.save_as_mainfile(filepath=V.ART + r"\Characters\%s.blend" % tag)
print('DONE', WHO, 'rig err', err)
