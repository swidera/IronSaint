# Inspect the Quaternius Universal Base Characters male body, hair pieces and the UAL2 animation rig.
import bpy, json, os
ROOT = r"C:\Users\alext\IronSaint\Art\ThirdParty\Quaternius\UBC_Standard\Universal Base Characters[Standard]"
MALE = os.path.join(ROOT, "Base Characters", "Godot - UE", "Superhero_Male_FullBody.gltf")
UAL2 = r"C:\Users\alext\IronSaint\Art\ThirdParty\Quaternius\UAL2_Standard\UAL2_Standard.glb"
out = {}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=MALE)
for o in bpy.data.objects:
    d = {"type": o.type, "parent": o.parent.name if o.parent else None, "dims": [round(x, 3) for x in o.dimensions]}
    if o.type == "MESH":
        d["verts"] = len(o.data.vertices)
        d["mats"] = [m.name for m in o.data.materials if m]
        d["shapekeys"] = [k.name for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else []
        d["uvs"] = [u.name for u in o.data.uv_layers]
    if o.type == "ARMATURE":
        d["bones"] = [b.name for b in o.data.bones]
    out[o.name] = d
for m in bpy.data.materials:
    imgs = []
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image:
                imgs.append(n.image.name)
    out["MAT:" + m.name] = imgs
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=UAL2)
arm = [o for o in bpy.data.objects if o.type == "ARMATURE"]
out["UAL2_bones"] = [b.name for b in arm[0].data.bones] if arm else []
out["UAL2_actions"] = sorted(a.name for a in bpy.data.actions)
out["UAL2_meshes"] = [o.name for o in bpy.data.objects if o.type == "MESH"]
json.dump(out, open(r"C:\Users\alext\AppData\Local\Temp\claude\s\350185218987\scratchpad\ubc_inspect.json", "w"), indent=1)
