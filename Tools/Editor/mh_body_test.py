import unreal
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
ch = unreal.load_asset("/Game/Varrum/Characters/Teren/MetaHuman/_Scratch/MHC_T_X2")
out = open("C:/Users/alext/IronSaint/Saved/Logs/mh_body_test.txt", "w")
sub.try_add_object_to_edit(ch)
cons = sub.get_body_constraints(character=ch, scale_measurement_ranges_with_height=False)
for c in cons:
    n = str(c.name)
    if n == "Height":
        c.is_active = True; c.target_measurement = 178.0
    elif n == "Fat":
        c.is_active = True; c.target_measurement = -1.2
    elif n == "Masculine/Feminine":
        c.is_active = True; c.target_measurement = -1.5
    elif n == "Muscularity":
        c.is_active = True; c.target_measurement = 0.9
out.write("set: " + ", ".join(f"{c.name}={c.target_measurement:.1f}/{c.is_active}" for c in cons if c.is_active) + "\n")
sub.set_body_constraints(character=ch, body_constraints=cons)
after = sub.get_body_constraints(character=ch, scale_measurement_ranges_with_height=False)
out.write("after set: " + ", ".join(f"{c.name}={c.target_measurement:.1f}/{c.is_active}" for c in after[:3] + after[-3:]) + "\n")
sub.commit_body_state(character=ch)
after = sub.get_body_constraints(character=ch, scale_measurement_ranges_with_height=False)
out.write("after commit: " + ", ".join(f"{c.name}={c.target_measurement:.1f}/{c.is_active}" for c in after[:3] + after[-3:]) + "\n")
unreal.EditorAssetLibrary.save_loaded_asset(ch, only_if_is_dirty=False)
sub.remove_object_to_edit(ch)
sub.try_add_object_to_edit(ch)
after = sub.get_body_constraints(character=ch, scale_measurement_ranges_with_height=False)
out.write("re-added: " + ", ".join(f"{c.name}={c.target_measurement:.1f}/{c.is_active}" for c in after[:3] + after[-3:]) + "\n")
sub.remove_object_to_edit(ch)
out.close()
