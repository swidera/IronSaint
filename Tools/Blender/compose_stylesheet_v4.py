"""Composes StyleSheet_v4.png (3840x2160) from Art/StyleSheet/Renders_v3:
charcoal smoke page, accent glows behind the subjects, face close-ups,
silhouettes on a blood-red panel, regional palettes and the M_Varrum_Ink rules.
v4: realism-first characters from Renders_v4; house and gladius carried over from Renders_v3.
Usage: run_blender.ps1 compose_stylesheet_v4.py"""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vr_common as V

R = V.ART + r"\StyleSheet\Renders_v4"
R3 = V.ART + r"\StyleSheet\Renders_v3"
OUTP = V.ART + r"\StyleSheet\StyleSheet_v4.png"
W, H = 3840, 2160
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

BONE = (0.86, 0.82, 0.74)
BONE_D = (0.60, 0.57, 0.52)
BLOOD = (0.88, 0.06, 0.04)
EMBER = (0.95, 0.42, 0.08)
GOLD = (1.0, 0.78, 0.10)
INK = (0.035, 0.03, 0.035)

def P(x, y):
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
def emit_mat(name, build):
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

def uvmap(g, sx=1.0, sy=1.0):
    tc = g.node('ShaderNodeTexCoord')
    vm = g.node('ShaderNodeMapping')
    g.link(tc.outputs['UV'], vm.inputs['Vector'])
    vm.inputs['Scale'].default_value = (sx, sy, 1)
    return vm.outputs['Vector']

def radial(g, cx=0.5, cy=0.5):
    tc = g.node('ShaderNodeTexCoord')
    vm = g.node('ShaderNodeMapping')
    g.link(tc.outputs['UV'], vm.inputs['Vector'])
    vm.inputs['Location'].default_value = (-2 * cx, -2 * cy, 0)
    vm.inputs['Scale'].default_value = (2, 2, 1)
    gr = g.node('ShaderNodeTexGradient', gradient_type='SPHERICAL')
    g.link(vm.outputs['Vector'], gr.inputs['Vector'])
    return gr.outputs['Fac']

# ---------------------------------------------------------------- backdrop: charcoal smoke
def page(g):
    co = uvmap(g, W / 1000.0, H / 1000.0)
    n1 = g.node('ShaderNodeTexNoise')
    g.link(co, n1.inputs['Vector'])
    n1.inputs['Scale'].default_value = 1.6
    n1.inputs['Detail'].default_value = 8.0
    n1.inputs['Roughness'].default_value = 0.62
    n1.inputs['Distortion'].default_value = 0.6
    smoke = g.maprange(n1.outputs['Fac'], 0.42, 0.75)
    c = g.mix('MIX', smoke, g.rgb(V.srgb((0.17, 0.16, 0.16))), g.rgb(V.srgb((0.30, 0.28, 0.27))))
    n2 = g.node('ShaderNodeTexNoise')
    g.link(co, n2.inputs['Vector'])
    n2.inputs['Scale'].default_value = 40.0
    grit = g.maprange(n2.outputs['Fac'], 0.66, 0.72)
    c = g.mix('MIX', g.math('MULTIPLY', grit, 0.5), c, g.rgb(V.srgb((0.02, 0.02, 0.02))))
    return c, None
plane('Page', 0, 0, W, H, emit_mat('M_Page', page))

def glow(cx, cy, rx, ry, col, a=0.55):
    def b(g):
        f = radial(g)
        n = g.node('ShaderNodeTexNoise')
        g.link(uvmap(g, 3, 3), n.inputs['Vector'])
        n.inputs['Scale'].default_value = 2.5
        n.inputs['Detail'].default_value = 6.0
        k = g.math('MULTIPLY', g.math('POWER', f, 1.6), g.maprange(n.outputs['Fac'], 0.3, 0.7, 0.45, 1.0))
        return V.srgb(col), g.math('MULTIPLY', k, a)
    plane('Glow', cx - rx, cy - ry, cx + rx, cy + ry, emit_mat('M_Glow', b))

def rect_outline(x0, y0, x1, y1, col, t=3):
    m = solid('M_Rule', col)
    plane('R', x0, y0, x1, y0 + t, m); plane('R', x0, y1 - t, x1, y1, m)
    plane('R', x0, y0, x0 + t, y1, m); plane('R', x1 - t, y0, x1, y1, m)

def text(s, x, y, size, font='body', color=BONE, width=None, align='LEFT', spacing=1.0):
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
    cu.materials.append(solid('M_Text', color))
    return ob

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
        col = g.rgb(V.srgb(tint)) if tint else tx.outputs['Color']
        return col, tx.outputs['Alpha']
    return emit_mat('M_Img', b)

def place(img, x0, y0, x1, y1, anchor='bottom', tint=None):
    iw, ih = img.size
    s = min((x1 - x0) / iw, (y1 - y0) / ih)
    w, h = iw * s, ih * s
    cx = (x0 + x1) / 2
    top = y1 - h if anchor == 'bottom' else (y0 if anchor == 'top' else (y0 + y1) / 2 - h / 2)
    plane('Img', cx - w / 2, top, cx + w / 2, top + h, img_mat(img, tint))
    return (cx - w / 2, top, cx + w / 2, top + h)

def panel(x0, y0, x1, y1, label, num, accent=BLOOD):
    plane('Panel', x0, y0, x1, y1, solid('M_Panel', (0.05, 0.045, 0.045), 0.30))
    rect_outline(x0, y0, x1, y1, (0.30, 0.28, 0.27), 2)
    plane('Tab', x0, y0, x0 + 10, y0 + 54, solid('M_Tab', accent))
    text(num, x0 + 26, y0 + 10, 40, 'title', accent)
    text(label, x0 + 100, y0 + 18, 28, 'bold', BONE)

def ground_shadow(cx, cy, rx, ry):
    def b(g):
        return V.srgb((0, 0, 0)), g.math('MULTIPLY', g.math('POWER', radial(g), 0.8), 0.8)
    plane('GS', cx - rx, cy - ry, cx + rx, cy + ry, emit_mat('M_GS', b))

# ---------------------------------------------------------------- title
text('VARRUM: THE IRON SAINT', 90, 46, 96, 'title', BONE)
text('Style Sheet v4  -  REALISM FIRST', 1420, 70, 60, 'title', BLOOD)
text('AAA open-world realism (Alex ref 02) with the Varrum flair: physically based skin, hair, cloth, leather and metal '
     'in natural daylight; the flair is the palette, one hot accent carried by a back rim, and a thin ink line.',
     2330, 48, 25, 'italic', BONE_D, width=1420)
plane('Rule', 90, 168, 3750, 172, solid('M_RuleRed', BLOOD))

# ---------------------------------------------------------------- row 1
T0, T1 = 200, 1570
panel(90, T0, 930, T1, "TEREN KEST  -  smith's child, turned fighter", 'I')
glow(510, 900, 470, 640, BLOOD, 0.30)
ground_shadow(510, 1470, 300, 40)
place(load_crop(R + r"\Teren_34.png"), 110, T0 + 80, 910, T1 - 70)
text('Textured CC0 skin, strand hair and stubble, wet eyes. Draped wool tunic, leather boots, lamellar pauldron, '
     "hammered manica, knee cop. Fist closed on the father's gladius.", 120, T1 - 64, 21, 'body', BONE_D, width=790)
panel(950, T0, 1770, T1, 'FACES  -  Teren, legionary, Halden, Wenna', 'II')
faces = (('Teren', BLOOD), ('Legionary', BLOOD), ('Halden', EMBER), ('Wenna', EMBER))
for i, (nm, acc) in enumerate(faces):
    x0 = 970 + (i % 2) * 400
    y0 = T0 + 75 + (i // 2) * 560
    img = bpy.data.images.load(R + r"\%s_face.png" % nm)
    plane('FaceBG', x0, y0, x0 + 380, y0 + 380, solid('M_FaceBG', (0.20, 0.17, 0.16)))
    glow(x0 + 190, y0 + 190, 230, 230, acc, 0.35)
    place(img, x0, y0, x0 + 380, y0 + 380, 'top')
    rect_outline(x0, y0, x0 + 380, y0 + 380, INK, 4)
    text(nm.upper() + {'Teren': '  -  grim', 'Legionary': '  -  veteran', 'Halden': '  -  smith, 40s', 'Wenna': '  -  50s'}[nm],
         x0 + 4, y0 + 392, 22, 'bold', BONE)
text('Real skin maps (pores, tone, subsurface), fitted hair, strand brows and lashes, '
     'glass corneas; age from MPFB modifiers. No ink on faces.', 970, T1 - 64, 21, 'body', BONE_D, width=780)
panel(1790, T0, 2630, T1, 'IMPERIAL LEGIONARY  -  arena guard', 'III')
glow(2210, 900, 470, 640, BLOOD, 0.30)
ground_shadow(2210, 1470, 330, 40)
place(load_crop(R + r"\Legionary_34.png"), 1810, T0 + 80, 2610, T1 - 70)
text('Arena accent is blood red: tunic, scutum and rim light. Lorica hoops are worn PBR iron with edge wear '
     'and dirt in the cavities; bronze is dull. Braced behind the shield.', 1820, T1 - 64, 21, 'body', BONE_D, width=790)
panel(2650, T0, 3750, 1110, 'BRANNOC STONE HOUSE  -  dusk', 'IV', EMBER)
glow(3200, 700, 560, 420, EMBER, 0.25)
place(load_crop(R3 + r"\House_34.png"), 2670, T0 + 70, 3730, 1040, 'center')
text('Carried over from v3 for reference only: the environment will be judged in Unreal.', 2680, 1050, 21,
     'body', BONE_D, width=1050)
panel(2650, 1130, 3750, T1, "THE FATHER'S GLADIUS", 'V', EMBER)
glow(3200, 1360, 520, 190, EMBER, 0.22)
place(load_crop(R3 + r"\Gladius_34.png"), 2680, 1200, 3720, 1500, 'center')
text('v3 render; the v4 PBR gladius is in the Teren and legionary renders.', 2680, T1 - 52, 21, 'body', BONE_D, width=1050)

# ---------------------------------------------------------------- row 2
B0, B1 = 1600, 2100
panel(90, B0, 1500, B1, 'SILHOUETTES', 'VI')
def redpanel(g):
    f = radial(g)
    return g.mix('MIX', f, g.rgb(V.srgb((0.30, 0.04, 0.03))), g.rgb(V.srgb((0.70, 0.10, 0.06)))), None
plane('SilBG', 110, B0 + 70, 1480, B1 - 20, emit_mat('M_SilBG', redpanel))
xs = [(120, 420), (430, 760), (770, 1250), (1260, 1470)]
for (x0, x1), nm in zip(xs, ('Teren', 'Legionary', 'House', 'Gladius')):
    im = load_crop((R + r"\%s_34.png" if nm in ("Teren", "Legionary") else R3 + r"\%s_sil.png") % nm, pad=2)
    place(im, x0, B0 + 90, x1, B1 - 30, 'bottom' if nm != 'Gladius' else 'center', tint=INK)
# VII: palettes
panel(1520, B0, 2600, B1, 'PALETTES  -  desaturated, one hot accent', 'VII')
def swatches(title, items, y, accent):
    text(title, 1545, y, 24, 'bold', accent)
    for i, (nm, c) in enumerate(items):
        x0 = 1545 + i * 172
        plane('Sw', x0, y + 34, x0 + 160, y + 82, solid('M_Sw', c))
        rect_outline(x0, y + 34, x0 + 160, y + 82, (0.30, 0.28, 0.27), 2)
        text(nm, x0 + 2, y + 86, 17, 'body', BONE_D)
swatches('Brannoc  (accent: ember)', [('ink', INK), ('fieldstone', (0.44, 0.44, 0.42)), ('straw', (0.38, 0.35, 0.29)),
                                      ('timber', (0.30, 0.22, 0.16)), ('work cloth', (0.52, 0.48, 0.41)), ('EMBER', EMBER)], B0 + 75, EMBER)
swatches('Arena / Caelestra  (accent: blood)', [('ink', INK), ('iron', (0.42, 0.43, 0.45)), ('dull bronze', (0.42, 0.35, 0.25)),
                                               ('oxblood', (0.42, 0.15, 0.12)), ('skin', (0.70, 0.55, 0.46)), ('BLOOD', BLOOD)], B0 + 205, BLOOD)
swatches('The divine  (never used for anything else)', [('ink', INK), ('bone', BONE), ('DIVINE GOLD', GOLD)], B0 + 335, GOLD)
# VIII: rules of the ink
panel(2620, B0, 3750, B1, 'THE LOOK  -  realism first, Varrum flair', 'VIII')
rules = ('1  Physically based first: real skin, hair, cloth, leather and metal maps.\n'
         '2  Natural sun and sky; no painted bands, no hatching.\n'
         '3  Flair = the palette: worn, earthy, with one hot accent per scene.\n'
         '4  The accent rides a warm back rim light. Gold is only ever divine.\n'
         '5  A thin warm-black ink line on silhouettes only (UE post outline).\n'
         '6  Grime, wear and use on everything; nothing looks new.')
text(rules, 2645, B0 + 80, 27, 'body', BONE, width=1080, spacing=1.3)
text('Full UE recipe: Art/StyleSheet/StyleSheet_v4.md', 2645, B1 - 60, 22, 'italic', BONE_D)

sc.render.filepath = OUTP
bpy.ops.render.render(write_still=True)
print('SHEET', OUTP)
