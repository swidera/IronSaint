"""Varrum: post-assembly setup of the built MetaHuman Teren (idempotent; headless, run_editor_script.ps1).
- 16 GB profile: cap every built texture at 2048 (max_texture_size; set 0 to raise later), log LOD/triangle counts.
- Hair/brows: force hair cards (no strands) on every groom LOD.
- Export the body skeletal mesh to Art/Export/Characters/Teren/MH/SKM_Teren_MH_Body.fbx for the Blender gear refit.
- Make A_Teren_MH_Stand: one-frame relaxed stand (arms lowered from the A-pose) on the body skeleton.
Log: Saved/Logs/mh_teren_post.txt"""
import math, os
import unreal

BUILT = "/Game/Varrum/Characters/Teren/MetaHuman/Built/Teren"
BODY = f"{BUILT}/Body/SKM_MHC_Teren_BodyMesh"
FACE = f"{BUILT}/Face/SKM_MHC_Teren_FaceMesh"
FBX = "C:/Users/alext/IronSaint/Art/Export/Characters/Teren/MH/SKM_Teren_MH_Body.fbx"
MAX_TEX = int(os.environ.get("MH_MAX_TEX", "2048"))
LOG = "C:/Users/alext/IronSaint/Saved/Logs/mh_teren_post.txt"
open(LOG, "w").close()
eal = unreal.EditorAssetLibrary


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")
    unreal.log(f"MH_POST {m}")


# ---------------------------------------------------------------- textures
for path in eal.list_assets(BUILT, recursive=True, include_folder=False):
    a = eal.find_asset_data(path)
    if str(a.asset_class_path.asset_name) != "Texture2D":
        continue
    t = unreal.load_asset(path)
    x = t.blueprint_get_size_x()
    if x > MAX_TEX and t.get_editor_property("max_texture_size") != MAX_TEX:
        t.set_editor_property("max_texture_size", MAX_TEX)
        eal.save_loaded_asset(t)
        log(f"capped {path} {x} -> {MAX_TEX}")

# ---------------------------------------------------------------- mesh info
for p in (BODY, FACE):
    sk = unreal.load_asset(p)
    try:
        lods = sk.get_editor_property("lod_info")
        log(f"{p}: {len(lods)} LODs")
    except Exception as ex:
        log(f"{p}: lod info {ex}")
    try:
        for i in range(8):
            n = unreal.SkeletalMeshEditorSubsystem.get_num_verts(sk, i) if hasattr(unreal, "SkeletalMeshEditorSubsystem") else None
            if not n:
                break
            log(f"  LOD{i} verts={n}")
    except Exception as ex:
        sme = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
        try:
            for i in range(sme.get_lod_count(sk)):
                log(f"  LOD{i} verts={sme.get_num_verts(sk, i)}")
        except Exception as ex2:
            log(f"  verts: {ex2}")
    try:
        log(f"  post_process_anim_bp={sk.get_editor_property('post_process_anim_blueprint')} skeleton={sk.skeleton.get_path_name()}")
    except Exception as ex:
        log(f"  ppbp: {ex}")

# ---------------------------------------------------------------- grooms -> cards only
for path in eal.list_assets(f"{BUILT}/Grooms", recursive=False, include_folder=False):
    a = eal.find_asset_data(path)
    if str(a.asset_class_path.asset_name) != "GroomAsset":
        continue
    g = unreal.load_asset(path)
    try:
        groups = g.get_editor_property("hair_groups_lod")
        changed = False
        desc = []
        for grp in groups:
            lods = grp.get_editor_property("lods")
            for li, l in enumerate(lods):
                gt = l.get_editor_property("geometry_type")
                desc.append(f"{li}:{gt}")
                if gt == unreal.GroomGeometryType.STRANDS:
                    l.set_editor_property("geometry_type", unreal.GroomGeometryType.CARDS)
                    changed = True
            grp.set_editor_property("lods", lods)
        if changed:
            g.set_editor_property("hair_groups_lod", groups)
            eal.save_loaded_asset(g)
        log(f"groom {path}: lods {desc} -> cards={changed}")
    except Exception as ex:
        log(f"groom {path}: {ex}; props {[p for p in dir(g) if 'lod' in p.lower() or 'card' in p.lower()]}")


# ---------------------------------------------------------------- skin materials: smoother JRPG skin (less micro/pore/cavity detail)
mel = unreal.MaterialEditingLibrary
SOFT = (("micro", 0.35), ("pore", 0.35), ("cavity", 0.5), ("detail", 0.5))
for path in eal.list_assets(BUILT, recursive=True, include_folder=False):
    a = eal.find_asset_data(path)
    if str(a.asset_class_path.asset_name) not in ("MaterialInstanceConstant",):
        continue
    mi = unreal.load_asset(path)
    try:
        sn = [str(n) for n in mel.get_scalar_parameter_names(mi)]
        tn = [str(n) for n in mel.get_texture_parameter_names(mi)]
    except Exception as ex:
        log(f"mi {path}: {ex}"); continue
    log(f"mi {path}: scalars {sn} textures {tn}")
    if "Skin" not in path and "MI_Body" not in path:   # face/body skin only (not eyes or teeth); NOT idempotent: run once per build
        continue
    changed = []
    for n in sn:
        low = n.lower()
        for key, k in SOFT:
            if key in low and "til" not in low and ("normal" in low or "strength" in low or "intensity" in low or "amount" in low or "scale" in low):
                v = mel.get_material_instance_scalar_parameter_value(mi, n)
                if v:
                    mel.set_material_instance_scalar_parameter_value(mi, n, v * k)
                    changed.append(f"{n} {v:.3f}->{v * k:.3f}")
                break
    if changed:
        mel.update_material_instance(mi)
        eal.save_loaded_asset(mi)
        log(f"  softened: {changed}")
# ---------------------------------------------------------------- FBX export of the body
os.makedirs(os.path.dirname(FBX), exist_ok=True)
body = unreal.load_asset(BODY)
task = unreal.AssetExportTask()
task.object = body
task.filename = FBX
task.automated = True
task.replace_identical = True
task.prompt = False
opt = unreal.FbxExportOption()
for k, v in (("ascii", False), ("level_of_detail", False), ("collision", False), ("export_morph_targets", False), ("vertex_color", False)):
    try:
        opt.set_editor_property(k, v)
    except Exception:
        pass
task.options = opt
log(f"fbx export: {unreal.Exporter.run_asset_export_task(task)} -> {FBX}")
import runpy as _rp
_rp.run_path("C:/Users/alext/IronSaint/Tools/Editor/mh_export_fbx.py")   # body again + face (neck) for Tools/Blender/mh_clothes.py
log("face fbx exported")

# ---------------------------------------------------------------- relaxed stand pose
skel = body.skeleton
DST = f"{BUILT}/Anim"
path = f"{DST}/A_Teren_MH_Stand"
if eal.does_asset_exist(path):
    eal.delete_asset(path)


def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def qinv(q):
    return (-q[0], -q[1], -q[2], q[3])


def qrot(q, v):
    return qmul(qmul(q, (v[0], v[1], v[2], 0.0)), qinv(q))[:3]


def T(q):
    return (q.x, q.y, q.z, q.w)


APE = unreal.AnimPoseExtensions
ref = APE.get_reference_pose(skel)
fac = unreal.AnimSequenceFactory()
fac.set_editor_property("target_skeleton", skel)
fac.set_editor_property("preview_skeletal_mesh", body)
eal.make_directory(DST)
seq = unreal.AssetToolsHelpers.get_asset_tools().create_asset("A_Teren_MH_Stand", DST, None, fac)
ctrl = seq.get_editor_property("controller")
ctrl.open_bracket(unreal.Text("pose"), False)
ctrl.set_frame_rate(unreal.FrameRate(30, 1), False)
ctrl.set_number_of_frames(unreal.FrameNumber(1), False)


def lower(bone, child, target_deg):
    """rotate bone (in world) so its direction to child sits target_deg from straight down"""
    wu = APE.get_bone_pose(ref, bone, unreal.AnimPoseSpaces.WORLD)
    wl = APE.get_bone_pose(ref, child, unreal.AnimPoseSpaces.WORLD)
    lu = APE.get_bone_pose(ref, bone, unreal.AnimPoseSpaces.LOCAL)
    v = (wl.translation.x - wu.translation.x, wl.translation.y - wu.translation.y, wl.translation.z - wu.translation.z)
    ln = math.sqrt(sum(c * c for c in v)); v = tuple(c / ln for c in v)
    down = (0.0, 0.0, -1.0)
    ang = math.acos(max(-1.0, min(1.0, -v[2])))
    n = (v[1] * down[2] - v[2] * down[1], v[2] * down[0] - v[0] * down[2], v[0] * down[1] - v[1] * down[0])
    nl = math.sqrt(sum(c * c for c in n)) or 1.0; n = tuple(c / nl for c in n)
    a = ang - math.radians(target_deg)
    d = (n[0] * math.sin(a / 2), n[1] * math.sin(a / 2), n[2] * math.sin(a / 2), math.cos(a / 2))
    if qrot(d, v)[2] > v[2]:
        d = (-d[0], -d[1], -d[2], d[3])
    qw, ql = T(wu.rotation), T(lu.rotation)
    qp = qmul(qw, qinv(ql))
    q = unreal.Quat(*qmul(qinv(qp), qmul(d, qw)))
    try:
        ctrl.add_bone_curve(bone, False)
    except Exception:
        ctrl.insert_bone_track(bone, -1, False)
    ctrl.set_bone_track_keys(bone, [lu.translation, lu.translation], [q, q], [lu.scale3d, lu.scale3d], False)
    log(f"pose {bone}: {math.degrees(ang):.1f} deg -> {target_deg}")


for s in ("l", "r"):
    lower(f"upperarm_{s}", f"lowerarm_{s}", float(os.environ.get("MH_ARM_DEG", "13")))
ctrl.close_bracket(False)
eal.save_loaded_asset(seq)
log("DONE")
