"""Varrum: assemble MHC_Teren for game use (UE Optimized pipeline) and list what it produced.
Env MH_QUALITY = low|medium|high (default medium). Output: /Game/Varrum/Characters/Teren/MetaHuman/Built (common assets in
/Game/Varrum/Characters/MetaHumanCommon). Log: Saved/Logs/mh_teren_build.txt"""
import os
import unreal

CH = os.environ.get("MH_CHAR", "/Game/Varrum/Characters/Teren/MetaHuman/MHC_Teren")
OUT = os.environ.get("MH_OUT", "/Game/Varrum/Characters/Teren/MetaHuman/Built")
COMMON = "/Game/Varrum/Characters/MetaHumanCommon"
LOG = "C:/Users/alext/IronSaint/Saved/Logs/mh_teren_build.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")
    unreal.log(f"MH_BUILD {m}")


sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
ch = unreal.load_asset(CH)
sub.try_add_object_to_edit(ch)
try:
    log(f"can_build={sub.can_build_meta_human(ch, True)} hires={ch.has_high_resolution_textures}")
    p = unreal.MetaHumanCharacterEditorBuildParameters()
    p.pipeline_type = unreal.MetaHumanDefaultPipelineType.OPTIMIZED
    p.pipeline_quality = getattr(unreal.MetaHumanQualityLevel, os.environ.get("MH_QUALITY", "medium").upper())
    p.absolute_build_path = OUT
    p.common_folder_path = COMMON
    p.name_override = "Teren"
    p.enable_wardrobe_item_validation = False
    try:
        sub.build_meta_human(character=ch, params=p)
    except Exception as ex:  # control-rig copy logs "Cannot break link" errors, which Python raises; assembly still succeeds
        log(f"build raised (checking output anyway): {str(ex)[:300]}")
    log(f"built {p.pipeline_type} {p.pipeline_quality}")
finally:
    sub.remove_object_to_edit(ch)

eal = unreal.EditorAssetLibrary
for path in sorted(list(eal.list_assets(OUT, recursive=True, include_folder=False)) + list(eal.list_assets(COMMON, recursive=True, include_folder=False))):
    a = eal.find_asset_data(path)
    extra = ""
    if str(a.asset_class_path.asset_name) == "SkeletalMesh":
        sk = unreal.load_asset(path)
        try:
            extra = f" LODs={sk.get_lod_num()} skel={sk.skeleton.get_path_name() if sk.skeleton else None}"
        except Exception as ex:
            extra = f" ({ex})"
    elif "Texture" in str(a.asset_class_path.asset_name):
        t = unreal.load_asset(path)
        try:
            extra = f" {t.blueprint_get_size_x()}x{t.blueprint_get_size_y()}"
        except Exception:
            pass
    log(f"{a.asset_class_path.asset_name}: {path}{extra}")
log("DONE")
if os.environ.get("MH_QUIT") == "1":  # full-editor run (run_editor_full.ps1): texture-graph baking needs the real renderer
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.SystemLibrary.quit_editor()
