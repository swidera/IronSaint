"""Varrum look test, step 1: import Poly Haven CC0 textures, meshes and HDRI into /Game/Varrum/LookTest/.
Idempotent: skips assets that already exist (delete the asset to force a reimport).
Run: Tools/Editor/run_editor_script.ps1 -Script <this file> -Role lighting-env
"""
import os, re, glob, json
import unreal

PH = r"C:/Users/alext/IronSaint/Art/ThirdParty/PolyHaven"
SRC = r"C:/Users/alext/IronSaint/Art/LookTest/Source"
DST = "/Game/Varrum/LookTest"
LOG = r"C:/Users/alext/IronSaint/Saved/Logs/looktest_import.json"
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
report = {"textures": [], "meshes": {}, "errors": []}

# Legacy FBX importer gives us FbxImportUI control (no auto materials).
for cmd in ("Interchange.FeatureFlags.Import.FBX 0", "Interchange.FeatureFlags.Import.FBX.ToLevel 0"):
    unreal.SystemLibrary.execute_console_command(None, cmd)


def import_file(path, dest, name, options=None):
    obj_path = f"{dest}/{name}"
    if eal.does_asset_exist(obj_path):
        return unreal.load_asset(obj_path)
    t = unreal.AssetImportTask()
    t.filename = path
    t.destination_path = dest
    t.destination_name = name
    t.automated = True
    t.replace_existing = True
    t.save = False
    if options:
        t.options = options
    tools.import_asset_tasks([t])
    a = unreal.load_asset(obj_path)
    if a is None:
        report["errors"].append(f"import failed: {path}")
    return a


def tex_kind(fname):
    f = fname.lower()
    if "nor_dx" in f:
        return "N"
    if "_arm_" in f or f.startswith("arm_"):
        return "ARM"
    if "alpha" in f or "mask" in f:
        return "A"
    return "D"


def import_texture(path, dest):
    base = os.path.splitext(os.path.basename(path))[0]
    base = re.sub(r"_(1k|2k)$", "", base)
    name = "T_" + base
    tex = import_file(path, dest, name)
    if not tex:
        return None
    k = tex_kind(os.path.basename(path))
    if k == "N":
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
        tex.set_editor_property("srgb", False)
    elif k in ("ARM", "A"):
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        tex.set_editor_property("srgb", False)
    eal.save_loaded_asset(tex)
    report["textures"].append(f"{dest}/{name}")
    return tex


# Default textures for the master material's parameters.
for f in glob.glob(SRC + "/T_Default_*.png"):
    name = os.path.splitext(os.path.basename(f))[0]
    tex = import_file(f, DST + "/Textures/Default", name)
    if tex and ("ARM" in name or "Mask" in name):
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        tex.set_editor_property("srgb", False)
    if tex:
        eal.save_loaded_asset(tex)

# Surface textures
for d in sorted(glob.glob(PH + "/textures/*")):
    aid = os.path.basename(d)
    for f in sorted(glob.glob(d + "/*")):
        import_texture(f, f"{DST}/Textures/{aid}")

# HDRI as a cubemap (skylight) and also the same file is used by the backdrop sphere material.
for f in glob.glob(PH + "/hdris/*/*.hdr"):
    aid = os.path.basename(os.path.dirname(f))
    import_file(f, f"{DST}/Textures/HDRI", "HDR_" + aid)

# Meshes
for d in sorted(glob.glob(PH + "/models/*")):
    aid = os.path.basename(d)
    dest = f"{DST}/Meshes/{aid}"
    for f in sorted(glob.glob(d + "/*.jpg") + glob.glob(d + "/*.png")):
        import_texture(f, dest)
    fbx = glob.glob(d + "/*.fbx")[0]
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", False)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    ui.set_editor_property("import_animations", False)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
    sd = ui.get_editor_property("static_mesh_import_data")
    sd.set_editor_property("combine_meshes", True)
    sd.set_editor_property("generate_lightmap_u_vs", True)
    sd.set_editor_property("auto_generate_collision", False)
    sd.set_editor_property("remove_degenerates", True)
    mesh = import_file(fbx, dest, "SM_" + aid, ui)
    if not mesh:
        continue
    info = {"slots": [str(m.material_slot_name) for m in mesh.get_editor_property("static_materials")]}
    try:
        sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        info["tris"] = sub.get_number_verts(mesh, 0)
        info["lods"] = sub.get_lod_count(mesh)
    except Exception as e:
        info["err"] = str(e)
    b = mesh.get_bounding_box()
    info["size_cm"] = [round(b.max.x - b.min.x), round(b.max.y - b.min.y), round(b.max.z - b.min.z)]
    report["meshes"][aid] = info
    eal.save_loaded_asset(mesh)

# Engine stand-in human: list what the tutorial mannequin folder offers.
report["tutorial_char"] = [str(p) for p in eal.list_assets("/Engine/Tutorial/SubEditors/TutorialAssets", recursive=True)]

eal.save_directory(DST)
with open(LOG, "w") as fh:
    json.dump(report, fh, indent=1)
unreal.log("LOOKTEST_IMPORT_DONE")
