"""Probe the showcase map and sequence: actors, bindings and whether they resolve. Log: Saved/Logs/ubc_showcase_probe.txt"""
import traceback
import unreal

LOG = "C:/Users/alext/IronSaint/Saved/Logs/ubc_showcase_probe.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


try:
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    les.load_level("/Game/Varrum/Characters/Teren_UBC/Showcase/L_Teren_UBC_Showcase")
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        log(f"actor {a.get_actor_label()} {a.get_class().get_name()} at {a.get_actor_location()}")
    seq = unreal.load_asset("/Game/Varrum/Characters/Teren_UBC/Showcase/LS_Teren_UBC_Showcase")
    world = unreal.EditorLevelLibrary.get_editor_world()
    for b in seq.get_bindings():
        objs = seq.locate_bound_objects(b, world) if hasattr(seq, "locate_bound_objects") else "?"
        log(f"binding {b.get_display_name()} id={b.get_id()} objs={objs}")
        for t in b.get_tracks():
            for s in t.get_sections():
                log(f"   {t.get_class().get_name()} {s.get_start_frame()}..{s.get_end_frame()}")
    for t in seq.get_tracks():
        log(f"seq track {t.get_class().get_name()}")
        for s in t.get_sections():
            try:
                log(f"   cut {s.get_start_frame()}..{s.get_end_frame()} cam={s.get_camera_binding_id()}")
            except Exception as ex:
                log(f"   {ex}")
except Exception:
    log("FAILED " + traceback.format_exc())
