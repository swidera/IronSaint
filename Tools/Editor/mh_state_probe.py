"""Varrum: log whether MHC_Teren can be assembled (rig + textures present). Read-only, no cloud calls."""
import unreal
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
ch = unreal.load_asset("/Game/Varrum/Characters/Teren/MetaHuman/MHC_Teren")
sub.try_add_object_to_edit(ch)
ok = sub.can_build_meta_human(ch, True)
open("C:/Users/alext/IronSaint/Saved/Logs/mh_state_probe.txt", "w").write(f"can_build={ok} hires={ch.has_high_resolution_textures}\n")
sub.remove_object_to_edit(ch)
