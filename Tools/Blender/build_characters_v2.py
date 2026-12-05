"""Style sheet v2 (inked dark graphic novel): Teren Kest and the legionary on the
unchanged SK_Varrum_Base skeleton, with M_Varrum_Ink materials, grim faces,
battered gear and dynamic poses.
Usage: run_blender.ps1 build_characters_v2.py teren|legionary"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix, Quaternion, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vr_common as V
import vr_ink as I
import vr_props as P
I.install()

WHO = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'teren'
OUT = V.ART + r"\StyleSheet\Renders_v2"
os.makedirs(OUT, exist_ok=True)
BLOOD = (0.88, 0.06, 0.04)
ACC = BLOOD

V.reset_scene()
coll = V.collection('CH_' + WHO.capitalize())
J = V.joints()
arm = V.build_armature(J, coll)

# key light (from the character's left, high) and rim (from behind-right)
KEY_YAW, KEY_PITCH = (6, 40) if WHO == 'teren' else (10, 40)
def sun_to_light(yaw, pitch):
    e = Euler((math.radians(90 - pitch), 0, math.radians(yaw)), 'XYZ')
    return -(e.to_matrix() @ Vector((0, 0, -1)))
I.KEY_TO_LIGHT = sun_to_light(KEY_YAW, KEY_PITCH).normalized()
I.RIM_DIR = Vector((-0.75, 0.5, 0.42)).normalized()

def side(s):
    return 1 if s == 'l' else -1

def lerp(a, b, t):
    return a + (b - a) * t

def hsh(*a):
    return (math.sin(a[0] * 12.9898 + (a[1] if len(a) > 1 else 0) * 78.233 + (a[2] if len(a) > 2 else 0) * 37.719) * 43758.5453) % 1.0

def ink(name, c, **k):
    k.setdefault('accent', ACC)
    return I.ink_mat(name, c, **k)

# ---------------------------------------------------------------- materials
T = WHO == 'teren'
M = {
    'skin': ink('M_Ink_Skin_' + WHO, (0.68, 0.53, 0.45) if T else (0.62, 0.47, 0.39), grime=0.3, mid=(0.62, 0.55, 0.56)),
    'stub': ink('M_Ink_Stubble_' + WHO, (0.36, 0.30, 0.28) if T else (0.40, 0.37, 0.35), grime=0.5, grime_scale=3.0),
    'white': ink('M_Ink_EyeWhite', (0.80, 0.77, 0.72), grime=0.0, hatch=0.0, rim=0.0),
    'iris': V.flat_mat('M_Ink_Iris_' + WHO, (0.30, 0.22, 0.14) if T else (0.33, 0.34, 0.28)),
    'dark': V.flat_mat('M_Ink_FaceLine', I.INK),
    'spec': V.flat_mat('M_Ink_EyeSpec', (0.95, 0.93, 0.88)),
    'lip': ink('M_Ink_Lip_' + WHO, (0.50, 0.33, 0.30), grime=0.2),
    'hair': ink('M_Ink_Hair_' + WHO, (0.24, 0.20, 0.17), grime=0.1, hatch=0.7),
    'leather': ink('M_Ink_Leather', (0.33, 0.24, 0.18), grime=0.6),
    'leather_d': ink('M_Ink_LeatherDark', (0.19, 0.15, 0.12), grime=0.5),
}
if T:
    M.update({
        'cloth': ink('M_Ink_Tunic_Teren', (0.50, 0.46, 0.39), grime=0.7, grime_scale=0.7),
        'band': ink('M_Ink_TunicBand_Teren', (0.30, 0.13, 0.10), grime=0.5),
        'iron': ink('M_Ink_Iron_Brannoc', (0.50, 0.52, 0.53), metal=True, grime=0.65),
        'hide': ink('M_Ink_Hide', (0.27, 0.22, 0.18), grime=0.6, grime_scale=1.5),
        'wrap': ink('M_Ink_Wrap', (0.55, 0.50, 0.43), grime=0.8, grime_scale=1.5),
        'wood': ink('M_Ink_Wood', (0.32, 0.23, 0.16), grime=0.5),
    })
else:
    M.update({
        'cloth': ink('M_Ink_Tunic_Legion', (0.42, 0.15, 0.12), grime=0.6, grime_scale=0.7),
        'band': ink('M_Ink_Focale', (0.60, 0.56, 0.49), grime=0.7),
        'iron': ink('M_Ink_Iron_Imperial', (0.58, 0.59, 0.61), metal=True, grime=0.55),
        'bronze': ink('M_Ink_Bronze_Imperial', (0.45, 0.38, 0.27), metal=True, grime=0.5),
        'crest': ink('M_Ink_Crest', (0.30, 0.09, 0.08), grime=0.3, grime_scale=2.0),
        'shield': ink('M_Ink_Scutum', (0.40, 0.14, 0.11), grime=0.85, grime_scale=0.6),
        'emblem': ink('M_Ink_ScutumEmblem', (0.58, 0.52, 0.40), grime=0.9),
        'wood': ink('M_Ink_Wood', (0.36, 0.26, 0.17), grime=0.5),
    })

PARTS = []
def add(ob, bones, sub=1, outline=0.55, bias=None):
    PARTS.append((ob, bones, sub, outline, bias))
    return ob

def dent(ob, amt=0.5, freq=0.35):
    """Hammered dents and bent edges on armour."""
    me = ob.data
    for v in me.vertices:
        n = v.normal
        p = v.co * freq
        d = math.sin(p.x * 1.7 + 0.3) * math.sin(p.y * 2.3 + 1.1) * math.sin(p.z * 1.9 + 2.0)
        d += 0.6 * (hsh(round(p.x, 0), round(p.y, 0), round(p.z, 0)) - 0.5)
        v.co -= n * amt * d
    return ob

# ---------------------------------------------------------------- base body
bulk = 1.0 if T else 1.07
def torso_rings():
    R = [(84, 12, 9.5, 0), (89, 15.5, 11, 0), (96, 16.5, 11.5, 0), (104, 14.4, 10.4, 0),
         (114, 16.0, 11.0, -0.3), (124, 19.2, 12.2, -1.2), (133, 21.2, 12.6, -1.2), (140, 21.6, 11.8, -0.4),
         (146.5, 18.6, 10.2, 0.2), (152.0, 12.0, 8.2, 0.8)]
    return [((0, dy, z), rx * (bulk if z > 110 else 1.0), ry * (bulk if z > 110 else 1.0)) for z, rx, ry, dy in R]

def body():
    S = M['skin']
    add(V.loft('Body_Torso', torso_rings(), segs=18, mat=S, coll=coll),
        ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'clavicle_l', 'clavicle_r', 'thigh_l', 'thigh_r'])
    add(V.loft('Body_Neck', [((0, 1.0, 146), 9.0 * bulk, 7.8), ((0, 0.6, 152), 7.4 * bulk, 6.7), ((0, -0.2, 159), 6.1, 6.0)],
               segs=12, mat=S, coll=coll), ['spine_03', 'neck_01', 'head'])
    for s in ('l', 'r'):
        sg = side(s)
        d = J['_dir_' + s]
        sh, el, wr = J['upperarm_' + s], J['lowerarm_' + s], J['hand_' + s]
        add(V.ellipsoid('Body_Delt_' + s, sh + Vector((0.3 * sg, 0, -0.5)), (7.8 * bulk, 7.5, 7.3 * bulk), rot=(0, 40 * sg, 0), mat=S, coll=coll),
            ['clavicle_' + s, 'upperarm_' + s, 'spine_03'])
        k = bulk * 1.15
        add(V.loft('Body_UpperArm_' + s, [(lerp(sh, el, -0.05), 6.6 * k, 6.4 * k), (lerp(sh, el, 0.35), 6.4 * k, 6.3 * k),
                                         (lerp(sh, el, 0.75), 5.0 * k, 4.9 * k), (lerp(sh, el, 1.05), 4.4, 4.3)],
                   segs=12, mat=S, coll=coll), ['clavicle_' + s, 'upperarm_' + s, 'lowerarm_' + s])
        add(V.loft('Body_Forearm_' + s, [(lerp(el, wr, -0.06), 4.6, 4.5), (lerp(el, wr, 0.25), 4.8 * k, 5.6 * k),
                                        (lerp(el, wr, 0.7), 3.6, 4.2), (lerp(el, wr, 1.02), 2.7, 3.5)],
                   segs=12, mat=S, coll=coll), ['upperarm_' + s, 'lowerarm_' + s, 'hand_' + s])
        kn = J['index_01_' + s]
        add(V.loft('Body_Palm_' + s, [(lerp(wr, kn, -0.05), 2.4, 3.5), (lerp(wr, kn, 0.5), 2.3, 4.6), (lerp(wr, kn, 1.05), 2.0, 4.7)],
                   segs=10, mat=S, coll=coll), ['lowerarm_' + s, 'hand_' + s])
        f1, f2, fe = J['index_01_' + s], J['index_02_' + s], J['index_end_' + s]
        for fi, (off, ln) in enumerate(((-3.1, 0.93), (-1.05, 1.0), (1.05, 0.95), (3.0, 0.78))):
            o = Vector((0, off, 0))
            a, b_, c_ = f1 + o - d * 0.6, lerp(f1, f2, ln) + o, f1 + (fe - f1) * ln + o
            add(V.loft('Body_Finger%d_%s' % (fi, s), [(a, 1.4, 1.1), (lerp(a, b_, 0.6), 1.3, 1.05), (b_, 1.2, 1.0),
                                                     (lerp(b_, c_, 0.6), 1.1, 0.95), (c_, 0.95, 0.85)],
                       segs=8, mat=S, coll=coll), ['hand_' + s, 'index_01_' + s, 'index_02_' + s], 1, 0.2)
        t1, t2, te = J['thumb_01_' + s], J['thumb_02_' + s], J['thumb_end_' + s]
        add(V.loft('Body_Thumb_' + s, [(lerp(wr, t1, 0.3), 2.0, 2.1), (t2, 1.6, 1.6), (te, 1.2, 1.25)], segs=8, mat=S, coll=coll),
            ['hand_' + s, 'thumb_01_' + s, 'thumb_02_' + s], 1, 0.3)
        th, kn2, an = J['thigh_' + s], J['calf_' + s], J['foot_' + s]
        add(V.loft('Body_Thigh_' + s, [(lerp(th, kn2, -0.05), 9.8, 10.0), (lerp(th, kn2, 0.3), 9.4, 9.6),
                                       (lerp(th, kn2, 0.72), 7.3, 7.4), (lerp(th, kn2, 1.04), 5.8, 6.0)],
                   segs=12, mat=S, coll=coll), ['pelvis', 'thigh_' + s, 'calf_' + s])
        add(V.loft('Body_Calf_' + s, [(lerp(kn2, an, -0.04), 5.6, 5.7), (lerp(kn2, an, 0.25) + Vector((0, 1.0, 0)), 6.2, 6.8),
                                      (lerp(kn2, an, 0.7), 4.3, 4.5), (lerp(kn2, an, 1.0), 3.7, 3.9)],
                   segs=12, mat=S, coll=coll), ['thigh_' + s, 'calf_' + s, 'foot_' + s])

def boots(color='leather', wraps=True):
    for s in ('l', 'r'):
        x = J['foot_' + s].x
        L = M[color]
        add(V.loft('Boot_Shaft_' + s, [((x, 1.2, 30), 5.6, 5.8), ((x, 1.4, 18), 5.0, 5.2), ((x, 1.6, 10), 4.8, 5.1), ((x, 2.0, 6), 4.9, 5.3)],
                   segs=12, mat=L, coll=coll, cap_ext=0.1), ['calf_' + s, 'foot_' + s])
        add(V.loft('Boot_Foot_' + s, [((x, 5.0, 6.5), 5.0, 4.9), ((x, 0.5, 5.0), 5.4, 4.3), ((x, -6, 4.0), 5.7, 3.5),
                                      ((x, -12, 3.2), 5.6, 3.0), ((x, -18.5, 3.0), 4.5, 2.4)],
                   segs=12, mat=L, coll=coll), ['foot_' + s, 'ball_' + s])
        if wraps:
            for i, z in enumerate((12, 17, 22, 27)):
                tilt = Vector((0, 0.18 * (1 if i % 2 else -1), 0))
                add(V.loft('Boot_Wrap_%s_%d' % (s, i), [(Vector((x, 1.4, z - 0.9)) - tilt * 2, 5.45 - i * 0.05, 5.7), (Vector((x, 1.4, z + 0.9)) + tilt * 2, 5.5, 5.75)],
                           segs=12, mat=M['leather_d'], coll=coll, cap_ext=0), ['calf_' + s, 'foot_' + s], 1, 0.25)

# ---------------------------------------------------------------- head & grim face
HC = Vector((0, -1.2, 167.4))
HR = Vector((7.8, 9.6, 11.8))

def head_deform(p, u):
    x, y, z = u.x, u.y, u.z
    f = max(0.0, min(1.0, (0.15 - z) / 1.15))
    x *= 1 - 0.20 * f ** 1.3            # square, heavy jaw
    if y > 0:
        y *= 1 - 0.45 * f
        if z > -0.1:
            y *= 1.06
    else:
        y = y * (1 - 0.06 * f) - 0.08 * f
    if y < -0.62:
        y = -0.62 + (y + 0.62) * 0.55
    if -0.05 < z < 0.45 and y < -0.4:
        y -= 0.05 * (1 - abs(z - 0.22) / 0.27)   # heavy brow ridge
    if -0.45 < z < 0.05:
        x *= 1.05                                  # cheekbones
    return Vector((x * HR.x, y * HR.y, z * HR.z))

def head(hair=True, brow_tilt=20, brow_h=2.9, age=0.5, scar=None):
    S = M['skin']
    h = V.ellipsoid('Head', HC, (1, 1, 1), mat=S, coll=coll, u=30, v=20, deform=head_deform)
    add(h, 'head', 1, 0.45)
    bpy.context.view_layer.update()

    def fp(x, z):
        ok, loc, nrm, _ = h.ray_cast(Vector((x, -60, HC.z + z)), Vector((0, 1, 0)))
        return loc, nrm.normalized()

    def feat(name, loc, n, radii, mat, roll=0.0, outline=0.0, u=12, v=8, pitch=0.0):
        q = Vector((0, -1, 0)).rotation_difference(n) @ Quaternion((0, 1, 0), math.radians(roll)) @ Quaternion((1, 0, 0), math.radians(pitch))
        ob = V.ellipsoid(name, (0, 0, 0), radii, mat=mat, coll=coll, u=u, v=v)
        for vt in ob.data.vertices:
            vt.co = loc + q @ vt.co
        add(ob, 'head', 1 if outline else 0, outline)
        return ob

    def stroke(name, x, z, length, roll, w=0.17, lift=0.12):
        loc, n = fp(x, z)
        return feat(name, loc + n * lift, n, (w, 0.2, length), M['dark'], roll=roll, u=8, v=6)

    # stubble shell over the lower face
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=30, v_segments=20, radius=1.0)
    kill = []
    for vt in bm.verts:
        u = vt.co.copy()
        if u.z > -0.12 - (0.25 if u.y > -0.5 else 0.0) or u.y > 0.35:
            kill.append(vt)
        vt.co = HC + head_deform(None, u) * 1.012
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    add(V.bm_to_obj('Stubble', bm, M['stub'], coll), 'head', 1, 0.0)

    for s in ('l', 'r'):
        sg = side(s)
        loc, n = fp(3.4 * sg, 0.5)
        n = (n + Vector((0.12 * sg, 0, 0))).normalized()
        feat('Eye_' + s, loc + n * -0.2, n, (1.8, 0.7, 1.0), M['white'], outline=0.06)
        feat('Iris_' + s, loc + n * 0.36 + Vector((-0.2 * sg, 0, 0.05)), n, (0.8, 0.34, 0.85), M['iris'])
        feat('EyeSpec_' + s, loc + n * 0.62 + Vector((-0.45 * sg, 0, 0.22)), n, (0.15, 0.1, 0.15), M['spec'], u=6, v=4)
        # heavy upper lid pressing down on the eye, ink lid line under it
        feat('Lid_' + s, loc + n * 0.05 + Vector((0, 0, 0.72)), n, (2.0, 0.8, 0.6), M['skin'], roll=-9 * sg)
        feat('LidLine_' + s, loc + n * 0.42 + Vector((0, 0, 0.32)), n, (2.15, 0.42, 0.28), M['dark'], roll=-9 * sg)
        feat('UnderEye_' + s, loc + n * 0.18 + Vector((0.15 * sg, 0, -1.25)), n, (1.4, 0.3, 0.13), M['dark'], roll=8 * sg)
        bl, bn = fp(3.6 * sg, brow_h)
        feat('Brow_' + s, bl + bn * 0.35, bn, (2.9, 0.6, 0.48), M['dark'], roll=-brow_tilt * sg)
        # ink face lines (graphic-novel structure)
        stroke('Nasolabial_' + s, 2.35 * sg, -4.4, 2.3, 22 * sg, w=0.16)
        stroke('Cheekline_' + s, 4.9 * sg, -2.6, 2.4 * (0.6 + age), -18 * sg, w=0.14)
        stroke('Glabella_' + s, 0.65 * sg, 2.4, 1.1, 8 * sg, w=0.13)
        stroke('MouthCorner_' + s, 1.85 * sg, -6.3, 0.7, -35 * sg, w=0.13)
        ear = V.ellipsoid('Ear_' + s, (7.45 * sg, HC.y + 1.2, HC.z - 0.6), (1.1, 2.2, 3.1), rot=(0, 0, 14 * sg), mat=S, coll=coll)
        add(ear, 'head', 1, 0.25)
    for i, z in enumerate((4.6, 5.7)[:1 + int(age > 0.6)]):
        loc, n = fp(0, z)
        feat('ForeheadLine_%d' % i, loc + n * 0.1, n, (3.0 - i * 0.4, 0.2, 0.12), M['dark'], u=10, v=6)
    nl, nn = fp(0, -1.6)
    feat('Nose', nl + nn * 0.5 + Vector((0, 0, -0.2)), nn, (1.1, 1.3, 2.5), S, pitch=-14, outline=0.0)
    stroke('NoseShadow', 0.9, -2.4, 1.2, -10, w=0.12, lift=0.9)
    for s in ('l', 'r'):
        sg = side(s)
        ml, mn = fp(0.95 * sg, -5.75)
        feat('Mouth_' + s, ml + mn * 0.3, mn, (1.25, 0.3, 0.22), M['dark'], roll=-7 * sg)
    ll, ln = fp(0, -6.6)
    feat('LowerLip', ll + ln * 0.25, ln, (1.5, 0.45, 0.5), M['lip'])
    cl, cn = fp(0, -7.6)
    feat('ChinCrease', cl + cn * 0.2, cn, (1.0, 0.2, 0.12), M['dark'])
    if scar:
        x, z, ln_, roll = scar
        stroke('Scar', x, z, ln_, roll, w=0.22, lift=0.15)
        loc, n = fp(x + 0.25, z)
        feat('ScarWelt', loc + n * 0.12, n, (0.3, 0.2, ln_ * 0.9), ink('M_Ink_Scar', (0.74, 0.58, 0.52), grime=0.0), roll=roll)
    if hair:
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=1.0)
        kill = []
        for vt in bm.verts:
            u = vt.co.copy()
            th = 0.55 if u.y < -0.35 else (0.10 if u.y < 0.25 else -0.75)
            if u.z < th:
                kill.append(vt)
            vt.co = HC + head_deform(None, u) * (1.09 + 0.05 * max(0, u.z)) + Vector((0, 0.3, 0.4))
        bmesh.ops.delete(bm, geom=kill, context='VERTS')
        hs = V.bm_to_obj('Hair', bm, M['hair'], coll)
        sd = hs.modifiers.new('Thick', 'SOLIDIFY')
        sd.thickness = 1.2
        sd.offset = -1
        add(hs, 'head', 1, 0.45)
        # cropped, shaggy smith's hair: tapered locks that hug the skull and flow
        # out from the crown (fringe stops above the brow so the face reads)
        crown = Vector((0, 0.35, 1)).normalized()
        def taper(p, u):
            t = max(0.0, u.z)
            return Vector((p.x * (1 - 0.9 * t), p.y * (1 - 0.7 * t), p.z))
        k = 0
        for el, step, ln_ in ((0.92, 120, 3.6), (0.7, 40, 4.0), (0.42, 30, 4.2), (0.12, 30, 4.4), (-0.25, 30, 4.8)):
            for a_deg in range(0, 360, step):
                a_ = math.radians(a_deg + 13 * el + 17 * hsh(k, el))
                r_ = math.sqrt(max(0.0, 1 - el * el))
                d = Vector((math.sin(a_) * r_, -math.cos(a_) * r_, el))
                if d.y < -0.35 and el < 0.55:      # forehead and face stay clear
                    continue
                if d.y < 0.2 and el < 0.0:
                    continue
                if el < 0.0 and abs(d.x) > 0.75 and d.y < 0.45:
                    continue
                nrm = d.normalized()
                p = HC + head_deform(None, d) * 1.13 + Vector((0, 0.3, 0.4))
                flow = (nrm - crown)
                flow = (flow - nrm * flow.dot(nrm))
                if flow.length < 1e-3:
                    flow = Vector((0, 1, 0))
                flow = (flow.normalized() + Vector((0.25 * (hsh(k, 2.0) - 0.5), 0, -0.15))).normalized()
                xa = flow.cross(nrm).normalized()
                ya = xa.cross(flow).normalized()
                R = Matrix((xa, ya, flow)).transposed()
                L_ = ln_ * (0.8 + 0.4 * hsh(k, 7.0))
                lk = V.ellipsoid('HairLock_%d' % k, (0, 0, 0), (1.45, 0.75, L_), mat=M['hair'], coll=coll,
                                 u=8, v=6, deform=taper)
                for vt in lk.data.vertices:
                    vt.co = p + flow * (L_ * 0.55) + R @ vt.co
                add(lk, 'head', 1, 0.3)
                k += 1
    return h

# ---------------------------------------------------------------- outfits
def cut(ob, pred):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if pred(v.co)], context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()

def folds(amp, n=7, ph=0.0):
    return lambda a: 1 + amp * math.sin(n * a + ph) + amp * 0.5 * math.sin(3 * a + 1.3) + amp * 0.35 * math.sin(17 * a + 0.4)

def tunic(hem_z, legion=False):
    C = M['cloth']
    R = [(150.5, 12.8, 9.2, None), (146, 19.2, 11.4, None), (140, 23.0, 13.2, None), (133, 22.6, 13.9, None),
         (124, 20.6, 13.5, None), (114, 17.4, 12.2, None), (105, 16.3, 11.8, None), (96, 19.0, 14.0, folds(0.03)),
         (84, 22.6, 17.0, folds(0.05)), (73, 25.0, 19.0, folds(0.08, ph=0.7)), (hem_z, 26.4, 20.0, folds(0.1, ph=1.1))]
    rings = []
    for z, rx, ry, pf in R:
        if z < hem_z:
            continue
        b = bulk if z > 110 else 1.0
        r = ((0, -0.4 if 120 < z < 140 else 0, z), rx * b, ry * b)
        rings.append(r + ((pf,) if pf else ()))
    last = rings.pop()
    for dz, k in ((6.0, 0.975), (4.8, 0.98)):
        rings.append(((0, 0, hem_z + dz), last[1] * k, last[2] * k, folds(0.1, ph=1.1)))
    rings.append(last)
    t = V.loft('Tunic', rings, segs=32, mat=C, coll=coll, caps=False)
    t.data.materials.append(M['band'] if not legion else M['leather_d'])
    for p in t.data.polygons:
        if max(t.data.vertices[i].co.z for i in p.vertices) < hem_z + 5.0:
            p.material_index = 1
    # ragged, torn hem
    for v in t.data.vertices:
        if v.co.z < hem_z + 0.5:
            v.co.z -= 8.0 * hsh(v.co.x, v.co.y) ** 2 if not legion else 2.0 * hsh(v.co.x, v.co.y)
    if not legion:
        cut(t, lambda co: co.z > 124 + 0.75 * (co.x + 10) and co.x < 6)
    SKB = {'pelvis': 3.0, 'spine_01': 2.0}
    add(t, ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'clavicle_l', 'clavicle_r', 'thigh_l', 'thigh_r'], 1, 0.5, SKB)
    sleeves = ('l', 'r') if legion else ('l',)
    for s in sleeves:
        sh, el = J['upperarm_' + s], J['lowerarm_' + s]
        sl = V.loft('Sleeve_' + s, [(lerp(sh, el, -0.15) + Vector((0, 0, 1.5)), 8.6 * bulk, 8.3), (lerp(sh, el, 0.2), 8.0 * bulk, 7.8),
                                    (lerp(sh, el, 0.42), 7.8 * bulk, 7.6, folds(0.07, 5))], segs=14, mat=C, coll=coll, caps=False)
        add(sl, ['clavicle_' + s, 'upperarm_' + s, 'spine_03'], 1, 0.45)

def belt(z0, z1, rx, ry, mat, name='Belt'):
    b = V.loft(name, [((0, 0, z0), rx, ry), ((0, 0, (z0 + z1) / 2), rx + 0.4, ry + 0.4), ((0, 0, z1), rx, ry)], segs=24, mat=mat, coll=coll, caps=False)
    sd = b.modifiers.new('Thick', 'SOLIDIFY')
    sd.thickness = 1.0
    add(b, ['pelvis', 'spine_01'], 1, 0.45)
    return b

def bands_on(seg_a, seg_b, ts, r, name, mat, cand, h=2.6, dents=0.0):
    for i, t in enumerate(ts):
        c = lerp(seg_a, seg_b, t)
        d = (seg_b - seg_a).normalized()
        rr = r(t)
        ob = V.loft('%s_%d' % (name, i), [(c - d * h / 2, rr, rr * 1.05), (c, rr + 0.2, rr * 1.05 + 0.2), (c + d * h / 2, rr * 0.97, rr * 1.02)],
                    segs=14, mat=mat, coll=coll, caps=False)
        if dents:
            dent(ob, dents, 0.6)
        sd = ob.modifiers.new('Thick', 'SOLIDIFY')
        sd.thickness = 0.7
        add(ob, cand, 1, 0.35)

def ribbon(name, pts, nrms, width, thick, mat, closed=True):
    bm = bmesh.new()
    n = len(pts)
    loops = []
    for i in range(n):
        p, nr = Vector(pts[i]), Vector(nrms[i]).normalized()
        t = (Vector(pts[(i + 1) % n]) - Vector(pts[i - 1])).normalized()
        up = t.cross(nr).normalized()
        loops.append([bm.verts.new(p + up * width / 2), bm.verts.new(p + up * width / 2 + nr * thick),
                      bm.verts.new(p - up * width / 2 + nr * thick), bm.verts.new(p - up * width / 2)])
    rng = n if closed else n - 1
    for i in range(rng):
        a, b = loops[i], loops[(i + 1) % n]
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    return V.bm_to_obj(name, bm, mat, coll)

def torso_point(a, z, extra=1.0):
    rs = torso_rings()
    for (c0, rx0, ry0), (c1, rx1, ry1) in zip(rs[:-1], rs[1:]):
        if c0[2] <= z <= c1[2]:
            t = (z - c0[2]) / (c1[2] - c0[2])
            rx, ry, dy = lerp(rx0, rx1, t), lerp(ry0, ry1, t), lerp(c0[1], c1[1], t)
            break
    else:
        rx, ry, dy = 18, 12, 0
    p = Vector((math.cos(a) * (rx + extra), dy + math.sin(a) * (ry + extra), z))
    nrm = Vector((math.cos(a) / (rx + extra), math.sin(a) / (ry + extra), 0)).normalized()
    return p, nrm

def teren():
    body()
    head(hair=True, brow_tilt=22, brow_h=2.8, age=0.4, scar=(3.9, 0.6, 3.4, 14))
    tunic(64)
    belt(98, 110, 17.8, 13.1, M['leather'])
    add(dent(V.box('BeltPlate', (0, -13.9, 104), (8.0, 1.2, 8.0), mat=M['iron'], coll=coll, bevel=0.6), 0.25, 0.8), 'pelvis', 0, 0.35)
    for x in (-12, -6, 6, 12):
        add(V.ellipsoid('BeltStud', (x, -13.1 + (abs(x) / 17.8) ** 2 * 4.6, 104), (1.0, 0.7, 1.0), mat=M['iron'], coll=coll, u=8, v=6), 'pelvis', 0, 0.15)
    # baldric strap: left shoulder across the bare chest to the right hip, iron ring at the crossing
    pts, nrs = [], []
    for i in range(40):
        a = 2 * math.pi * i / 40
        z = 125 + 19 * math.cos(a - math.radians(10))
        p, nr = torso_point(a, max(min(z, 146), 100), 1.4 if z < 140 else 2.5)
        pts.append(p)
        nrs.append(nr)
    add(ribbon('Baldric', pts, nrs, 4.2, 0.7, M['leather_d']), ['spine_01', 'spine_02', 'spine_03', 'clavicle_l', 'pelvis'], 0, 0.3)
    add(V.loft('BaldricRing', [((-8, -14.6, 120.5), 2.4, 2.4), ((-8, -15.8, 120.5), 2.4, 2.4)], segs=12, mat=M['iron'], coll=coll, cap_ext=0),
        ['spine_02', 'spine_03'], 1, 0.3)
    # smith's hammer hanging at the left hip (story piece)
    add(V.cylinder('Hammer_Haft', (16.5, -6, 103), (19, -9, 76), 1.2, 1.0, mat=M['wood'], coll=coll, segs=8), ['pelvis', 'thigh_l'], 0, 0.3,
        {'pelvis': 6.0})
    add(dent(V.box('Hammer_Head', (19.3, -9.4, 74), (3.6, 9.5, 3.8), rot=(18, 0, 6), mat=M['iron'], coll=coll, bevel=0.5), 0.2, 0.8),
        ['pelvis', 'thigh_l'], 0, 0.35, {'pelvis': 6.0})
    # hide mantle on the left shoulder, hanging down the back, ragged edge
    bm = bmesh.new()
    rows, cols = 9, 13
    grid = []
    for j in range(rows):
        v = j / (rows - 1)
        row = []
        for i in range(cols):
            u = i / (cols - 1)
            a = math.radians(-30 + u * 200)              # from left front, over the shoulder, round the back
            ztop = 150 - 9 * abs(u - 0.18)
            z = lerp(ztop, 92 + 10 * u - 9 * hsh(i, j) * (j == rows - 1), v)
            p, nr = torso_point(a, max(min(z, 151), 100), 3.2 + 5 * v + (5.5 if z > 140 else 0))
            if z < 100:
                p.z = z
            row.append(bm.verts.new(p))
        grid.append(row)
    for j in range(rows - 1):
        for i in range(cols - 1):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    ml = V.bm_to_obj('HideMantle', bm, M['hide'], coll)
    sd = ml.modifiers.new('Thick', 'SOLIDIFY')
    sd.thickness = 1.4
    add(ml, ['spine_02', 'spine_03', 'clavicle_l', 'pelvis', 'spine_01'], 1, 0.55, {'spine_03': 2.0})
    add(V.ellipsoid('MantleFur', (11, 2, 151), (11, 13, 4.5), rot=(0, 22, 0), mat=M['hide'], coll=coll,
                    deform=lambda p, u: p * (1 + 0.12 * math.sin(u.x * 9 + u.y * 7))), ['clavicle_l', 'spine_03'], 1, 0.5)
    sh = J['upperarm_l']
    def dish(p, u):
        r2 = (u.x ** 2 + u.y ** 2)
        lip = 2.2 * max(0.0, -u.x - 0.55) / 0.45
        return Vector((p.x, p.y, p.z - 5.5 * r2 + lip))
    add(dent(V.ellipsoid('ShoulderPlate_l', sh + Vector((2.5, 0.3, 7.5)), (13.0, 11.5, 1.7), rot=(0, 30, 0), mat=M['iron'], coll=coll,
                         u=20, v=10, deform=dish), 0.6, 0.4), ['clavicle_l', 'upperarm_l'], 1, 0.5, {'upperarm_l': 2.0})
    bands_on(J['upperarm_r'], J['lowerarm_r'], [0.16, 0.3, 0.44, 0.58, 0.72, 0.86], lambda t: 8.8 - t * 2.6, 'Manica_Upper', M['iron'],
             ['clavicle_r', 'upperarm_r', 'lowerarm_r'], h=5.2, dents=0.35)
    bands_on(J['lowerarm_r'], J['hand_r'], [0.1, 0.25, 0.4, 0.55, 0.7, 0.85], lambda t: 7.3 - t * 2.8, 'Manica_Lower', M['iron'],
             ['upperarm_r', 'lowerarm_r', 'hand_r'], h=4.6, dents=0.3)
    add(dent(V.ellipsoid('ElbowCop_r', J['lowerarm_r'] + Vector((0, 3.2, 0)), (4.8, 2.7, 4.8), mat=M['iron'], coll=coll), 0.4, 0.6),
        ['upperarm_r', 'lowerarm_r'], 1, 0.35)
    # dirty cloth wraps on the off-hand forearm and both hands
    el, wr = J['lowerarm_l'], J['hand_l']
    bands_on(el, wr, [0.35, 0.5, 0.65, 0.8, 0.95], lambda t: 5.6 - t * 2.0, 'Wrap_l', M['wrap'], ['lowerarm_l', 'hand_l'], h=3.0)
    for s in ('l', 'r'):
        kn = J['index_01_' + s]
        add(V.loft('HandWrap_' + s, [(lerp(J['hand_' + s], kn, 0.15), 2.8, 4.0), (lerp(J['hand_' + s], kn, 0.8), 2.4, 4.9)],
                   segs=10, mat=M['wrap'], coll=coll, caps=False), ['lowerarm_' + s, 'hand_' + s], 1, 0.3)
    x = J['calf_l'].x
    add(dent(V.loft('Greave_l', [((x, -0.4, 48), 7.0, 7.2), ((x, 0.2, 39), 7.3, 7.8), ((x, 0.8, 30), 6.4, 6.8)],
                    segs=14, mat=M['iron'], coll=coll, cap_ext=0.05), 0.4, 0.5), ['calf_l', 'thigh_l', 'foot_l'], 1, 0.45)
    add(dent(V.ellipsoid('KneeCop_l', J['calf_l'] + Vector((0, -5.2, 1.0)), (5.2, 3.0, 5.8), mat=M['iron'], coll=coll), 0.4, 0.6),
        ['thigh_l', 'calf_l'], 1, 0.4)
    boots()

def legionary():
    body()
    head(hair=False, brow_tilt=24, brow_h=2.7, age=0.9, scar=(-1.2, -1.0, 3.8, -38))
    tunic(57, legion=True)
    zs = [107, 112, 117, 122, 127, 132]
    rxs = {107: 18.6, 112: 19.2, 117: 20.4, 122: 21.8, 127: 22.9, 132: 23.8}
    rys = {107: 13.6, 112: 13.8, 117: 14.2, 122: 14.8, 127: 15.2, 132: 15.2}
    for i, z in enumerate(zs):
        rx, ry = rxs[z] * bulk, rys[z] * bulk
        ob = V.loft('Lorica_Hoop_%d' % i, [((0, -0.3, z - 2.7), rx - 0.6, ry - 0.6), ((0, -0.4, z + 0.6), rx, ry), ((0, -0.4, z + 3.0), rx - 0.2, ry - 0.2)],
                    segs=24, mat=M['iron'], coll=coll, caps=False)
        dent(ob, 0.45, 0.4)
        sd = ob.modifiers.new('Thick', 'SOLIDIFY')
        sd.thickness = 0.8
        add(ob, ['spine_01', 'spine_02', 'spine_03'], 1, 0.45)
    add(dent(V.loft('Lorica_Chest', [((0, -0.4, 135), 24.0 * bulk, 15.0 * bulk), ((0, -0.2, 141), 22.6 * bulk, 13.6 * bulk), ((0, 0.4, 148), 14.5, 10.0)],
                    segs=24, mat=M['iron'], coll=coll, caps=False), 0.4, 0.4), ['spine_03', 'clavicle_l', 'clavicle_r', 'neck_01'], 1, 0.45)
    for s in ('l', 'r'):
        sg = side(s)
        sh = J['upperarm_' + s]
        for i in range(4):
            c = sh + Vector((sg * (-3.0 + i * 3.0), 0.2, 7.0 - i * 3.0))
            add(dent(V.ellipsoid('Lorica_Shoulder_%s_%d' % (s, i), c, (8.5, 11.0, 2.0), rot=(0, sg * (18 + i * 17), 0), mat=M['iron'], coll=coll), 0.35, 0.5),
                ['clavicle_' + s, 'upperarm_' + s], 1, 0.4)
    belt(99, 105, 17.9, 13.3, M['leather'], 'Cingulum')
    for i, x in enumerate((-6, -2, 2, 6)):
        add(V.box('Apron_%d' % i, (x, -14.2 - abs(x) * 0.12, 90), (2.2, 0.5, 22), mat=M['leather_d'], coll=coll, bevel=0.3),
            ['pelvis', 'thigh_l', 'thigh_r'], 0, 0.25)
        for z in (97, 91, 85):
            add(V.ellipsoid('ApronStud', (x, -14.8 - abs(x) * 0.12, z), (1.0, 0.5, 1.0), mat=M['bronze'], coll=coll, u=8, v=5), 'pelvis', 0, 0.1)
    add(V.loft('Focale', [((0, 0.5, 146), 10.8 * bulk, 8.8, folds(0.08, 5)), ((0, 0.3, 150), 9.4 * bulk, 8.2, folds(0.08, 5))],
               segs=16, mat=M['band'], coll=coll), ['spine_03', 'neck_01'], 1, 0.4)
    H = M['iron']
    def dome(p, u):
        return Vector((p.x, p.y, p.z if u.z > 0 else p.z * 0.25))
    add(dent(V.ellipsoid('Helmet_Dome', HC + Vector((0, 0.6, 3.4)), (9.5, 11.3, 9.7), mat=H, coll=coll, u=24, v=14, deform=dome), 0.35, 0.4), 'head', 1, 0.5)
    add(V.loft('Helmet_Brow', [(HC + Vector((0, 0.6, 2.2)), 10.0, 11.8), (HC + Vector((0, 0.6, 4.0)), 10.0, 11.8)], segs=24, mat=M['bronze'], coll=coll, caps=False), 'head', 1, 0.35)
    add(V.ellipsoid('Helmet_NeckGuard', HC + Vector((0, 10.5, -2.5)), (12.0, 6.5, 1.4), rot=(-35, 0, 0), mat=H, coll=coll), 'head', 1, 0.45)
    for s in ('l', 'r'):
        sg = side(s)
        add(dent(V.ellipsoid('Helmet_Cheek_' + s, HC + Vector((sg * 8.4, -3.8, -4.8)), (0.9, 4.4, 7.6), rot=(14, 0, -sg * 16), mat=H, coll=coll), 0.25, 0.8), 'head', 1, 0.4)
    add(V.ellipsoid('Helmet_CrestHolder', HC + Vector((0, 0.6, 12.6)), (1.3, 3.0, 1.4), mat=M['bronze'], coll=coll), 'head', 1, 0.3)
    def ragged(p, u):
        return Vector((p.x, p.y, p.z * (1 + 0.18 * math.sin(u.y * 23) * max(0, u.z))))
    add(V.ellipsoid('Helmet_Crest', HC + Vector((0, 3.0, 14.0)), (2.4, 15.5, 11.5), rot=(-6, 0, 0), mat=M['crest'], coll=coll, u=24, v=12, deform=ragged), 'head', 1, 0.45)
    boots('leather', wraps=False)

teren() if T else legionary()

for ob, bones, sub, ol, bias in PARTS:
    if isinstance(bones, str):
        V.rigid(ob, arm, bones)
    else:
        V.skin(ob, arm, bones, bias=bias)
    V.finish(ob, sub, ol)

# ---------------------------------------------------------------- weapons
def gladius_ink_mats(father=True):
    return {
        'blade': ink('M_Ink_Gladius_Blade', (0.62, 0.64, 0.65), base=P.blade_base, metal=True, grime=0.5, grime_scale=4.0),
        'wood': ink('M_Ink_Gladius_Walnut', (0.28, 0.19, 0.13), grime=0.4, grime_scale=4.0),
        'bone': ink('M_Ink_Gladius_Bone', (0.62, 0.57, 0.48), grime=0.7, grime_scale=4.0),
        'bronze': ink('M_Ink_Gladius_Bronze', (0.42, 0.35, 0.25), metal=True, grime=0.4, grime_scale=4.0),
        'mark': V.flat_mat('M_Ink_ForgeMark', (1.0, 0.45, 0.08)) if father else V.flat_mat('M_Ink_Mark', I.INK),
    }
gl = P.build_gladius(coll, gladius_ink_mats(T), prefix='SM_Gladius_Father' if T else 'SM_Gladius_Legion', outline=0.3)
for o in gl:
    if not T and 'Forge' in o.name:
        bpy.data.objects.remove(o)
        continue
    V.attach_to_bone(o, arm, 'weapon_r', Matrix.Rotation(math.radians(-90), 4, 'X'))
if not T:
    sc = V.loft('Scabbard', [((0, 0, 7), 3.4, 1.6), ((0, 0, 40), 3.1, 1.5), ((0, 0, 58), 2.4, 1.3), ((0, 0, 66), 0.9, 0.9)], segs=10,
                mat=M['leather_d'], coll=coll)
    M_ = Matrix.Translation((-21, 4, 95)) @ Matrix.Rotation(math.radians(160), 4, 'Y') @ Matrix.Rotation(math.radians(-10), 4, 'X')
    for v in sc.data.vertices:
        v.co = M_ @ v.co
    V.rigid(sc, arm, 'pelvis')
    V.finish(sc, 1, 0.4)

# ---------------------------------------------------------------- rig + dynamic pose
err = V.build_control_rig(arm)
pb = arm.pose.bones
CT = V.CTRL_PREFIX

def sword_q(tdir, knuckle_hint=(0, 0, -1)):
    tdir = Vector(tdir).normalized()
    h = Vector(knuckle_hint)
    ddir = (h - tdir * h.dot(tdir)).normalized()
    return V.q_from_pairs(Vector((0, -1, 0)), tdir, J['_dir_r'], ddir)

def pose_teren():
    # coiled wind-up of a diagonal overhead cut, lunging on the lead leg
    V.set_world_loc(pb['pelvis'], (2, -6, -14))
    V.set_world_rot(pb['pelvis'], V.qrot((0, 0, 1), -16) @ V.qrot((0, 1, 0), -4))
    V.set_world_rot(pb['spine_01'], V.qrot((1, 0, 0), 7))
    V.set_world_rot(pb['spine_02'], V.qrot((1, 0, 0), 6) @ V.qrot((0, 0, 1), -12) @ V.qrot((0, 1, 0), 5))
    V.set_world_rot(pb['spine_03'], V.qrot((1, 0, 0), 4) @ V.qrot((0, 0, 1), -14) @ V.qrot((0, 1, 0), 6))
    V.set_world_rot(pb['neck_01'], V.qrot((0, 0, 1), -12))
    V.set_world_rot(pb['head'], V.qrot((0, 0, 1), 52) @ V.qrot((1, 0, 0), -10))
    V.set_world_loc(pb[CT + 'foot_l'], (8, -38, 0))
    V.set_world_rot(pb[CT + 'foot_l'], V.qrot((0, 0, 1), 18))
    V.set_world_loc(pb[CT + 'foot_r'], (-14, 32, 4))
    V.set_world_rot(pb[CT + 'foot_r'], V.qrot((0, 0, 1), -40) @ V.qrot((1, 0, 0), 22))
    V.set_world_loc(pb[CT + 'knee_l'], (12, -15, 0))
    V.set_world_loc(pb[CT + 'knee_r'], (-30, 5, 0))
    V.pose_hand(arm, 'r', (-34, 10, 156), sword_q((0.25, 0.62, 0.74), (0, -1, 0.2)))
    V.set_world_loc(pb[CT + 'elbow_r'], (-30, 15, 40))
    V.curl_fingers(arm, 'r', 85, 35)
    q2 = V.q_from_pairs(J['_dir_l'], Vector((0.15, -0.85, 0.45)), Vector((0, -1, 0)), Vector((-0.3, -0.2, 0.9)))
    V.pose_hand(arm, 'l', (28, -46, 126), q2)
    V.set_world_loc(pb[CT + 'elbow_l'], (25, 0, -30))
    V.curl_fingers(arm, 'l', 30, 10)

def pose_legion():
    # braced behind the scutum, gladius drawn back for the thrust
    V.set_world_loc(pb['pelvis'], (0, -2, -13))
    V.set_world_rot(pb['pelvis'], V.qrot((0, 0, 1), -18))
    V.set_world_rot(pb['spine_01'], V.qrot((1, 0, 0), 8))
    V.set_world_rot(pb['spine_02'], V.qrot((1, 0, 0), 7) @ V.qrot((0, 0, 1), 4))
    V.set_world_rot(pb['spine_03'], V.qrot((1, 0, 0), 5) @ V.qrot((0, 0, 1), 6))
    V.set_world_rot(pb['head'], V.qrot((0, 0, 1), 12) @ V.qrot((1, 0, 0), -6))
    V.set_world_loc(pb[CT + 'foot_l'], (6, -32, 0))
    V.set_world_rot(pb[CT + 'foot_l'], V.qrot((0, 0, 1), 20))
    V.set_world_loc(pb[CT + 'foot_r'], (-10, 28, 3))
    V.set_world_rot(pb[CT + 'foot_r'], V.qrot((0, 0, 1), -35) @ V.qrot((1, 0, 0), 16))
    V.set_world_loc(pb[CT + 'knee_l'], (12, -10, 0))
    V.set_world_loc(pb[CT + 'knee_r'], (-30, 5, 0))
    V.pose_hand(arm, 'r', (-28, 6, 104), sword_q((-0.7, 0.45, 0.55), (0, -1, 0)))
    V.set_world_loc(pb[CT + 'elbow_r'], (-30, 35, 0))
    V.curl_fingers(arm, 'r', 85, 35)
    q2 = V.q_from_pairs(J['_dir_l'], Vector((0.1, -1, 0)), Vector((0, -1, 0)), Vector((-1, 0, 0.2)))
    V.pose_hand(arm, 'l', (26, -36, 98), q2)
    V.set_world_loc(pb[CT + 'elbow_l'], (35, -10, -25))
    V.curl_fingers(arm, 'l', 85, 35)

pose_teren() if T else pose_legion()
for o in coll.all_objects:
    if o.name.startswith(('Hair', 'Brow', 'Lid', 'Ear')):
        o.visible_shadow = False
bpy.context.view_layer.update()

if not T:
    pm = {'wood': M['wood'], 'bronze': M['bronze'], 'iron': M['iron'], 'shield': M['shield'], 'emblem': M['emblem']}
    sh_parts = P.build_scutum(coll, pm, outline=0.5)
    for o in sh_parts:
        dent(o, 0.4, 0.25) if o.name.startswith('SM_Scutum_Board') else None
    bpy.context.view_layer.update()
    hand_m = arm.matrix_world @ pb['shield_l'].matrix
    centre = hand_m.translation + Vector((0, -6.5, 0))
    W = Matrix.Translation(centre) @ Matrix.Rotation(math.radians(-14), 4, 'Z') @ Matrix.Rotation(math.radians(-4), 4, 'X')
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
RW, RH = 1200, 1650
V.setup_render(RW, RH, samples=32)
bpy.context.scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.05
key = V.key_light(yaw=KEY_YAW, pitch=KEY_PITCH, strength=3.4, color=(1.0, 0.96, 0.9))
key.data.use_shadow = True
key.data.angle = math.radians(1.0)
I.set_hatch(RW / RH, RH / 14.0)
I.set_rim(I.RIM_DIR)
if T:
    cam = V.camera((0, -10, 104), yaw=-28, pitch=-5, frame_h=228, lens=70)
else:
    cam = V.camera((-14, -8, 104), yaw=-46, pitch=-4, frame_h=236, lens=70)
tag = 'Teren' if T else 'Legionary'
V.render(OUT + '\\%s_34.png' % tag)
V.render_silhouette(OUT + '\\%s_sil.png' % tag)
bpy.context.view_layer.update()
hm = arm.matrix_world @ pb['head'].matrix
hc = hm.translation + (hm.to_3x3() @ Vector((0, 11.0, 0)))
V.setup_render(900, 900, samples=32)
bpy.context.scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.05
I.set_hatch(1.0, 900 / 13.0)
hb = arm.data.bones['head'].matrix_local.to_3x3()
fwd = (hm.to_3x3() @ (hb.inverted() @ Vector((0, -1, 0)))).normalized()
fyaw = math.degrees(math.atan2(fwd.x, -fwd.y))
fpitch = math.degrees(math.asin(max(-1, min(1, fwd.z))))
key.rotation_euler = Euler((math.radians(90 - 14), 0, math.radians(fyaw + 34)), 'XYZ')
for o in coll.all_objects:
    if o.name.startswith('SM_Scutum'):
        o.hide_render = True
print('FACE fwd yaw %.1f pitch %.1f' % (fyaw, fpitch))
bpy.context.scene.camera = V.camera(hc + Vector((0, 0, -1.0)), yaw=fyaw - 24, pitch=fpitch + 2, frame_h=34, lens=110, name='FaceCam')
V.render(OUT + '\\%s_face.png' % tag)
bpy.context.scene.camera = cam
bpy.ops.wm.save_as_mainfile(filepath=V.ART + r"\Characters\%s_v2.blend" % tag)
print('DONE', WHO, 'rig err', err)
