"""Prop builders shared by characters and the style sheet: the father's gladius,
the legionary scutum and pilum. Local frames: gladius grip centre at origin,
blade +Z, flats facing +/-Y."""
import bpy, bmesh, math
from mathutils import Vector, Matrix
import vr_common as V

def blade_base(g, tc):
    """Painted wear: honed cutting edges lighter than the flats."""
    sep = g.node('ShaderNodeSeparateXYZ')
    g.link(tc.outputs['Object'], sep.inputs[0])
    ay = g.math('ABSOLUTE', sep.outputs['Y'])
    f = g.maprange(ay, 0.22, 0.06)
    return g.mix('MIX', g.math('MULTIPLY', f, 0.85), g.rgb(V.srgb((0.62, 0.64, 0.63))), g.rgb(V.srgb((0.93, 0.92, 0.86))))

def gladius_mats():
    return {
        'blade': V.paint_mat('M_Gladius_Blade', (0.70, 0.71, 0.70), base=blade_base, metal=True, var=0.25,
                             var_scale=0.15, cavity=0.3, ao_dist=1.5, hi=0.5, shadow=(0.55, 0.58, 0.72)),
        'wood': V.paint_mat('M_Gladius_Walnut', (0.40, 0.25, 0.15), var=0.3, var_scale=0.3, ao_dist=1.5, hi=0.45),
        'bone': V.paint_mat('M_Gladius_BoneGrip', (0.82, 0.74, 0.58), var=0.3, var_scale=0.4, ao_dist=1.0, hi=0.4),
        'bronze': V.paint_mat('M_Gladius_Bronze', (0.62, 0.48, 0.30), metal=True, ao_dist=1.0),
        'mark': V.flat_mat('M_Gladius_ForgeMark', (0.16, 0.13, 0.12)),
    }

def build_gladius(coll, mats=None, prefix='SM_Gladius_Father', outline=0.18):
    mats = mats or gladius_mats()
    parts = []
    # blade: diamond section lofted through stations (z, half width)
    st = [(7.6, 2.95), (11, 2.85), (22, 2.6), (32, 2.55), (44, 2.9), (54, 2.5), (61, 1.3), (65.5, 0.0)]
    bm = bmesh.new()
    loops = []
    for z, w in st[:-1]:
        t = 0.62 * (0.5 + 0.5 * w / 2.95)
        loops.append([bm.verts.new((w, 0, z)), bm.verts.new((0, -t, z)),
                      bm.verts.new((-w, 0, z)), bm.verts.new((0, t, z))])
    tip = bm.verts.new((0, 0, st[-1][0]))
    for a, b in zip(loops[:-1], loops[1:]):
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    for k in range(4):
        bm.faces.new((loops[-1][k], loops[-1][(k + 1) % 4], tip))
    bm.faces.new(list(reversed(loops[0])))
    blade = V.bm_to_obj(prefix + '_Blade', bm, mats['blade'], coll, smooth=False)
    V.add_outline(blade, outline)
    parts.append(blade)
    # guard (rounded wooden hilt block) + bronze collar
    g = V.ellipsoid(prefix + '_Guard', (0, 0, 5.6), (4.9, 3.1, 2.0), mat=mats['wood'], coll=coll)
    V.finish(g, 1, outline)
    parts.append(g)
    c = V.loft(prefix + '_Collar', [((0, 0, 7.0), 3.4, 1.4), ((0, 0, 7.9), 3.3, 1.2)], segs=16, mat=mats['bronze'], coll=coll)
    V.finish(c, 0, outline * 0.6)
    parts.append(c)
    # grip with finger ridges
    rings = []
    for i in range(9):
        z = -4.6 + i * 1.15
        r = 1.75 if i % 2 == 0 else 1.5
        rings.append(((0, 0, z), r, r * 0.92))
    gr = V.loft(prefix + '_Grip', rings, segs=12, mat=mats['bone'], coll=coll)
    V.finish(gr, 1, outline)
    parts.append(gr)
    # pommel: big bulb + collar
    p = V.ellipsoid(prefix + '_Pommel', (0, 0, -7.9), (3.3, 3.0, 2.7), mat=mats['wood'], coll=coll)
    V.finish(p, 1, outline)
    parts.append(p)
    pc = V.ellipsoid(prefix + '_PommelCap', (0, 0, -10.4), (1.3, 1.3, 0.8), mat=mats['bronze'], coll=coll)
    V.finish(pc, 0, outline * 0.6)
    parts.append(pc)
    # the father's forge mark, stamped on both flats near the hilt
    for sgn in (-1, 1):
        m = V.ellipsoid(prefix + '_ForgeMark', (0, sgn * 0.56, 12.6), (1.1, 0.06, 1.1), mat=mats['mark'], coll=coll, u=12, v=6)
        parts.append(m)
        bar = V.box(prefix + '_ForgeMarkBar', (0, sgn * 0.6, 14.6), (0.35, 0.05, 1.6), mat=mats['mark'], coll=coll)
        parts.append(bar)
    return parts

def join(parts, name):
    """Join parts into one object (keeps modifiers of the active one only, so
    only use for static meshes without per-part modifiers)."""
    ctx = bpy.context
    for o in ctx.view_layer.objects:
        o.select_set(False)
    for o in parts:
        o.select_set(True)
    ctx.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    parts[0].name = name
    return parts[0]

def build_scutum(coll, mats, outline=0.3):
    """Curved shield; local: centre at origin, front faces -Y, up +Z."""
    W, H, R = 68.0, 106.0, 48.0
    arc = W / R
    bm = bmesh.new()
    cols, rows = 14, 9
    grid = []
    for j in range(rows):
        z = (j / (rows - 1) - 0.5) * H
        row = []
        for i in range(cols):
            a = (i / (cols - 1) - 0.5) * arc
            row.append(bm.verts.new((R * math.sin(a), -R * (math.cos(a) - 1) - 0.0, z)))
        grid.append(row)
    for j in range(rows - 1):
        for i in range(cols - 1):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    board = V.bm_to_obj('SM_Scutum_Board', bm, mats['shield'], coll, smooth=True)
    for p in board.data.polygons:
        p.use_smooth = True
    board.data.materials.append(mats['bronze'])
    sd = board.modifiers.new('Thick', 'SOLIDIFY')
    sd.thickness = 2.2
    sd.offset = 0.0
    sd.material_offset_rim = 1
    V.add_outline(board, outline)
    parts = [board]
    boss = V.ellipsoid('SM_Scutum_Boss', (0, -1.0, 0), (8.5, 4.2, 8.5), mat=mats['bronze'], coll=coll)
    V.finish(boss, 1, outline)
    parts.append(boss)
    # painted emblem: ring + four rays (pale ochre, never saturated gold)
    ring = []
    for k in range(20):
        a = 2 * math.pi * k / 20
        ring.append(((14 * math.cos(a), 0.0, 14 * math.sin(a) * 1.2), 1.1, 0.5))
    em = V.loft('SM_Scutum_EmblemRing', ring, segs=6, mat=mats['emblem'], coll=coll, closed=True)
    parts.append(em)
    for ang in (35, 145, 215, 325):
        a = math.radians(ang)
        cx, cz = 26 * math.cos(a), 34 * math.sin(a)
        ray = V.ellipsoid('SM_Scutum_EmblemRay', (cx, 0.0, cz), (2.2, 0.5, 13),
                          rot=(0, -math.degrees(math.atan2(cz, cx)) + 90, 0), mat=mats['emblem'], coll=coll, u=10, v=6)
        parts.append(ray)
    for zz in (-46, 46):
        band = V.loft('SM_Scutum_Band', [((R * math.sin(a * arc), -R * (math.cos(a * arc) - 1) - 1.4, zz), 1.0, 0.4)
                                         for a in [i / 12 - 0.5 for i in range(13)]], segs=6, mat=mats['emblem'], coll=coll, cap_ext=0)
        parts.append(band)
    # board is convex toward -Y (front); wrap emblem parts onto the curve
    for o in parts[2:]:
        if o.name.startswith('SM_Scutum_Band'):
            continue
        for v in o.data.vertices:
            x = v.co.x
            v.co.y += (R - math.sqrt(max(R * R - x * x, 0))) - 1.3
    for o in parts[1:]:
        V.add_outline(o, outline * 0.5) if not o.name.startswith('SM_Scutum_Boss') else None
    return parts

def build_pilum(coll, mats, outline=0.2):
    """Pilum along +Z, butt at z=0, grip area around z=92."""
    parts = []
    s = V.cylinder('SM_Pilum_Shaft', (0, 0, 2), (0, 0, 140), 1.45, 1.35, mat=mats['wood'], coll=coll, segs=8)
    V.finish(s, 0, outline)
    parts.append(s)
    b = V.ellipsoid('SM_Pilum_Weight', (0, 0, 138), (2.6, 2.6, 4.2), mat=mats['bronze'], coll=coll, u=10, v=8)
    V.finish(b, 0, outline)
    parts.append(b)
    sh = V.cylinder('SM_Pilum_Shank', (0, 0, 141), (0, 0, 196), 0.75, 0.6, mat=mats['iron'], coll=coll, segs=6)
    V.finish(sh, 0, outline)
    parts.append(sh)
    tip = V.loft('SM_Pilum_Tip', [((0, 0, 195), 0.9, 0.9), ((0, 0, 198.5), 1.5, 1.5), ((0, 0, 205), 0.05, 0.05)], segs=4,
                 mat=mats['iron'], coll=coll, cap_ext=0)
    for p in tip.data.polygons:
        p.use_smooth = False
    V.finish(tip, 0, outline)
    parts.append(tip)
    butt = V.loft('SM_Pilum_Butt', [((0, 0, 7), 1.6, 1.6), ((0, 0, 0), 0.6, 0.6)], segs=6, mat=mats['iron'], coll=coll, cap_ext=0)
    V.finish(butt, 0, outline)
    parts.append(butt)
    return parts
