"""Varrum prototype: brown hair for the playable Teren only.
The MHC_Teren_Base build's scalp-hair material carries a yellow dye, 50% grey (WhiteAmount), light ombre tips and
highlights, which reads platinum in game. Alex wants Teren brown, so BP_Teren_Proto gets its own copies with those
switched off; the MHC and its BuiltBase output are not touched. Delete /Game/Varrum/Prototype/Materials/Hair to undo
(then rerun proto_scene.py). Log: Saved/Logs/proto_hair.txt"""
import traceback
import unreal

LOG = "C:/Users/alext/IronSaint/Saved/Logs/proto_hair.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


eal = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
SRC = "/Game/Varrum/Characters/Teren/MetaHuman/BuiltBase/Teren/Grooms"
DST = "/Game/Varrum/Prototype/Materials/Hair"
BP = "/Game/Varrum/Prototype/Blueprints/BP_Teren_Proto"
try:
    made = {}
    for n in ("MI_WI_Hair_S_SweptUp_Hair", "MI_WI_Hair_S_SweptUp_Hair_Cards", "MI_WI_Hair_S_SweptUp_Hair_Helmet"):
        dst = f"{DST}/{n}_Brown"
        if not eal.does_asset_exist(dst):
            eal.duplicate_asset(f"{SRC}/{n}", dst)
        mi = unreal.load_asset(dst)
        for p, v in (("WhiteAmount", 0.0), ("Ombre", 0.0), ("Highlights", 0.0)):
            MEL.set_material_instance_scalar_parameter_value(mi, p, v)
        MEL.set_material_instance_vector_parameter_value(mi, "hairDye", unreal.LinearColor(1, 1, 1, 0))
        MEL.update_material_instance(mi)
        eal.save_loaded_asset(mi)
        made[f"{SRC}/{n}.{n}"] = mi
        log(f"made {dst}")
    bp = unreal.load_asset(BP)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    SDL = unreal.SubobjectDataBlueprintFunctionLibrary
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = SDL.get_data(h)
        if str(SDL.get_variable_name(d)) == "Hair":
            gc = SDL.get_object(d)
            mats = [made.get(m.get_path_name(), m) if m else m for m in gc.get_editor_property("override_materials")]
            binding = gc.get_editor_property("binding_asset")
            gc.set_editor_property("override_materials", mats)
            # Re-setting materials headless can drop the skin binding (hair then floats off the scalp): put it back.
            gc.set_editor_property("binding_asset", binding or unreal.load_asset(f"{SRC}/Hair_S_SweptUp_Binding"))
            log("Hair override_materials -> " + ", ".join(m.get_path_name() if m else "None" for m in mats))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp)
    log("DONE")
except Exception:
    log("FAILED " + traceback.format_exc())
