"""Teren outfit: Roman tunic + gladiator gear, fitted to the MPFB body.
exec()'d by teren_build.py in its namespace (me, J, HEIGHT, extract, principled, sc ...).
Every piece is a separate, simple mesh that follows the body (bands/tubes/shells): easy to skin later.

  exomis-style tunic: left shoulder strap, right shoulder bare, hem at mid-thigh
  cingulum (wide leather belt) with bronze buckle + studs, pteruges (leather strips) at the front
  manica (segmented leather arm guard) on the right arm, leather wraps on the left wrist
  caligae (strapped sandal-boots) with straps up the shin, leather/bronze greave on the left shin
"""
O = CFG.get('outfit_cfg', {})
VS = [v.co.copy() for v in me.vertices]
FRONT = Vector((0, -1, 0))

# ---------------------------------------------------------------- materials (earthy, worn)
def worn(name, color, rough, metal=0.0, sheen=0.0, scale=35.0, amount=0.18, grain=None):
    """grain = (kind, scale, strength): fine relief so the key light picks out the surface"""
    m, t, b = principled(name, color, rough=rough, metal=metal, spec=0.35)
    if grain:
        kind, gs, gstr = grain
        if kind == 'leather':
            g = t.nodes.new('ShaderNodeTexVoronoi'); g.inputs['Scale'].default_value = gs
            g.feature = 'DISTANCE_TO_EDGE'
            hgt = g.outputs['Distance']
        elif kind == 'linen':
            g = t.nodes.new('ShaderNodeTexWave'); g.inputs['Scale'].default_value = gs
            g.wave_type = 'BANDS'; g.bands_direction = 'Z'; g.inputs['Distortion'].default_value = 2.0
            g.inputs['Detail'].default_value = 3.0
            hgt = g.outputs['Fac']
        else:
            g = t.nodes.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value = gs
            g.inputs['Detail'].default_value = 8.0
            hgt = g.outputs['Fac']
        bump = t.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = gstr
        bump.inputs['Distance'].default_value = 0.002
        t.links.new(hgt, bump.inputs['Height'])
        # broad dents / scuffs on top of the grain
        dn = t.nodes.new('ShaderNodeTexNoise'); dn.inputs['Scale'].default_value = scale * 0.6
        bump2 = t.nodes.new('ShaderNodeBump'); bump2.inputs['Strength'].default_value = gstr * 0.6
        bump2.inputs['Distance'].default_value = 0.004
        t.links.new(dn.outputs['Fac'], bump2.inputs['Height'])
        t.links.new(bump.outputs['Normal'], bump2.inputs['Normal'])
        t.links.new(bump2.outputs['Normal'], b.inputs['Normal'])
    nz = t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = 6.0
    mr = t.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = 1.0 - amount; mr.inputs['To Max'].default_value = 1.0 + amount * 0.5
    t.links.new(nz.outputs['Fac'], mr.inputs['Value'])
    mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    mx.inputs['Factor'].default_value = 1.0
    mx.inputs[6].default_value = (*color, 1)
    cmb = t.nodes.new('ShaderNodeCombineColor')
    for i in range(3):
        t.links.new(mr.outputs[0], cmb.inputs[i])
    t.links.new(cmb.outputs[0], mx.inputs[7])
    t.links.new(mx.outputs[2], b.inputs['Base Color'])
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen
    return m

M_LINEN = worn('M_Teren_Linen', tuple(O.get('linen', (0.125, 0.095, 0.064))), 0.93, sheen=0.35, scale=60, amount=0.14,
               grain=('linen', 900, 0.12))
M_LEATHER = worn('M_Teren_Leather', tuple(O.get('leather', (0.12, 0.07, 0.042))), 0.5, scale=25, amount=0.25,
                 grain=('leather', 260, 0.45))
M_DLEATHER = worn('M_Teren_LeatherDark', tuple(O.get('leather_dark', (0.05, 0.034, 0.024))), 0.45, scale=25, amount=0.2,
                  grain=('leather', 260, 0.45))
M_ARMOR = worn('M_Teren_HardLeather', tuple(O.get('armor', (0.048, 0.029, 0.017))), 0.58, scale=14, amount=0.35,
               grain=('leather', 180, 0.6))
M_BRONZE = worn('M_Teren_Bronze', tuple(O.get('bronze', (0.30, 0.19, 0.10))), 0.45, metal=1.0, scale=18, amount=0.3,
                grain=('noise', 90, 0.15))

# ---------------------------------------------------------------- geometry helpers
def seg(p, a, b):
    ab = b - a
    t = (p - a).dot(ab) / ab.length_squared
    return (p - (a + ab * max(0.0, min(1.0, t)))).length, t

def is_arm(co):
    for s in ('l', 'r'):
        S, E, W = J[s + '-shoulder'], J[s + '-elbow'], J[s + '-hand']
        d, t = seg(co, S, E)
        if t > O.get('arm_t0', 0.15) and d < O.get('arm_r', 0.075):
            return True
        d, t = seg(co, E, W)
        if d < 0.075 or (t > 0.9 and (co - W).length < 0.22):
            return True
    return False

def hull2d(pts):
    pts = sorted(set(pts))
    if len(pts) < 3:
        return pts
    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]

def ray_hull(h, ang):
    dx, dy = math.cos(ang), math.sin(ang)
    best = 0.0
    n = len(h)
    for i in range(n):
        (x1, y1), (x2, y2) = h[i], h[(i + 1) % n]
        ex, ey = x2 - x1, y2 - y1
        den = dx * ey - dy * ex
        if abs(den) < 1e-12:
            continue
        t = (x1 * ey - y1 * ex) / den
        s = (x1 * dy - y1 * dx) / den
        if t > 0 and -1e-6 <= s <= 1 + 1e-6:
            best = max(best, t)
    return best

def frame(a, ref=FRONT):
    a = a.normalized()
    u = ref - a * ref.dot(a)
    if u.length < 1e-4:
        u = Vector((1, 0, 0)) - a * a.x
    u.normalize()
    return a, u, a.cross(u)

def profile(c, a, cand, slab, N=48, ref=FRONT):
    """convex cross-section radius r(theta) of the candidate verts in a slab around c, axis a"""
    a, u, v = frame(a, ref)
    pts = []
    for p in cand:
        q = p - c
        if abs(q.dot(a)) < slab:
            pts.append((round(q.dot(u), 5), round(q.dot(v), 5)))
    h = hull2d(pts)
    if len(h) < 3:
        return None
    return [ray_hull(h, 2 * math.pi * k / N) for k in range(N)], (a, u, v)

def ring(c, fr, rs, off, angs=None):
    a, u, v = fr
    N = len(rs)
    out = []
    for k in (angs if angs is not None else range(N)):
        th = 2 * math.pi * k / N
        out.append(c + (u * math.cos(th) + v * math.sin(th)) * (rs[k % N] + off))
    return out

def mesh_from_rings(name, rings, mat, closed=True, cap=False, solid=0.0, subd=1):
    bmx = bmesh.new()
    vs = [[bmx.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for i in range(len(vs) - 1):
        for k in range(n if closed else n - 1):
            k2 = (k + 1) % n
            bmx.faces.new((vs[i][k], vs[i][k2], vs[i + 1][k2], vs[i + 1][k]))
    if cap:
        bmx.faces.new(vs[0][::-1]); bmx.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bmx, faces=bmx.faces)
    m2 = bpy.data.meshes.new(name); bmx.to_mesh(m2); bmx.free()
    m2.materials.append(mat)
    for p in m2.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, m2); sc.collection.objects.link(ob)
    if solid:
        sd = ob.modifiers.new('Thick', 'SOLIDIFY'); sd.thickness = solid; sd.offset = 1
    if subd:
        s2 = ob.modifiers.new('Subdiv', 'SUBSURF'); s2.levels = 1; s2.render_levels = subd
    return ob

def join(name, obs):
    if not obs:
        return None
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    obs[0].name = name
    return obs[0]

def band(name, c, a, cand, width, off, mat, slab=None, flare=0.0, solid=0.003, ref=FRONT):
    pr = profile(c, a, cand, slab or max(width * 0.6, 0.012), ref=ref)
    if not pr:
        return None
    rs, fr = pr
    return mesh_from_rings(name, [ring(c - fr[0] * width / 2, fr, rs, off + flare), ring(c + fr[0] * width / 2, fr, rs, off)],
                           mat, solid=solid)

# ---------------------------------------------------------------- landmarks
LS, RS = J['l-shoulder'], J['r-shoulder']
PEL = J['pelvis']
ZB = HEIGHT * O.get('belt_h', 0.585)                       # belt centre (natural waist)
KNEE_Z = (J['l-knee'].z + J['r-knee'].z) / 2
ZH = KNEE_Z + O.get('hem_above_knee', 0.13)                 # tunic hem, mid-thigh
CY = PEL.y
torso_cand = [p for p in VS if not is_arm(p)]
print('OUTFIT ZB %.3f ZH %.3f knee %.3f' % (ZB, ZH, KNEE_Z))

NECK_Z = J['neck'].z
UP = Vector((0, 0, 1))
N = 96

# ---------------------------------------------------------------- cuirass: hardened leather over the torso
# lower body of the cuirass: convex slices of the torso (hard planes, no skin detail), belt to just under the arms
ZA = RS.z - O.get('armpit_drop', 0.115)
ZT = NECK_Z - O.get('collar_drop', 0.075)
C_OFF = O.get('cuirass_off', 0.022)
cu_rings = []
NRC = 12
cu_pr = []
for i in range(NRC + 1):
    z = (ZB - 0.03) + (ZA - (ZB - 0.03)) * i / NRC
    pr = profile(Vector((0, CY, z)), UP, [p for p in torso_cand if abs(p.x) < O.get('cuirass_w', 0.175)], 0.02, N=N)
    cu_pr.append((z, pr))
# a male cuirass falls from the pectoral line instead of tucking in under the pecs (that read as a bust):
# walking down from the top, the front half may only narrow by 'cuirass_taper' per ring
CU_TAPER = O.get('cuirass_taper', 0.0025)
for i in range(NRC - 1, -1, -1):
    up_rs, rs = cu_pr[i + 1][1][0], cu_pr[i][1][0]
    for k in range(N):
        fw = max(0.0, math.cos(2 * math.pi * k / N)) ** 0.5          # 1 at the front, 0 at the sides/back
        rs[k] = max(rs[k], rs[k] + fw * (up_rs[k] - CU_TAPER - rs[k]))
for i, (z, pr) in enumerate(cu_pr):
    rs = list(pr[0])
    # flatten the chest: the front sector is pulled toward its own smooth average (one broad plate, no twin mounds)
    fl = O.get('cuirass_flatten', 0.6)
    sm = [sum(rs[(k + j) % N] for j in range(-8, 9)) / 17 for k in range(N)]
    for k in range(N):
        fw = max(0.0, math.cos(2 * math.pi * k / N))
        rs[k] = max(rs[k] * (1 - fl * fw) + sm[k] * fl * fw, sm[k] * fw * 0.98) if fw > 0 else rs[k]
    cu_rings.append(ring(Vector((0, CY, z)), pr[1], rs, C_OFF))
cuirass = [mesh_from_rings('Teren_Cuirass', cu_rings, M_ARMOR, solid=0.006, subd=2)]
# upper plates (front + back) from under the arms to the collar; arm openings at the sides stay open
FA = int(N * O.get('plate_front_frac', 0.19))      # half-width of a plate, in angle steps (0.19 -> ~68 deg)
for name, a0 in (('Front', 0), ('Back', N // 2)):
    rows = []
    for i in range(7):
        z = (ZA - 0.03) + (ZT - (ZA - 0.03)) * i / 6
        wlim = O.get('cuirass_w', 0.175) - 0.05 * i / 6
        cand = [p for p in torso_cand if abs(p.x) < wlim]
        pr = profile(Vector((0, CY, z)), UP, cand, 0.02, N=N)
        if pr:
            rows.append(ring(Vector((0, CY, z)), pr[1], pr[0], C_OFF + 0.002, angs=range(a0 - FA, a0 + FA + 1)))
    if len(rows) > 1:
        cuirass.append(mesh_from_rings('Teren_Plate' + name, rows, M_ARMOR, closed=False, solid=0.006, subd=2))
        # bronze rivets along the top edge
        for k in range(0, len(rows[-1]), 4):
            p = rows[-1][k]
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0032, location=p + (p - Vector((0, CY, p.z))).normalized() * 0.007 - UP * 0.012,
                                                 segments=10, ring_count=6)
            bpy.context.active_object.data.materials.append(M_BRONZE); cuirass.append(bpy.context.active_object)
# shoulder straps joining front and back plates over the trapezius
# (arc of the y-z cross-section at x = +-xs, from the front plate's top edge over the shoulder to the back plate's)
XS = O.get('strap_x', 0.11)
for sgn in (1, -1):
    xs = XS * sgn
    c = Vector((xs, CY, ZT - 0.02))
    arc = range(0, -N // 2 - 1, -1)        # front (0) -> top (-90 deg) -> back (-180 deg)
    rows = []
    for dx in (-0.024, 0.024):
        # surface-following (not convex-hull) section at this edge of the strap, so it lies on the shoulder
        ce = c + Vector((dx, 0, 0))
        fr = frame(Vector((1, 0, 0)))
        _, u_, v_ = fr
        bins = [0.0] * N
        for p in torso_cand:
            q = p - ce
            if abs(q.x) < 0.008 and ZT - 0.08 < p.z < NECK_Z - 0.01:
                r = math.hypot(q.dot(u_), q.dot(v_))
                k = int(round(math.atan2(q.dot(v_), q.dot(u_)) / (2 * math.pi) * N)) % N
                bins[k] = max(bins[k], r)
        for _ in range(N):                  # fill empty bins from neighbours
            for k in range(N):
                if bins[k] == 0.0:
                    nb = [bins[(k - 1) % N], bins[(k + 1) % N]]
                    nb = [x for x in nb if x > 0]
                    if nb:
                        bins[k] = sum(nb) / len(nb)
        bins = [(bins[(k - 1) % N] + 2 * bins[k] + bins[(k + 1) % N]) / 4 for k in range(N)]
        rows.append(ring(ce, fr, bins, O.get('strap_off', 0.007), angs=arc))
    cuirass.append(mesh_from_rings('Teren_Strap', rows, M_ARMOR, closed=False, solid=0.006))
    for k in (N // 8, N // 4, 3 * N // 8):
        p = (rows[0][k] + rows[1][k]) / 2
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0035, location=p + (p - c).normalized() * 0.007, segments=10, ring_count=6)
        bpy.context.active_object.data.materials.append(M_BRONZE); cuirass.append(bpy.context.active_object)
# pauldron: overlapping curved plates over the right shoulder (side of the manica)
S, E = RS, J['r-elbow']
pc = [p for p in VS if p.x * S.x > 0 and seg(p, S, E)[0] < 0.095]
PA = int(N * 0.27)
for i, t in enumerate(O.get('pauldron_t', (0.02, 0.12, 0.22, 0.32))):
    c = S + (E - S) * t
    pr = profile(c, E - S, pc, 0.02, N=N, ref=UP)
    if not pr:
        continue
    a = pr[1][0]
    off = 0.02 + 0.006 * (3 - i)
    rows = [ring(c - a * 0.035, pr[1], pr[0], off + 0.006, angs=range(-PA, PA + 1)),
            ring(c + a * 0.04, pr[1], pr[0], off, angs=range(-PA, PA + 1))]
    cuirass.append(mesh_from_rings('Teren_Pauldron', rows, M_ARMOR if i % 2 == 0 else M_LEATHER, closed=False, solid=0.005))
    for k in range(0, len(rows[0]), 6):
        p = (rows[0][k] * 0.7 + rows[1][k] * 0.3)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0032, location=p + (p - c).normalized() * 0.006, segments=10, ring_count=6)
        bpy.context.active_object.data.materials.append(M_BRONZE); cuirass.append(bpy.context.active_object)
join('Teren_Armor', cuirass)

# ---------------------------------------------------------------- tunic: skirt (convex hull of hips/legs, hangs with folds)
skirt_rings, skirt_r = [], []
NR = 16
prev = None
for i in range(NR + 1):
    f = i / NR
    z = (ZB - 0.02) + (ZH - (ZB - 0.02)) * f
    c = Vector((0, CY, z))
    pr = profile(c, Vector((0, 0, 1)), torso_cand, 0.025, N=N)
    rs = pr[0]
    rs = [r + O.get('skirt_off', 0.009) for r in rs]
    if prev:
        rs = [max(r, p) for r, p in zip(rs, prev)]   # fabric falls straight from the hips
    prev = rs
    fa = f ** 0.7 * O.get('fold_amp', 1.0)
    fold = []
    for k in range(N):
        th = 2 * math.pi * k / N
        fold.append(fa * (0.011 * math.sin(13 * th + 1.3 + 0.6 * f) + 0.006 * math.sin(7 * th + 0.4) + 0.004 * math.sin(23 * th + 2.1 - f)))
    flare = O.get('skirt_flare', 0.014) * f ** 1.6
    pts = ring(c, pr[1], [r + flare + fd for r, fd in zip(rs, fold)], 0.0)
    if i == NR:   # slightly uneven hem
        pts = [p + Vector((0, 0, 0.008 * noise.noise(p * 25.0))) for p in pts]
    skirt_rings.append(pts)
    skirt_r.append(rs)
skirt = mesh_from_rings('Teren_TunicSkirt', skirt_rings, M_LINEN, solid=0.003, subd=2)
SK_FR = frame(Vector((0, 0, 1)))

# ---------------------------------------------------------------- cingulum (belt)
bw = O.get('belt_w', 0.07)
pr = profile(Vector((0, CY, ZB)), Vector((0, 0, 1)), torso_cand, bw * 0.6, N=N)
belt_rs = [r + O.get('belt_off', 0.028) for r in pr[0]]
belt = mesh_from_rings('Teren_Belt', [ring(Vector((0, CY, ZB - bw / 2)), pr[1], belt_rs, 0.002),
                                       ring(Vector((0, CY, ZB + bw / 2)), pr[1], belt_rs, 0.0)], M_LEATHER, solid=0.006)
def on_ring(rs, z, k, off):
    th = 2 * math.pi * k / N
    a, u, v = SK_FR
    d = u * math.cos(th) + v * math.sin(th)
    return Vector((0, CY, z)) + d * (rs[k % N] + off), d
bronze = []
bp, bd = on_ring(belt_rs, ZB, 0, 0.008)
bpy.ops.mesh.primitive_cube_add(size=1, location=bp)
bk = bpy.context.active_object; bk.scale = (0.05, 0.008, 0.055); bk.data.materials.append(M_BRONZE)
bv = bk.modifiers.new('Bevel', 'BEVEL'); bv.width = 0.004; bv.segments = 2
bronze.append(bk)
for k in list(range(-21, -3, 4)) + list(range(4, 22, 4)):
    sp, sd_ = on_ring(belt_rs, ZB, k, 0.007)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.006, location=sp, segments=12, ring_count=8)
    st = bpy.context.active_object; st.scale = (1, 1, 1); st.data.materials.append(M_BRONZE)
    bronze.append(st)

# ---------------------------------------------------------------- pteruges: leather strips hanging from the belt at the front
strips = []
n_str = O.get('strips', 30)
L_str = O.get('strip_len', 0.24)
for j in range(n_str):
    kc = (j - (n_str - 1) / 2) * (N / n_str)    # in skirt angle units (N per turn)
    rows = []
    for s in range(9):
        f = s / 8
        z = ZB - bw / 2 + 0.005 - L_str * f
        # radius of the skirt at this height (interpolate rings)
        fi = max(0.0, min(NR, (z - (ZB - 0.02)) / ((ZH - (ZB - 0.02)) / NR)))
        i0 = int(min(NR - 1, fi)); w_ = fi - i0
        row = []
        for side in (-0.4 * N / n_str, 0.4 * N / n_str):
            kk = kc + side
            k0 = int(math.floor(kk)); t_ = kk - k0
            r0 = skirt_r[i0][k0 % N] * (1 - t_) + skirt_r[i0][(k0 + 1) % N] * t_
            r1 = skirt_r[i0 + 1][k0 % N] * (1 - t_) + skirt_r[i0 + 1][(k0 + 1) % N] * t_
            r = r0 * (1 - w_) + r1 * w_ + 0.03 * (i0 + w_) / NR ** 1.0 * 0 + 0.022 + O.get('skirt_flare', 0.014) * ((i0 + w_) / NR) ** 1.6 + 0.004 * f
            th = 2 * math.pi * kk / N
            a, u, v = SK_FR
            row.append(Vector((0, CY, z)) + (u * math.cos(th) + v * math.sin(th)) * r)
        rows.append(row)
    ob = mesh_from_rings('Teren_Strip%d' % j, rows, M_LEATHER if j % 2 else M_DLEATHER, closed=False, solid=0.004)
    strips.append(ob)
    tip = (rows[-1][0] + rows[-1][1]) / 2
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.006, location=tip + (tip - Vector((0, CY, tip.z))).normalized() * 0.006,
                                         segments=12, ring_count=8)
    tp = bpy.context.active_object; tp.data.materials.append(M_BRONZE); bronze.append(tp)
join('Teren_Pteruges', strips)
join('Teren_Bronze', bronze)

# ---------------------------------------------------------------- manica on the right arm, wraps on the left wrist
def arm_cand(s):
    S, E, W = J[s + '-shoulder'], J[s + '-elbow'], J[s + '-hand']
    return [p for p in VS if min(seg(p, S, E)[0], seg(p, E, W)[0]) < 0.11 and (p.x * S.x) > 0]
man = []
s = 'r'
S, E, W = J[s + '-shoulder'], J[s + '-elbow'], J[s + '-hand']
ac = arm_cand(s)
segs = [(S, E, 0.32, 1.0), (E, W, 0.0, 0.93)]
for A_, B_, t0, t1 in segs:
    ax = (B_ - A_)
    L = ax.length
    n = max(2, int(round((t1 - t0) * L / 0.03)))
    for i in range(n):
        t = t0 + (t1 - t0) * (i + 0.5) / n
        c = A_ + ax * t
        b_ = band('Teren_Manica', c, ax, ac, (t1 - t0) * L / n + 0.014, 0.008 + 0.001 * (i % 2), M_LEATHER if i % 2 else M_DLEATHER,
                  slab=0.018, flare=0.003)
        if b_:
            man.append(b_)
    # quilted under-sleeve: one continuous tube under the bands
    rings_ = []
    for i in range(13):
        t = t0 + (t1 - t0) * i / 12
        c = A_ + ax * t
        pr = profile(c, ax, ac, 0.015)
        if pr:
            rings_.append(ring(c, pr[1], pr[0], 0.005))
    if len(rings_) > 1:
        man.append(mesh_from_rings('Teren_ManicaSleeve', rings_, M_DLEATHER, solid=0.002))
join('Teren_Manica', man)
wr = []
s = 'l'
S, E, W = J[s + '-shoulder'], J[s + '-elbow'], J[s + '-hand']
ac = arm_cand(s)
for i, t in enumerate((0.70, 0.76, 0.82, 0.88, 0.935)):
    b_ = band('Teren_Wrap', E + (W - E) * t, W - E, ac, 0.022, 0.005, M_LEATHER, slab=0.014, flare=0.002)
    if b_:
        wr.append(b_)
join('Teren_WristWrap', wr)

# ---------------------------------------------------------------- caligae (sandal-boots) + greave
cal = []
greave = None
for s in ('l', 'r'):
    K, A_ = J[s + '-knee'], J[s + '-ankle']
    toe = J.get(s + '-toe-3-1', J.get(s + '-foot-2'))
    side = [p for p in VS if p.x * A_.x > 0 and p.z < K.z + 0.02]
    foot = [p for p in side if p.z < A_.z + 0.03]
    # sole: hull of the foot footprint, a slab under the foot
    pts = [(round(p.x, 5), round(p.y, 5)) for p in foot if p.z < 0.03]
    h = hull2d(pts)
    cx = sum(q[0] for q in h) / len(h); cy_ = sum(q[1] for q in h) / len(h)
    hh = [(q[0] - cx, q[1] - cy_) for q in h]
    rs = [ray_hull(hh, 2 * math.pi * k / N) + 0.006 for k in range(N)]
    rings_ = []
    for z in (-0.006, 0.014):
        rings_.append([Vector((cx + math.cos(2 * math.pi * k / N) * rs[k], cy_ + math.sin(2 * math.pi * k / N) * rs[k], z)) for k in range(N)])
    cal.append(mesh_from_rings('Teren_Sole', rings_, M_DLEATHER, cap=True))
    # foot straps: rings around the foot, perpendicular to the foot's long axis
    fa = Vector((toe.x - A_.x, toe.y - A_.y, 0)).normalized()
    heel = min(foot, key=lambda p: (p - A_).dot(fa))
    tip = max(foot, key=lambda p: (p - A_).dot(fa))
    l0, l1 = (heel - A_).dot(fa), (tip - A_).dot(fa)
    for f in O.get('foot_straps', (0.38, 0.52, 0.66, 0.8)):
        c = A_ + fa * (l0 + (l1 - l0) * f)
        c.z = 0.03
        b_ = band('Teren_Strap', c, fa, foot, 0.016, 0.004, M_LEATHER, slab=0.01, ref=Vector((0, 0, 1)))
        if b_:
            cal.append(b_)
    # heel/ankle cup and straps up the shin
    lg = (K - A_)
    for t in O.get('shin_straps', (-0.02, 0.06, 0.14, 0.22, 0.30, 0.38, 0.46)):
        c = A_ + lg * t
        b_ = band('Teren_Strap', c, lg, side, 0.02 if t < 0.05 else 0.014, 0.004, M_LEATHER if t < 0.05 else M_DLEATHER, slab=0.012)
        if b_:
            cal.append(b_)
    if s == O.get('greave_side', ''):
        rings_ = []
        a0, a1 = -O.get('greave_half', 11), O.get('greave_half', 11)
        for i, t in enumerate([0.1 + 0.08 * j for j in range(10)]):
            c = A_ + lg * t
            pr = profile(c, lg, side, 0.015, N=N)
            if not pr:
                continue
            rings_.append(ring(c, pr[1], pr[0], 0.016 + 0.004 * math.sin(math.pi * (i / 9)), angs=range(a0, a1 + 1)))
        greave = mesh_from_rings('Teren_Greave', rings_, M_BRONZE, closed=False, solid=0.003)
        bv = greave.modifiers.new('Bevel', 'BEVEL'); bv.width = 0.002
join('Teren_Caligae', cal)
print('OUTFIT DONE')
