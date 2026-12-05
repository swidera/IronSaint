"""Varrum: build Teren's clothes directly on the MetaHuman body (replaces the refit v4 gear, which read puffy and lumpy).
Input : Art/Export/Characters/Teren/MH/SKM_Teren_MH_Body.fbx (exported from UE by Tools/Editor/mh_teren_post.py)
Output: Art/Export/Characters/Teren/MH/SK_Teren_MH_Clothes.fbx (skinned to metahuman_base_skel, root joint "root")
        Art/Characters/SK_Teren_MH_Clothes.blend, previews Art/Export/Characters/Teren/MH/clothes_front/_side/_back/_34.png
        Art/Export/Characters/Teren/MH/clothes_cover.txt (body vertex indices hidden under the clothes)
Pieces (3 material slots: Tunic, Leather, Metal):
  tunic  - per-slice convex hull of the torso (+ hips/thighs for the skirt) sampled radially, plus a smooth ease that
           grows toward a bloused waist, cinched at the belt, a skirt that only widens downward with a gentle flare and
           hanging folds, short loose sleeves; one clean closed shell (solidify), no push-out pass, so no lumps or holes
  belt   - leather band at the natural waist + bronze buckle;  bracers - leather on both forearms
  guard  - three overlapping iron lames over the left shoulder
Weights: transferred from the MetaHuman body (torso pieces from a torso-only copy so the tunic never follows the arms),
helper bones folded into their parents, skirt blended toward the pelvis so the legs do not split it.
Usage: run_blender.ps1 mh_clothes.py"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ROOT = r"C:\Users\alext\IronSaint"
SRC = ROOT + r"\Art\Characters\SK_Teren_v4.blend"      # opened only for its scene unit setup (cm numbers, as the UE exports)
MHFBX = ROOT + r"\Art\Export\Characters\Teren\MH\SKM_Teren_MH_Body.fbx"
OUT = ROOT + r"\Art\Export\Characters\Teren\MH\SK_Teren_MH_Clothes.fbx"
BLEND = ROOT + r"\Art\Characters\SK_Teren_MH_Clothes.blend"
PREV = ROOT + r"\Art\Export\Characters\Teren\MH\clothes"
COVER = ROOT + r"\Art\Export\Characters\Teren\MH\clothes_cover.txt"
NT = 72            # samples around the tunic
DZ = 1.25          # slice step (cm)


def say(*a):
    print("CLO", *a); sys.stdout.flush()


bpy.ops.wm.open_mainfile(filepath=SRC)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
sc = bpy.context.scene
bpy.ops.import_scene.fbx(filepath=MHFBX, use_anim=False, ignore_leaf_bones=False, automatic_bone_orientation=False)
arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
body = [o for o in bpy.data.objects if o.type == "MESH"][0]
# bake the importer's 0.01 parent empty into the armature (as in mh_fit_gear.py) so world == armature space
mw = arm.matrix_world.copy(); arm.parent = None; arm.matrix_world = mw
bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for o in list(bpy.data.objects):
    if o not in (arm, body):
        bpy.data.objects.remove(o)
bpy.context.view_layer.update()
BW = body.matrix_world
P = [BW @ v.co for v in body.data.vertices]
zs = [p.z for p in P]
say(f"body verts {len(P)} z {min(zs):.1f}..{max(zs):.1f}")
# the MetaHuman face mesh carries the neck and the top of the shoulders: use its lower part for the collar region
FACEFBX = ROOT + r"\Art\Export\Characters\Teren\MH\SKM_Teren_MH_Face.fbx"
before = set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=FACEFBX, use_anim=False, ignore_leaf_bones=False, automatic_bone_orientation=False)
fobs = [o for o in bpy.data.objects if o not in before]
bpy.context.view_layer.update()
FACEP = []
for o in fobs:
    if o.type == "MESH":
        FACEP += [o.matrix_world @ v.co for v in o.data.vertices]
for o in fobs:
    bpy.data.objects.remove(o)
say(f"face verts {len(FACEP)} z {min(p.z for p in FACEP):.1f}..{max(p.z for p in FACEP):.1f}")


def bh(n):
    return arm.matrix_world @ arm.data.bones[n].head_local


# ---------------------------------------------------------------- vertex classes by dominant (folded) bone
MAIN = {"root", "pelvis", "spine_01", "spine_02", "spine_03", "spine_04", "spine_05", "neck_01", "neck_02", "head"} | {
    f"{b}_{s}" for b in ("clavicle", "upperarm", "lowerarm", "hand", "thigh", "calf", "foot", "ball") for s in "lr"}


def fold(name):
    """fold helper, twist, corrective and finger bones into their main parent (the clothes are posed by single-node anims,
    which leave the MetaHuman helper bones at rest)"""
    b = arm.data.bones.get(name)
    while b and b.name not in MAIN:
        b = b.parent
    return b.name if b else name


gname = {vg.index: fold(vg.name) for vg in body.vertex_groups}
dom = []
for v in body.data.vertices:
    acc = {}
    for g in v.groups:
        n = gname[g.group]; acc[n] = acc.get(n, 0) + g.weight
    dom.append(max(acc, key=acc.get) if acc else "")
ARMB = ("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky")
LEGB = ("thigh", "calf", "foot", "ball", "toe", "bigtoe", "littletoe", "indextoe", "middletoe", "ringtoe")


def cls(n):
    """class by the bone's chain: anything under upperarm_* is arm (incl. wrist/elbow helpers), under thigh_* is leg"""
    b = arm.data.bones.get(n)
    while b:
        if b.name.startswith("upperarm_"):
            return "arm"
        if b.name.startswith("thigh_"):
            return "leg"
        if b.name in ("neck_02", "head"):
            return "head"
        b = b.parent
    return "torso"


C = [cls(n) for n in dom]

# key heights and directions
fw = bh("ball_l") - bh("foot_l"); fw.z = 0; fw.normalize()
z_pel = bh("pelvis").z
z_neck = bh("neck_01").z
z_sh = bh("upperarm_l").z
z_thigh = bh("thigh_l").z
z_knee = bh("calf_l").z
z_hem = z_thigh - 0.52 * (z_thigh - z_knee)
th_f = math.atan2(fw.y, fw.x)
say(f"pelvis {z_pel:.1f} neck {z_neck:.1f} shoulder {z_sh:.1f} thigh {z_thigh:.1f} knee {z_knee:.1f} hem {z_hem:.1f} front {math.degrees(th_f):.0f}")


def arm_t(p, s):
    a, b = bh(f"upperarm_{s}"), bh(f"lowerarm_{s}")
    u = b - a
    return (p - a).dot(u) / u.length_squared


side_of = lambda p: "l" if (p - bh("pelvis")).dot(bh("upperarm_l") - bh("upperarm_r")) > 0 else "r"
# torso point set: torso + legs (skirt) + the shoulder cap of the arms
TOR = [i for i, p in enumerate(P) if C[i] in ("torso", "leg") or (C[i] == "arm" and dom[i].startswith("upperarm") and arm_t(p, side_of(p)) < 0.05)]


# ---------------------------------------------------------------- 2D helpers
def hull2(pts):
    pts = sorted(set((round(x, 3), round(y, 3)) for x, y in pts))
    if len(pts) < 3:
        return pts
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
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


def ray_hull(h, c, ang):
    dx, dy = math.cos(ang), math.sin(ang)
    best = 0.0
    for i in range(len(h)):
        ax, ay = h[i]; bx, by = h[(i + 1) % len(h)]
        ex, ey = bx - ax, by - ay
        den = dx * ey - dy * ex
        if abs(den) < 1e-9:
            continue
        t = ((ax - c[0]) * ey - (ay - c[1]) * ex) / den
        s = ((ax - c[0]) * dy - (ay - c[1]) * dx) / den
        if t > 0 and -1e-6 <= s <= 1 + 1e-6:
            best = max(best, t)
    return best


def smooth_ring(r, n=2):
    for _ in range(n):
        r = [(r[i - 1] + 2 * r[i] + r[(i + 1) % len(r)]) / 4 for i in range(len(r))]
    return r


# ---------------------------------------------------------------- tunic body: rings from the hem up to the neck
z_top = z_neck + 1.0     # body + the face mesh's neck/shoulder skin (the body mesh stops at the collar line)
levels = []
z = z_hem
while z <= z_top + 1e-3:
    levels.append(z); z += DZ
HP = [P[i] for i in TOR] + [p for p in FACEP if p.z < z_top + 2.0]
band = {}
for p in HP:
    k = int(round((p.z - z_hem) / DZ))
    for kk in range(k - 2, k + 3):
        if 0 <= kk < len(levels) and abs(p.z - levels[kk]) < 1.7:
            band.setdefault(kk, []).append(p)
hulls, cents = [], []
for k, zl in enumerate(levels):
    pts = [(p.x, p.y) for p in band.get(k, [])]
    h = hull2(pts)
    hulls.append(h)
    cents.append((sum(x for x, _ in h) / len(h), sum(y for _, y in h) / len(h)) if h else None)
# smooth centres along z (posture), fill gaps
for k in range(len(cents)):
    if cents[k] is None:
        cents[k] = cents[k - 1]
cz = [(sum(cents[j][0] for j in range(max(0, k - 3), min(len(cents), k + 4))) / (min(len(cents), k + 4) - max(0, k - 3)),
       sum(cents[j][1] for j in range(max(0, k - 3), min(len(cents), k + 4))) / (min(len(cents), k + 4) - max(0, k - 3))) for k in range(len(cents))]
# skirt centre: fixed at the pelvis below the hips
pc = (bh("pelvis").x, bh("pelvis").y)
ANG = [th_f + math.pi + 2 * math.pi * j / NT for j in range(NT)]
R = []
for k, zl in enumerate(levels):
    c = pc if zl < z_pel else cz[k]
    cz[k] = c
    R.append([ray_hull(hulls[k], c, a) if len(hulls[k]) >= 3 else 0.0 for a in ANG])
# narrowest torso slice between the hips and the lower ribs = belt line
cand = [k for k, zl in enumerate(levels) if z_pel + 4 < zl < z_pel + 18]
k_belt = min(cand, key=lambda k: sum(R[k]))
z_belt = levels[k_belt]
say(f"belt at {z_belt:.1f}")


def ease(zl):
    """gap between skin hull and tunic (cm)"""
    pts = [(z_hem, 1.6), (z_pel, 1.5), (z_belt - 3.0, 1.3), (z_belt - 1.2, 0.9), (z_belt + 1.2, 0.9), (z_belt + 3.5, 2.2),
           (z_belt + 9.0, 2.0), (z_sh - 6.0, 1.2), (z_sh, 1.0), (z_top, 1.3)]
    for (za, a), (zb, b) in zip(pts, pts[1:]):
        if za <= zl <= zb:
            t = (zl - za) / (zb - za); t = t * t * (3 - 2 * t)
            return a + (b - a) * t
    return pts[0][1] if zl < pts[0][0] else pts[-1][1]


# skin hull + ease, then: skirt only widens downward, flare, folds
for k in range(len(levels)):
    R[k] = [r + ease(levels[k]) for r in smooth_ring(R[k], 2)]
RAW = [list(r) for r in R]          # hull + ease: the smoothed shell may never go inside this minus 0.5 cm
k_pel = max(k for k, zl in enumerate(levels) if zl <= z_pel)
for k in range(k_pel - 1, -1, -1):
    R[k] = [max(R[k][j], R[k + 1][j]) for j in range(NT)]
for k in range(len(levels)):
    zl = levels[k]
    if zl < z_pel:
        s = (z_pel - zl) / (z_pel - z_hem)
        R[k] = [r + 2.6 * s ** 1.4 + 0.9 * s * s * math.sin(11 * a + 0.8 * math.sin(3 * a)) for r, a in zip(R[k], ANG)]
    elif z_belt + 2 < zl < z_belt + 10:   # soft blouse folds over the belt
        w = math.sin(math.pi * (zl - z_belt - 2) / 8)
        R[k] = [r + 0.35 * w * math.sin(9 * a + 1.3) for r, a in zip(R[k], ANG)]
# vertical smoothing of the radii (kills slice noise; keeps the belt cinch, which is wide)
for _ in range(6):
    R = [R[0]] + [[(R[k - 1][j] + 2 * R[k][j] + R[k + 1][j]) / 4 for j in range(NT)] for k in range(1, len(R) - 1)] + [R[-1]]
R = [[max(R[k][j], RAW[k][j] - 0.8) for j in range(NT)] for k in range(len(R))]


def build_tube(rings, close_u=True):
    """rings: list of lists of (Vector, (u, v)); the last point of each ring repeats the first (UV seam).
    close_u: weld that seam (closed tube, one shared vertex column, smooth normals across); else an open strip."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    n = len(rings[0])
    nv = n - 1 if close_u else n
    vs = [[bm.verts.new(ring[j][0]) for j in range(nv)] for ring in rings]
    for k in range(len(rings) - 1):
        for j in range(n - 1):
            j2 = (j + 1) % nv if close_u else j + 1
            f = bm.faces.new((vs[k][j], vs[k][j2], vs[k + 1][j2], vs[k + 1][j]))
            for loop, (kk, jj) in zip(f.loops, ((k, j), (k, j + 1), (k + 1, j + 1), (k + 1, j))):
                loop[uvl].uv = rings[kk][jj][1]
    return bm


MATS3 = []
for _n, _col in (("Tunic", (0.62, 0.52, 0.38, 1)), ("Leather", (0.22, 0.13, 0.07, 1)), ("Metal", (0.55, 0.45, 0.3, 1))):
    _m = bpy.data.materials.new(_n); _m.diffuse_color = _col; MATS3.append(_m)


def mesh_obj(name, bm, mat_index, thickness=None, flip=False):
    if flip:
        for f in bm.faces:
            f.normal_flip()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    for m in MATS3:
        me.materials.append(m)
    for p in me.polygons:
        p.material_index = mat_index
        p.use_smooth = True
    if thickness:
        m = ob.modifiers.new("solid", "SOLIDIFY"); m.thickness = thickness; m.offset = -1.0; m.use_rim = True
        m.use_even_offset = True; m.material_offset_rim = 0
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier="solid")
    return ob


# u: around (2 repeats of a 0..1 texture span), v: height / 30 cm; the last column duplicates the first for a clean seam
def ring_pts(c, zl, r, wave=0.0):
    out = []
    for j in range(NT + 1):
        jj = j % NT
        a = ANG[jj]
        zz = zl + wave * math.sin(5 * a + 1.0)
        out.append((Vector((c[0] + r[jj] * math.cos(a), c[1] + r[jj] * math.sin(a), zz)), (2.0 * j / NT, zl / 30.0)))
    return out


rings = [ring_pts(cz[k], levels[k], R[k], 0.6 if k == 0 else 0.0) for k in range(len(levels))]
# round neckline: close the top in to a collar around the neck base (the body mesh stops at the neck seam, so the
# collar ring is taken from the top 2.5 cm of the neck, plus ease)
nk = [(p.x, p.y) for p in FACEP if z_top + 1.0 < p.z < z_top + 2.2]
hn = hull2(nk)
nc = (sum(x for x, _ in hn) / len(hn), sum(y for _, y in hn) / len(hn))
rn = smooth_ring([ray_hull(hn, nc, a) + 1.3 for a in ANG], 2)
ct, rt = cz[-1], R[-1]
for s in (0.3, 0.55, 0.75, 0.9, 1.0):
    e = s * s * (3 - 2 * s)
    c = (ct[0] + (nc[0] - ct[0]) * e, ct[1] + (nc[1] - ct[1]) * e)
    rings.append(ring_pts(c, z_top + 1.6 * math.sin(s * math.pi / 2), [a + (b - a) * e for a, b in zip(rt, rn)]))
say(f"neckline: collar ring radius {min(rn):.1f}..{max(rn):.1f} at z {z_top + 1.6:.1f}")
bm = build_tube(rings, close_u=True)
tunic = mesh_obj("Tunic", bm, 0)


def outward(ob, centre_fn):
    """make normals point away from the body axis"""
    me = ob.data
    flip = 0
    for p in me.polygons:
        c = p.center
        if p.normal.dot(c - centre_fn(c)) < 0:
            flip += 1
    if flip > len(me.polygons) / 2:
        for p in me.polygons:
            p.flip()
    me.update()


outward(tunic, lambda c: Vector((pc[0], pc[1], c.z)))


# ---------------------------------------------------------------- limb tubes (sleeves, bracers, guard lames)
def limb_frame(a, b):
    u = (b - a).normalized()
    up = Vector((0, 0, 1)); e1 = (up - up.dot(u) * u).normalized()   # up-and-outward, away from the torso
    e2 = u.cross(e1)
    return u, e1, e2


def limb_rings(s, bone_a, bone_b, idx, t0, t1, steps, off_fn, nphi=40, phi0=-math.pi, phi1=math.pi, closed=True, rad_fn=None):
    a, b = bh(bone_a), bh(bone_b)
    L = (b - a).length
    u, e1, e2 = limb_frame(a, b)
    pts = [(P[i] - a) for i in idx]
    proj = [(q.dot(u) / L, q.dot(e1), q.dot(e2)) for q in pts]
    rings = []
    rads = []
    for st in range(steps + 1):
        t = t0 + (t1 - t0) * st / steps
        sel = [(x, y) for tt, x, y in proj if abs(tt - t) < 0.05]
        h = hull2(sel)
        cnt = (0.0, 0.0)
        np_ = nphi if closed else nphi + 1
        phis = [phi0 + (phi1 - phi0) * j / nphi for j in range(np_)]
        r = [ray_hull(h, cnt, ph) if len(h) >= 3 else 0 for ph in phis]
        if closed:
            r = smooth_ring(r, 2)
        rads.append(r)
    valid = [k for k, r in enumerate(rads) if max(r) > 0.5]
    for k in range(len(rads)):   # slices with too few points (the shoulder end): copy the nearest good ring
        if max(rads[k]) <= 0.5:
            rads[k] = list(rads[min(valid, key=lambda q: abs(q - k))])
    for _ in range(2):  # smooth along the limb
        rads = [rads[0]] + [[(rads[k - 1][j] + 2 * rads[k][j] + rads[k + 1][j]) / 4 for j in range(len(rads[0]))] for k in range(1, len(rads) - 1)] + [rads[-1]]
    for st in range(steps + 1):
        t = t0 + (t1 - t0) * st / steps
        ring = []
        cnt = a + u * (t * L)
        np_ = nphi + 1
        for j in range(np_):
            jj = j % nphi if closed else j
            ph = phi0 + (phi1 - phi0) * j / nphi
            rr = (rad_fn(t, ph, rads[st][jj]) if rad_fn else rads[st][jj]) + off_fn(t, ph)
            ring.append((cnt + (e1 * math.cos(ph) + e2 * math.sin(ph)) * rr, (j / nphi, t * L / 30.0)))
        rings.append(ring)
    return rings, (a, u, L)


arm_idx = {s: [i for i in range(len(P)) if dom[i].startswith(f"upperarm_{s}")] for s in "lr"}
fore_idx = {s: [i for i in range(len(P)) if dom[i].startswith(f"lowerarm_{s}")] for s in "lr"}
pieces = [tunic]
for s in "lr":
    # sleeve: starts inside the tunic's shoulder cap, ease grows to a loose 2.6 cm at the hem (t = 0.42)
    off = lambda t, ph: (0.5 if t < 0.04 else 0.5 + 1.4 * min(1.0, (t - 0.04) / 0.12)) + 0.8 * max(0.0, (t - 0.25) / 0.17)
    rg, _ = limb_rings(s, f"upperarm_{s}", f"lowerarm_{s}", arm_idx[s], -0.1, 0.42, 18, off)
    rg[-1] = [(p - Vector((0, 0, 0.4 * math.sin(4 * j / 40 * 2 * math.pi))), uv) for j, (p, uv) in enumerate(rg[-1])]
    sl = mesh_obj(f"Sleeve_{s}", build_tube(rg, close_u=True), 0)
    a = bh(f"upperarm_{s}"); u = (bh(f"lowerarm_{s}") - a).normalized()
    outward(sl, lambda c, a=a, u=u: a + u * (c - a).dot(u))
    pieces.append(sl)
    # bracer: forearm, 4 cm from the elbow to just above the wrist
    rg, _ = limb_rings(s, f"lowerarm_{s}", f"hand_{s}", fore_idx[s], 0.5, 0.92, 8, lambda t, ph: 0.55)
    br = mesh_obj(f"Bracer_{s}", build_tube(rg, close_u=True), 1)
    a = bh(f"lowerarm_{s}"); u = (bh(f"hand_{s}") - a).normalized()
    outward(br, lambda c, a=a, u=u: a + u * (c - a).dot(u))
    pieces.append(br)
# shoulder guard (left): three lames, each a 220 degree shell over the outer shoulder, upper lames outside the lower ones
for i in range(3):
    t0, t1 = -0.12 + 0.1 * i, 0.06 + 0.1 * i
    rg, _ = limb_rings("l", "upperarm_l", "lowerarm_l", arm_idx["l"], t0, t1, 5,
                       lambda t, ph, i=i: 3.4 - 0.45 * i, nphi=30, phi0=-math.radians(115), phi1=math.radians(115), closed=False)
    gm = mesh_obj(f"Guard_{i}", build_tube(rg, close_u=False), 2)
    a = bh("upperarm_l"); u = (bh("lowerarm_l") - a).normalized()
    outward(gm, lambda c, a=a, u=u: a + u * (c - a).dot(u))
    pieces.append(gm)


# belt: closed leather box ring at the belt line, sitting 0.4 cm on the cinched tunic
def tunic_r(zl):
    k = min(range(len(levels)), key=lambda k: abs(levels[k] - zl))
    return cz[k], R[k]


c_b, r_b = tunic_r(z_belt)
bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
prof = [(-2.2, 0.35), (2.2, 0.35), (2.2, 1.0), (-2.2, 1.0)]   # (dz, radial offset) around the band, counter-clockwise
grid = [[bm.verts.new(Vector((c_b[0] + (r_b[j] + dr) * math.cos(ANG[j]), c_b[1] + (r_b[j] + dr) * math.sin(ANG[j]), z_belt + dz)))
         for (dz, dr) in prof] for j in range(NT)]
for j in range(NT):
    j2 = (j + 1) % NT
    for q in range(4):
        q2 = (q + 1) % 4
        f = bm.faces.new((grid[j][q], grid[j2][q], grid[j2][q2], grid[j][q2]))
        for loop, (jj, qq) in zip(f.loops, ((j, q), (j2, q), (j2, q2), (j, q2))):
            loop[uvl].uv = (3.0 * jj / NT, qq * 0.04)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
belt = mesh_obj("Belt", bm, 1)
# buckle: bronze plate at the front of the belt
fr = Vector((math.cos(th_f), math.sin(th_f), 0))
pos = Vector((c_b[0], c_b[1], z_belt)) + fr * (r_b[0] + 1.25)
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=Vector((5.0, 0.6, 3.6)), verts=bm.verts)
bmesh.ops.rotate(bm, cent=Vector(), matrix=Matrix.Rotation(th_f - math.pi / 2, 3, "Z"), verts=bm.verts)
bmesh.ops.translate(bm, vec=pos, verts=bm.verts)
bm.loops.layers.uv.new("UVMap")
buckle = mesh_obj("Buckle", bm, 2)
pieces += [belt, buckle]
# thickness for the cloth (clean hems, no see-through), leather and metal
for ob in pieces:
    if ob.name.startswith(("Tunic", "Sleeve")):
        th = 0.35
    elif ob.name.startswith("Bracer"):
        th = 0.5
    elif ob.name.startswith("Guard"):
        th = 0.3
    else:
        continue
    m = ob.modifiers.new("solid", "SOLIDIFY"); m.thickness = th; m.offset = 1.0; m.use_rim = True; m.use_even_offset = True
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier="solid")

# ---------------------------------------------------------------- clearance check against the skin (no push-out: report only)
bmb = bmesh.new(); bmb.from_mesh(body.data); bmb.transform(BW); bmb.normal_update()
tb = BVHTree.FromBMesh(bmb)
for ob in pieces:
    inside = 0
    for v in ob.data.vertices:
        p, n, _, d = tb.find_nearest(ob.matrix_world @ v.co)
        if p is not None and (ob.matrix_world @ v.co - p).dot(n) < 0.1:
            inside += 1
    say(f"{ob.name}: {len(ob.data.vertices)} verts, {inside} closer than 1 mm to / inside the skin")

# ---------------------------------------------------------------- body vertices covered by the clothes (hidden in UE)
cover = []
for i, p in enumerate(P):
    c = C[i]
    if c == "torso" and z_hem + 4 < p.z < z_neck - 1.5 and not dom[i].startswith("neck"):
        cover.append(i)
    elif c == "leg" and p.z > z_hem + 4:
        cover.append(i)
    elif c == "arm" and dom[i].startswith("upperarm") and arm_t(p, side_of(p)) < 0.36:
        cover.append(i)
open(COVER, "w").write(" ".join(map(str, cover)))
say(f"covered body verts {len(cover)} of {len(P)}")

# ---------------------------------------------------------------- weights (per piece, before the join)
TOR_SET = set(TOR)


def weight_source(keep, name):
    ob = body.copy(); ob.data = body.data.copy(); ob.name = name; sc.collection.objects.link(ob)
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in range(len(P)) if not keep(i)], context="VERTS")
    bm.to_mesh(ob.data); bm.free()
    return ob


src_torso = weight_source(lambda i: i in TOR_SET, "W_Torso")     # the tunic body never takes arm (beyond the cap) weights
src_full = weight_source(lambda i: C[i] != "head", "W_Full")
for ob in pieces:
    src = src_torso if ob.name in ("Tunic", "Belt", "Buckle") else src_full
    ob.vertex_groups.clear()
    for vg in src.vertex_groups:
        ob.vertex_groups.new(name=vg.name)
    m = ob.modifiers.new("dt", "DATA_TRANSFER"); m.object = src
    m.use_vert_data = True; m.data_types_verts = {"VGROUP_WEIGHTS"}; m.vert_mapping = "POLYINTERP_NEAREST"
    m.layers_vgroup_select_src = "ALL"; m.layers_vgroup_select_dst = "NAME"
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier="dt")

# ---------------------------------------------------------------- join, materials
bpy.ops.object.select_all(action="DESELECT")
for ob in pieces:
    ob.select_set(True)
bpy.context.view_layer.objects.active = tunic
bpy.ops.object.join()
clo = tunic
clo.name = "SK_Teren_MH_Clothes"
me = clo.data

# fold helper bones, skirt toward the pelvis, keep the top 4 influences
for v in me.vertices:
    acc = {}
    for g in v.groups:
        nm = fold(clo.vertex_groups[g.group].name)
        acc[nm] = acc.get(nm, 0.0) + g.weight
    co = clo.matrix_world @ v.co
    if v.groups and me.polygons and co.z < z_pel and abs(co.z - z_belt) > 3:
        s = min(1.0, (z_pel - co.z) / (z_pel - z_hem))
        a = 0.25 + 0.4 * s      # how much of the skirt follows the pelvis instead of the thighs
        tot = sum(acc.values()) or 1.0
        acc = {k: w / tot * (1 - a) for k, w in acc.items()}
        acc["pelvis"] = acc.get("pelvis", 0.0) + a
    top = sorted(acc.items(), key=lambda x: -x[1])[:4]
    s = sum(w for _, w in top) or 1.0
    for g in list(v.groups):
        clo.vertex_groups[g.group].remove([v.index])
    for nm, w in top:
        vg = clo.vertex_groups.get(nm) or clo.vertex_groups.new(name=nm)
        vg.add([v.index], w / s, "REPLACE")
for vg in list(clo.vertex_groups):
    if fold(vg.name) != vg.name:
        clo.vertex_groups.remove(vg)
unw = sum(1 for v in me.vertices if not v.groups)
say(f"clothes: {len(me.vertices)} verts, {len(me.polygons)} faces, {len(clo.vertex_groups)} bone groups, unweighted {unw}")

# ---------------------------------------------------------------- previews (workbench, body + clothes)
for o in (src_torso, src_full):
    o.hide_render = True
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "MATERIAL"
sc.render.resolution_x, sc.render.resolution_y = 900, 1400
skin = bpy.data.materials.new("prev_skin"); skin.diffuse_color = (0.75, 0.55, 0.42, 1)
body.data.materials.clear(); body.data.materials.append(skin)
pts = [clo.matrix_world @ v.co for v in me.vertices] + P
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
c = (lo + hi) / 2
cd = bpy.data.cameras.new("cam"); cd.type = "ORTHO"; cd.ortho_scale = (hi.z - lo.z) * 1.05
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
side = Vector((-fw.y, fw.x, 0))
for tag, d in (("front", fw), ("side", side), ("back", -fw), ("34", (fw + side * 0.8).normalized())):
    cam.location = c + d * 400
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"{PREV}_{tag}.png"
    bpy.ops.render.render(write_still=True)
# torso close-up front (fit check)
cd.ortho_scale = 70; cam.location = Vector((c.x, c.y, z_belt + 12)) + fw * 400
cam.rotation_euler = (-fw).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = f"{PREV}_torso.png"; bpy.ops.render.render(write_still=True)
say("previews written")

# ---------------------------------------------------------------- export on the MetaHuman skeleton (root joint = "root")
bpy.data.objects.remove(src_torso); bpy.data.objects.remove(src_full)
clo.parent = arm
clo.matrix_parent_inverse = arm.matrix_world.inverted()
am = clo.modifiers.new("Armature", "ARMATURE"); am.object = arm
arm.name = "root"
bpy.ops.object.select_all(action="DESELECT")
arm.select_set(True); clo.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False,
                         use_armature_deform_only=False, primary_bone_axis="Y", secondary_bone_axis="X",
                         armature_nodetype="ROOT", bake_anim=False, mesh_smooth_type="FACE", use_mesh_modifiers=False,
                         apply_unit_scale=True, global_scale=1.0)
say("exported", OUT)
