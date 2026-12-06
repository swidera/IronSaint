"""Varrum prototype: read-only probe. Can MHC_Teren_Base be assembled? What skeleton do built MetaHuman bodies use?
Log: Saved/Logs/proto_probe.txt"""
import unreal

LOG = "C:/Users/alext/IronSaint/Saved/Logs/proto_probe.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
for path in ["/Game/Varrum/Characters/Teren/MetaHuman/MHC_Teren_Base"]:
    ch = unreal.load_asset(path)
    log(f"{path}: class={ch.get_class().get_name()}")
    sub.try_add_object_to_edit(ch)
    try:
        log(f"  can_build={sub.can_build_meta_human(ch, True)} hires={ch.has_high_resolution_textures}")
        for p in ["rig_state", "has_face_dna", "has_body_dna", "is_rigged"]:
            if hasattr(ch, p):
                log(f"  {p}={getattr(ch, p)}")
        for fn in ["get_rigging_state", "is_character_rigged", "get_rig_state"]:
            if hasattr(sub, fn):
                try:
                    log(f"  sub.{fn}={getattr(sub, fn)(ch)}")
                except Exception as ex:
                    log(f"  sub.{fn}: {ex}")
        log("  char attrs: " + " ".join(a for a in dir(ch) if not a.startswith('_') and any(k in a.lower() for k in ['rig', 'dna', 'body', 'texture', 'wardrobe', 'groom', 'skin'])))
    finally:
        sub.remove_object_to_edit(ch)

log("sub fns: " + " ".join(a for a in dir(sub) if not a.startswith('_')))
sk = unreal.load_asset("/Game/Varrum/Characters/Teren/MetaHuman/Built/Teren/Body/SKM_MHC_Teren_BodyMesh")
log(f"old built body skeleton={sk.skeleton.get_path_name() if sk else None}")
log("DONE")
