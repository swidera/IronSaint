"""Varrum prototype: import Quaternius Universal Animation Library 2 (CC0, Art/ThirdParty/Quaternius) into
/Game/Varrum/Prototype/UAL2 with Quaternius's recommended settings (skeleton None, import animations,
bake at 30 Hz, snap to closest frame). Non-root-motion file. Log: Saved/Logs/proto_ual2_import.txt"""
import traceback
import unreal

LOG = "C:/Users/alext/IronSaint/Saved/Logs/proto_ual2_import.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


SRC = "C:/Users/alext/IronSaint/Art/ThirdParty/Quaternius/UAL2_Standard/UAL2_Standard.glb"
DST = "/Game/Varrum/Prototype/UAL2"
PIPE = "/Game/Varrum/Prototype/UAL2/PL_UAL2_GLTFAssets"
eal = unreal.EditorAssetLibrary
try:
    base = None
    for p in ("/Interchange/Pipelines/DefaultGLTFAssetsPipeline.DefaultGLTFAssetsPipeline",
              "/Interchange/Pipelines/DefaultAssetsPipeline.DefaultAssetsPipeline"):
        base = unreal.load_object(None, p)
        if base:
            break
    log(f"base pipeline: {base}")
    if eal.does_asset_exist(PIPE):
        pl = unreal.load_asset(PIPE)
    else:
        pl = unreal.AssetToolsHelpers.get_asset_tools().duplicate_asset(PIPE.split("/")[-1], DST, base)
    log(f"pipeline class: {pl.get_class().get_name()}")
    common = pl.get_editor_property("common_skeletal_meshes_and_animations_properties")
    common.set_editor_property("skeleton", None)
    common.set_editor_property("import_only_animations", False)
    anim = pl.get_editor_property("animation_pipeline")
    for k, v in (("import_animations", True), ("import_bone_tracks", True),
                 ("use30hz_to_bake_bone_animation", True), ("snap_to_closest_frame_boundary", True)):
        try:
            anim.set_editor_property(k, v)
            log(f"set {k}={v}")
        except Exception as ex:
            log(f"anim prop {k}: {ex}")
    eal.save_loaded_asset(pl)

    params = unreal.ImportAssetParameters()
    params.is_automated = True
    params.override_pipelines = [unreal.SoftObjectPath(PIPE + "." + PIPE.split("/")[-1])]
    src = unreal.InterchangeManager.create_source_data(SRC)
    mgr = unreal.InterchangeManager.get_interchange_manager_scripted()
    ok = mgr.import_asset(DST, src, params)
    log(f"import_asset -> {ok}")
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    assets = eal.list_assets(DST, recursive=True, include_folder=False)
    kinds = {}
    for a in assets:
        cls = str(eal.find_asset_data(a).asset_class_path.asset_name)
        kinds.setdefault(cls, []).append(a.split(".")[0].split("/")[-1])
    for cls, names in kinds.items():
        log(f"{cls} ({len(names)}): {', '.join(sorted(names))}")
    log("DONE")
except Exception:
    log("FAILED " + traceback.format_exc())
