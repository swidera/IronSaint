"""Varrum: read-only check of MHC_Teren's rig vs its edited state (no cloud calls).
Duplicates MHC_Teren to _Scratch/MHC_T_Unrig, removes the face rig there and asks whether it can still be assembled.
Log: Saved/Logs/mh_rig_probe.txt"""
import unreal

LOG = "C:/Users/alext/IronSaint/Saved/Logs/mh_rig_probe.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
eal = unreal.EditorAssetLibrary
SRC = "/Game/Varrum/Characters/Teren/MetaHuman/MHC_Teren"
DST = "/Game/Varrum/Characters/Teren/MetaHuman/_Scratch/MHC_T_Unrig"
ch = unreal.load_asset(SRC)
sub.try_add_object_to_edit(ch)
log(f"MHC_Teren can_build={sub.can_build_meta_human(ch, True)}")
try:
    log(f"rig type={ch.get_editor_property('rig_type') if hasattr(ch, 'rig_type') else '?'}")
except Exception as ex:
    log(f"rig_type: {ex}")
log("char props: " + " ".join(p for p in dir(ch) if 'rig' in p.lower() or 'dna' in p.lower() or 'dirty' in p.lower()))
log("sub props: " + " ".join(p for p in dir(sub) if 'rig' in p.lower() or 'dna' in p.lower() or 'body' in p.lower()))
sub.remove_object_to_edit(ch)
if eal.does_asset_exist(DST):
    eal.delete_asset(DST)
dup = eal.duplicate_asset(SRC, DST)
sub.try_add_object_to_edit(dup)
try:
    log(f"copy before unrig: can_build={sub.can_build_meta_human(dup, True)}")
    sub.remove_face_rig(dup)
    log(f"unrigged copy: can_build={sub.can_build_meta_human(dup, True)}")
except Exception as ex:
    log(f"remove_face_rig: {ex}")
sub.remove_object_to_edit(dup)
eal.save_loaded_asset(dup)
log("DONE")
