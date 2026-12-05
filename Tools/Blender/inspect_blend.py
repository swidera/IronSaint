"""Print objects of a .blend (headless). Usage: run_blender.ps1 inspect_blend.py -ScriptArgs <file.blend>"""
import bpy, sys
path = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=path)
for o in bpy.data.objects:
    extra = ""
    if o.type == "MESH":
        extra = f"verts={len(o.data.vertices)} mats={[m.name if m else None for m in o.data.materials]} mods={[m.type for m in o.modifiers]} vgroups={len(o.vertex_groups)}"
    if o.type == "ARMATURE":
        extra = f"bones={len(o.data.bones)}"
    print("OBJ", o.name, o.type, "parent=", o.parent.name if o.parent else None, "dims=", tuple(round(d, 3) for d in o.dimensions), "hide_render=", o.hide_render, extra)
