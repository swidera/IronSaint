"""Varrum: log every body constraint of a MetaHuman Character (read-only). Env MH_ASSET. Log Saved/Logs/mh_body_probe.txt"""
import os
import unreal
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
ch = unreal.load_asset(os.environ.get("MH_ASSET", "/Game/Varrum/Characters/Teren/MetaHuman/MHC_Teren"))
sub.try_add_object_to_edit(ch)
with open("C:/Users/alext/IronSaint/Saved/Logs/mh_body_probe.txt", "w") as f:
    for c in sub.get_body_constraints(character=ch, scale_measurement_ranges_with_height=False):
        f.write(f"{c.name}: active={c.is_active} target={c.target_measurement:.1f} range=[{c.min_measurement:.1f}..{c.max_measurement:.1f}]\n")
    f.write(f"fixed_body_type={ch.fixed_body_type}\n")
sub.remove_object_to_edit(ch)
