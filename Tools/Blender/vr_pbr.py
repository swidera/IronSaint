"""v4 realism: physically based materials (Cycles / UE-bakeable) with the Varrum
'flair' kept as colour, a warm accent rim and a thin ink outline.
Every procedural input here bakes to BaseColor / Normal / Roughness / Metallic
(see export_teren_v4.py), so UE gets plain texture maps."""
import bpy, math
from mathutils import Vector
import vr_common as V

INK = (0.045, 0.035, 0.03)

def _img(g, path, uv, colorspace='sRGB'):
    im = bpy.data.images.load(path, check_existing=True)
    try:
        im.colorspace_settings.name = colorspace
    except Exception:
        pass
    t = g.node('ShaderNodeTexImage')
    t.image = im
    g.link(uv, t.inputs['Vector'])
    return t

def _noise(g, vec, scale, detail=4.0, rough=0.6, dist=0.0):
    n = g.node('ShaderNodeTexNoise')
    g.link(vec, n.inputs['Vector'])
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail
    n.inputs['Roughness'].default_value = rough
    n.inputs['Distortion'].default_value = dist
    return n.outputs['Fac']

def _voronoi(g, vec, scale, feature='F1', out='Distance'):
    v = g.node('ShaderNodeTexVoronoi', feature=feature)
    g.link(vec, v.inputs['Vector'])
    v.inputs['Scale'].default_value = scale
    return v.outputs[out]

def _wave(g, vec, scale, direction='X', dist=2.0):
    w = g.node('ShaderNodeTexWave', wave_type='BANDS', bands_direction=direction)
    g.link(vec, w.inputs['Vector'])
    w.inputs['Scale'].default_value = scale
    w.inputs['Distortion'].default_value = dist
    w.inputs['Detail'].default_value = 3.0
    return w.outputs['Fac']

def height_field(g, kind, vec, s=1.0):
    """procedural micro-surface (object space, cm). Returns a height socket."""
    if kind == 'pores':      # skin: fine pores + soft micro-wrinkle noise
        p = g.maprange(_voronoi(g, vec, 9.0 * s), 0.0, 0.35, 0.0, 1.0)
        w = _noise(g, vec, 2.2 * s, 8.0, 0.65)
        return g.math('ADD', g.math('MULTIPLY', p, 0.6), g.math('MULTIPLY', w, 0.4))
    if kind == 'weave':      # coarse linen / wool weave
        a = _wave(g, vec, 3.2 * s, 'X', 0.4)
        b = _wave(g, vec, 3.2 * s, 'Z', 0.4)
        n = _noise(g, vec, 0.6 * s, 4.0, 0.6)
        return g.math('ADD', g.math('MULTIPLY', g.math('ADD', a, b), 0.35), g.math('MULTIPLY', n, 0.3))
    if kind == 'leather':    # grain + creases
        gr = g.maprange(_voronoi(g, vec, 4.0 * s), 0.0, 0.4)
        cr = g.maprange(_voronoi(g, vec, 0.6 * s, 'DISTANCE_TO_EDGE'), 0.0, 0.05)
        n = _noise(g, vec, 1.2 * s, 6.0, 0.6)
        return g.math('ADD', g.math('MULTIPLY', g.math('MULTIPLY', gr, cr), 0.6), g.math('MULTIPLY', n, 0.4))
    if kind == 'hammered':   # smith-worked iron: shallow facets + pitting
        f = _voronoi(g, vec, 0.45 * s, 'F1', 'Distance')
        pit = g.maprange(_noise(g, vec, 3.0 * s, 6.0, 0.7), 0.62, 0.7, 1.0, 0.0)
        return g.math('MULTIPLY', g.math('ADD', g.math('MULTIPLY', f, 0.8), 0.2), pit)
    if kind == 'wood':
        w = _wave(g, vec, 0.35 * s, 'Z', 6.0)
        n = _noise(g, vec, 2.0 * s, 6.0, 0.6)
        return g.math('ADD', g.math('MULTIPLY', w, 0.6), g.math('MULTIPLY', n, 0.4))
    if kind == 'fur':
        return _wave(g, vec, 6.0 * s, 'Z', 8.0)
    return None

def pbr_mat(name, color=(0.5, 0.5, 0.5), tex=None, tint=None, normal_tex=None, rough=0.6, rough_var=0.15,
            metal=0.0, sss=0.0, sss_radius=(1.0, 0.38, 0.22), sss_scale=0.35, bump=None, bump_strength=0.15,
            bump_scale=1.0, var=0.12, var_scale=0.15, grime=0.25, coat=0.0, coat_rough=0.05, sheen=0.0,
            alpha_tex=False, alpha=None, desat=0.0, spec=0.5, base=None, ao_grime=True, wear=0.0):
    m = V.new_mat(name)
    g = V.NT(m)
    tc = g.node('ShaderNodeTexCoord')
    uv, ob = tc.outputs['UV'], tc.outputs['Object']
    bs = g.node('ShaderNodeBsdfPrincipled')
    if tex:
        t = _img(g, tex, uv)
        col = t.outputs['Color']
        if desat:
            hs = g.node('ShaderNodeHueSaturation')
            hs.inputs['Saturation'].default_value = 1.0 - desat
            g.link(col, hs.inputs['Color'])
            col = hs.outputs['Color']
        if tint:
            col = g.mix('MULTIPLY', 1.0, col, g.rgb(V.srgb(tint)))
        if alpha_tex:
            g.link(t.outputs['Alpha'], bs.inputs['Alpha'])
    elif base:
        col = base(g, tc)
    else:
        col = g.rgb(V.srgb(color))
    # large-scale tone variation (sun-bleach, dye unevenness, blotchy skin)
    if var:
        vn = _noise(g, ob, var_scale, 3.0, 0.5)
        col = g.mix('OVERLAY', g.math('MULTIPLY', g.maprange(vn, 0.3, 0.7), var), col, g.rgb((0.5, 0.5, 0.5, 1)))
    # dirt in cavities (AO) and blotches
    if grime:
        gb = g.maprange(_noise(g, ob, 0.35, 6.0, 0.7), 0.5, 0.75)
        cav = gb
        if ao_grime:
            ao = g.node('ShaderNodeAmbientOcclusion')
            ao.inputs['Distance'].default_value = 1.5
            cav = g.math('MAXIMUM', g.math('MULTIPLY', gb, 0.7), g.maprange(ao.outputs['AO'], 0.9, 0.4))
        col = g.mix('MULTIPLY', g.math('MULTIPLY', cav, grime), col, g.rgb(V.srgb((0.42, 0.36, 0.30))))
    # edge wear on metal: brighter bare metal on convex edges (geometry pointiness)
    if wear:
        geo = g.node('ShaderNodeNewGeometry')
        ew = g.math('MULTIPLY', g.maprange(geo.outputs['Pointiness'], 0.52, 0.6), wear)
        col = g.mix('MIX', ew, col, g.rgb(V.srgb((0.78, 0.77, 0.74))))
    g.link(col, bs.inputs['Base Color'])
    # roughness with variation
    rn = _noise(g, ob, 0.8, 4.0, 0.6)
    g.link(g.math('ADD', rough, g.math('MULTIPLY', g.math('SUBTRACT', rn, 0.5), rough_var * 2)), bs.inputs['Roughness'])
    bs.inputs['Metallic'].default_value = metal
    try:
        bs.inputs['Specular IOR Level'].default_value = spec
    except Exception:
        pass
    if sss:
        bs.inputs['Subsurface Weight'].default_value = sss
        bs.inputs['Subsurface Radius'].default_value = sss_radius
        bs.inputs['Subsurface Scale'].default_value = sss_scale
    if coat:
        bs.inputs['Coat Weight'].default_value = coat
        bs.inputs['Coat Roughness'].default_value = coat_rough
    if sheen:
        bs.inputs['Sheen Weight'].default_value = sheen
        bs.inputs['Sheen Roughness'].default_value = 0.5
    if alpha is not None:
        bs.inputs['Alpha'].default_value = alpha
    nrm = None
    if normal_tex:
        nt = _img(g, normal_tex, uv, 'Non-Color')
        nm = g.node('ShaderNodeNormalMap')
        g.link(nt.outputs['Color'], nm.inputs['Color'])
        nrm = nm.outputs['Normal']
    if bump:
        h = height_field(g, bump, ob, bump_scale)
        bp = g.node('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump_strength
        bp.inputs['Distance'].default_value = 0.05
        g.link(h, bp.inputs['Height'])
        if nrm is not None:
            g.link(nrm, bp.inputs['Normal'])
        nrm = bp.outputs['Normal']
    if nrm is not None:
        g.link(nrm, bs.inputs['Normal'])
        if coat:
            g.link(nrm, bs.inputs['Coat Normal'])
    out = g.node('ShaderNodeOutputMaterial')
    g.link(bs.outputs[0], out.inputs['Surface'])
    m['pbr'] = 1
    return m

_OL = [None]
def outline_mat():
    """thin warm-black ink line (inverted hull) that works in Cycles: front faces of the
    flipped shell are transparent, and the shell casts no shadow."""
    try:
        if _OL[0] and _OL[0].name in bpy.data.materials:
            return _OL[0]
    except ReferenceError:
        pass
    m = V.new_mat('M_Varrum_InkLine')
    g = V.NT(m)
    em = g.node('ShaderNodeEmission')
    em.inputs['Color'].default_value = V.srgb(INK)
    tr = g.node('ShaderNodeBsdfTransparent')
    geo = g.node('ShaderNodeNewGeometry')
    lp = g.node('ShaderNodeLightPath')
    hide = g.math('MAXIMUM', geo.outputs['Backfacing'],
                  g.math('MAXIMUM', lp.outputs['Is Shadow Ray'], g.math('SUBTRACT', 1.0, lp.outputs['Is Camera Ray'])))
    mx = g.node('ShaderNodeMixShader')
    g.link(hide, mx.inputs[0])
    g.link(em.outputs[0], mx.inputs[1])
    g.link(tr.outputs[0], mx.inputs[2])
    out = g.node('ShaderNodeOutputMaterial')
    g.link(mx.outputs[0], out.inputs['Surface'])
    m.use_backface_culling = True
    _OL[0] = m
    return m

def install():
    import vr_ink as I
    I.install()
    I.ink_outline_mat = outline_mat
    V.outline_mat = outline_mat

def setup_cycles(w, h, samples=96, transparent=True):
    sc = bpy.context.scene
    V.setup_render(w, h, transparent=transparent, samples=samples)
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 8
    sc.cycles.transparent_max_bounces = 32
    sc.cycles.use_adaptive_sampling = True
    sc.render.filter_size = 1.5
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        sc.view_settings.look = 'None'
    dev = 'CPU'
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        for t in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
            try:
                prefs.compute_device_type = t
                prefs.get_devices()
                if any(d.type == t for d in prefs.devices):
                    for d in prefs.devices:
                        d.use = d.type == t
                    dev = 'GPU'
                    break
            except Exception:
                pass
    except Exception:
        pass
    sc.cycles.device = dev
    print('CYCLES device', dev)
    return dev

def daylight(sun_yaw=-40, sun_pitch=38, strength=4.0, sky=(0.55, 0.66, 0.85), sky_strength=0.9,
             rim=(1.0, 0.45, 0.25), rim_strength=1.6, rim_yaw=150, rim_pitch=25):
    """natural sun + sky, plus a warm accent back-rim (the Varrum flair)."""
    sc = bpy.context.scene
    bg = sc.world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = V.srgb(sky)
    bg.inputs['Strength'].default_value = sky_strength
    key = V.key_light(yaw=sun_yaw, pitch=sun_pitch, strength=strength, color=(1.0, 0.95, 0.86), angle=1.5, name='Sun')
    rl = V.key_light(yaw=rim_yaw, pitch=rim_pitch, strength=rim_strength, color=rim, angle=3.0, name='Rim')
    return key, rl

def eye_mat(name, tex):
    """MakeHuman eye texture: alpha marks the cornea shell -> clear wet cornea
    (glass, IOR 1.376) over the textured, slightly subsurface eyeball."""
    m = V.new_mat(name)
    g = V.NT(m)
    tc = g.node('ShaderNodeTexCoord')
    t = _img(g, tex, tc.outputs['UV'])
    ball = g.node('ShaderNodeBsdfPrincipled')
    g.link(t.outputs['Color'], ball.inputs['Base Color'])
    ball.inputs['Roughness'].default_value = 0.25
    ball.inputs['Subsurface Weight'].default_value = 0.15
    ball.inputs['Subsurface Scale'].default_value = 0.1
    cor = g.node('ShaderNodeBsdfPrincipled')
    cor.inputs['Base Color'].default_value = (1, 1, 1, 1)
    cor.inputs['Roughness'].default_value = 0.0
    cor.inputs['Transmission Weight'].default_value = 1.0
    cor.inputs['IOR'].default_value = 1.376
    mx = g.node('ShaderNodeMixShader')
    g.link(g.maprange(t.outputs['Alpha'], 0.4, 0.6), mx.inputs[0])
    g.link(cor.outputs[0], mx.inputs[1])
    g.link(ball.outputs[0], mx.inputs[2])
    out = g.node('ShaderNodeOutputMaterial')
    g.link(mx.outputs[0], out.inputs['Surface'])
    return m
