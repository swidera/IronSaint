"""Varrum shared Blender helpers: painted materials, outline, mesh builders,
the SK_Varrum_Base skeleton, distance skinning, control rig and render utils.
All geometry is authored in centimetres (scene unit scale 0.01, 1 BU = 1 cm),
character faces -Y, Z up. Colours are given in sRGB and converted here."""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Quaternion, Euler

ROOT = r"C:\Users\alext\IronSaint"
ART = ROOT + r"\Art"

# ---------------------------------------------------------------- scene
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 0.01
    sc.unit_settings.length_unit = 'CENTIMETERS'
    sc.render.fps = 30
    return sc

def srgb(c):
    def f(x):
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
    out = tuple(f(x) for x in c[:3])
    return out + (1.0,)

def collection(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    return c

# ---------------------------------------------------------------- materials
class NT:
    def __init__(self, mat):
        self.nt = mat.node_tree
        self.n = self.nt.nodes
        self.l = self.nt.links
    def node(self, t, **props):
        nd = self.n.new(t)
        for k, v in props.items():
            setattr(nd, k, v)
        return nd
    def link(self, a, b):
        self.l.new(a, b)
    def math(self, op, a, b=None, clamp=False):
        nd = self.node('ShaderNodeMath', operation=op, use_clamp=clamp)
        self._in(nd.inputs[0], a)
        if b is not None:
            self._in(nd.inputs[1], b)
        return nd.outputs[0]
    def _in(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.link(v, sock)
        else:
            sock.default_value = v
    def maprange(self, v, a, b, c=0.0, d=1.0, smooth=True):
        nd = self.node('ShaderNodeMapRange', clamp=True)
        if smooth:
            nd.interpolation_type = 'SMOOTHSTEP'
        self._in(nd.inputs['Value'], v)
        nd.inputs['From Min'].default_value = a
        nd.inputs['From Max'].default_value = b
        nd.inputs['To Min'].default_value = c
        nd.inputs['To Max'].default_value = d
        return nd.outputs['Result']
    def mix(self, blend, fac, a, b):
        nd = self.node('ShaderNodeMix', data_type='RGBA', blend_type=blend)
        fs = [s for s in nd.inputs if s.name == 'Factor' and s.type == 'VALUE'][0]
        sa = [s for s in nd.inputs if s.name == 'A' and s.type == 'RGBA'][0]
        sb = [s for s in nd.inputs if s.name == 'B' and s.type == 'RGBA'][0]
        self._in(fs, fac)
        self._in(sa, a)
        self._in(sb, b)
        return [s for s in nd.outputs if s.type == 'RGBA'][0]
    def rgb(self, c):
        nd = self.node('ShaderNodeRGB')
        nd.outputs[0].default_value = c
        return nd.outputs[0]

def new_mat(name):
    m = bpy.data.materials.get(name)
    if m:
        bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    m.node_tree.nodes.clear()
    return m

def paint_mat(name, color, shadow=(0.66, 0.60, 0.80), hi=0.35, rim=0.22,
              var=0.18, var_scale=0.035, stroke=0.22, stroke_scale=0.12,
              grad=0.22, cavity=0.5, ao_dist=6.0, metal=False, base=None,
              shadow_th=0.32, hi_th=0.88):
    """Painted-light master material (EEVEE). Lighting goes through
    Shader-to-RGB, is broken up by a brush noise, banded into shadow / lit /
    highlight, tinted cool in shadow, darkened in cavities (AO), lifted by a
    top-biased warm rim, and emitted flat so the colour is exactly what is
    painted. `base` is an optional fn(NT)->colour socket for patterned bases."""
    m = new_mat(name)
    g = NT(m)
    tc = g.node('ShaderNodeTexCoord')
    col = base(g, tc) if base else g.rgb(srgb(color))
    # painted colour variation (low frequency mottling)
    nz = g.node('ShaderNodeTexNoise')
    g.link(tc.outputs['Object'], nz.inputs['Vector'])
    nz.inputs['Scale'].default_value = var_scale
    nz.inputs['Detail'].default_value = 3.0
    col = g.mix('SOFT_LIGHT', var, col, nz.outputs['Fac'])
    # vertical painted gradient (darker toward the feet / base)
    sep = g.node('ShaderNodeSeparateXYZ')
    g.link(tc.outputs['Generated'], sep.inputs[0])
    gz = g.maprange(sep.outputs['Z'], 0.0, 1.0, 1.0 - grad, 1.0 + grad * 0.25, smooth=False)
    col = g.mix('MULTIPLY', 1.0, col, gz)
    # lighting value
    dif = g.node('ShaderNodeBsdfDiffuse')
    s2r = g.node('ShaderNodeShaderToRGB')
    g.link(dif.outputs[0], s2r.inputs[0])
    bw = g.node('ShaderNodeRGBToBW')
    g.link(s2r.outputs['Color'], bw.inputs[0])
    L = bw.outputs[0]
    bn = g.node('ShaderNodeTexNoise')
    g.link(tc.outputs['Object'], bn.inputs['Vector'])
    bn.inputs['Scale'].default_value = stroke_scale
    bn.inputs['Detail'].default_value = 2.0
    bn.inputs['Distortion'].default_value = 2.5
    brush = g.math('MULTIPLY', g.math('SUBTRACT', bn.outputs['Fac'], 0.5), stroke)
    L = g.math('ADD', L, brush)
    f_lit = g.maprange(L, shadow_th - 0.06, shadow_th + 0.06)
    f_hi = g.maprange(L, hi_th - 0.05, hi_th + 0.05)
    sh_col = g.mix('MULTIPLY', 1.0, col, g.rgb(srgb(shadow)))
    c = g.mix('MIX', f_lit, sh_col, col)
    hi_col = g.mix('SCREEN', 0.45, col, g.rgb(srgb((1.0, 0.93, 0.78))))
    c = g.mix('MIX', g.math('MULTIPLY', f_hi, hi), c, hi_col)
    if metal:
        gl = None
        for t in ('ShaderNodeBsdfGlossy', 'ShaderNodeBsdfAnisotropic'):
            try:
                gl = g.node(t)
                break
            except Exception:
                pass
        gl.inputs['Roughness'].default_value = 0.35
        s2 = g.node('ShaderNodeShaderToRGB')
        g.link(gl.outputs[0], s2.inputs[0])
        bw2 = g.node('ShaderNodeRGBToBW')
        g.link(s2.outputs['Color'], bw2.inputs[0])
        sp = g.maprange(g.math('ADD', bw2.outputs[0], g.math('MULTIPLY', brush, 3.0)), 0.74, 0.95)
        geo = g.node('ShaderNodeNewGeometry')
        sn = g.node('ShaderNodeSeparateXYZ')
        g.link(geo.outputs['Normal'], sn.inputs[0])
        env = g.maprange(sn.outputs['Z'], -0.6, 0.9, 0.6, 1.15, smooth=False)
        c = g.mix('MULTIPLY', 1.0, c, env)
        # scuffs: lighter worn patches
        sc = g.node('ShaderNodeTexNoise')
        g.link(tc.outputs['Object'], sc.inputs['Vector'])
        sc.inputs['Scale'].default_value = 0.25
        sc.inputs['Detail'].default_value = 4.0
        scf = g.maprange(sc.outputs['Fac'], 0.62, 0.72, 0.0, 0.18)
        c = g.mix('SCREEN', scf, c, g.rgb(srgb((0.75, 0.74, 0.70))))
        c = g.mix('MIX', g.math('MULTIPLY', sp, 0.4), c, g.rgb(srgb((1.0, 0.95, 0.84))))
    # cavity darkening
    ao = g.node('ShaderNodeAmbientOcclusion')
    ao.inputs['Distance'].default_value = ao_dist
    cav = g.maprange(ao.outputs['AO'], 0.0, 1.0, 1.0 - cavity, 1.0, smooth=False)
    c = g.mix('MULTIPLY', 1.0, c, g.mix('MIX', cav, g.rgb(srgb((0.45, 0.30, 0.30))), g.rgb((1, 1, 1, 1))))
    # warm rim, biased to upper surfaces
    lw = g.node('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.3
    geo2 = g.node('ShaderNodeNewGeometry')
    sn2 = g.node('ShaderNodeSeparateXYZ')
    g.link(geo2.outputs['Normal'], sn2.inputs[0])
    top = g.maprange(sn2.outputs['Z'], -0.2, 0.8)
    rm = g.math('MULTIPLY', g.math('MULTIPLY', g.maprange(lw.outputs['Facing'], 0.72, 0.92), top), rim)
    c = g.mix('SCREEN', rm, c, g.rgb(srgb((1.0, 0.88, 0.66))))
    em = g.node('ShaderNodeEmission')
    g.link(c, em.inputs['Color'])
    out = g.node('ShaderNodeOutputMaterial')
    g.link(em.outputs[0], out.inputs['Surface'])
    return m

def flat_mat(name, color, alpha=None):
    m = new_mat(name)
    g = NT(m)
    em = g.node('ShaderNodeEmission')
    em.inputs['Color'].default_value = srgb(color)
    out = g.node('ShaderNodeOutputMaterial')
    g.link(em.outputs[0], out.inputs['Surface'])
    return m

_OUTLINE = None
def outline_mat():
    global _OUTLINE
    if _OUTLINE and _OUTLINE.name in bpy.data.materials:
        return _OUTLINE
    m = flat_mat('M_Varrum_Outline', (0.10, 0.06, 0.05))
    m.use_backface_culling = True
    try:
        m.use_backface_culling_shadow = True
    except Exception:
        pass
    _OUTLINE = m
    return m

# ---------------------------------------------------------------- mesh builders
def bm_to_obj(name, bm, mat=None, coll=None, smooth=True):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    if mat:
        me.materials.append(mat)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return ob

def _frame(t):
    t = t.normalized()
    ref = Vector((0, -1, 0)) if abs(t.y) < 0.9 else Vector((0, 0, 1))
    fy = (ref - t * ref.dot(t)).normalized()
    fx = fy.cross(t).normalized()
    return fx, fy

def loft(name, rings, segs=12, mat=None, coll=None, closed=False, caps=True, cap_ext=0.35):
    """rings: list of (center, rx, ry[, profile(angle)->scale])."""
    bm = bmesh.new()
    cs = [Vector(r[0]) for r in rings]
    n = len(rings)
    loops = []
    for i, r in enumerate(rings):
        if closed:
            t = cs[(i + 1) % n] - cs[(i - 1) % n]
        else:
            t = cs[min(i + 1, n - 1)] - cs[max(i - 1, 0)]
        fx, fy = _frame(t)
        prof = r[3] if len(r) > 3 else None
        lp = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            s = prof(a) if prof else 1.0
            lp.append(bm.verts.new(cs[i] + fx * math.cos(a) * r[1] * s + fy * math.sin(a) * r[2] * s))
        loops.append(lp)
    m = n if closed else n - 1
    for i in range(m):
        a, b = loops[i], loops[(i + 1) % n]
        for k in range(segs):
            bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
    if caps and not closed:
        for idx, sgn in ((0, -1), (n - 1, 1)):
            t = (cs[min(idx + 1, n - 1)] - cs[max(idx - 1, 0)]).normalized()
            r = rings[idx]
            cv = bm.verts.new(cs[idx] + t * sgn * min(r[1], r[2]) * cap_ext)
            lp = loops[idx]
            for k in range(segs):
                bm.faces.new((lp[k], lp[(k + 1) % segs], cv))
    return bm_to_obj(name, bm, mat, coll)

def ellipsoid(name, center, radii, rot=(0, 0, 0), mat=None, coll=None, u=16, v=10, deform=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0)
    R = Euler([math.radians(a) for a in rot]).to_matrix()
    for vt in bm.verts:
        p = Vector((vt.co.x * radii[0], vt.co.y * radii[1], vt.co.z * radii[2]))
        if deform:
            p = deform(p, vt.co.copy())
        vt.co = Vector(center) + R @ p
    return bm_to_obj(name, bm, mat, coll)

def box(name, center, size, rot=(0, 0, 0), mat=None, coll=None, bevel=0.0, seg=2, smooth=False):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    R = Euler([math.radians(a) for a in rot]).to_matrix()
    for vt in bm.verts:
        vt.co = Vector(center) + R @ Vector((vt.co.x * size[0], vt.co.y * size[1], vt.co.z * size[2]))
    ob = bm_to_obj(name, bm, mat, coll, smooth=smooth)
    if bevel > 0:
        md = ob.modifiers.new('Bevel', 'BEVEL')
        md.width = bevel
        md.segments = seg
        md.limit_method = 'NONE'
        if not smooth:
            ob.data.polygons.foreach_set('use_smooth', [False] * len(ob.data.polygons))
    return ob

def cylinder(name, p0, p1, r0, r1=None, mat=None, coll=None, segs=12, caps=True):
    r1 = r0 if r1 is None else r1
    return loft(name, [(p0, r0, r0), (p1, r1, r1)], segs=segs, mat=mat, coll=coll, caps=caps, cap_ext=0.0)

def finish(ob, subsurf=1, outline=0.35, extra_mats=()):
    for m in extra_mats:
        ob.data.materials.append(m)
    if subsurf:
        md = ob.modifiers.new('Subsurf', 'SUBSURF')
        md.levels = subsurf
        md.render_levels = subsurf
    if outline:
        add_outline(ob, outline)
    return ob

def add_outline(ob, t):
    om = outline_mat()
    if om.name not in [m.name for m in ob.data.materials if m]:
        ob.data.materials.append(om)
    idx = [m.name if m else '' for m in ob.data.materials].index(om.name)
    md = ob.modifiers.new('Outline', 'SOLIDIFY')
    md.thickness = t
    md.offset = 1.0
    md.use_flip_normals = True
    md.use_rim = False
    md.material_offset = idx
    md.material_offset_rim = idx
    return md

# ---------------------------------------------------------------- skeleton
def joints(p=None):
    """Joint positions (cm) of the shared base body. p tweaks proportions."""
    p = p or {}
    sw = p.get('shoulder', 1.0)
    J = {}
    J['root'] = Vector((0, 0, 0))
    J['pelvis'] = Vector((0, 0, 97))
    J['spine_01'] = Vector((0, 0, 104))
    J['spine_02'] = Vector((0, 0, 117))
    J['spine_03'] = Vector((0, -0.5, 130))
    J['neck_01'] = Vector((0, 0.5, 146))
    J['head'] = Vector((0, 0, 156))
    J['head_end'] = Vector((0, 0, 181))
    for s, sg in (('l', 1), ('r', -1)):
        cl = Vector((3 * sg, -2.5, 144))
        sh = Vector((19 * sw * sg, 0.5, 144))
        d = Vector((0.707 * sg, 0, -0.707))
        el = sh + d * 30 + Vector((0, 2.0, 0))
        wr = el + d * 26 + Vector((0, -2.0, 0))
        kn = wr + d * 10
        J['clavicle_' + s] = cl
        J['upperarm_' + s] = sh
        J['lowerarm_' + s] = el
        J['hand_' + s] = wr
        J['index_01_' + s] = kn
        J['index_02_' + s] = kn + d * 5
        J['index_end_' + s] = kn + d * 9.5
        th = wr + d * 2.5 + Vector((0, -2.6, 0))
        J['thumb_01_' + s] = th
        J['thumb_02_' + s] = th + (d * 0.6 + Vector((0, -0.8, 0))).normalized() * 4.5
        J['thumb_end_' + s] = J['thumb_02_' + s] + (d * 0.5 + Vector((0, -0.85, 0))).normalized() * 4
        J['thigh_' + s] = Vector((10 * sg, 0, 93))
        J['calf_' + s] = Vector((10.5 * sg, -1.5, 51))
        J['foot_' + s] = Vector((10.5 * sg, 1.5, 9))
        J['ball_' + s] = Vector((10.5 * sg, -11, 2.5))
        J['toe_end_' + s] = Vector((10.5 * sg, -19, 2.5))
        J['_dir_' + s] = d
    return J

def grip_point(J, s):
    """Centre of a closed fist (weapon_r / shield_l socket position)."""
    d = J['_dir_' + s]
    sg = 1 if s == 'l' else -1
    palm = Vector((-0.707 * sg, 0, -0.707))  # palm faces the thigh in A pose
    return J['hand_' + s] + d * 6.5 + palm * 3.2

BONES = [  # name, head, tail, parent, connect
    ('root', 'root', None, None, False),
    ('pelvis', 'pelvis', 'spine_01', 'root', False),
    ('spine_01', 'spine_01', 'spine_02', 'pelvis', True),
    ('spine_02', 'spine_02', 'spine_03', 'spine_01', True),
    ('spine_03', 'spine_03', 'neck_01', 'spine_02', True),
    ('neck_01', 'neck_01', 'head', 'spine_03', True),
    ('head', 'head', 'head_end', 'neck_01', True),
]
for _s in ('l', 'r'):
    BONES += [
        ('clavicle_' + _s, 'clavicle_' + _s, 'upperarm_' + _s, 'spine_03', False),
        ('upperarm_' + _s, 'upperarm_' + _s, 'lowerarm_' + _s, 'clavicle_' + _s, True),
        ('lowerarm_' + _s, 'lowerarm_' + _s, 'hand_' + _s, 'upperarm_' + _s, True),
        ('hand_' + _s, 'hand_' + _s, 'index_01_' + _s, 'lowerarm_' + _s, True),
        ('index_01_' + _s, 'index_01_' + _s, 'index_02_' + _s, 'hand_' + _s, True),
        ('index_02_' + _s, 'index_02_' + _s, 'index_end_' + _s, 'index_01_' + _s, True),
        ('thumb_01_' + _s, 'thumb_01_' + _s, 'thumb_02_' + _s, 'hand_' + _s, False),
        ('thumb_02_' + _s, 'thumb_02_' + _s, 'thumb_end_' + _s, 'thumb_01_' + _s, True),
        ('thigh_' + _s, 'thigh_' + _s, 'calf_' + _s, 'pelvis', False),
        ('calf_' + _s, 'calf_' + _s, 'foot_' + _s, 'thigh_' + _s, True),
        ('foot_' + _s, 'foot_' + _s, 'ball_' + _s, 'calf_' + _s, True),
        ('ball_' + _s, 'ball_' + _s, 'toe_end_' + _s, 'foot_' + _s, True),
    ]

def build_armature(J, coll=None, name='Armature'):
    ad = bpy.data.armatures.new('SK_Varrum_Base')
    ad.display_type = 'STICK'
    arm = bpy.data.objects.new(name, ad)
    (coll or bpy.context.scene.collection).objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = ad.edit_bones
    for nm, h, t, par, con in BONES:
        b = eb.new(nm)
        b.head = J[h]
        b.tail = J[t] if t else J[h] + Vector((0, 0, 15))
        if par:
            b.parent = eb[par]
            b.use_connect = con
        if nm.startswith(('foot', 'ball')):
            b.align_roll(Vector((0, 0, 1)))
        else:
            b.align_roll(Vector((0, -1, 0)))
    # sockets: weapon_r and shield_l (deforming=False, exported as bones)
    for nm, s, par in (('weapon_r', 'r', 'hand_r'), ('shield_l', 'l', 'hand_l')):
        b = eb.new(nm)
        gp = grip_point(J, s)
        b.head = gp
        if nm == 'weapon_r':
            b.tail = gp + Vector((0, -10, 0))      # +Y of socket = blade direction
            b.align_roll(Vector((0, 0, 1)) if False else J['_dir_r'])
        else:
            b.tail = gp + J['_dir_l'] * 10           # +Y of socket = shield face normal
            b.align_roll(Vector((0, 1, 0)))
        b.parent = eb[par]
        b.use_deform = False
    bpy.ops.object.mode_set(mode='OBJECT')
    return arm

DEFORM = [b[0] for b in BONES]

# ---------------------------------------------------------------- skinning
def _seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (p - (a + ab * t)).length

def skin(ob, arm, bones, power=4.0, keep=3, bias=None):
    """Distance-to-bone-segment weights over a candidate bone set."""
    bd = arm.data.bones
    segs = [(nm, bd[nm].head_local.copy(), bd[nm].tail_local.copy()) for nm in bones]
    groups = {nm: (ob.vertex_groups.get(nm) or ob.vertex_groups.new(name=nm)) for nm in bones}
    for v in ob.data.vertices:
        ws = []
        for nm, a, b in segs:
            d = _seg_dist(v.co, a, b)
            ws.append((1.0 / (d ** power + 1e-3) * (bias or {}).get(nm, 1.0), nm))
        ws.sort(reverse=True)
        ws = ws[:keep]
        tot = sum(w for w, _ in ws)
        for w, nm in ws:
            if w / tot > 0.02:
                groups[nm].add([v.index], w / tot, 'REPLACE')
    _bind(ob, arm)

def rigid(ob, arm, bone):
    g = ob.vertex_groups.get(bone) or ob.vertex_groups.new(name=bone)
    g.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    _bind(ob, arm)

def _bind(ob, arm):
    if not any(m.type == 'ARMATURE' for m in ob.modifiers):
        md = ob.modifiers.new('Armature', 'ARMATURE')
        md.object = arm
        # armature must evaluate first
        while ob.modifiers.find('Armature') > 0:
            with bpy.context.temp_override(object=ob):
                bpy.ops.object.modifier_move_up(modifier='Armature')
    ob.parent = arm

def attach_to_bone(ob, arm, bone, local=Matrix.Identity(4)):
    """Parent a rigid prop to a bone, placed at bone rest matrix @ local."""
    bpy.context.view_layer.update()
    world = arm.matrix_world @ arm.data.bones[bone].matrix_local @ local
    ob.parent = arm
    ob.parent_type = 'BONE'
    ob.parent_bone = bone
    bpy.context.view_layer.update()
    ob.matrix_world = world

# ---------------------------------------------------------------- control rig
CTRL_PREFIX = 'CTRL_'

def _pole_angle(base_h, base_t, base_x, ik_t, pole):
    pole_normal = (ik_t - base_h).cross(pole - base_h)
    proj = pole_normal.cross(base_t - base_h)
    a = base_x.angle(proj)
    if base_x.cross(proj).dot(base_t - base_h) < 0:
        a = -a
    return a

def build_control_rig(arm):
    """IK legs and arms (2-bone IK + pole), controls parented to root."""
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.data.edit_bones
    info = {}
    for s in ('l', 'r'):
        for kind, ik_end, mid, base, pole_off in (
                ('foot', 'foot_' + s, 'calf_' + s, 'thigh_' + s, Vector((0, -45, 0))),
                ('hand', 'hand_' + s, 'lowerarm_' + s, 'upperarm_' + s, Vector((0, 45, 0)))):
            src = eb[ik_end]
            c = eb.new(CTRL_PREFIX + kind + '_' + s)
            c.head, c.tail, c.roll = src.head.copy(), src.tail.copy(), src.roll
            c.parent = eb['root']
            c.use_deform = False
            pl = eb.new(CTRL_PREFIX + ('knee_' if kind == 'foot' else 'elbow_') + s)
            pl.head = eb[mid].head + pole_off
            pl.tail = pl.head + Vector((0, 0, 6))
            pl.parent = eb['root']
            pl.use_deform = False
            b = eb[base]
            info[(kind, s)] = (b.head.copy(), b.tail.copy(), b.x_axis.copy(), eb[mid].tail.copy(), pl.head.copy())
    bpy.ops.object.mode_set(mode='POSE')
    pb = arm.pose.bones
    for (kind, s), (bh, bt, bx, it, pole) in info.items():
        mid = ('calf_' if kind == 'foot' else 'lowerarm_') + s
        end = ('foot_' if kind == 'foot' else 'hand_') + s
        ik = pb[mid].constraints.new('IK')
        ik.target = arm
        ik.subtarget = CTRL_PREFIX + kind + '_' + s
        ik.pole_target = arm
        ik.pole_subtarget = CTRL_PREFIX + ('knee_' if kind == 'foot' else 'elbow_') + s
        ik.pole_angle = _pole_angle(bh, bt, bx, it, pole)
        ik.chain_count = 2
        cr = pb[end].constraints.new('COPY_ROTATION')
        cr.target = arm
        cr.subtarget = CTRL_PREFIX + kind + '_' + s
    for b in pb:
        b.rotation_mode = 'QUATERNION'
    bpy.ops.object.mode_set(mode='OBJECT')
    # choose the pole angle that keeps the rest pose exact
    for (kind, s) in info:
        mid = ('calf_' if kind == 'foot' else 'lowerarm_') + s
        ik = arm.pose.bones[mid].constraints['IK']
        a0 = ik.pole_angle
        best = None
        for a in (a0, a0 + math.pi, -a0, math.pi - a0, a0 + math.pi / 2, a0 - math.pi / 2):
            a = math.atan2(math.sin(a), math.cos(a))
            ik.pole_angle = a
            bpy.context.view_layer.update()
            pbm = arm.pose.bones[mid]
            e = (pbm.matrix.translation - pbm.bone.matrix_local.translation).length
            if best is None or e < best[0]:
                best = (e, a)
        ik.pole_angle = best[1]
    # sanity: rest pose must be unchanged by the IK
    bpy.context.view_layer.update()
    err = 0.0
    for b in arm.pose.bones:
        e = max((b.matrix.translation - b.bone.matrix_local.translation).length, (b.tail - b.bone.tail_local).length)
        if e > 0.05:
            print('  RIG dev', b.name, round(e, 3))
        err = max(err, e)
    print('RIG rest deviation (cm):', round(err, 4))
    return err

# pose helpers working in world/armature space ----------------------------
def rest_rot(pb):
    return pb.bone.matrix_local.to_quaternion()

def set_world_loc(pb, world_delta, frame=None):
    """Move a bone by a delta given in armature space (relative to rest)."""
    R = pb.bone.matrix_local.to_3x3()
    pb.location = R.inverted() @ Vector(world_delta)
    if frame is not None:
        pb.keyframe_insert('location', frame=frame, group=pb.name)

def set_world_rot(pb, q_world, frame=None):
    """Rotate a bone by q_world (armature space) about its own rest frame."""
    r = rest_rot(pb)
    pb.rotation_quaternion = r.inverted() @ q_world @ r
    if frame is not None:
        pb.keyframe_insert('rotation_quaternion', frame=frame, group=pb.name)

def qrot(axis, deg):
    return Quaternion(Vector(axis).normalized(), math.radians(deg))

def q_from_pairs(a1, b1, a2, b2):
    """Rotation mapping direction a1->b1 and (as near as possible) a2->b2."""
    def basis(x, y):
        x = Vector(x).normalized()
        z = x.cross(Vector(y)).normalized()
        y = z.cross(x)
        return Matrix((x, y, z)).transposed()
    return (basis(b1, b2) @ basis(a1, a2).inverted()).to_quaternion()

def pose_hand(arm, s, wrist_world, q_world, frame=None):
    pb = arm.pose.bones[CTRL_PREFIX + 'hand_' + s]
    set_world_loc(pb, Vector(wrist_world) - pb.bone.head_local, frame)
    set_world_rot(pb, q_world, frame)

def curl_fingers(arm, s, deg_f=75, deg_t=35, frame=None):
    J_d = (arm.data.bones['hand_' + s].tail_local - arm.data.bones['hand_' + s].head_local).normalized()
    sg = 1 if s == 'l' else -1
    palm = Vector((-0.707 * sg, 0, -0.707))
    ax = J_d.cross(palm).normalized()
    for nm, dg in (('index_01_', deg_f), ('index_02_', deg_f * 0.9)):
        set_world_rot(arm.pose.bones[nm + s], qrot(ax, dg), frame)
    for nm, dg in (('thumb_01_', deg_t * 0.5), ('thumb_02_', deg_t)):
        set_world_rot(arm.pose.bones[nm + s], qrot(palm.cross(Vector((0, -1, 0))), dg * -sg), frame)

# ---------------------------------------------------------------- render
def setup_render(w, h, transparent=True, samples=48):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = w
    sc.render.resolution_y = h
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = transparent
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    try:
        sc.eevee.taa_render_samples = samples
    except Exception:
        pass
    sc.render.filter_size = 1.2
    w_ = bpy.data.worlds.new('W_Painted')
    sc.world = w_
    try:
        w_.use_nodes = True
    except Exception:
        pass
    bg = w_.node_tree.nodes.get('Background') or w_.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs['Color'].default_value = srgb((0.42, 0.44, 0.50))
    bg.inputs['Strength'].default_value = 0.35
    if not w_.node_tree.nodes.get('World Output'):
        o = w_.node_tree.nodes.new('ShaderNodeOutputWorld')
        w_.node_tree.links.new(bg.outputs[0], o.inputs[0])

def key_light(yaw=-35, pitch=50, strength=3.2, color=(1.0, 0.95, 0.86), angle=4.0, name='Key'):
    ld = bpy.data.lights.new(name, 'SUN')
    ld.energy = strength
    ld.color = srgb(color)[:3]
    ld.angle = math.radians(angle)
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    # sun direction: shines from yaw/pitch toward origin; yaw 0 = from front (-Y)
    ob.rotation_euler = Euler((math.radians(90 - pitch), 0, math.radians(yaw)), 'XYZ')
    ob.rotation_euler.rotate_axis('Z', 0)
    return ob

def camera(target, yaw=-35, pitch=8, frame_h=210, lens=100, aspect_w=None, name='Cam', ortho=False):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = 'VERTICAL'
    cd.sensor_height = 24
    cd.clip_start = 10
    cd.clip_end = 20000
    dist = frame_h * lens / 24.0
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = frame_h if not aspect_w else max(frame_h, aspect_w)
    ob = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(ob)
    y, p = math.radians(yaw), math.radians(pitch)
    off = Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * dist
    ob.location = Vector(target) + off
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = ob
    return ob

def render(path):
    sc = bpy.context.scene
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print('RENDERED', path)

def render_silhouette(path):
    vl = bpy.context.view_layer
    m = flat_mat('M_Silhouette', (0, 0, 0))
    vl.material_override = m
    render(path)
    vl.material_override = None
