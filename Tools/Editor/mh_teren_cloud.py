"""Varrum: Epic cloud steps for MHC_Teren (auto-rig, then Download Texture Sources), blocking, then save.
Needs the persisted Epic sign-in from the editor; if login fails headless, it logs that and stops (no retry loop).
Env MH_RIG = joints|full (default full), MH_TEX_RES = 2k|4k (default 2k), MH_ASSET (default MHC_Teren).
Log: Saved/Logs/mh_teren_cloud.txt"""
import os
import unreal

PATH = os.environ.get("MH_ASSET", "/Game/Varrum/Characters/Teren/MetaHuman/MHC_Teren")
LOG = "C:/Users/alext/IronSaint/Saved/Logs/mh_teren_cloud.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")
    unreal.log(f"MH_CLOUD {m}")


sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
ch = unreal.load_asset(PATH)
sub.try_add_object_to_edit(ch)
try:
    rig = unreal.MetaHumanCharacterAutoRiggingRequestParams()
    rig.blocking = True
    rig.report_progress = False
    rig.rig_type = unreal.MetaHumanRigType.JOINTS_ONLY if os.environ.get("MH_RIG", "full") == "joints" else unreal.MetaHumanRigType.JOINTS_AND_BLEND_SHAPES
    if os.environ.get("MH_SKIP_RIG") != "1":
        sub.request_auto_rigging(ch, rig)
        log(f"auto-rig returned ({rig.rig_type})")
    tex = unreal.MetaHumanCharacterTextureRequestParams()
    tex.blocking = True
    tex.report_progress = False
    try:
        res = os.environ.get("MH_TEX_RES", "2k").upper()
        tex.resolution = getattr(unreal.RequestTextureResolution, "RES" + res, getattr(unreal.RequestTextureResolution, "RES_" + res, tex.resolution))
        log(f"texture resolution {tex.resolution}")
    except Exception as ex:
        log(f"texture resolution field: {ex}; fields {[a for a in dir(tex) if not a.startswith('_')]}")
    sub.request_texture_sources(ch, tex)
    log(f"textures returned; has_high_resolution_textures={ch.has_high_resolution_textures}")
    log(f"can_build={sub.can_build_meta_human(ch, True)}")
finally:
    unreal.EditorAssetLibrary.save_loaded_asset(ch, only_if_is_dirty=False)
    sub.remove_object_to_edit(ch)
    log("saved")
