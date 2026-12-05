"""Varrum: read-only probe of the Teren clothes materials. Log: Saved/Logs/mh_mat_probe.txt"""
import unreal
L = open("C:/Users/alext/IronSaint/Saved/Logs/mh_mat_probe.txt", "w")
sk = unreal.load_asset("/Game/Varrum/Characters/Teren/MetaHuman/Built/Teren/Clothes/SK_Teren_MH_Clothes")
for m in sk.get_editor_property("materials"):
    mi = m.get_editor_property("material_interface")
    L.write(f"slot {m.get_editor_property('material_slot_name')} -> {mi.get_path_name() if mi else None}\n")
    if mi:
        base = mi.get_base_material()
        L.write(f"  base {base.get_path_name()} skel={base.get_editor_property('used_with_skeletal_mesh')} morph={base.get_editor_property('used_with_morph_targets')} clothing={base.get_editor_property('used_with_clothing')}\n")
        mel = unreal.MaterialEditingLibrary
        for n in mel.get_texture_parameter_names(mi):
            L.write(f"  tex {n} = {mel.get_material_instance_texture_parameter_value(mi, n)}\n")
st = unreal.load_asset("/Game/Varrum/LookTest/StandIn/Teren/MI_LT_TerenJ_Gear")
L.write(f"standin base skel={st.get_base_material().get_editor_property('used_with_skeletal_mesh')}\n")
try:
    L.write(f"has morphs: {len(sk.get_editor_property('morph_targets'))}\n")
except Exception as ex:
    L.write(f"morphs: {ex}\n")
L.close()
