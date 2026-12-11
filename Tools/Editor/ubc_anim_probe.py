import traceback, unreal
LOG = "C:/Users/alext/IronSaint/Saved/Logs/ubc_anim_probe.txt"
open(LOG, "w").close()
def log(m):
    with open(LOG, "a") as f: f.write(str(m) + "\n")
try:
    mesh = unreal.load_asset("/Game/Varrum/Characters/Teren_UBC/Teren_UBC/SkeletalMeshes/Teren_UBC")
    log(f"mesh skel {mesh.skeleton.get_path_name()}")
    for p in ("/Game/Varrum/Characters/Teren_UBC/Anim/UAL1/UAL1_Walk_Loop", "/Game/Varrum/Characters/Teren_UBC/Anim/UAL2/UAL2_Sword_Regular_Combo"):
        a = unreal.load_asset(p)
        log(f"{p.split('/')[-1]} skel={a.get_editor_property('skeleton').get_path_name()} len={a.get_play_length()}")
        AL = unreal.AnimationLibrary
        try:
            names = AL.get_animation_track_names(a)
            log(f"  tracks {len(names)} {[str(n) for n in names][:8]}")
        except Exception as ex:
            log(f"  tracks err {ex}")
        try:
            log(f"  frames {AL.get_num_frames(a)}")
        except Exception as ex:
            log(f"  frames err {ex}")
        try:
            t = unreal.AnimPose()
            log(f"  pose spine_02 @0.3: {AL.get_bone_pose_for_time(a, 'spine_02', 0.3, False)}")
            log(f"  pose upperarm_l @0.3: {AL.get_bone_pose_for_time(a, 'upperarm_l', 0.3, False)}")
        except Exception as ex:
            log(f"  pose err {ex}")
    sk = mesh.skeleton
    log(f"skeleton bones: {[str(sk.get_bone_name(i)) for i in range(min(8, sk.get_num_bones() if hasattr(sk,'get_num_bones') else 0))]}")
    refn = unreal.SkeletalMeshEditorSubsystem if hasattr(unreal, 'SkeletalMeshEditorSubsystem') else None
except Exception:
    log("FAILED " + traceback.format_exc())
