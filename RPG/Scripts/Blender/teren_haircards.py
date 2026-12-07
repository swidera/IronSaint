# Teren hair cards (exec'd from teren_build.py, shares its globals).
# Game-style hair: a generated RGBA strand texture on a few hundred curved cards
# that follow the scalp, laid in two overlapping layers over a dark scalp base.
import numpy as np

C = H['cards']
TEX_DIR = os.path.join(OUT, 'Textures')
os.makedirs(TEX_DIR, exist_ok=True)

# ------------------------------------------------------------------ strand texture (RGBA)
def make_card_texture(path, W=1024, Ht=1024, n=C.get('tex_strands', 420), seed=5):
    rng = np.random.default_rng(seed)
    acc_a = np.zeros((Ht, W), np.float32)      # coverage: 1 - prod(1 - a)
    acc_c = np.zeros((Ht, W), np.float32)      # value weighted by alpha
    acc_w = np.zeros((Ht, W), np.float32)
    keep = np.ones((Ht, W), np.float32)
    for _ in range(n):
        # fewer strands near the card's side edges so card borders never show
        while True:
            x0 = rng.uniform(0, W)
            e = min(x0, W - x0) / (W * 0.5)
            if rng.random() < min(1.0, 0.1 + 1.4 * e):
                break
        y0 = rng.uniform(0.0, C.get('root_stagger', 0.3)) * Ht                   # staggered roots
        y1 = min(Ht - 2, y0 + rng.uniform(C.get('min_len', 0.35), 1.0) * Ht)  # varied tips
        ys = np.arange(int(y0), int(y1))
        if len(ys) < 8:
            continue
        t = (ys - y0) / max(1.0, y1 - y0)
        drift = rng.normal(0, 0.05) * W
        xs = x0 + drift * t ** 1.4 + rng.uniform(1, 5) * np.sin(t * rng.uniform(3, 9) + rng.uniform(0, 6.28))
        wid = rng.uniform(0.9, 1.8) * (1.0 - 0.65 * t ** 2)  # half-width px, tapered tip
        fade = np.clip((1.0 - t) / 0.3, 0, 1) ** 1.5 * np.clip(t / 0.06, 0, 1)
        val = rng.uniform(0.4, 1.5)
        for dx in range(-3, 4):
            px = np.floor(xs).astype(int) + dx
            a = np.clip(wid + 0.5 - np.abs(px + 0.5 - xs), 0, 1) * fade
            ok = (px >= 0) & (px < W)
            yy, pp, aa = ys[ok], px[ok], a[ok]
            keep[yy, pp] *= (1.0 - aa)
            acc_c[yy, pp] += aa * val
            acc_w[yy, pp] += aa
    acc_a = 1.0 - keep
    v = np.where(acc_w > 1e-4, acc_c / np.maximum(acc_w, 1e-4), 1.0)
    img = bpy.data.images.new('Teren_HairCard', W, Ht, alpha=True)
    px = np.zeros((Ht, W, 4), np.float32)
    px[..., 0] = px[..., 1] = px[..., 2] = np.clip(v * 0.7, 0, 1)
    px[..., 3] = np.clip(acc_a, 0, 1)
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = path
    img.file_format = 'PNG'
    img.save()
    print('card texture', path, 'coverage', float(acc_a.mean()))
    return img

card_img = make_card_texture(os.path.join(TEX_DIR, 'Teren_HairCard_RGBA.png'))
card_img.colorspace_settings.name = 'Non-Color'

# ------------------------------------------------------------------ material
cm_ = bpy.data.materials.new('M_Teren_HairCards')
ct = nt(cm_)
co_ = ct.nodes.new('ShaderNodeOutputMaterial')
cb = ct.nodes.new('ShaderNodeBsdfPrincipled')
uvn = ct.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'UVMap'
tx = ct.nodes.new('ShaderNodeTexImage'); tx.image = card_img; tx.interpolation = 'Cubic'
ct.links.new(uvn.outputs['UV'], tx.inputs['Vector'])
sep = ct.nodes.new('ShaderNodeSeparateXYZ'); ct.links.new(uvn.outputs['UV'], sep.inputs[0])
# root -> tip colour along the card (UV v), plus darker roots for depth (AO)
grad = ct.nodes.new('ShaderNodeMix'); grad.data_type = 'RGBA'
grad.inputs[6].default_value = (*H['root_color'], 1); grad.inputs[7].default_value = (*H['tip_color'], 1)
ct.links.new(sep.outputs['Y'], grad.inputs['Factor'])
m1 = ct.nodes.new('ShaderNodeMix'); m1.data_type = 'RGBA'; m1.blend_type = 'MULTIPLY'; m1.inputs['Factor'].default_value = 1.0
ct.links.new(grad.outputs[2], m1.inputs[6]); ct.links.new(tx.outputs['Color'], m1.inputs[7])
# per-card brightness
ca = ct.nodes.new('ShaderNodeAttribute'); ca.attribute_name = 'card_val'
m2 = ct.nodes.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'MULTIPLY'; m2.inputs['Factor'].default_value = 1.0
ct.links.new(m1.outputs[2], m2.inputs[6]); ct.links.new(ca.outputs['Color'], m2.inputs[7])
gain = ct.nodes.new('ShaderNodeMix'); gain.data_type = 'RGBA'; gain.blend_type = 'MULTIPLY'; gain.inputs['Factor'].default_value = 1.0
gain.inputs[7].default_value = (C.get('gain', 1.4),) * 3 + (1,)
ct.links.new(m2.outputs[2], gain.inputs[6])
ct.links.new(gain.outputs[2], cb.inputs['Base Color'])
ag_ = ct.nodes.new('ShaderNodeMath'); ag_.operation = 'MULTIPLY'; ag_.use_clamp = True
ag_.inputs[1].default_value = C.get('alpha_gain', 1.0)
ct.links.new(tx.outputs['Alpha'], ag_.inputs[0])
# per-vertex edge mask: cards fade out where they leave the hair area (soft temples and nape, no flags)
ea_ = ct.nodes.new('ShaderNodeAttribute'); ea_.attribute_name = 'edge'
em2 = ct.nodes.new('ShaderNodeMath'); em2.operation = 'MULTIPLY'
ct.links.new(ag_.outputs[0], em2.inputs[0]); ct.links.new(ea_.outputs['Fac'], em2.inputs[1])
# soft card borders: fade the sides and the root end of every card (second UV = position on the card)
cuv = ct.nodes.new('ShaderNodeUVMap'); cuv.uv_map = 'CardUV'
csep = ct.nodes.new('ShaderNodeSeparateXYZ'); ct.links.new(cuv.outputs['UV'], csep.inputs[0])
cx1 = ct.nodes.new('ShaderNodeMath'); cx1.operation = 'MULTIPLY_ADD'; cx1.inputs[1].default_value = 2.0; cx1.inputs[2].default_value = -1.0
ct.links.new(csep.outputs['X'], cx1.inputs[0])
cx2 = ct.nodes.new('ShaderNodeMath'); cx2.operation = 'ABSOLUTE'; ct.links.new(cx1.outputs[0], cx2.inputs[0])
cx3 = ct.nodes.new('ShaderNodeMapRange'); cx3.interpolation_type = 'SMOOTHSTEP'
cx3.inputs['From Min'].default_value = C.get('side_soft', 0.45); cx3.inputs['From Max'].default_value = 1.0
cx3.inputs['To Min'].default_value = 1.0; cx3.inputs['To Max'].default_value = 0.0
ct.links.new(cx2.outputs[0], cx3.inputs['Value'])
cy3 = ct.nodes.new('ShaderNodeMapRange'); cy3.interpolation_type = 'SMOOTHSTEP'
cy3.inputs['From Min'].default_value = 0.0; cy3.inputs['From Max'].default_value = C.get('root_soft', 0.22)
ct.links.new(csep.outputs['Y'], cy3.inputs['Value'])
cm3 = ct.nodes.new('ShaderNodeMath'); cm3.operation = 'MULTIPLY'
ct.links.new(cx3.outputs[0], cm3.inputs[0]); ct.links.new(cy3.outputs[0], cm3.inputs[1])
cm4 = ct.nodes.new('ShaderNodeMath'); cm4.operation = 'MULTIPLY'
ct.links.new(em2.outputs[0], cm4.inputs[0]); ct.links.new(cm3.outputs[0], cm4.inputs[1])
ct.links.new(cm4.outputs[0], cb.inputs['Alpha'])
cb.inputs['Roughness'].default_value = C.get('rough', 0.45)
cb.inputs['Specular IOR Level'].default_value = C.get('spec', 0.35)
cb.inputs['IOR'].default_value = C.get('ior', 1.35)
try:
    tg = ct.nodes.new('ShaderNodeTangent'); tg.direction_type = 'UV_MAP'
    ct.links.new(tg.outputs[0], cb.inputs['Tangent'])
    cb.inputs['Anisotropic'].default_value = C.get('aniso', 0.6)
    cb.inputs['Anisotropic Rotation'].default_value = 0.25
except Exception as e:
    print('aniso', e)
ct.links.new(cb.outputs[0], co_.inputs['Surface'])
try:
    cm_.surface_render_method = 'DITHERED'
except Exception:
    pass
cm_.use_backface_culling = False

# ------------------------------------------------------------------ card placement
# cards follow the *rendered* (subdivided) skin, not the coarse cage under it
_lv = sub.levels; sub.levels = sub.render_levels
_dg = bpy.context.evaluated_depsgraph_get(); _dg.update()
BVH_S = BVHTree.FromObject(body, _dg)
sub.levels = _lv
if os.environ.get('TEREN_DBG'):
    _ds = []
    for co, n in sample_faces(lambda v: 1.0 if scalp_a.data[v.index].value > 0.0 else 0.0, 3000):
        l2, n2, _i, _d = BVH_S.find_nearest(co)
        _ds.append((l2 - co).dot(n))
    print('DBG subdiv offset from cage: min %.4f max %.4f mean %.4f' % (min(_ds), max(_ds), sum(_ds) / len(_ds)))
def surf(p):
    loc, n, _i, _d = BVH_S.find_nearest(p)
    return loc, n

def dart(cands, spacing, rng):
    """random points with a minimum spacing (grid hash)"""
    rng.shuffle(cands)
    cell = spacing / math.sqrt(3)
    grid = {}
    out = []
    for co, n in cands:
        k = (int(co.x // cell), int(co.y // cell), int(co.z // cell))
        ok = True
        r = int(math.ceil(spacing / cell))
        for i in range(-r, r + 1):
            for j in range(-r, r + 1):
                for l in range(-r, r + 1):
                    q = grid.get((k[0] + i, k[1] + j, k[2] + l))
                    if q is not None and (q - co).length < spacing:
                        ok = False; break
                if not ok: break
            if not ok: break
        if ok:
            grid[k] = co
            out.append((co, n))
    return out

def card_len(co, z):
    u, h, d = hc(co)
    L = (H['side_len'] * (1 - z) + H['top_len'] * z) * C.get('len_gain', 1.0) * random.uniform(0.85, 1.1)
    if z > 0.3 and d >= 1.5:
        L *= H['crown_gain']
    if d < H['front_d'] + 0.3:
        front_ = hairline_h(co, u)
        L *= C.get('edge_min', 0.6) + (1 - C.get('edge_min', 0.6)) * min(1.0, max(0.0, (h - front_) / H.get('edge_fade', 0.35)))
    if z < 0.5:   # sides/nape: shorter toward the lower edge so the hairline stays soft
        L *= 0.1 + 0.9 * min(1.0, max(0.0, (h - low_h(d)) / C.get('side_fade', 0.8))) ** 1.5
    return L

from mathutils.kdtree import KDTree as _KDc
_skd = _KDc(len(me.vertices))
for _v in me.vertices:
    _skd.insert(_v.co, _v.index)
_skd.balance()
from mathutils.interpolate import poly_3d_calc
bm.faces.ensure_lookup_table()
def scalp_at(p):
    """paint value at the nearest skin point, interpolated over its face like the renderer does"""
    loc, _n, fi, _d = BVH.find_nearest(p)
    f = bm.faces[fi]
    w = poly_3d_calc([v.co for v in f.verts], loc)
    return sum(scalp_a.data[v.index].value * wi for v, wi in zip(f.verts, w))

def spine(co, n, z, L, layer, jit=None, tl=None, trim=True):
    """card centre line from the root, combed like the strand hair, kept at a set height off the scalp;
    cards that would run off the hair area are shortened so their soft tips end at its edge"""
    NPc = C.get('points', 7)
    dir0 = strand_dir(co, n, z)
    if jit is None:
        jit = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * C.get('messy', H['messy']) * (0.15 + z)
        tl = random.random()
    L0 = L
    base = C['lift'] + layer * C['layer_gap']
    hts, pts = [], []
    # start the card a little ahead of its root, so the sparse root end of the texture sits over the root
    pre = C.get('pre', 0.0)
    p = co - dir0 * (L * pre)
    L = L * (1 + pre)
    for j in range(NPc):
        f = j / (NPc - 1)
        if j:
            d_ = (dir0 + jit * f).normalized()
            if z > 0.5 and d_.z < 0.25:
                d_.z = 0.25; d_.normalize()
            p = p + d_ * (L / (NPc - 1))
        hgt = (base + (H['top_root_lift'] * z * C.get('top_lift', 1.0)) * math.sin(min(1.0, f * 1.6) * 1.5708)
               + C.get('tip_lift', 0.0) * f + C.get('tip_lift_top', 0.0) * z * tl * f * f)
        loc, nn = surf(p)
        p = loc + nn * hgt
        pts.append(p.copy()); hts.append(hgt)
    if trim:
        j0 = int(math.ceil(pre * (NPc - 1) / (1 + pre))) + 1
        for j in range(j0, NPc):
            if scalp_at(pts[j]) < C.get('edge_thresh', 0.15):
                frac = max(C.get('trim_min', 0.25), (j - 0.5 - pre * (NPc - 1) / (1 + pre)) / ((NPc - 1) / (1 + pre)))
                return spine(co, n, z, L0 * frac, layer, jit, tl, False)
    return pts, hts

scalp_faces = sample_faces(lambda v: 1.0 if scalp_a.data[v.index].value > 0.0 else 0.0, C.get('cand_density', 60000), partial=front_ok)
rng_ = random.Random(31)
verts, faces, uvs, vals, norms, cuvs = [], [], [], [], [], []
WS = C.get('width_segs', 4)
for layer, (spacing, wmul) in enumerate(C['layers']):
    roots_ = dart(list(scalp_faces), spacing, rng_)
    # no cards on the thin lower fringe (sideburns, nape edge): the painted scalp carries it,
    # tiny cards there read as square tiles
    roots_ = [(co, n) for co, n in roots_
              if scalp_at(co) >= C.get('root_min', 0.0) and hc(co)[1] - low_h(hc(co)[2]) >= C.get('root_low', 0.0)]
    for co, n in roots_:
        z = zone(co)
        L = card_len(co, z) * (1.0 + 0.12 * layer)
        pts, hts = spine(co, n, z, L, layer)
        W_ = C['width'] * wmul * random.uniform(0.85, 1.15) * (1.0 - 0.55 * max(0.0, 1 - (hc(co)[1] - low_h(hc(co)[2])) / C.get('side_fade', 0.8)))
        u0 = rng_.uniform(0, 1 - C.get('uv_w', 0.5))
        base_i = len(verts)
        NPc = len(pts)
        for j, p in enumerate(pts):
            f = j / (NPc - 1)
            t_ = (pts[min(j + 1, NPc - 1)] - pts[max(j - 1, 0)]).normalized()
            _, nn = surf(p)
            wv = nn.cross(t_).normalized()
            half = W_ * 0.5 * (1.0 - C.get('tip_narrow', 0.3) * f)
            for s in range(WS + 1):
                k = s / WS - 0.5
                q = p + wv * (2 * k * half)
                # keep the card's sides on the hair area: pull an overhanging edge back toward the centre line
                if k != 0 and C.get('edge_thresh', 0) > 0:
                    sh = 1.0
                    while sh > 0.2 and scalp_at(surf(p + wv * (2 * k * half * sh))[0]) < C['edge_thresh']:
                        sh -= 0.2
                    q = p + wv * (2 * k * half * sh)
                loc, n2 = surf(q)
                # cup the card slightly so its edges tuck into the layer below
                q = loc + n2 * (hts[j] - C.get('cup', 0.0006) * (2 * k) ** 2)
                verts.append(q); norms.append(tuple(n2))
                uvs.append((u0 + (s / WS) * C.get('uv_w', 0.5), f)); cuvs.append((s / WS, f))
        for j in range(NPc - 1):
            for s in range(WS):
                a = base_i + j * (WS + 1) + s
                faces.append((a, a + 1, a + WS + 2, a + WS + 1))
                vals.append(rng_.uniform(1.0 - C.get('var', 0.25), 1.0 + C.get('var', 0.25) * 0.6))
    print('card layer', layer, 'cards', len(roots_))
    if os.environ.get('TEREN_DBG'):
        bk = {}
        for co, n in roots_:
            u_, h_, d_ = hc(co); k_ = (round(d_ * 2) / 2, round(h_ * 2) / 2)
            bk[k_] = bk.get(k_, 0) + 1
        print('DBG d,h buckets', sorted(bk.items()))
        cs = [hc(co) for co, n in scalp_faces]
        print('DBG cand d range', min(c[2] for c in cs), max(c[2] for c in cs), 'front cands', sum(1 for c in cs if c[2] < -0.5))

if os.environ.get('TEREN_DBG'):
    st_ = (C.get('points', 7)) * (WS + 1)
    ws_ = [(verts[i] - verts[i + WS]).length for i in range(0, len(verts), st_)]
    ls_ = [(verts[i] - verts[i + st_ - WS - 1]).length for i in range(0, len(verts), st_)]
    print('DBG card width avg', sum(ws_) / len(ws_), 'min', min(ws_), 'len avg', sum(ls_) / len(ls_), 'min', min(ls_))
if os.environ.get('TEREN_DBG'):
    off = [v for v in verts if scalp_at(v) < 0.15]
    print('DBG off-scalp card verts', len(off), 'of', len(verts))
    import collections
    cc = collections.Counter((round(hc(v)[0], 1), round(hc(v)[1], 1), round(hc(v)[2], 1)) for v in off)
    print('DBG off sample', cc.most_common(15))
    for v in off[:5]:
        res = _skd.find_n(v, 3)
        print('DBG nearest', [(round(d_, 4), round(scalp_a.data[i].value, 2)) for _c, i, d_ in res])
cme = bpy.data.meshes.new('Teren_HairCards')
cme.from_pydata([tuple(v) for v in verts], [], faces)
uvl = cme.uv_layers.new(name='UVMap')
for poly in cme.polygons:
    for li in poly.loop_indices:
        uvl.data[li].uv = uvs[cme.loops[li].vertex_index]
uvc = cme.uv_layers.new(name='CardUV')
for poly in cme.polygons:
    for li in poly.loop_indices:
        uvc.data[li].uv = cuvs[cme.loops[li].vertex_index]
cme.uv_layers.active = uvl
ed_ = cme.attributes.new('edge', 'FLOAT', 'POINT')
e0, e1 = C.get('edge_fade', (0.05, 0.45))
for i, v_ in enumerate(verts):
    x_ = min(1.0, max(0.0, (scalp_at(v_) - e0) / (e1 - e0)))
    ed_.data[i].value = x_ * x_ * (3 - 2 * x_)
cv_ = cme.color_attributes.new('card_val', 'FLOAT_COLOR', 'FACE')
for i, v_ in enumerate(vals):
    cv_.data[i].color = (v_, v_, v_, 1)
for poly in cme.polygons:
    poly.use_smooth = True
# shade every card with the scalp's own normal: the cards read as one head of hair, not as overlapping scales
if C.get('scalp_normals', True):
    cme.normals_split_custom_set_from_vertices(norms)
cme.materials.append(cm_)
cards_ob = bpy.data.objects.new('Teren_HairCards', cme)
sc.collection.objects.link(cards_ob)
print('HAIR CARDS', len(faces) // max(1, (C.get('points', 7) - 1) * WS), 'cards', len(faces), 'quads')

if os.environ.get('TEREN_CARDS_ONLY'):
    import sys as _s; _s.exit(0)
if os.environ.get('TEREN_UVDBG'):
    em_ = ct.nodes.new('ShaderNodeEmission'); cc_ = ct.nodes.new('ShaderNodeCombineColor')
    ct.links.new(sep.outputs['X'], cc_.inputs[0]); ct.links.new(sep.outputs['Y'], cc_.inputs[1])
    ct.links.new(tx.outputs['Alpha'], cc_.inputs[2])
    ct.links.new(cc_.outputs[0], em_.inputs['Color'])
    ct.links.new(em_.outputs[0], co_.inputs['Surface'])
