"""Import the test Teren built on Quaternius Universal Base Characters (Art/Characters/Teren_UBC/Teren_UBC.glb)
into /Game/Varrum/Characters/Teren_UBC, then the UAL2 clips straight onto his skeleton (same 65 bones).
Log: Saved/Logs/ubc_import.txt"""
import traceback
import unreal

LOG = "C:/Users/alext/IronSaint/Saved/Logs/ubc_import.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


GLB = "C:/Users/alext/IronSaint/Art/Characters/Teren_UBC/Teren_UBC.glb"
UAL2 = "C:/Users/alext/IronSaint/Art/ThirdParty/Quaternius/UAL2_Standard/UAL2_Standard.glb"
UAL1 = "C:/Users/alext/IronSaint/Art/ThirdParty/Quaternius/UAL1_Standard/Universal Animation Library[Standard]/Unreal-Godot/UAL1_Standard.glb"
DST = "/Game/Varrum/Characters/Teren_UBC"
ANIM = DST + "/Anim/UAL2"
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()


def pipeline(name, folder, skeleton=None, anims=False, only_anims=False):
    base = None
    for p in ("/Interchange/Pipelines/DefaultGLTFAssetsPipeline.DefaultGLTFAssetsPipeline",
              "/Interchange/Pipelines/DefaultAssetsPipeline.DefaultAssetsPipeline"):
        base = unreal.load_object(None, p)
        if base:
            break
    path = f"{folder}/{name}"
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    pl = at.duplicate_asset(name, folder, base)
    common = pl.get_editor_property("common_skeletal_meshes_and_animations_properties")
    common.set_editor_property("skeleton", skeleton)
    common.set_editor_property("import_only_animations", only_anims)
    a = pl.get_editor_property("animation_pipeline")
    for k, v in (("import_animations", anims), ("import_bone_tracks", anims),
                 ("use30hz_to_bake_bone_animation", True), ("snap_to_closest_frame_boundary", True)):
        try:
            a.set_editor_property(k, v)
        except Exception as ex:
            log(f"anim prop {k}: {ex}")
    try:
        sk = pl.get_editor_property("skeletal_mesh_pipeline")
        sk.set_editor_property("create_physics_asset", False)
    except Exception as ex:
        log(f"physics prop: {ex}")
    eal.save_loaded_asset(pl)
    return path + "." + name


def run_import(src, folder, pl_path):
    params = unreal.ImportAssetParameters()
    params.is_automated = True
    params.override_pipelines = [unreal.SoftObjectPath(pl_path)]
    sd = unreal.InterchangeManager.create_source_data(src)
    mgr = unreal.InterchangeManager.get_interchange_manager_scripted()
    ok = mgr.import_asset(folder, sd, params)
    log(f"import {src} -> {ok}")
    eal.save_directory(DST, only_if_is_dirty=True, recursive=True)


def listing(folder):
    out = {}
    for a in eal.list_assets(folder, recursive=True, include_folder=False):
        cls = str(eal.find_asset_data(a).asset_class_path.asset_name)
        out.setdefault(cls, []).append(a.split(".")[0])
    return out


def tidy_anims(folder, prefix):
    """Move the clips up out of the importer's SkeletalMeshes subfolder and drop the long pack prefix."""
    for a in eal.list_assets(folder, recursive=True, include_folder=False):
        p = a.split(".")[0]
        if str(eal.find_asset_data(a).asset_class_path.asset_name) != "AnimSequence":
            continue
        n = p.split("/")[-1].replace(prefix + "_Standard", prefix + "_")
        dst = f"{folder}/{n}"
        if p != dst:
            eal.rename_asset(p, dst)
    eal.save_directory(folder, only_if_is_dirty=True, recursive=True)


try:
    if eal.does_directory_exist(DST):
        eal.delete_directory(DST)
    run_import(GLB, DST, pipeline("PL_TerenUBC", DST))
    found = listing(DST)
    for cls, names in found.items():
        log(f"{cls} ({len(names)}): {names[:12]}")
    skm = unreal.load_asset(found["SkeletalMesh"][0])
    skel = skm.skeleton
    log(f"mesh {skm.get_path_name()} skeleton {skel.get_path_name()} bones={skm.get_editor_property('skeleton').get_path_name()}")
    run_import(UAL2, ANIM, pipeline("PL_UAL2_OnTeren", ANIM, skeleton=skel, anims=True, only_anims=True))
    tidy_anims(ANIM, "UAL2")
    A1 = DST + "/Anim/UAL1"
    run_import(UAL1, A1, pipeline("PL_UAL1_OnTeren", A1, skeleton=skel, anims=True, only_anims=True))
    tidy_anims(A1, "UAL1")
    for cls, names in listing(A1).items():
        log(f"UAL1 {cls} ({len(names)}): {[n.split('/')[-1] for n in names]}")
    for cls, names in listing(ANIM).items():
        log(f"UAL2 {cls} ({len(names)}): {[n.split('/')[-1] for n in names]}")
    log("DONE")
except Exception:
    log("FAILED " + traceback.format_exc())
