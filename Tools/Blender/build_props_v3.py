"""Style sheet v3 props (lighter lit-panel look) in the M_Varrum_Ink look: a Brannoc stone house at dusk
(ember accent: lit windows, door crack, chimney glow, inked smoke) and the
father's gladius (nicked, grimy, ember forge mark).
Usage: run_blender.ps1 build_props_v2.py house|gladius"""
import bpy, sys, os, math
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vr_common as V
import vr_ink as I
import vr_props as P
I.install()

WHAT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'house'
OUT = V.ART + r"\StyleSheet\Renders_v3"
os.makedirs(OUT, exist_ok=True)
os.makedirs(V.ART + r"\Props", exist_ok=True)
EMBER = (0.95, 0.42, 0.08)

# reuse the v1 procedural bases (stone, thatch, wood) without running v1
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_props.py'), encoding='utf-8-sig').read()
exec(_src[_src.index('def ramp'):_src.index('def house')])

V.reset_scene()

def sun_to_light(yaw, pitch):
    from mathutils import Euler
    e = Euler((math.radians(90 - pitch), 0, math.radians(yaw)), 'XYZ')
    return -(e.to_matrix() @ Vector((0, 0, -1)))

def ink(name, c, **k):
    k.setdefault('accent', EMBER)
    if not k.get('glow'):
        k.setdefault('core', 0.07)
        k.setdefault('t1', 0.22)
        k.setdefault('t2', 0.52)
    return I.ink_mat(name, c, **k)

def key(yaw, pitch):
    I.KEY_TO_LIGHT = sun_to_light(yaw, pitch).normalized()
    return yaw, pitch

def thatch_ink(g, tc):
    """Weathered straw drawn as ink strokes: grey-brown base, dark straw lines."""
    co = scaled_coords(g, tc, (1, 1, 1))
    wv = g.node('ShaderNodeTexWave', wave_type='BANDS', bands_direction='X')
    g.link(co, wv.inputs['Vector'])
    wv.inputs['Scale'].default_value = 0.03
    wv.inputs['Distortion'].default_value = 9.0
    wv.inputs['Detail'].default_value = 3.0
    nz = g.node('ShaderNodeTexNoise')
    g.link(co, nz.inputs['Vector'])
    nz.inputs['Scale'].default_value = 0.006
    base = g.mix('MIX', g.maprange(nz.outputs['Fac'], 0.4, 0.65), g.rgb(V.srgb((0.40, 0.36, 0.29))), g.rgb(V.srgb((0.30, 0.28, 0.24))))
    lines = g.maprange(wv.outputs['Fac'], 0.78, 0.86)
    return g.mix('MIX', g.math('MULTIPLY', lines, 0.85), base, g.rgb(V.srgb((0.07, 0.06, 0.06))))

def house():
    KY, KP = key(40, 28)
    I.RIM_DIR = Vector((-0.8, 0.45, 0.4)).normalized()
    coll = V.collection('SM_Brannoc_House_A')
    gs = 0.012
    M = {
        'stone': ink('M_Ink_Brannoc_Stone', (0.5, 0.5, 0.5), base=stone_base(
            [(0.0, (0.36, 0.37, 0.36)), (0.35, (0.44, 0.44, 0.42)), (0.7, (0.50, 0.49, 0.46)), (1.0, (0.40, 0.40, 0.40))],
            (0.16, 0.15, 0.15)), grime=0.6, grime_scale=gs),
        'plinth': ink('M_Ink_Brannoc_Plinth', (0.5, 0.5, 0.5), base=stone_base(
            [(0.0, (0.28, 0.28, 0.27)), (1.0, (0.34, 0.33, 0.31))], (0.12, 0.11, 0.11), scale=(0.009, 0.009, 0.014)),
            grime=0.6, grime_scale=gs),
        'quoin': ink('M_Ink_Brannoc_Quoin', (0.50, 0.49, 0.45), grime=0.6, grime_scale=gs),
        'timber': ink('M_Ink_Brannoc_Timber', (0.5, 0.5, 0.5), base=wood_base((0.30, 0.22, 0.16)), grime=0.5, grime_scale=gs * 3),
        'plaster': ink('M_Ink_Brannoc_Plaster', (0.62, 0.58, 0.50), grime=0.8, grime_scale=gs),
        'thatch': ink('M_Ink_Brannoc_Thatch', (0.5, 0.5, 0.5), base=thatch_ink, grime=0.5, grime_scale=gs),
        'thatch_d': ink('M_Ink_Brannoc_Ridge', (0.36, 0.32, 0.25), grime=0.5, grime_scale=gs),
        'grass': ink('M_Ink_Brannoc_Ground', (0.30, 0.30, 0.25), grime=0.7, grime_scale=gs, rim=0.0),
        'iron': ink('M_Ink_Brannoc_Iron', (0.30, 0.30, 0.30), metal=True, grime=0.5, grime_scale=gs * 3),
        'dark': V.flat_mat('M_Ink_Brannoc_Interior', I.INK),
        'ember': ink('M_Ink_Ember', EMBER, glow=True),
        'ember_hot': ink('M_Ink_EmberHot', (1.0, 0.72, 0.30), glow=True),
        'smoke': ink('M_Ink_Smoke', (0.30, 0.29, 0.30), grime=0.3, grime_scale=gs, rim=1.0, mid=(0.75, 0.72, 0.74)),
    }
    OL = 2.2
    W, D, H, Z0 = 760.0, 520.0, 250.0, 40.0
    pitch = math.radians(50)
    rise = (D / 2) * math.tan(pitch)
    zt = Z0 + H
    def fin(o, ol=OL, sub=0):
        V.finish(o, sub, ol)
        return o
    def mound(p, u):
        n = math.sin(u.x * 5.1) * 0.05 + math.cos(u.y * 4.3) * 0.05
        return Vector((p.x * (1 + n), p.y * (1 + n), p.z))
    fin(V.ellipsoid('Ground', (30, 30, -36), (640, 500, 40), mat=M['grass'], coll=coll, u=40, v=12, deform=mound), OL, 1)
    fin(V.box('Plinth', (0, 0, Z0 / 2 + 2), (W + 34, D + 34, Z0 + 4), mat=M['plinth'], coll=coll, bevel=6))
    fin(V.box('Walls', (0, 0, Z0 + H / 2), (W, D, H), mat=M['stone'], coll=coll, bevel=4))
    for sx in (-1, 1):
        for sy in (-1, 1):
            for i in range(6):
                z = Z0 + 22 + i * 40
                lx, ly = (52, 30) if i % 2 == 0 else (30, 52)
                fin(V.box('Quoin', (sx * (W / 2 - lx / 2 + 3), sy * (D / 2 - ly / 2 + 3), z), (lx, ly, 34),
                          mat=M['quoin'], coll=coll, bevel=4), 1.4)
    import bmesh
    for sx in (-1, 1):
        x = sx * (W / 2 - 4)
        bm = bmesh.new()
        vs = [bm.verts.new((x + sx * 6 * k, y, z)) for k in (0, 1) for (y, z) in ((-D / 2, zt), (D / 2, zt), (0, zt + rise))]
        bm.faces.new(vs[0:3]); bm.faces.new(vs[3:6][::-1])
        for a, b_ in ((0, 1), (1, 2), (2, 0)):
            bm.faces.new((vs[a], vs[b_], vs[b_ + 3], vs[a + 3]))
        fin(V.bm_to_obj('Gable', bm, M['plaster'], coll, smooth=False))
        xs = x + sx * 9
        for (y, z), (ln, th) in (((0, zt + 6), (D, 14)), ((0, zt + rise * 0.48), (D * 0.52, 12))):
            fin(V.box('GableBeam', (xs, y, z), (8, ln, th), mat=M['timber'], coll=coll, bevel=2), 1.2)
        fin(V.box('GablePost', (xs, 0, zt + rise / 2), (8, 14, rise), mat=M['timber'], coll=coll, bevel=2), 1.2)
        for sy in (-1, 1):
            ang = math.degrees(math.atan2(rise * 0.48, D * 0.26))
            fin(V.box('GableBrace', (xs, sy * D * 0.2, zt + rise * 0.22), (7, 12, rise * 0.62), rot=(sy * (90 - ang) * 0.75, 0, 0),
                      mat=M['timber'], coll=coll, bevel=2), 1.2)
            fin(V.box('GableRafter', (xs, sy * D / 4, zt + rise / 2), (9, 14, math.hypot(D / 2, rise) + 10),
                      rot=(sy * math.degrees(math.atan2(D / 2, rise)), 0, 0), mat=M['timber'], coll=coll, bevel=2), 1.2)
    over = 75.0
    L = (D / 2 + over) / math.cos(pitch)
    T = 46.0
    for sy in (-1, 1):
        o = V.box('Thatch', (0, 0, 0), (W + 140, L, T), rot=(-sy * math.degrees(pitch), 0, 0), mat=M['thatch'], coll=coll)
        top_edge = Vector((0, 0, zt + rise + T * 0.35))
        ctr = top_edge + Vector((0, sy * math.cos(pitch), -math.sin(pitch))) * (L / 2 - 8)
        for v in o.data.vertices:
            # ragged, sagging eaves
            sag = 6 * math.sin(v.co.x * 0.02) + 4 * math.sin(v.co.x * 0.07 + 1.0)
            v.co = v.co + ctr + Vector((0, 0, sag if abs(v.co.y) > L * 0.4 else 0))
        bv = o.modifiers.new('Round', 'BEVEL')
        bv.width = 20
        bv.segments = 4
        bv.limit_method = 'NONE'
        for p in o.data.polygons:
            p.use_smooth = True
        fin(o, OL)
    fin(V.cylinder('Ridge', (-(W + 150) / 2, 0, zt + rise + 22), ((W + 150) / 2, 0, zt + rise + 22), 34, mat=M['thatch_d'], coll=coll, segs=16), OL)
    for i in range(9):
        x = -(W + 120) / 2 + i * (W + 120) / 8
        fin(V.cylinder('RidgeBind', (x - 5, 0, zt + rise + 22), (x + 5, 0, zt + rise + 22), 36, mat=M['timber'], coll=coll, segs=16), 1.2)
    # chimney with forge glow at the mouth and inked smoke
    cx = -(W / 2 - 50)
    fin(V.box('Chimney', (cx, 70, Z0 + 330), (90, 90, 660), mat=M['stone'], coll=coll, bevel=4))
    fin(V.box('ChimneyCap', (cx, 70, Z0 + 665), (110, 110, 16), mat=M['quoin'], coll=coll, bevel=3))
    fin(V.box('ChimneyMouth', (cx, 70, Z0 + 671), (62, 62, 10), mat=M['ember_hot'], coll=coll), 0)
    smoke = [((0, 0, 40), 38), ((-6, 6, 100), 50), ((22, 14, 165), 62), ((-4, 20, 235), 70), ((40, 30, 300), 82), ((95, 40, 370), 92), ((60, 50, 440), 100), ((150, 60, 470), 96)]
    for i, (off, r) in enumerate(smoke):
        def lumpy(p, u, i=i):
            n = 1 + 0.12 * math.sin(u.x * 7 + i) + 0.1 * math.cos(u.z * 6 + 2 * i) + 0.08 * math.sin(u.y * 9)
            return p * n
        fin(V.ellipsoid('Smoke_%d' % i, Vector((cx, 70, Z0 + 680)) + Vector(off), (r, r * 0.85, r * 0.7), mat=M['smoke'],
                        coll=coll, u=20, v=12, deform=lumpy), OL * 0.8, 1)
    # door ajar: ember light spilling through the crack
    fy = -D / 2
    dx = -150
    fin(V.box('DoorRecess', (dx, fy + 2, Z0 + 100), (110, 10, 200), mat=M['dark'], coll=coll), 0)
    fin(V.box('DoorCrack', (dx + 50, fy - 1, Z0 + 100), (9, 6, 192), mat=M['ember'], coll=coll), 0)
    fin(V.box('Door', (dx - 2, fy - 2, Z0 + 98), (96, 8, 194), rot=(0, 0, -8), mat=M['timber'], coll=coll, bevel=2), 1.4)
    for z in (Z0 + 40, Z0 + 150):
        fin(V.box('DoorStrap', (dx - 2, fy - 7.5, z), (92, 2, 9), rot=(0, 0, -8), mat=M['iron'], coll=coll, bevel=1), 1.0)
    fin(V.box('Lintel', (dx, fy - 8, Z0 + 212), (170, 26, 28), rot=(0, 3, 0), mat=M['timber'], coll=coll, bevel=3))
    for sx in (-1, 1):
        fin(V.box('DoorPost', (dx + sx * 64, fy - 6, Z0 + 100), (18, 20, 200), mat=M['timber'], coll=coll, bevel=3))
    fin(V.box('Step', (dx, fy - 40, 10), (150, 70, 22), rot=(0, 0, 4), mat=M['quoin'], coll=coll, bevel=4))
    fin(V.box('DoorSpill', (dx + 70, fy - 70, 22), (16, 90, 1.5), rot=(0, 0, -14), mat=M['ember'], coll=coll), 0)
    for wx in (120, 290):
        fin(V.box('Window', (wx, fy + 2, Z0 + 165), (62, 10, 58), mat=M['ember'], coll=coll), 0)
        fin(V.box('WinBar', (wx, fy - 2, Z0 + 165), (5, 6, 58), mat=M['dark'], coll=coll), 0)
        fin(V.box('WinLintel', (wx, fy - 7, Z0 + 202), (96, 22, 18), rot=(0, -3, 0), mat=M['timber'], coll=coll, bevel=2), 1.4)
        fin(V.box('WinSill', (wx, fy - 8, Z0 + 132), (86, 24, 10), mat=M['quoin'], coll=coll, bevel=2), 1.4)
        for sx in (-1, 1):
            fin(V.box('Shutter', (wx + sx * 50, fy - 18, Z0 + 165), (6, 30, 58), rot=(0, 0, sx * (30 + 18 * (wx > 200))),
                      mat=M['timber'], coll=coll, bevel=1.5), 1.2)
    for i in range(3):
        for j in range(5 - i):
            x0 = 210 + j * 26 + i * 13
            fin(V.cylinder('Log', (x0 + 60, fy - 30, 14 + i * 24), (x0 + 60, fy - 110, 14 + i * 24), 12, mat=M['timber'], coll=coll, segs=10), 1.2)
    fin(V.loft('Barrel', [((-300, fy - 55, 2), 30, 30), ((-300, fy - 55, 45), 36, 36), ((-300, fy - 55, 88), 30, 30)], segs=16,
               mat=M['timber'], coll=coll), OL, 1)
    for z in (14, 76):
        fin(V.loft('BarrelHoop', [((-300, fy - 55, z - 3), 33.5, 33.5), ((-300, fy - 55, z + 3), 33.5, 33.5)], segs=16,
                   mat=M['iron'], coll=coll, caps=False), 1.0, 1)
    RW, RH = 1800, 1350
    V.setup_render(RW, RH, samples=32)
    bpy.context.scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
    k = V.key_light(yaw=KY, pitch=KP, strength=3.4, color=(0.92, 0.93, 1.0))
    k.data.use_shadow = True
    k.data.angle = math.radians(1)
    I.set_hatch(RW / RH, RH / 12.0)
    I.set_rim(I.RIM_DIR)
    V.camera((-40, 0, 470), yaw=-38, pitch=12, frame_h=1330, lens=120)
    V.render(OUT + r"\House_34.png")
    bpy.data.objects['Ground'].hide_render = True
    V.render_silhouette(OUT + r"\House_sil.png")
    bpy.data.objects['Ground'].hide_render = False
    bpy.ops.wm.save_as_mainfile(filepath=V.ART + r"\Props\SM_Brannoc_House_A_v3.blend")

def gladius():
    KY, KP = key(30, 35)
    I.RIM_DIR = Vector((-0.7, 0.4, 0.6)).normalized()
    coll = V.collection('SM_Gladius_Father')
    mats = {
        'blade': ink('M_Ink_Gladius_Blade', (0.62, 0.64, 0.65), base=P.blade_base, metal=True, grime=0.55, grime_scale=4.0),
        'wood': ink('M_Ink_Gladius_Walnut', (0.28, 0.19, 0.13), grime=0.4, grime_scale=4.0),
        'bone': ink('M_Ink_Gladius_Bone', (0.62, 0.57, 0.48), grime=0.7, grime_scale=4.0),
        'bronze': ink('M_Ink_Gladius_Bronze', (0.42, 0.35, 0.25), metal=True, grime=0.4, grime_scale=4.0),
        'mark': ink('M_Ink_ForgeMark', EMBER, glow=True),
    }
    parts = P.build_gladius(coll, mats, outline=0.22)
    blade = [o for o in parts if o.name.endswith('_Blade')][0]
    # nicks along both edges
    xs = [abs(v.co.x) for v in blade.data.vertices]
    for z0, side in ((22.0, 1), (31.0, -1), (37.5, 1), (16.0, -1)):
        for v in blade.data.vertices:
            if abs(v.co.z - z0) < 0.9 and v.co.x * side > 0.5:
                v.co.x *= 0.82 + 0.1 * abs(v.co.z - z0)
    R = Matrix.Rotation(math.radians(-14), 4, 'Z') @ Matrix.Rotation(math.radians(-58), 4, 'Y')
    for o in parts:
        o.matrix_world = R
    RW, RH = 1800, 800
    V.setup_render(RW, RH, samples=32)
    bpy.context.scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
    k = V.key_light(yaw=KY, pitch=KP, strength=3.4, color=(1.0, 0.96, 0.9))
    k.data.use_shadow = True
    k.data.angle = math.radians(1)
    I.set_hatch(RW / RH, RH / 16.0)
    I.set_rim(I.RIM_DIR)
    V.camera(R @ Vector((0, 0, 28)), yaw=-35, pitch=8, frame_h=44, lens=200)
    V.render(OUT + r"\Gladius_34.png")
    V.render_silhouette(OUT + r"\Gladius_sil.png")
    bpy.ops.wm.save_as_mainfile(filepath=V.ART + r"\Props\SM_Gladius_Father_v3.blend")

house() if WHAT == 'house' else gladius()
print('DONE', WHAT)
