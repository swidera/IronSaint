"""Varrum: dump face landmarks of a MetaHuman Character (read-only). Env MH_ASSET. Out: Saved/MH/landmarks.csv"""
import os
import unreal
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
ch = unreal.load_asset(os.environ.get("MH_ASSET", "/Game/Varrum/Characters/Teren/MetaHuman/_Scratch/MHC_T_A"))
sub.try_add_object_to_edit(ch)
try:
    lm = sub.get_face_landmarks(character=ch)
    with open("C:/Users/alext/IronSaint/Saved/MH/landmarks.csv", "w") as f:
        f.write("i,x,y,z\n")
        for i, v in enumerate(lm):
            f.write(f"{i},{v.x:.3f},{v.y:.3f},{v.z:.3f}\n")
finally:
    sub.remove_object_to_edit(ch)
