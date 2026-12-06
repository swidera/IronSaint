"""Varrum prototype: retarget the Quaternius UAL2 clips we use (block, hit, sword/shield) onto
- Teren's MetaHuman body (BuiltBase)  -> /Game/Varrum/Prototype/Anim/UAL2/MH_*
- the UE mannequin used by the training dummies (hit reaction) -> /Game/Varrum/Prototype/Anim/UAL2/Manny_*
Auto IK rigs + retargeters like proto_retarget.py. Log: Saved/Logs/proto_ual2_retarget.txt"""
import traceback
import unreal

LOG = "C:/Users/alext/IronSaint/Saved/Logs/proto_ual2_retarget.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


RIGS = "/Game/Varrum/Prototype/Rigs"
OUT = "/Game/Varrum/Prototype/Anim/UAL2"
UAL = "/Game/Varrum/Prototype/UAL2/UAL2_Standard/SkeletalMeshes"
SRC_MESH = f"{UAL}/UAL2_Standard"
MH_MESH = "/Game/Varrum/Characters/Teren/MetaHuman/BuiltBase/Teren/Body/SKM_MHC_Teren_Base_BodyMesh"
MANNY_MESH = "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple"
FOR_MH = ["Sword_Block", "Idle_Shield_Loop", "Idle_Shield_Break", "Hit_Knockback", "Sword_Regular_A", "Sword_Regular_A_Rec",
          "Sword_Regular_B", "Sword_Regular_B_Rec", "Sword_Regular_C", "Sword_Regular_Combo", "Sword_Heavy_Combo",
          "Sword_Dash", "Shield_Dash", "Shield_OneShot", "Melee_Hook", "Melee_Hook_Rec"]
FOR_MANNY = ["Hit_Knockback", "Idle_Shield_Break"]

eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
SRC, TGT = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET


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


def make_rtg(name, src_rig, src_mesh, tgt_rig, tgt_mesh):
    path = f"{RIGS}/{name}"
    rtg = unreal.load_asset(path) if eal.does_asset_exist(path) else \
        at.create_asset(name, RIGS, unreal.IKRetargeter, unreal.IKRetargetFactory())
    rc = unreal.IKRetargeterController.get_controller(rtg)
    rc.remove_all_ops()
    rc.set_ik_rig(SRC, src_rig)
    rc.set_ik_rig(TGT, tgt_rig)
    rc.set_preview_mesh(SRC, src_mesh)
    rc.set_preview_mesh(TGT, tgt_mesh)
    if hasattr(rc, "add_default_ops"):
        rc.add_default_ops()
    if hasattr(rc, "assign_ik_rig_to_all_ops"):
        rc.assign_ik_rig_to_all_ops(SRC, src_rig)
        rc.assign_ik_rig_to_all_ops(TGT, tgt_rig)
    try:
        rc.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
    except Exception as ex:
        log(f"auto_map_chains: {ex}")
    # UAL2 binds in a T-pose; MetaHuman and Manny in an A-pose. Align the target's retarget pose to the source.
    if hasattr(rc, "auto_align_all_bones"):
        try:
            rc.auto_align_all_bones(TGT)
            log(f"{name}: auto_align_all_bones ok")
        except Exception as ex:
            log(f"{name}: auto_align_all_bones: {ex}")
    eal.save_loaded_asset(rtg)
    return rtg


def retarget(names, tgt_mesh, rtg, prefix):
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    picked = []
    for n in names:
        ad = eal.find_asset_data(f"{UAL}/UAL2_Standard{n}")
        if ad and ad.is_valid():
            picked.append(ad)
        else:
            log(f"missing clip {n}")
    res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(
        picked, unreal.load_asset(SRC_MESH), tgt_mesh, rtg, search="UAL2_Standard", replace="", prefix=prefix,
        suffix="", target_path=OUT, include_referenced_assets=False)
    for ad in res or []:
        p, name = str(ad.package_name), str(ad.asset_name)
        dst = f"{OUT}/{name}"
        if p != dst:
            if eal.does_asset_exist(dst):
                eal.delete_asset(dst)
            eal.rename_asset(p, dst)
        a = unreal.load_asset(dst)
        try:
            log(f"  {name}: {a.get_play_length():.2f}s @ {a.get_editor_property('target_frame_rate') if hasattr(a, 'get_editor_property') else '?'}")
        except Exception:
            log(f"  {name}")


try:
    src_mesh = unreal.load_asset(SRC_MESH)
    mh_mesh = unreal.load_asset(MH_MESH)
    manny = unreal.load_asset(MANNY_MESH)
    ual_rig = make_ik_rig("IK_UAL2_Auto", src_mesh)
    mh_rig = make_ik_rig("IK_MetaHumanBase_Auto", mh_mesh)
    manny_rig = unreal.load_asset(f"{RIGS}/IK_Manny_Auto")
    rtg_mh = make_rtg("RTG_UAL2_To_MetaHuman", ual_rig, src_mesh, mh_rig, mh_mesh)
    rtg_manny = make_rtg("RTG_UAL2_To_Manny", ual_rig, src_mesh, manny_rig, manny)
    log("-> MetaHuman")
    retarget(FOR_MH, mh_mesh, rtg_mh, "MH_")
    log("-> Manny")
    retarget(FOR_MANNY, manny, rtg_manny, "Manny_")
    eal.save_directory(OUT, only_if_is_dirty=False, recursive=True)
    log("DONE")
except Exception:
    log("FAILED " + traceback.format_exc())

