# Shared helpers for the Teren test built on Quaternius Universal Base Characters (CC0).
import bpy, os, math
from mathutils import Vector

ROOT = r"C:\Users\alext\IronSaint\Art\ThirdParty\Quaternius\UBC_Standard\Universal Base Characters[Standard]"
BASE = os.path.join(ROOT, "Base Characters")
TEX = os.path.join(BASE, "Textures")
HAIR = os.path.join(ROOT, "Hairstyles", "Rigged to Head Bone", "glTF (Godot -Unreal)")
OUT = r"C:\Users\alext\IronSaint\Art\Characters\Teren_UBC"
os.makedirs(OUT, exist_ok=True)


def import_male():
    bpy.ops.import_scene.gltf(filepath=os.path.join(BASE, "Godot - UE", "Superhero_Male_FullBody.gltf"))
    for o in list(bpy.data.objects):
        if o.name.startswith("Icosphere"):
            bpy.data.objects.remove(o)
    arm = bpy.data.objects["Armature"]
    return arm


def import_hair(name, arm):
    """Import a head-bone-rigged hair piece and move it onto the body's armature."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(HAIR, name + ".gltf"))
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH" and not o.name.startswith("Icosphere")]
    for m in meshes:
        mw = m.matrix_world.copy()
        m.parent = arm
        m.matrix_world = mw
        for mod in m.modifiers:
            if mod.type == "ARMATURE":
                mod.object = arm
        if not any(mod.type == "ARMATURE" for mod in m.modifiers):
            mod = m.modifiers.new("Armature", "ARMATURE"); mod.object = arm
        m.name = "UBC_" + name
    for o in new:
        if o not in meshes:
            bpy.data.objects.remove(o)
    return meshes


def load_img(path, colorspace="sRGB"):
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = colorspace
    return img


def set_tex(mat, label_contains, img):
    for n in mat.node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image and label_contains.lower() in n.image.name.lower():
            n.image = img
            return True
    return False


def studio(target=(0, 0, 1.0), dist=3.0, lens=50, res=(1080, 1350), az=0.0, el=0.0, engine="BLENDER_EEVEE"):
    sc = bpy.context.scene
    sc.render.engine = engine
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    w = bpy.data.worlds.new("W") if not sc.world else sc.world
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.32, 0.3, 0.33, 1); bg.inputs[1].default_value = 0.6
    t = Vector(target)
    cam = bpy.data.objects.get("Cam")
    if not cam:
        cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam)
    cam.data.lens = lens
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * dist
    cam.location = t + d
    cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    if not bpy.data.objects.get("Key"):
        for nm, loc, e, col in (("Key", (2.5, -3.0, 3.2), 900, (1.0, 0.86, 0.72)),
                                ("Fill", (-3.0, -2.0, 1.6), 300, (0.75, 0.8, 1.0)),
                                ("Rim", (0.5, 3.5, 2.8), 700, (1.0, 0.9, 0.85))):
            L = bpy.data.lights.new(nm, "AREA"); L.energy = e; L.color = col; L.size = 2.0
            o = bpy.data.objects.new(nm, L); sc.collection.objects.link(o); o.location = loc
            o.rotation_euler = (Vector((0, 0, 1.1)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return cam


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
