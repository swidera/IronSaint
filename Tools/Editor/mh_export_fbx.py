"""Varrum: export the built Teren body and face skeletal meshes to FBX for Blender (clothes fitting needs the face mesh's neck).
Full editor only (FBX export asserts under NullRHI). Called by mh_teren_post.py; can also run alone via run_py_then_quit.py."""
import os
import unreal

BUILT = "/Game/Varrum/Characters/Teren/MetaHuman/Built/Teren"
OUTD = "C:/Users/alext/IronSaint/Art/Export/Characters/Teren/MH"
os.makedirs(OUTD, exist_ok=True)
for asset, fn in ((f"{BUILT}/Body/SKM_MHC_Teren_BodyMesh", "SKM_Teren_MH_Body.fbx"), (f"{BUILT}/Face/SKM_MHC_Teren_FaceMesh", "SKM_Teren_MH_Face.fbx")):
    task = unreal.AssetExportTask()
    task.object = unreal.load_asset(asset)
    task.filename = f"{OUTD}/{fn}"
    task.automated, task.replace_identical, task.prompt = True, True, False
    opt = unreal.FbxExportOption()
    for k, v in (("ascii", False), ("level_of_detail", False), ("collision", False), ("export_morph_targets", False), ("vertex_color", False)):
        try:
            opt.set_editor_property(k, v)
        except Exception:
            pass
    task.options = opt
    ok = unreal.Exporter.run_asset_export_task(task)
    unreal.log(f"MH_FBX {fn}: {ok}")
    with open("C:/Users/alext/IronSaint/Saved/Logs/mh_export_fbx.txt", "a") as f:
        f.write(f"{fn}: {ok}\n")
