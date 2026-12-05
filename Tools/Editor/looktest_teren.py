"""Varrum look test: import the realistic Teren v4 export as the stand-in human and make a one-pose standing anim.
  /Game/Varrum/LookTest/StandIn/Teren/SK_Teren_v4 (+ skeleton), T_Teren_*, MI_LT_Teren_*, A_LT_Teren_Stand
The anim lowers the arms from the export's A-pose to a relaxed stand (rest pose otherwise). Idempotent.
Source: Art/Export/Characters/Teren (owned by the art lead; read-only here). Normals: flip green (Pipeline.md)."""
import glob, json, math, os
import unreal

SRC = r"C:/Users/alext/IronSaint/Art/Export/Characters/Teren"
DST = "/Game/Varrum/LookTest/StandIn/Teren"
MIDIR = DST
MASTER = "/Game/Varrum/Materials/Master/M_Varrum_PBR"
LOG = r"C:/Users/alext/IronSaint/Saved/Logs/looktest_teren.json"
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
rep = {"errors": []}
for c in ("Interchange.FeatureFlags.Import.FBX 0",):
    unreal.SystemLibrary.execute_console_command(None, c)


def imp(path, name, options=None, force=False):
    p = f"{DST}/{name}"
    if eal.does_asset_exist(p) and not force:
        return unreal.load_asset(p)
    t = unreal.AssetImportTask()
    t.filename, t.destination_path, t.destination_name = path, DST, name
    t.automated, t.replace_existing, t.save = True, True, False
    if options:
        t.options = options
    tools.import_asset_tasks([t])
    return unreal.load_asset(p)


# textures
for f in sorted(glob.glob(SRC + "/Textures/*.png")):
    n = os.path.splitext(os.path.basename(f))[0]
    t = imp(f, n)
    if not t:
        rep["errors"].append("tex " + n); continue
    if n.endswith("_N"):
        t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
        t.set_editor_property("srgb", False)
        t.set_editor_property("flip_green_channel", True)
    elif n.endswith("_ORM"):
        t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        t.set_editor_property("srgb", False)
    eal.save_loaded_asset(t)
    if n in ("T_Teren_Hair_BC", "T_Teren_Eye_BC"):  # second copy as linear mask so the opacity can come from its alpha
        a = imp(f, n.replace("_BC", "_Alpha"))
        a.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        a.set_editor_property("srgb", False)
        eal.save_loaded_asset(a)

# skeletal mesh
ui = unreal.FbxImportUI()
ui.set_editor_property("import_mesh", True)
ui.set_editor_property("import_as_skeletal", True)
ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
ui.set_editor_property("import_materials", False)
ui.set_editor_property("import_textures", False)
ui.set_editor_property("import_animations", False)
ui.set_editor_property("create_physics_asset", False)
sk = imp(SRC + "/SK_Teren_v4.fbx", "SK_Teren_v4", ui)
if sk and not sk.get_editor_property("skeleton") and not eal.does_asset_exist(f"{DST}/SK_Teren_v4_Skeleton"):
    eal.delete_asset(f"{DST}/SK_Teren_v4")
    sk = imp(SRC + "/SK_Teren_v4.fbx", "SK_Teren_v4", ui, force=True)
eal.save_directory(DST)
if not sk:
    raise RuntimeError("Teren import failed")
skel = sk.get_editor_property("skeleton") or unreal.load_asset(f"{DST}/SK_Teren_v4_Skeleton")
rep["slots"] = [str(m.get_editor_property("material_slot_name")) for m in sk.get_editor_property("materials")]
b = sk.get_bounds()
rep["bounds_extent"] = [b.box_extent.x, b.box_extent.y, b.box_extent.z]


def mi(name, params, masked=False):
    p = f"{MIDIR}/{name}"
    inst = unreal.load_asset(p) if eal.does_asset_exist(p) else tools.create_asset(name, MIDIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    inst.set_editor_property("parent", unreal.load_asset(MASTER))
    mel.clear_all_material_instance_parameters(inst)
    for k, v in params.items():
        if isinstance(v, str):
            mel.set_material_instance_texture_parameter_value(inst, k, unreal.load_asset(f"{DST}/{v}"))
        elif isinstance(v, tuple):
            mel.set_material_instance_vector_parameter_value(inst, k, unreal.LinearColor(*v))
        else:
            mel.set_material_instance_scalar_parameter_value(inst, k, float(v))
    if masked:
        ov = inst.get_editor_property("base_property_overrides")
        ov.set_editor_property("override_blend_mode", True); ov.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
        ov.set_editor_property("override_two_sided", True); ov.set_editor_property("two_sided", True)
        inst.set_editor_property("base_property_overrides", ov)
    mel.update_material_instance(inst)
    eal.save_loaded_asset(inst)
    return inst


mats = {
    "skin": mi("MI_LT_Teren_Skin", {"BaseColorMap": "T_Teren_Skin_BC", "NormalMap": "T_Teren_Skin_N", "ARMMap": "T_Teren_Skin_ORM", "Specular": 0.35, "GrimeAmount": 0.0, "MetallicScale": 0.0}),
    "gear": mi("MI_LT_Teren_Gear", {"BaseColorMap": "T_Teren_Gear_BC", "NormalMap": "T_Teren_Gear_N", "ARMMap": "T_Teren_Gear_ORM", "GrimeAmount": 0.0}),
    "hair": mi("MI_LT_Teren_Hair", {"BaseColorMap": "T_Teren_Hair_BC", "NormalMap": "T_Teren_Hair_N", "OpacityMap": "T_Teren_Hair_Alpha", "OpacityUseAlpha": 1.0,
                                    "MetallicScale": 0.0, "RoughnessScale": 0.6, "GrimeAmount": 0.0}, True),
    "eye": mi("MI_LT_Teren_Eye", {"BaseColorMap": "T_Teren_Eye_BC", "MetallicScale": 0.0, "RoughnessScale": 0.15, "GrimeAmount": 0.0,
                                  "OpacityMap": "T_Teren_Eye_Alpha", "OpacityUseAlpha": 1.0}, True),
}
# JRPG-leaning variant: smoother skin, clean gear, glossier hair, warm fresnel rim, slight self-lift (softer shadow side)
RIM = (1.0, 0.62, 0.40, 1)
mi("MI_LT_TerenJ_Skin", {"BaseColorMap": "T_Teren_Skin_BC", "NormalMap": "T_Teren_Skin_N", "ARMMap": "T_Teren_Skin_ORM", "Specular": 0.4,
                         "GrimeAmount": 0.0, "MetallicScale": 0.0, "NormalStrength": 0.15, "RoughnessScale": 1.1, "Brightness": 0.9,
                         "Tint": (1.03, 0.98, 0.95, 1), "SelfLift": 0.03, "RimStrength": 0.25, "RimColor": RIM})
mi("MI_LT_TerenJ_Gear", {"BaseColorMap": "T_Teren_Gear_BC", "NormalMap": "T_Teren_Gear_N", "ARMMap": "T_Teren_Gear_ORM", "GrimeAmount": 0.0,
                         "NormalStrength": 0.8, "RoughnessScale": 0.85, "SelfLift": 0.0, "Tint": (0.78, 0.72, 0.62, 1), "RimStrength": 0.35, "RimColor": RIM})
mi("MI_LT_TerenJ_Hair", {"BaseColorMap": "T_Teren_Hair_BC", "NormalMap": "T_Teren_Hair_N", "OpacityMap": "T_Teren_Hair_Alpha", "OpacityUseAlpha": 1.0,
                         "MetallicScale": 0.0, "RoughnessScale": 0.75, "NormalStrength": 0.35, "Specular": 0.4, "GrimeAmount": 0.0,
                         "SelfLift": 0.04, "RimStrength": 0.7, "RimColor": RIM}, True)
mi("MI_LT_TerenJ_Eye", {"BaseColorMap": "T_Teren_Eye_BC", "MetallicScale": 0.0, "RoughnessScale": 0.05, "GrimeAmount": 0.0,
                        "Brightness": 1.1, "SelfLift": 0.06, "OpacityMap": "T_Teren_Eye_Alpha", "OpacityUseAlpha": 1.0}, True)
smats = sk.get_editor_property("materials")
for m in smats:
    n = str(m.get_editor_property("material_slot_name")).lower()
    key = "hair" if ("hair" in n or "brow" in n or "lash" in n) else "eye" if "eye" in n else "skin" if ("skin" in n or "body" in n or "teeth" in n or "tongue" in n) else "gear"
    m.set_editor_property("material_interface", mats[key])
sk.set_editor_property("materials", smats)
eal.save_loaded_asset(sk)

# --- standing pose anim: rotate both upper arms down toward the body
def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)
def qinv(q):
    return (-q[0], -q[1], -q[2], q[3])
def qrot(q, v):
    p = qmul(qmul(q, (v[0], v[1], v[2], 0.0)), qinv(q))
    return p[:3]
def T(q):
    return (q.x, q.y, q.z, q.w)

APE = unreal.AnimPoseExtensions
ref = APE.get_reference_pose(skel)
def pose(bone, space):
    return APE.get_bone_pose(ref, bone, space)

path = f"{DST}/A_LT_Teren_Stand"
if eal.does_asset_exist(path):
    eal.delete_asset(path)
fac = unreal.AnimSequenceFactory()
fac.set_editor_property("target_skeleton", skel)
try:
    fac.set_editor_property("preview_skeletal_mesh", sk)
except Exception as ex:
    rep["errors"].append(f"preview mesh: {ex}")
try:
    seq = tools.create_asset("A_LT_Teren_Stand", DST, None, fac)
except Exception as ex:
    rep["errors"].append(f"create_asset raised: {str(ex)[:200]}")
    seq = unreal.load_asset(path)
if seq and not seq.get_editor_property("skeleton"):
    try:
        seq.set_editor_property("skeleton", skel)
    except Exception as ex:
        rep["errors"].append(f"set skeleton: {ex}")
rep["seq_skeleton"] = str(seq.get_editor_property("skeleton")) if seq else None
ctrl = seq.get_editor_property("controller")
ctrl.open_bracket(unreal.Text("pose"), False)
rep["ctrl_methods"] = [m for m in dir(ctrl) if not m.startswith("_")]
with open(LOG, "w") as fh:
    json.dump(rep, fh, indent=1)
ctrl.set_frame_rate(unreal.FrameRate(30, 1), False)
ctrl.set_number_of_frames(unreal.FrameNumber(1), False)
rep["arms"] = {}
for side, target_deg in (("l", 9.0), ("r", 9.0)):
    ua, la = f"upperarm_{side}", f"lowerarm_{side}"
    wu, wl, lu = pose(ua, unreal.AnimPoseSpaces.WORLD), pose(la, unreal.AnimPoseSpaces.WORLD), pose(ua, unreal.AnimPoseSpaces.LOCAL)
    v = (wl.translation.x - wu.translation.x, wl.translation.y - wu.translation.y, wl.translation.z - wu.translation.z)
    ln = math.sqrt(sum(c * c for c in v)); v = tuple(c / ln for c in v)
    down = (0.0, 0.0, -1.0)
    ang = math.acos(max(-1.0, min(1.0, -v[2])))
    n = (v[1] * down[2] - v[2] * down[1], v[2] * down[0] - v[0] * down[2], v[0] * down[1] - v[1] * down[0])
    nl = math.sqrt(sum(c * c for c in n)) or 1.0; n = tuple(c / nl for c in n)
    a = ang - math.radians(target_deg)
    d = (n[0] * math.sin(a / 2), n[1] * math.sin(a / 2), n[2] * math.sin(a / 2), math.cos(a / 2))
    if qrot(d, v)[2] > v[2]:  # went up: flip
        d = (-d[0], -d[1], -d[2], d[3])
    qw, ql = T(wu.rotation), T(lu.rotation)
    qp = qmul(qw, qinv(ql))
    new_local = qmul(qinv(qp), qmul(d, qw))
    rep["arms"][side] = {"from_deg": math.degrees(ang), "to_deg": target_deg, "check_z": qrot(d, v)[2]}
    q = unreal.Quat(*new_local)
    try:
        ctrl.add_bone_curve(ua, False)
    except Exception as ex:
        rep["errors"].append(f"add_bone_curve: {ex}")
        try:
            ctrl.insert_bone_track(ua, -1, False)
        except Exception as ex2:
            rep["errors"].append(f"insert_bone_track: {ex2}")
    ctrl.set_bone_track_keys(ua, [lu.translation, lu.translation], [q, q], [lu.scale3d, lu.scale3d], False)
ctrl.close_bracket(False)
eal.save_loaded_asset(seq)
eal.save_directory(DST)
with open(LOG, "w") as fh:
    json.dump(rep, fh, indent=1)
unreal.log("LOOKTEST_TEREN_DONE")









