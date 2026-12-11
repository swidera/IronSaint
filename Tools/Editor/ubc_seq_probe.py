"""Probe sequence keys/ranges. Log: Saved/Logs/ubc_seq_probe.txt"""
import traceback, unreal
LOG = "C:/Users/alext/IronSaint/Saved/Logs/ubc_seq_probe.txt"
open(LOG, "w").close()
def log(m):
    with open(LOG, "a") as f: f.write(str(m) + "\n")
try:
    seq = unreal.load_asset("/Game/Varrum/Characters/Teren_UBC/Showcase/LS_Teren_UBC_Showcase")
    log(f"display {seq.get_display_rate()} tick {seq.get_tick_resolution()} play {seq.get_playback_start()}..{seq.get_playback_end()}")
    for b in seq.get_bindings():
        log(f"binding {b.get_display_name()} possessed={b.get_possessed_object_class() if hasattr(b,'get_possessed_object_class') else '?'}")
        try:
            tmpl = b.get_object_template()
            log(f"  template {tmpl} {tmpl.get_class().get_name() if tmpl else None}")
            if tmpl and hasattr(tmpl, 'skeletal_mesh_component'):
                c = tmpl.skeletal_mesh_component
                log(f"  mesh {c.get_skeletal_mesh_asset()} mode {c.get_editor_property('animation_mode')} mob {c.get_editor_property('mobility')}")
        except Exception as ex:
            log(f"  tmpl err {ex}")
        for t in b.get_tracks():
            for s in t.get_sections():
                try:
                    r = f"{s.get_start_frame()}..{s.get_end_frame()}"
                except Exception:
                    r = "inf"
                if isinstance(s, unreal.MovieSceneSkeletalAnimationSection):
                    log(f"  anim {r} row {s.get_row_index()} {s.get_editor_property('params').get_editor_property('animation').get_name()}")
                elif isinstance(s, unreal.MovieScene3DTransformSection):
                    for ch in s.get_all_channels()[:6]:
                        log(f"  {ch.get_name()} {[(k.get_time().frame_number.value, round(k.get_value(),1)) for k in ch.get_keys()][:6]}")
                else:
                    log(f"  {s.get_class().get_name()} {r}")
except Exception:
    log("FAILED " + traceback.format_exc())
