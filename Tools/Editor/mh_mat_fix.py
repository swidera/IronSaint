"""Varrum: assign the Teren clothes material instances to SK_Teren_MH_Clothes by slot name (also done in mh_teren_level.py)."""
import unreal
eal = unreal.EditorAssetLibrary
D = "/Game/Varrum/Characters/Teren/MetaHuman/Built/Teren/Clothes"
L = open("C:/Users/alext/IronSaint/Saved/Logs/mh_mat_probe.txt", "w")
sk = unreal.load_asset(f"{D}/SK_Teren_MH_Clothes")
mats = {k: unreal.load_asset(f"{D}/MI_Teren_MH_{k}") for k in ("Tunic", "Leather", "Metal")}
L.write(f"mis {[(k, v.get_path_name() if v else None) for k, v in mats.items()]}\n")
for i, m in enumerate(sk.get_editor_property("materials")):
    n = str(m.get_editor_property("material_slot_name"))
    key = next((k for k in mats if k.lower() in n.lower()), "Tunic")
    sm = unreal.SkeletalMaterial(material_interface=mats[key], material_slot_name=m.get_editor_property("material_slot_name"))
    arr = sk.get_editor_property("materials")
    arr[i] = sm
    sk.set_editor_property("materials", arr)
eal.save_loaded_asset(sk, only_if_is_dirty=False)
for m in sk.get_editor_property("materials"):
    mi = m.get_editor_property("material_interface")
    L.write(f"slot {m.get_editor_property('material_slot_name')} -> {mi.get_path_name() if mi else None}\n")
L.close()
