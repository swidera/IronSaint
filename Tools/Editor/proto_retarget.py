"""Varrum prototype: retarget Unreal's bundled mannequin mocap (idle/walk/jog/dash/unarmed attacks/deaths + ABP_Unarmed)
onto the MetaHuman body skeleton used by Teren. Auto-generated IK rigs + retargeter, then batch duplicate-and-retarget.
Output: /Game/Varrum/Prototype/Anim (retargeted copies, prefix MH_). Log: Saved/Logs/proto_retarget.txt"""
import traceback
import unreal

LOG = "C:/Users/alext/IronSaint/Saved/Logs/proto_retarget.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


OUT = "/Game/Varrum/Prototype/Anim"
RIGS = "/Game/Varrum/Prototype/Rigs"
SRC_MESH = "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple"
TGT_MESH = "/Game/Varrum/Characters/Teren/MetaHuman/Built/Teren/Body/SKM_MHC_Teren_BodyMesh"
ANIMS = "/Game/Characters/Mannequins/Anims"

eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()


def make_ik_rig(name, mesh):
    path = f"{RIGS}/{name}"
    rig = unreal.load_asset(path) if eal.does_asset_exist(path) else \
        at.create_asset(name, RIGS, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    c = unreal.IKRigController.get_controller(rig)
    c.set_skeletal_mesh(mesh)
    ok = c.apply_auto_generated_retarget_definition()
    try:
        c.apply_auto_fbik()
    except Exception as ex:
        log(f"  auto fbik ({name}): {ex}")
    chains = [str(ch.chain_name) for ch in c.get_retarget_chains()]
    log(f"IK rig {name}: auto={ok} root={c.get_retarget_root()} chains={chains}")
    eal.save_loaded_asset(rig)
    return rig


try:
    src_mesh = unreal.load_asset(SRC_MESH)
    tgt_mesh = unreal.load_asset(TGT_MESH)
    log(f"src skel={src_mesh.skeleton.get_path_name()} tgt skel={tgt_mesh.skeleton.get_path_name()}")
    src_rig = make_ik_rig("IK_Manny_Auto", src_mesh)
    tgt_rig = make_ik_rig("IK_MetaHuman_Auto", tgt_mesh)

    rtg_path = f"{RIGS}/RTG_Manny_To_MetaHuman"
    rtg = unreal.load_asset(rtg_path) if eal.does_asset_exist(rtg_path) else \
        at.create_asset("RTG_Manny_To_MetaHuman", RIGS, unreal.IKRetargeter, unreal.IKRetargetFactory())
    rc = unreal.IKRetargeterController.get_controller(rtg)
    rc.remove_all_ops()
    log("retargeter controller fns: " + " ".join(a for a in dir(rc) if not a.startswith('_')))
    SRC, TGT = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET
    rc.set_ik_rig(SRC, src_rig)
    rc.set_ik_rig(TGT, tgt_rig)
    rc.set_preview_mesh(SRC, src_mesh)
    rc.set_preview_mesh(TGT, tgt_mesh)
    if hasattr(rc, "add_default_ops"):
        rc.add_default_ops()
        log("added default ops")
    if hasattr(rc, "assign_ik_rig_to_all_ops"):
        rc.assign_ik_rig_to_all_ops(SRC, src_rig)
        rc.assign_ik_rig_to_all_ops(TGT, tgt_rig)
    try:
        rc.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
    except Exception as ex:
        log(f"auto_map_chains: {ex}")
    # MetaHuman bind pose is an A-pose, Manny's is an A-pose too; align target to source with auto-align if offered.
    for fn in ["auto_align_all_bones"]:
        if hasattr(rc, fn):
            try:
                getattr(rc, fn)(TGT)
                log(f"{fn} ok")
            except Exception as ex:
                log(f"{fn}: {ex}")
    eal.save_loaded_asset(rtg)
    log("retargeter saved")

    # Gather sources: unarmed set + deaths + ABP_Unarmed (batch op remaps the ABP's references to the copies).
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    picked = []
    for folder in [f"{ANIMS}/Unarmed", f"{ANIMS}/Death"]:
        for ad in reg.get_assets_by_path(folder, recursive=True):
            cls = str(ad.asset_class_path.asset_name)
            if cls in ("AnimSequence", "BlendSpace", "AnimBlueprint", "AnimMontage"):
                picked.append(ad)
    log(f"retargeting {len(picked)} assets: {[str(a.asset_name) for a in picked]}")
    bo = unreal.IKRetargetBatchOperation
    log(bo.duplicate_and_retarget.__doc__)
    res = bo.duplicate_and_retarget(picked, src_mesh, tgt_mesh, rtg, search="", replace="", prefix="MH_", suffix="", target_path=OUT, include_referenced_assets=True)
    log(f"batch returned {len(res) if res else res}")
    # Move outputs into OUT
    moved = 0
    for ad in res or []:
        p = str(ad.package_name)
        name = str(ad.asset_name)
        dst = f"{OUT}/{name}"
        if p != dst:
            if eal.does_asset_exist(dst):
                eal.delete_asset(dst)
            if eal.rename_asset(p, dst):
                moved += 1
        log(f"  out {name} ({ad.asset_class_path.asset_name}) at {dst}")
    log(f"moved {moved}")
    eal.save_directory(OUT, only_if_is_dirty=False, recursive=True)
    log("DONE")
except Exception:
    log("FAILED " + traceback.format_exc())
