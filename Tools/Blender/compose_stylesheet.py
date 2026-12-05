"""Composes the one-page style sheet (3840x2160) from the renders in
Art/StyleSheet/Renders: fresco backdrop, mosaic bands, panels, captions,
silhouette row and regional palettes. All in Blender (no Pillow needed).
Usage: blender -b --factory-startup --python compose_stylesheet.py -- [version]"""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vr_common as V

VER = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'v1'
R = V.ART + r"\StyleSheet\Renders"
OUTP = V.ART + r"\StyleSheet\StyleSheet_%s.png" % VER
W, H = 3840, 2160
FONTS = {k: bpy.data.fonts.load(r"C:\Windows\Fonts\%s" % f) for k, f in
         (('title', 'CENTAUR.TTF'), ('body', 'pala.ttf'), ('italic', 'palai.ttf'), ('bold', 'palab.ttf'))}

bpy.ops.wm.read_factory_settings(use_empty=True)
FONTS = {k: bpy.data.fonts.load(r"C:\Windows\Fonts\%s" % f) for k, f in
         (('title', 'CENTAUR.TTF'), ('body', 'pala.ttf'), ('italic', 'palai.ttf'), ('bold', 'palab.ttf'))}
sc = bpy.context.scene
V.setup_render(W, H, transparent=False, samples=16)
sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.0
cd = bpy.data.cameras.new('PageCam')
cd.type = 'ORTHO'
cd.ortho_scale = W
cd.sensor_fit = 'HORIZONTAL'
cd.clip_start = 1
cd.clip_end = 2000
cam = bpy.data.objects.new('PageCam', cd)
sc.collection.objects.link(cam)
cam.location = (0, 0, 500)
sc.camera = cam
Z = [0.0]

def P(x, y):
    """page px (top-left origin) -> BU"""
    return Vector((x - W / 2, H / 2 - y, 0))

def nextz():
    Z[0] += 0.5
    return Z[0]

def plane(name, x0, y0, x1, y1, mat):
    me = bpy.data.meshes.new(name)
    a, b = P(x0, y0), P(x1, y1)
    me.from_pydata([(a.x, b.y, 0), (b.x, b.y, 0), (b.x, a.y, 0), (a.x, a.y, 0)], [], [(0, 1, 2, 3)])
    me.uv_layers.new()
    uv = me.uv_layers[0].data
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv[i].uv = c
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    ob.location.z = nextz()
    me.materials.append(mat)
    return ob

_N = [0]
def emit_mat(name, build, blend=False):
    _N[0] += 1
    m = V.new_mat('%s_%03d' % (name, _N[0]))
    g = V.NT(m)
    col, alpha = build(g)
    em = g.node('ShaderNodeEmission')
    g._in(em.inputs['Color'], col)
    out = g.node('ShaderNodeOutputMaterial')
    if alpha is not None:
        tr = g.node('ShaderNodeBsdfTransparent')
        mx = g.node('ShaderNodeMixShader')
        g._in(mx.inputs[0], alpha)
        g.link(tr.outputs[0], mx.inputs[1])
        g.link(em.outputs[0], mx.inputs[2])
        g.link(mx.outputs[0], out.inputs['Surface'])
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:
            m.blend_method = 'BLEND'
    else:
        g.link(em.outputs[0], out.inputs['Surface'])
    return m

def solid(name, c, a=None):
    return emit_mat(name, lambda g: (V.srgb(c), a))

def ramp(g, fac, stops, const=False):
    nd = g.node('ShaderNodeValToRGB')
    if const:
        nd.color_ramp.interpolation = 'CONSTANT'
    el = nd.color_ramp.elements
    el[0].position, el[0].color = stops[0][0], V.srgb(stops[0][1])
    el[1].position, el[1].color = stops[-1][0], V.srgb(stops[-1][1])
    for p, c in stops[1:-1]:
        e = el.new(p)
        e.color = V.srgb(c)
    g._in(nd.inputs[0], fac)
    return nd.outputs['Color']

# ---------------------------------------------------------------- backdrop
def fresco(g, base=((0.0, (0.80, 0.72, 0.58)), (0.5, (0.87, 0.80, 0.66)), (1.0, (0.91, 0.86, 0.74))), crack=True):
    tc = g.node('ShaderNodeTexCoord')
    nz = g.node('ShaderNodeTexNoise')
    g.link(tc.outputs['Object'], nz.inputs['Vector'])
    nz.inputs['Scale'].default_value = 0.0022
    nz.inputs['Detail'].default_value = 8.0
    nz.inputs['Roughness'].default_value = 0.62
    col = ramp(g, nz.outputs['Fac'], list(base))
    st = g.node('ShaderNodeTexWave', wave_type='BANDS', bands_direction='Y')
    g.link(tc.outputs['Object'], st.inputs['Vector'])
    st.inputs['Scale'].default_value = 0.004
    st.inputs['Distortion'].default_value = 12
    st.inputs['Detail'].default_value = 4
    col = g.mix('SOFT_LIGHT', 0.07, col, st.outputs['Fac'])
    if crack:
        vo = g.node('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE')
        g.link(tc.outputs['Object'], vo.inputs['Vector'])
        vo.inputs['Scale'].default_value = 0.0035
        cr = g.maprange(vo.outputs['Distance'], 0.006, 0.0)
        n2 = g.node('ShaderNodeTexNoise')
        g.link(tc.outputs['Object'], n2.inputs['Vector'])
        n2.inputs['Scale'].default_value = 0.003
        msk = g.maprange(n2.outputs['Fac'], 0.55, 0.62)
        col = g.mix('MULTIPLY', g.math('MULTIPLY', g.math('MULTIPLY', cr, msk), 0.45), col, g.rgb(V.srgb((0.55, 0.45, 0.35))))
    return col

def mosaic(g, tile=26.0):
    tc = g.node('ShaderNodeTexCoord')
    br = g.node('ShaderNodeTexBrick')
    g.link(tc.outputs['Object'], br.inputs['Vector'])
    br.offset = 0.5
    br.inputs['Scale'].default_value = 1.0 / tile
    br.inputs['Mortar Size'].default_value = 0.05
    br.inputs['Brick Width'].default_value = 1.0
    br.inputs['Row Height'].default_value = 1.0
    br.inputs['Bias'].default_value = 0.0
    br.inputs['Color1'].default_value = V.srgb((0.70, 0.35, 0.22))
    br.inputs['Color2'].default_value = V.srgb((0.90, 0.84, 0.70))
    br.inputs['Mortar'].default_value = V.srgb((0.18, 0.14, 0.12))
    nz = g.node('ShaderNodeTexNoise')
    g.link(tc.outputs['Object'], nz.inputs['Vector'])
    nz.inputs['Scale'].default_value = 0.05
    return g.mix('SOFT_LIGHT', 0.35, br.outputs['Color'], nz.outputs['Fac'])

plane('BG', 0, 0, W, H, emit_mat('M_Fresco', lambda g: (fresco(g), None)))
RED = (0.56, 0.19, 0.13)
def red_mat(g):
    return (fresco(g, ((0.0, (0.48, 0.15, 0.10)), (0.5, (0.56, 0.19, 0.13)), (1.0, (0.62, 0.24, 0.16))), crack=False), None)
mr = emit_mat('M_PompeianRed', red_mat)
B = 46
for x0, y0, x1, y1 in ((0, 0, W, B), (0, H - B, W, H), (0, 0, B, H), (W - B, 0, W, H)):
    plane('Frame', x0, y0, x1, y1, mr)
ochre = solid('M_OchreLine', (0.74, 0.58, 0.32))
for x0, y0, x1, y1 in ((B + 8, B + 8, W - B - 8, B + 12), (B + 8, H - B - 12, W - B - 8, H - B - 8),
                       (B + 8, B + 8, B + 12, H - B - 8), (W - B - 12, B + 8, W - B - 8, H - B - 8)):
    plane('FrameLine', x0, y0, x1, y1, ochre)
mm = emit_mat('M_Mosaic', lambda g: (mosaic(g), None))
for y in (236, 1588):
    plane('MosaicBand', B + 20, y, W - B - 20, y + 26, mm)
    plane('MosaicEdge', B + 20, y - 4, W - B - 20, y, solid('M_Dark', (0.18, 0.14, 0.12)))
    plane('MosaicEdge', B + 20, y + 26, W - B - 20, y + 30, solid('M_Dark2', (0.18, 0.14, 0.12)))

# ---------------------------------------------------------------- text
def text(s, x, y, size, font='body', color=(0.22, 0.13, 0.09), width=None, align='LEFT', spacing=1.0):
    cu = bpy.data.curves.new('T', 'FONT')
    cu.body = s
    cu.font = FONTS[font]
    cu.size = size
    cu.align_x = align
    cu.align_y = 'TOP'
    cu.space_line = spacing
    if width:
        cu.text_boxes[0].width = width
    ob = bpy.data.objects.new('Text', cu)
    sc.collection.objects.link(ob)
    p = P(x, y)
    ob.location = (p.x, p.y, nextz() + 50)
    cu.materials.append(solid('M_Text_%s' % (color,), color))
    return ob

# ---------------------------------------------------------------- images
def load_crop(path, pad=12):
    img = bpy.data.images.load(path)
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)
    ys, xs = np.where(a[:, :, 3] > 0.02)
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad, h - 1)
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad, w - 1)
    c = a[y0:y1 + 1, x0:x1 + 1].copy()
    ni = bpy.data.images.new(os.path.basename(path) + '_crop', c.shape[1], c.shape[0], alpha=True)
    ni.pixels.foreach_set(c.ravel())
    return ni

def img_mat(img, tint=None):
    def b(g):
        tx = g.node('ShaderNodeTexImage')
        tx.image = img
        tx.interpolation = 'Cubic'
        col = tx.outputs['Color']
        if tint:
            col = g.rgb(V.srgb(tint))
        return col, tx.outputs['Alpha']
    m = emit_mat('M_Img_' + img.name, b)
    return m

def place(img, x0, y0, x1, y1, anchor='bottom', tint=None):
    iw, ih = img.size
    s = min((x1 - x0) / iw, (y1 - y0) / ih)
    w, h = iw * s, ih * s
    cx = (x0 + x1) / 2
    if anchor == 'bottom':
        top = y1 - h
    elif anchor == 'top':
        top = y0
    else:
        top = (y0 + y1) / 2 - h / 2
    plane('Img', cx - w / 2, top, cx + w / 2, top + h, img_mat(img, tint))
    return (cx - w / 2, top, cx + w / 2, top + h)

def shadow_ellipse(cx, cy, rx, ry, a=0.35):
    def b(g):
        tc = g.node('ShaderNodeTexCoord')
        gr = g.node('ShaderNodeTexGradient', gradient_type='SPHERICAL')
        vm = g.node('ShaderNodeMapping')
        g.link(tc.outputs['UV'], vm.inputs['Vector'])
        vm.inputs['Location'].default_value = (-1, -1, 0)
        vm.inputs['Scale'].default_value = (2, 2, 1)
        g.link(vm.outputs['Vector'], gr.inputs['Vector'])
        return V.srgb((0.35, 0.24, 0.17)), g.math('MULTIPLY', g.maprange(gr.outputs['Fac'], 0.0, 0.8), a)
    plane('Shadow', cx - rx, cy - ry, cx + rx, cy + ry, emit_mat('M_Shadow', b))

def panel(x0, y0, x1, y1, label=None, num=None):
    pm = emit_mat('M_Panel', lambda g: (fresco(g, ((0.0, (0.88, 0.83, 0.71)), (1.0, (0.94, 0.90, 0.80))), crack=False), None))
    plane('Panel', x0, y0, x1, y1, pm)
    ln = solid('M_PanelLine', (0.60, 0.30, 0.18))
    for a in ((x0, y0, x1, y0 + 4), (x0, y1 - 4, x1, y1), (x0, y0, x0 + 4, y1), (x1 - 4, y0, x1, y1)):
        plane('PanelLine', *a, ln)
    if label:
        text(('%s  ' % num if num else '') + label, x0 + 22, y0 + 18, 34, 'title', (0.50, 0.17, 0.11))

# ---------------------------------------------------------------- layout
text('VARRUM', B + 50, 66, 120, 'title', (0.45, 0.14, 0.09))
text('THE IRON SAINT', B + 500, 96, 70, 'title', (0.30, 0.17, 0.11))
text('Style sheet v1  -  "painted myth"  -  shape first, light painted in, fresco and mosaic, colour by region',
     B + 52, 180, 38, 'italic', (0.32, 0.21, 0.14))
text('W7 / day 2 review', W - B - 60, 84, 34, 'italic', (0.40, 0.26, 0.17), align='RIGHT')
text('Blender 5.3 EEVEE  |  one painted-light master material  |  low-to-mid poly', W - B - 60, 132, 28, 'body',
     (0.40, 0.26, 0.17), align='RIGHT')

TOP, BOT = 290, 1565
cap_c = (0.25, 0.16, 0.11)
# Teren
panel(90, TOP, 1010, BOT, 'TEREN KEST  -  hero', 'I')
t = load_crop(R + r"\Teren_34.png")
shadow_ellipse(550, 1405, 290, 34)
place(t, 110, TOP + 70, 990, 1410)
text("Smith's child turned gladiator. Worker's exomis leaves the sword shoulder bare; "
     "manica on the sword arm, one plate, one greave: the asymmetry reads at range.",
     115, 1428, 27, 'body', cap_c, width=870)
# Legionary
panel(1040, TOP, 1960, BOT, 'IMPERIAL LEGIONARY', 'II')
l = load_crop(R + r"\Legionary_34.png")
shadow_ellipse(1480, 1405, 300, 34)
place(l, 1060, TOP + 70, 1940, 1410)
text('Caelestra terracotta red and bright iron. Read by three shapes: crest, tall curved scutum, pilum. '
     'Same body and skeleton as the hero; the empire is a uniform.', 1065, 1428, 27, 'body', cap_c, width=870)
# House
panel(1990, TOP, 3190, 1150, 'BRANNOC HOUSE', 'III')
hs = load_crop(R + r"\House_34.png", pad=4)
place(hs, 2010, TOP + 70, 3170, 1040, anchor='center')
text('Grey-green fieldstone, pale quoins, steep moss-patched thatch, timber gable. '
     'Chunky overhang = readable silhouette; forge glow in the window.', 2015, 1052, 27, 'body', cap_c, width=1150)
# Gladius
panel(1990, 1170, 3190, BOT, "THE FATHER'S GLADIUS", 'IV')
gd = load_crop(R + r"\Gladius_34.png", pad=4)
place(gd, 2010, 1225, 3170, 1470, anchor='center')
text('Waisted Mainz-style blade, slightly oversized; walnut hilt, bone grip, honed edges painted light. '
     'The forge mark is stamped by the hilt.', 2015, 1478, 27, 'body', cap_c, width=1150)
# Face
panel(3220, TOP, 3750, 1000, 'FACES CARRY THE STORY', 'V')
fc = load_crop(R + r"\Teren_face.png", pad=0)
place(fc, 3240, TOP + 70, 3730, 850, anchor='center')
text('Large readable eyes, heavy brows, near-real head size. 12 expressions per key cast.',
     3245, 860, 26, 'body', cap_c, width=490)
# Palettes
panel(3220, 1020, 3750, BOT, 'COLOUR BY REGION', 'VI')
def swatches(title, items, y):
    text(title, 3245, y, 28, 'bold', (0.30, 0.18, 0.12))
    for i, (nm, c) in enumerate(items):
        col, row = i % 3, i // 3
        x0 = 3245 + col * 165
        y0 = y + 42 + row * 100
        plane('Swatch', x0, y0, x0 + 150, y0 + 60, solid('M_Sw_%s' % nm, c))
        text(nm, x0 + 2, y0 + 64, 20, 'body', (0.30, 0.20, 0.14))
swatches('Brannoc', [('fieldstone', (0.47, 0.52, 0.46)), ('moss', (0.40, 0.46, 0.29)), ('slate shade', (0.33, 0.37, 0.38)),
                     ('thatch', (0.65, 0.57, 0.40)), ('timber', (0.40, 0.28, 0.18)), ('forge ember', (0.90, 0.48, 0.20))], 1080)
swatches('Caelestra', [('sun marble', (0.92, 0.89, 0.82)), ('marble shade', (0.78, 0.71, 0.62)), ('terracotta', (0.76, 0.42, 0.27)),
                       ('legion red', (0.66, 0.25, 0.16)), ('bleached sky', (0.62, 0.75, 0.84)), ('olive', (0.53, 0.54, 0.34))], 1322)
# Bottom row: silhouettes
SB0, SB1 = 1632, 2095
panel(90, SB0, 2440, SB1, 'SILHOUETTE TEST  -  black fill, same views', 'VII')
xs = [(120, 560), (580, 1060), (1080, 1900), (1920, 2420)]
for (x0, x1), nm in zip(xs, ('Teren', 'Legionary', 'House', 'Gladius')):
    im = load_crop(R + r"\%s_sil.png" % nm, pad=2)
    place(im, x0, SB0 + 70, x1, SB1 - 20, anchor='bottom' if nm != 'Gladius' else 'center', tint=(0.08, 0.05, 0.04))
# Divine gold + pillars
panel(2470, SB0, 3750, SB1, 'RULES OF THE LOOK', 'VIII')
def halo(cx, cy, r):
    def b(g):
        tc = g.node('ShaderNodeTexCoord')
        gr = g.node('ShaderNodeTexGradient', gradient_type='SPHERICAL')
        vm = g.node('ShaderNodeMapping')
        g.link(tc.outputs['UV'], vm.inputs['Vector'])
        vm.inputs['Location'].default_value = (-1, -1, 0)
        vm.inputs['Scale'].default_value = (2, 2, 1)
        g.link(vm.outputs['Vector'], gr.inputs['Vector'])
        return V.srgb((1.0, 0.86, 0.35)), g.math('MULTIPLY', g.maprange(gr.outputs['Fac'], 0.0, 0.9), 0.85)
    plane('Halo', cx - r, cy - r, cx + r, cy + r, emit_mat('M_Halo', b))
halo(2590, 1790, 92)
plane('Gold', 2545, 1745, 2635, 1835, solid('M_DivineGold', (1.0, 0.78, 0.10)))
text('Divine gold: the only saturated gold in the game, always with a soft shimmer. '
     'Everyday brass and bronze stay dull.', 2705, 1752, 26, 'body', cap_c, width=1010)
text('Light, shade and wear are painted into one master material (banded light, cool shade, warm rim, '
     'cavity dark, brush-broken edges). A thin warm-black outline keeps shapes readable at distance. '
     'Fresco plaster and mosaic bands frame UI, banners and loading screens.',
     2500, 1880, 26, 'body', cap_c, width=1220)

sc.render.filepath = OUTP
bpy.ops.render.render(write_still=True)
print('SHEET', OUTP)
