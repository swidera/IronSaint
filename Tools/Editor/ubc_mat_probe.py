"""Probe Teren_UBC materials and one sequence section. Log: Saved/Logs/ubc_mat_probe.txt"""
import traceback
import unreal

LOG = "C:/Users/alext/IronSaint/Saved/Logs/ubc_mat_probe.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


try:
    D = "/Game/Varrum/Characters/Teren_UBC/Teren_UBC/Materials/"
    for n in ("MI_Superhero_Male", "MI_Teren_Leather", "MI_Teren_Hair"):
        mi = unreal.load_asset(D + n)
        log(f"{n} parent={mi.get_editor_property('parent').get_path_name()}")
        for p in mi.get_editor_property("texture_parameter_values"):
            log(f"   tex {p.parameter_info.name} = {p.parameter_value.get_path_name() if p.parameter_value else None}")
        for p in mi.get_editor_property("scalar_parameter_values"):
            log(f"   scalar {p.parameter_info.name} = {p.parameter_value}")
        for p in mi.get_editor_property("vector_parameter_values"):
            log(f"   vec {p.parameter_info.name} = {p.parameter_value}")
        sp = mi.get_editor_property("static_parameters") if hasattr(mi, "static_parameters") else None
    seq = unreal.load_asset("/Game/Varrum/Characters/Teren_UBC/Showcase/LS_Teren_UBC_Showcase")
    for b in seq.get_bindings():
        log(f"binding {b.get_display_name()}")
        for t in b.get_tracks():
            for s in t.get_sections():
                if isinstance(s, unreal.MovieSceneSkeletalAnimationSection):
                    p = s.get_editor_property("params")
                    log(f"   anim {p.get_editor_property('animation')}")
                    break
                if isinstance(s, unreal.MovieScene3DTransformSection):
                    for i, ch in enumerate(s.get_all_channels()):
                        log(f"   ch{i} {ch.get_name()} keys={len(ch.get_keys())}")
except Exception:
    log("FAILED " + traceback.format_exc())
