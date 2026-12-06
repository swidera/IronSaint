"""Varrum: read-only probe of eye colour data: built eye MIs (params) and MHC_Teren eyes settings. Log: Saved/Logs/mh_eye_probe.txt"""
import unreal
L = open("C:/Users/alext/IronSaint/Saved/Logs/mh_eye_probe.txt", "w")
mel = unreal.MaterialEditingLibrary
B = "/Game/Varrum/Characters/Teren/MetaHuman/Built/Teren/Face/Materials/"
for n in ("MI_EyeL_Baked", "MI_EyeR_Baked"):
    mi = unreal.load_asset(B + n)
    L.write(f"== {n} parent {mi.get_editor_property('parent').get_path_name()} base {mi.get_base_material().get_path_name()}\n")
    for nm in mel.get_scalar_parameter_names(mi):
        L.write(f"  s {nm} = {mel.get_material_instance_scalar_parameter_value(mi, nm)}\n")
    for nm in mel.get_vector_parameter_names(mi):
        L.write(f"  v {nm} = {mel.get_material_instance_vector_parameter_value(mi, nm)}\n")
    for nm in mel.get_texture_parameter_names(mi):
        t = mel.get_material_instance_texture_parameter_value(mi, nm)
        L.write(f"  t {nm} = {t.get_path_name() if t else None}\n")
    for nm in mel.get_static_switch_parameter_names(mi):
        L.write(f"  sw {nm} = {mel.get_material_instance_static_switch_parameter_value(mi, nm)}\n")
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
ch = unreal.load_asset("/Game/Varrum/Characters/Teren/MetaHuman/MHC_Teren")
sub.try_add_object_to_edit(ch)
L.write(f"can_build={sub.can_build_meta_human(ch, True)}\n")
es = ch.eyes_settings
def dump(o, pre, depth=0):
    for a in dir(o):
        if a.startswith("_"): continue
        try: v = getattr(o, a)
        except Exception: continue
        if callable(v): continue
        if depth < 3 and hasattr(v, "__dir__") and type(v).__module__ == "unreal" and not isinstance(v, (int, float, str, bool)) and "Struct" in str(type(v).__mro__):
            L.write(f"{pre}{a}: {type(v).__name__}\n"); dump(v, pre + "  ", depth + 1)
        else:
            L.write(f"{pre}{a} = {v}\n")
dump(es.eye_left, "  L.")
L.write("eyes settings attrs: " + " ".join(a for a in dir(es) if not a.startswith("_")) + "\n")
sub.remove_object_to_edit(ch)
L.close()
