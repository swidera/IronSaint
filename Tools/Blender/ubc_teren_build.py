# Builds the test Teren on the Quaternius Universal Base Characters male body (CC0):
# tan skin, lavender eyes, messy fauxhawk reshaped from the pack's SimpleParted hair, stubble from the
# pack's beard pressed to the skin, and leather armour cut from the body itself (so it is skinned already).
# Usage: run_blender.ps1 ubc_teren_build.py [-- head|full]
import bpy, bmesh, sys, os, math, random
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(__file__))
import ubc_common as U

MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "full"
TEXOUT = os.path.join(U.OUT, "Textures"); os.makedirs(TEXOUT, exist_ok=True)
HAIR_RGB = (0.075, 0.042, 0.024)      # dark brown, linear
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
arm = U.import_male()
body = bpy.data.objects["SuperHero_Male"]
brows = bpy.data.objects["Eyebrows"]
eyes = bpy.data.objects["Eyes"]
head_bone = arm.data.bones["Head"]
HC = arm.matrix_world @ head_bone.head_local


def save_np(arr, name, alpha=False):
    h, w = arr.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=alpha)
    a = np.ones((h, w, 4), np.float32); a[..., :arr.shape[2]] = arr
    img.pixels[:] = a.ravel()
    img.filepath_raw = os.path.join(TEXOUT, name + ".png"); img.file_format = "PNG"; img.save()
    img.reload()
    return img


def read_np(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    return np.array(img.pixels[:], np.float32).reshape(h, w, 4)


# ---------- skin: the pack's light-skin map, warmed a touch toward tan ----------
skin = read_np(os.path.join(U.TEX, "T_Superhero_Male_Ligh.png"))
rgb = skin[..., :3]
gray = (rgb.max(-1) - rgb.min(-1)) < 0.06          # the grey underwear areas: darken to near-black cloth
tan = rgb * np.array([0.93, 0.80, 0.66]) * 0.95
tan[gray] = rgb[gray] * 0.12
skin_img = save_np(tan, "T_Teren_Skin")
print("SKINSET", U.set_tex(body.active_material, "Superhero_Male_Dark", skin_img), [n.image.name for n in body.active_material.node_tree.nodes if n.type=="TEX_IMAGE"])
skin_n = U.load_img(os.path.join(U.TEX, "T_Superhero_Male_Normal.png"), "Non-Color")
U.set_tex(body.active_material, "Normal", skin_n)

# ---------- eyes: recolour the brown iris to lavender ----------
eye = read_np(os.path.join(U.TEX, "T_Eye_Brown.png"))
h, w = eye.shape[:2]
yy, xx = np.mgrid[0:h, 0:w]
# iris centre: darkest saturated blob near the middle
cy, cx = h * 0.5, w * 0.5
r = np.hypot(yy - cy, xx - cx)
e = eye[..., :3]
sat = e.max(-1) - e.min(-1)
iris = (r < w * 0.13) & (sat > 0.12) & (e.max(-1) < 0.75)
lum = (e * np.array([0.3, 0.55, 0.15])).sum(-1, keepdims=True)
lav = np.array([0.62, 0.48, 0.92])
mix = np.clip(lum / max(lum[iris].max(), 1e-3), 0, 1) ** 0.8
e2 = e.copy()
e2[iris] = (lav * (0.35 + 0.95 * mix[iris]))
pupil = (r < w * 0.045) & (e.max(-1) < 0.2)
e2[pupil] = e[pupil]
eye_img = save_np(e2, "T_Teren_Eye")
U.set_tex(eyes.active_material, "Eye_Brown", eye_img)
eye_n = U.load_img(os.path.join(U.TEX, "T_Eye_Normal.png"), "Non-Color")
U.set_tex(eyes.active_material, "Normal", eye_n)

# ---------- hair texture: the pack's grey hair map tinted dark brown ----------
hair = read_np(os.path.join(U.TEX, "T_Hair_1_BaseColor.png"))
hair_rgb = hair[..., :3] * np.array(HAIR_RGB) / 0.6
hair_img = save_np(np.clip(hair_rgb, 0, 1) ** (1 / 1.0), "T_Teren_Hair")
hair_n = U.load_img(os.path.join(U.TEX, "T_Hair_1_Normal.png"), "Non-Color")


def hair_material(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = hair_img
    nt.links.new(t.outputs[0], p.inputs["Base Color"])
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = hair_n
    nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(n.outputs[0], nm.inputs[1])
    nt.links.new(nm.outputs[0], p.inputs["Normal"])
    p.inputs["Roughness"].default_value = 0.82
    p.inputs["Specular IOR Level"].default_value = 0.3
    return m


HAIRMAT = hair_material("MI_Teren_Hair")
brows.data.materials[0] = HAIRMAT

# BVH of the rest-pose body for skull / skin distances
dg = bpy.context.evaluated_depsgraph_get()
bm_body = bmesh.new(); bm_body.from_mesh(body.data); bm_body.transform(body.matrix_world)
BVH = BVHTree.FromBMesh(bm_body)


def to_world_verts(o):
    return [o.matrix_world @ v.co for v in o.data.vertices]


# ---------- fauxhawk from SimpleParted ----------
fh = U.import_hair("Hair_SimpleParted", arm)[0]
fh.name = "Teren_Hair"
fh.data.materials[0] = HAIRMAT
mw = fh.matrix_world; mwi = mw.inverted()
ws = to_world_verts(fh)
zs = [p.z for p in ws]; ztop = max(zs)
C = Vector((HC.x, HC.y + 0.0, HC.z + 0.07))      # roughly skull centre
for v, p in zip(fh.data.vertices, ws):
    d = (p - C)
    if d.length < 1e-5:
        continue
    dirn = d.normalized()
    hit = BVH.ray_cast(C, dirn)
    skull_r = (hit[0] - C).length if hit[0] else d.length - 0.01
    thick = max(d.length - skull_r, 0.0)
    up = max(dirn.z, 0.0)
    ridge = math.exp(-(d.x / 0.034) ** 2)             # band down the middle of the head
    front = 0.5 + 0.5 * max(-dirn.y, 0.0)             # taller toward the front, swept up
    s_side = 0.95                                     # sides kept short but not shaved
    s = s_side + (1.5 * front) * ridge * (up ** 0.7)
    jitter = 1.0 + 0.18 * math.sin(p.x * 230 + p.y * 170) * math.cos(p.y * 210 - p.z * 90)
    new_r = skull_r + max(thick, 0.012) * s * jitter
    q = C + dirn * new_r
    # comb the crest up and slightly forward
    q += Vector((0, -0.010, 0.006)) * ridge * up * front
    # pull the sides inward a little
    q.x = C.x + (q.x - C.x) * (1.0 - 0.06 * (1 - ridge) * up)
    v.co = mwi @ q
fh.data.update()

# ---------- stubble: the pack beard pressed onto the skin ----------
bd = U.import_hair("Hair_Beard", arm)[0]
bd.name = "Teren_Stubble"
mw = bd.matrix_world; mwi = mw.inverted()
for v in bd.data.vertices:
    p = mw @ v.co
    loc, nrm, idx, dist = BVH.find_nearest(p)
    if loc is None:
        continue
    v.co = mwi @ (loc + nrm * 0.0016)
bd.data.update()
# speckled stubble texture with alpha
S = 512
rng = np.random.default_rng(3)
noise = rng.random((S, S))
# soften: small blur by averaging shifted copies
nz = sum(np.roll(np.roll(noise, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9.0
alpha = np.clip((nz - 0.30) * 3.5, 0, 1) * 0.8
# opaque (Unreal's glTF material has no opacity): mix the skin's own jaw tone toward dark brown
skin_tone = np.median(tan[~gray].reshape(-1, 3), axis=0) * 0.92
st = np.zeros((S, S, 4), np.float32)
st[..., :3] = skin_tone * (1 - alpha[..., None]) + np.array((0.03, 0.02, 0.014)) * alpha[..., None]
st[..., 3] = 1.0
stub_img = save_np(st, "T_Teren_Stubble")
sm = bpy.data.materials.new("MI_Teren_Stubble"); sm.use_nodes = True
nt = sm.node_tree; p = nt.nodes["Principled BSDF"]
t = nt.nodes.new("ShaderNodeTexImage"); t.image = stub_img
nt.links.new(t.outputs[0], p.inputs["Base Color"])
p.inputs["Roughness"].default_value = 0.8
sm.surface_render_method = "DITHERED"
bd.data.materials[0] = sm
# beard uses UVs of the pack's hair atlas: tile the speckle densely via a fresh planar UV
uvl = bd.data.uv_layers.active
for poly in bd.data.polygons:
    for li in poly.loop_indices:
        co = mw @ bd.data.vertices[bd.data.loops[li].vertex_index].co
        uvl.data[li].uv = (co.x * 14.0, co.z * 14.0 + co.y * 6.0)

if MODE == "head":
    for nm, az in (("front", 0), ("34", 35), ("side", 90)):
        U.studio(target=(0, 0, HC.z + 0.07), dist=0.85, lens=60, res=(700, 800), az=math.radians(az))
        U.render(os.path.join(U.OUT, "_preview", f"head_{nm}.png"))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(U.OUT, "Teren_UBC_head.blend"))
    sys.exit(0)

exec(open(os.path.join(os.path.dirname(__file__), "ubc_teren_armour.py")).read())
