"""M_Varrum_Ink: the v2 'inked graphic novel' master material for EEVEE, built
from nodes that all have direct UE material equivalents (see StyleSheet_v2.md).
  hard 3-band light (lit / mid / ink-black) with a wobbly brush threshold,
  screen-space ink hatching that thickens toward shadow + cross-hatch near it,
  an inked terminator line, grime + grit, hard metal glints and scratches,
  a hard accent-colour rim light (one saturated accent per scene),
  and a variable-weight inverted-hull ink outline (thicker on the shadow side)."""
import bpy, math
from mathutils import Vector
import vr_common as V

INK = (0.035, 0.03, 0.035)
STATE = {'aspect': [], 'freq': [], 'rim': []}
KEY_TO_LIGHT = Vector((0.6, -0.45, 0.66)).normalized()   # set by scripts to match the key light
RIM_DIR = Vector((-0.55, 0.7, 0.45)).normalized()

def set_hatch(aspect, lines_per_height):
    for n in STATE['aspect']:
        n.outputs[0].default_value = aspect
    for n in STATE['freq']:
        n.outputs[0].default_value = lines_per_height

def set_rim(direction):
    d = Vector(direction).normalized()
    for n in STATE['rim']:
        n.inputs[1].default_value = d

def _tri(g, u):
    # triangle wave 0 (line centre) .. 1
    return g.math('MULTIPLY', g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', u), 0.5)), 2.0)

def _line(g, width, tri, soft=0.06):
    return g.maprange(g.math('SUBTRACT', width, tri), -soft, soft)

def ink_mat(name, color, accent=(0.85, 0.07, 0.05), rim=1.0, metal=False, grime=0.45, grime_scale=1.0,
            base=None, t1=0.36, t2=0.62, hatch=1.0, mid=(0.66, 0.63, 0.66), glow=False, aspect=0.667, freq=230.0,
            core=None, shade=(0.42, 0.42, 0.48)):
    """core=None: v2 look (shadow band = solid ink). core=value: v3 'lit panel' look:
    shadow band = base * shade (cool) with hatching, solid ink only below L<core."""
    m = V.new_mat(name)
    g = V.NT(m)
    tc = g.node('ShaderNodeTexCoord')
    if glow:  # emissive accent (embers, divine gold): no light banding
        em = g.node('ShaderNodeEmission')
        em.inputs['Color'].default_value = V.srgb(color)
        out = g.node('ShaderNodeOutputMaterial')
        g.link(em.outputs[0], out.inputs['Surface'])
        return m
    col = base(g, tc) if base else g.rgb(V.srgb(color))
    # grime blotches + grit speckle
    n1 = g.node('ShaderNodeTexNoise')
    g.link(tc.outputs['Object'], n1.inputs['Vector'])
    n1.inputs['Scale'].default_value = 0.12 * grime_scale
    n1.inputs['Detail'].default_value = 6.0
    n1.inputs['Roughness'].default_value = 0.7
    gm = g.math('MULTIPLY', g.maprange(n1.outputs['Fac'], 0.45, 0.72), grime)
    col = g.mix('MULTIPLY', gm, col, g.rgb(V.srgb((0.38, 0.34, 0.32))))
    n2 = g.node('ShaderNodeTexNoise')
    g.link(tc.outputs['Object'], n2.inputs['Vector'])
    n2.inputs['Scale'].default_value = 1.7 * grime_scale
    n2.inputs['Detail'].default_value = 2.0
    sp = g.math('MULTIPLY', g.maprange(n2.outputs['Fac'], 0.64, 0.68), grime * 0.8)
    col = g.mix('MIX', sp, col, g.rgb(V.srgb((0.10, 0.09, 0.09))))
    # light value with brush wobble
    dif = g.node('ShaderNodeBsdfDiffuse')
    s2r = g.node('ShaderNodeShaderToRGB')
    g.link(dif.outputs[0], s2r.inputs[0])
    bw = g.node('ShaderNodeRGBToBW')
    g.link(s2r.outputs['Color'], bw.inputs[0])
    n3 = g.node('ShaderNodeTexNoise')
    g.link(tc.outputs['Object'], n3.inputs['Vector'])
    n3.inputs['Scale'].default_value = 0.22 * grime_scale
    n3.inputs['Distortion'].default_value = 1.5
    wob = g.math('SUBTRACT', n3.outputs['Fac'], 0.5)
    L = g.math('ADD', bw.outputs[0], g.math('MULTIPLY', wob, 0.16))
    f_lit = g.maprange(L, t2 - 0.012, t2 + 0.012)
    f_mid = g.maprange(L, t1 - 0.012, t1 + 0.012)
    if core is None:
        dark = g.mix('MIX', 0.995, col, g.rgb(V.srgb(INK)))
    else:
        f_core = g.maprange(L, core - 0.01, core + 0.01)
        dark = g.mix('MIX', f_core, g.rgb(V.srgb(INK)), g.mix('MULTIPLY', 1.0, col, g.rgb(V.srgb(shade))))
    midc = g.mix('MULTIPLY', 1.0, col, g.rgb(V.srgb(mid)))
    c = g.mix('MIX', f_mid, dark, midc)
    c = g.mix('MIX', f_lit, c, col)
    # screen-space hatching
    if hatch > 0:
        sep = g.node('ShaderNodeSeparateXYZ')
        g.link(tc.outputs['Window'], sep.inputs[0])
        an = g.node('ShaderNodeValue'); an.outputs[0].default_value = aspect; STATE['aspect'].append(an)
        fq = g.node('ShaderNodeValue'); fq.outputs[0].default_value = freq; STATE['freq'].append(fq)
        x = g.math('MULTIPLY', sep.outputs['X'], an.outputs[0])
        y = sep.outputs['Y']
        jit = g.math('MULTIPLY', wob, 0.6)
        u = g.math('ADD', g.math('MULTIPLY', g.math('ADD', x, y), fq.outputs[0]), jit)
        v = g.math('ADD', g.math('MULTIPLY', g.math('SUBTRACT', x, y), g.math('MULTIPLY', fq.outputs[0], 0.8)), jit)
        lo = t1 if core is None else core
        w1 = g.math('MULTIPLY', g.maprange(L, t2 + 0.02, lo, 0.0, 0.42 if core is None else 0.34, smooth=False), hatch)
        c = g.mix('MIX', _line(g, w1, _tri(g, u)), c, g.rgb(V.srgb(INK)))
        w2 = g.math('MULTIPLY', g.maprange(L, lo + 0.05, lo, 0.0, 0.3, smooth=False), hatch)
        c = g.mix('MIX', _line(g, w2, _tri(g, v)), c, g.rgb(V.srgb(INK)))
    # inked terminator
    term = g.maprange(g.math('ABSOLUTE', g.math('SUBTRACT', L, t1)), 0.03, 0.0, smooth=False)
    c = g.mix('MIX', g.math('MULTIPLY', term, 0.9 if core is None else 0.55), c, g.rgb(V.srgb(INK)))
    if metal:
        gl = None
        for t in ('ShaderNodeBsdfGlossy', 'ShaderNodeBsdfAnisotropic'):
            try:
                gl = g.node(t)
                break
            except Exception:
                pass
        gl.inputs['Roughness'].default_value = 0.3
        s2 = g.node('ShaderNodeShaderToRGB')
        g.link(gl.outputs[0], s2.inputs[0])
        b2 = g.node('ShaderNodeRGBToBW')
        g.link(s2.outputs['Color'], b2.inputs[0])
        glint = g.maprange(g.math('ADD', b2.outputs[0], g.math('MULTIPLY', wob, 1.2)), 0.55, 0.58)
        c = g.mix('MIX', glint, c, g.rgb(V.srgb((0.93, 0.92, 0.88))))
        # hammered facets: thin dark Voronoi edges (smith-worked iron), not marble
        vo = g.node('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE')
        g.link(tc.outputs['Object'], vo.inputs['Vector'])
        vo.inputs['Scale'].default_value = 0.17 * grime_scale
        fac = g.math('ADD', vo.outputs['Distance'], g.math('MULTIPLY', wob, 0.03))
        scr = g.math('MULTIPLY', g.maprange(fac, 0.016, 0.006), 0.4)
        c = g.mix('MIX', scr, c, g.rgb(V.srgb(INK)))
    # hard accent rim from behind
    if rim > 0:
        lw = g.node('ShaderNodeLayerWeight')
        lw.inputs['Blend'].default_value = 0.35
        geo = g.node('ShaderNodeNewGeometry')
        dt = g.node('ShaderNodeVectorMath', operation='DOT_PRODUCT')
        g.link(geo.outputs['Normal'], dt.inputs[0])
        dt.inputs[1].default_value = RIM_DIR
        STATE['rim'].append(dt)
        rf = g.math('MULTIPLY', lw.outputs['Facing'], g.maprange(dt.outputs['Value'], 0.05, 0.45, smooth=False))
        rmask = g.math('MULTIPLY', g.maprange(rf, 0.57, 0.60), rim)
        c = g.mix('MIX', rmask, c, g.rgb(V.srgb(accent)))
    em = g.node('ShaderNodeEmission')
    g.link(c, em.inputs['Color'])
    out = g.node('ShaderNodeOutputMaterial')
    g.link(em.outputs[0], out.inputs['Surface'])
    return m

_OL = [None]
def ink_outline_mat():
    if _OL[0] and _OL[0].name in bpy.data.materials:
        return _OL[0]
    m = V.flat_mat('M_Varrum_InkLine', INK)
    m.use_backface_culling = True
    try:
        m.use_backface_culling_shadow = True
    except Exception:
        pass
    _OL[0] = m
    return m

def ink_outline(ob, t):
    """Variable-weight inverted hull: thicker on the side away from the key light,
    with a little hand-drawn variation."""
    om = ink_outline_mat()
    if om.name not in [m.name for m in ob.data.materials if m]:
        ob.data.materials.append(om)
    idx = [m.name if m else '' for m in ob.data.materials].index(om.name)
    vg = ob.vertex_groups.get('ink') or ob.vertex_groups.new(name='ink')
    for v in ob.data.vertices:
        away = -v.normal.dot(KEY_TO_LIGHT)
        w = 0.35 + 0.65 * max(0.0, min(1.0, (away + 0.25) / 0.9))
        w *= 0.85 + 0.3 * (0.5 + 0.5 * math.sin(v.co.x * 0.9 + v.co.y * 1.3 + v.co.z * 0.7))
        vg.add([v.index], min(w, 1.0), 'REPLACE')
    md = ob.modifiers.new('Outline', 'SOLIDIFY')
    md.thickness = t
    md.offset = 1.0
    md.use_flip_normals = True
    md.use_rim = False
    md.material_offset = idx
    md.material_offset_rim = idx
    md.vertex_group = 'ink'
    md.thickness_vertex_group = 0.0
    return md

def install():
    """Route vr_common.finish()/add_outline() through the ink outline."""
    V.add_outline = ink_outline
    V.outline_mat = ink_outline_mat
