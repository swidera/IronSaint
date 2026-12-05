"""Style-sheet props: a Brannoc stone house and the father's gladius.
Usage: blender -b --factory-startup --python build_props.py -- house|gladius"""
import bpy, sys, os, math, importlib
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vr_common as V
import vr_props as P

WHAT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'house'
OUT = V.ART + r"\StyleSheet\Renders"
os.makedirs(OUT, exist_ok=True)
os.makedirs(V.ART + r"\Props", exist_ok=True)
V.reset_scene()

def ramp(g, fac, stops):
    nd = g.node('ShaderNodeValToRGB')
    el = nd.color_ramp.elements
    el[0].position, el[0].color = stops[0][0], V.srgb(stops[0][1])
    el[1].position, el[1].color = stops[-1][0], V.srgb(stops[-1][1])
    for p, c in stops[1:-1]:
        e = el.new(p)
        e.color = V.srgb(c)
    g._in(nd.inputs[0], fac)
    return nd.outputs['Color']

def scaled_coords(g, tc, scale):
    vm = g.node('ShaderNodeVectorMath', operation='MULTIPLY')
    g.link(tc.outputs['Object'], vm.inputs[0])
    vm.inputs[1].default_value = scale
    return vm.outputs[0]

def stone_base(stones, mortar, scale=(0.0115, 0.0115, 0.019)):
    def b(g, tc):
        co = scaled_coords(g, tc, scale)
        vo = g.node('ShaderNodeTexVoronoi')
        g.link(co, vo.inputs['Vector'])
        vo.inputs['Randomness'].default_value = 0.85
        sep = g.node('ShaderNodeSeparateColor')
        g.link(vo.outputs['Color'], sep.inputs[0])
        col = ramp(g, sep.outputs[0], stones)
        ve = g.node('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE')
        g.link(co, ve.inputs['Vector'])
        ve.inputs['Randomness'].default_value = 0.85
        m = g.maprange(ve.outputs['Distance'], 0.02, 0.06)
        # each stone lighter toward its top: painted bevel feel
        return g.mix('MIX', m, g.rgb(V.srgb(mortar)), col)
    return b

def thatch_base(g, tc):
    co = scaled_coords(g, tc, (1, 1, 1))
    wv = g.node('ShaderNodeTexWave', wave_type='BANDS', bands_direction='X')
    g.link(co, wv.inputs['Vector'])
    wv.inputs['Scale'].default_value = 0.022
    wv.inputs['Distortion'].default_value = 7.0
    wv.inputs['Detail'].default_value = 4.0
    col = ramp(g, wv.outputs['Fac'], [(0.0, (0.58, 0.50, 0.34)), (0.5, (0.65, 0.57, 0.40)), (1.0, (0.70, 0.63, 0.45))])
    nz = g.node('ShaderNodeTexNoise')
    g.link(co, nz.inputs['Vector'])
    nz.inputs['Scale'].default_value = 0.006
    nz.inputs['Detail'].default_value = 4.0
    moss = g.maprange(nz.outputs['Fac'], 0.56, 0.64)
    return g.mix('MIX', g.math('MULTIPLY', moss, 0.8), col, g.rgb(V.srgb((0.40, 0.46, 0.29))))

def grass_base(g, tc):
    co = scaled_coords(g, tc, (1, 1, 1))
    nz = g.node('ShaderNodeTexNoise')
    g.link(co, nz.inputs['Vector'])
    nz.inputs['Scale'].default_value = 0.004
    nz.inputs['Detail'].default_value = 3.0
    return ramp(g, nz.outputs['Fac'], [(0.35, (0.38, 0.44, 0.30)), (0.55, (0.45, 0.50, 0.33)), (0.68, (0.52, 0.45, 0.33))])

def wood_base(c):
    def b(g, tc):
        co = scaled_coords(g, tc, (1, 1, 1))
        wv = g.node('ShaderNodeTexWave', wave_type='RINGS')
        g.link(co, wv.inputs['Vector'])
        wv.inputs['Scale'].default_value = 0.05
        wv.inputs['Distortion'].default_value = 6.0
        return g.mix('MULTIPLY', g.maprange(wv.outputs['Fac'], 0.2, 0.9, 0.0, 0.35), g.rgb(V.srgb(c)), g.rgb(V.srgb((0.6, 0.5, 0.45))))
    return b

def house():
    coll = V.collection('SM_Brannoc_House_A')
    HK = dict(var_scale=0.004, stroke_scale=0.02, ao_dist=45.0, stroke=0.25)
    M = {
        'stone': V.paint_mat('M_Brannoc_Stone', (0.5, 0.5, 0.5), base=stone_base(
            [(0.0, (0.40, 0.45, 0.41)), (0.35, (0.47, 0.52, 0.46)), (0.7, (0.53, 0.55, 0.49)), (1.0, (0.44, 0.47, 0.47))],
            (0.36, 0.38, 0.34)), cavity=0.5, **HK),
        'plinth': V.paint_mat('M_Brannoc_StonePlinth', (0.5, 0.5, 0.5), base=stone_base(
            [(0.0, (0.33, 0.37, 0.34)), (1.0, (0.40, 0.43, 0.39))], (0.22, 0.23, 0.21), scale=(0.009, 0.009, 0.014)), **HK),
        'quoin': V.paint_mat('M_Brannoc_Quoin', (0.55, 0.57, 0.51), **HK),
        'timber': V.paint_mat('M_Brannoc_Timber', (0.5, 0.5, 0.5), base=wood_base((0.40, 0.28, 0.18)), **HK),
        'plaster': V.paint_mat('M_Brannoc_Plaster', (0.78, 0.73, 0.61), **HK),
        'thatch': V.paint_mat('M_Brannoc_Thatch', (0.5, 0.5, 0.5), base=thatch_base, hi=0.45, rim=0.3, **HK),
        'thatch_d': V.paint_mat('M_Brannoc_ThatchRidge', (0.48, 0.42, 0.30), stroke=0.35, var=0.3, var_scale=0.02, stroke_scale=0.05, ao_dist=45.0),
        'grass': V.paint_mat('M_Brannoc_Ground', (0.5, 0.5, 0.5), base=grass_base, grad=0.0, rim=0.0, **HK),
        'iron': V.paint_mat('M_Iron_Brannoc', (0.30, 0.31, 0.30), metal=True, **HK),
        'dark': V.flat_mat('M_Brannoc_Interior', (0.10, 0.08, 0.07)),
        'ember': V.paint_mat('M_Brannoc_Ember', (0.90, 0.48, 0.20), hi=0.0, rim=0.0, cavity=0.0),
    }
    OL = 1.6
    W, D, H, Z0 = 760.0, 520.0, 250.0, 40.0
    pitch = math.radians(50)
    rise = (D / 2) * math.tan(pitch)
    zt = Z0 + H
    def fin(o, ol=OL, sub=0):
        V.finish(o, sub, ol)
        return o
    # ground mound
    def mound(p, u):
        n = math.sin(u.x * 5.1) * 0.05 + math.cos(u.y * 4.3) * 0.05
        return Vector((p.x * (1 + n), p.y * (1 + n), p.z))
    fin(V.ellipsoid('Ground', (30, 30, -36), (640, 500, 40), mat=M['grass'], coll=coll, u=40, v=12, deform=mound), OL, 1)
    fin(V.box('Plinth', (0, 0, Z0 / 2 + 2), (W + 34, D + 34, Z0 + 4), mat=M['plinth'], coll=coll, bevel=6))
    walls = fin(V.box('Walls', (0, 0, Z0 + H / 2), (W, D, H), mat=M['stone'], coll=coll, bevel=4))
    # corner quoins
    for sx in (-1, 1):
        for sy in (-1, 1):
            for i in range(6):
                z = Z0 + 22 + i * 40
                lx, ly = (52, 30) if i % 2 == 0 else (30, 52)
                fin(V.box('Quoin', (sx * (W / 2 - lx / 2 + 3), sy * (D / 2 - ly / 2 + 3), z), (lx, ly, 34),
                          rot=(0, 0, 0), mat=M['quoin'], coll=coll, bevel=4), 1.2)
    # gables with half-timbering
    for sx in (-1, 1):
        x = sx * (W / 2 - 4)
        import bmesh
        bm = bmesh.new()
        vs = [bm.verts.new((x + sx * 6 * k, y, z)) for k in (0, 1) for (y, z) in ((-D / 2, zt), (D / 2, zt), (0, zt + rise))]
        bm.faces.new(vs[0:3]); bm.faces.new(vs[3:6][::-1])
        for a, b_ in ((0, 1), (1, 2), (2, 0)):
            bm.faces.new((vs[a], vs[b_], vs[b_ + 3], vs[a + 3]))
        fin(V.bm_to_obj('Gable', bm, M['plaster'], coll, smooth=False))
        xs = x + sx * 9
        beams = [((0, zt + 6), (D, 14)), ((0, zt + rise * 0.48), (D * 0.52, 12))]
        for (y, z), (ln, th) in beams:
            fin(V.box('GableBeam', (xs, y, z), (8, ln, th), mat=M['timber'], coll=coll, bevel=2), 1.0)
        fin(V.box('GablePost', (xs, 0, zt + rise / 2), (8, 14, rise), mat=M['timber'], coll=coll, bevel=2), 1.0)
        for sy in (-1, 1):
            ang = math.degrees(math.atan2(rise * 0.48, D * 0.26))
            fin(V.box('GableBrace', (xs, sy * D * 0.2, zt + rise * 0.22), (7, 12, rise * 0.62), rot=(sy * (90 - ang) * 0.75, 0, 0),
                      mat=M['timber'], coll=coll, bevel=2), 1.0)
            fin(V.box('GableRafter', (xs, sy * D / 4, zt + rise / 2), (9, 14, math.hypot(D / 2, rise) + 10),
                      rot=(sy * math.degrees(math.atan2(D / 2, rise)), 0, 0), mat=M['timber'], coll=coll, bevel=2), 1.0)
    # thatch roof: two thick rounded slabs + ridge roll
    over = 75.0
    L = (D / 2 + over) / math.cos(pitch)
    T = 46.0
    for sy in (-1, 1):
        cy = sy * ((D / 2 + over) / 2 - over * 0.0) - sy * over / 2 + sy * T * 0.5 * math.sin(pitch)
        cz = zt + rise / 2 - over / 2 * math.tan(pitch) + T * 0.5 * math.cos(pitch)
        o = V.box('Thatch', (0, sy * (D / 4) + sy * 0.0, 0), (W + 140, L, T), rot=(-sy * math.degrees(pitch), 0, 0), mat=M['thatch'], coll=coll)
        # position: slab's upper edge meets the ridge
        top_edge = Vector((0, 0, zt + rise + T * 0.35))
        ctr = top_edge + Vector((0, sy * math.cos(pitch), -math.sin(pitch))) * (L / 2 - 8)
        for v in o.data.vertices:
            v.co = v.co - Vector((0, sy * (D / 4), 0)) + ctr
        bv = o.modifiers.new('Round', 'BEVEL')
        bv.width = 20
        bv.segments = 4
        bv.limit_method = 'NONE'
        for p in o.data.polygons:
            p.use_smooth = True
        fin(o, OL)
    ridge = V.cylinder('Ridge', (-(W + 150) / 2, 0, zt + rise + 22), ((W + 150) / 2, 0, zt + rise + 22), 34, mat=M['thatch_d'], coll=coll, segs=16)
    fin(ridge, OL)
    for i in range(9):
        x = -(W + 120) / 2 + i * (W + 120) / 8
        fin(V.cylinder('RidgeBind', (x - 5, 0, zt + rise + 22), (x + 5, 0, zt + rise + 22), 36, mat=M['timber'], coll=coll, segs=16), 1.0)
    # chimney on the camera-side gable
    cx = -(W / 2 - 50)
    fin(V.box('Chimney', (cx, 70, Z0 + 330), (90, 90, 660), mat=M['stone'], coll=coll, bevel=4))
    fin(V.box('ChimneyCap', (cx, 70, Z0 + 665), (110, 110, 16), mat=M['quoin'], coll=coll, bevel=3))
    fin(V.box('ChimneyMouth', (cx, 70, Z0 + 670), (60, 60, 10), mat=M['dark'], coll=coll), 0)
    # door with timber frame and iron straps (front wall, -Y)
    fy = -D / 2
    dx = -150
    fin(V.box('DoorRecess', (dx, fy + 2, Z0 + 100), (110, 10, 200), mat=M['dark'], coll=coll), 0)
    fin(V.box('Door', (dx + 6, fy - 2, Z0 + 98), (100, 8, 194), rot=(0, 0, -8), mat=M['timber'], coll=coll, bevel=2), 1.2)
    for z in (Z0 + 40, Z0 + 150):
        fin(V.box('DoorStrap', (dx + 6, fy - 7.5, z), (96, 2, 9), rot=(0, 0, -8), mat=M['iron'], coll=coll, bevel=1), 0.8)
    fin(V.box('Lintel', (dx, fy - 8, Z0 + 212), (170, 26, 28), mat=M['timber'], coll=coll, bevel=3))
    for sx in (-1, 1):
        fin(V.box('DoorPost', (dx + sx * 64, fy - 6, Z0 + 100), (18, 20, 200), mat=M['timber'], coll=coll, bevel=3))
    fin(V.box('Step', (dx, fy - 40, 10), (150, 70, 22), mat=M['quoin'], coll=coll, bevel=4))
    # windows with open shutters (warm forge glow inside the right one)
    for wx, glow in ((120, True), (290, False)):
        fin(V.box('Window', (wx, fy + 2, Z0 + 165), (62, 10, 58), mat=M['ember'] if glow else M['dark'], coll=coll), 0)
        fin(V.box('WinLintel', (wx, fy - 7, Z0 + 202), (96, 22, 18), mat=M['timber'], coll=coll, bevel=2), 1.2)
        fin(V.box('WinSill', (wx, fy - 8, Z0 + 132), (86, 24, 10), mat=M['quoin'], coll=coll, bevel=2), 1.2)
        for sx in (-1, 1):
            fin(V.box('Shutter', (wx + sx * 50, fy - 18, Z0 + 165), (6, 30, 58), rot=(0, 0, sx * 30), mat=M['timber'], coll=coll, bevel=1.5), 1.0)
    # props: woodpile, barrel
    for i in range(3):
        for j in range(5 - i):
            x0 = 210 + j * 26 + i * 13
            fin(V.cylinder('Log', (x0 + 60, fy - 30, 14 + i * 24), (x0 + 60, fy - 110, 14 + i * 24), 12, mat=M['timber'], coll=coll, segs=10), 1.0)
    fin(V.loft('Barrel', [((-300, fy - 55, 2), 30, 30), ((-300, fy - 55, 45), 36, 36), ((-300, fy - 55, 88), 30, 30)], segs=16,
               mat=M['timber'], coll=coll), OL, 1)
    for z in (14, 76):
        fin(V.loft('BarrelHoop', [((-300, fy - 55, z - 3), 33.5 + (0 if z < 40 else 0), 33.5), ((-300, fy - 55, z + 3), 33.5, 33.5)], segs=16,
                   mat=M['iron'], coll=coll, caps=False), 1.0, 1)
    V.setup_render(1800, 1350)
    k = V.key_light(yaw=-5, pitch=42)
    k.data.use_shadow = True
    k.data.angle = math.radians(2)
    f = V.key_light(yaw=-150, pitch=20, strength=0.5, color=(0.7, 0.78, 1.0), name='Fill')
    f.data.use_shadow = False
    V.camera((-40, 0, 280), yaw=-38, pitch=12, frame_h=930, lens=120)
    V.render(OUT + r"\House_34.png")
    bpy.data.objects['Ground'].hide_render = True
    V.render_silhouette(OUT + r"\House_sil.png")
    bpy.data.objects['Ground'].hide_render = False
    bpy.ops.wm.save_as_mainfile(filepath=V.ART + r"\Props\SM_Brannoc_House_A.blend")

def gladius():
    coll = V.collection('SM_Gladius_Father')
    parts = P.build_gladius(coll, outline=0.16)
    R = Matrix.Rotation(math.radians(-14), 4, 'Z') @ Matrix.Rotation(math.radians(-58), 4, 'Y')
    for o in parts:
        o.matrix_world = R
    V.setup_render(1800, 800)
    k = V.key_light(yaw=-5, pitch=42)
    k.data.use_shadow = False
    f = V.key_light(yaw=-150, pitch=20, strength=0.5, color=(0.7, 0.78, 1.0), name='Fill')
    f.data.use_shadow = False
    c = (R @ Vector((0, 0, 28)))
    V.camera(c, yaw=-35, pitch=8, frame_h=44, lens=200)
    V.render(OUT + r"\Gladius_34.png")
    V.render_silhouette(OUT + r"\Gladius_sil.png")
    bpy.ops.wm.save_as_mainfile(filepath=V.ART + r"\Props\SM_Gladius_Father.blend")

house() if WHAT == 'house' else gladius()
print('DONE', WHAT)
