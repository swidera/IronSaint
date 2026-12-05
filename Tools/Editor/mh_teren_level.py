"""Varrum: put the MetaHuman Teren into L_LookTest_Brannoc_JRPG (idempotent). Full editor: run_editor_full.ps1 + run_py_then_quit.py.
1. import Art/Export/Characters/Teren/MH/SK_Teren_MH_Clothes.fbx (Tools/Blender/mh_clothes.py) on the body skeleton -> Built/Teren/Clothes
   with MI_Teren_MH_Tunic / _Leather / _Metal (M_Varrum_PBR, CC0 hessian and iron maps)
2. level: hide StandIn_Human (asset kept), spawn BP_Teren as Teren_MH at the stand-in spot + gear actor (same stand anim),
   lighting channels 0+1 so the character-only rim/fill lights still hit him
3. Cam 5 grade: camera post-process overrides (cooler, darker, less bloom); softer warm key; Cam_6_TerenFace (3/4 face close-up)
All lights touched are movable and the character is dynamic, so no lightmap re-bake. Log: Saved/Logs/mh_teren_level.txt"""
import math, os
import unreal

ROOT = "C:/Users/alext/IronSaint"
MAP = "/Game/Varrum/Maps/LookTest/L_LookTest_Brannoc_JRPG"
BUILT = "/Game/Varrum/Characters/Teren/MetaHuman/Built/Teren"
GEAR_FBX = f"{ROOT}/Art/Export/Characters/Teren/MH/SK_Teren_MH_Clothes.fbx"
GEAR_DIR = f"{BUILT}/Clothes"
LOG = f"{ROOT}/Saved/Logs/mh_teren_level.txt"
open(LOG, "w").close()
eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")
    unreal.log(f"MH_LEVEL {m}")


body = unreal.load_asset(f"{BUILT}/Body/SKM_MHC_Teren_BodyMesh")
skel = body.skeleton
anim = unreal.load_asset(f"{BUILT}/Anim/A_Teren_MH_Stand")

# ---------------------------------------------------------------- 1. clothes import (built on the MetaHuman body in Blender: Tools/Blender/mh_clothes.py)
unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
ui = unreal.FbxImportUI()
ui.set_editor_property("import_mesh", True)
ui.set_editor_property("import_as_skeletal", True)
ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
ui.set_editor_property("skeleton", skel)
ui.set_editor_property("import_materials", False)
ui.set_editor_property("import_textures", False)
ui.set_editor_property("import_animations", False)
ui.set_editor_property("create_physics_asset", False)
if eal.does_asset_exist(f"{GEAR_DIR}/SK_Teren_MH_Clothes"):
    eal.delete_asset(f"{GEAR_DIR}/SK_Teren_MH_Clothes")
t = unreal.AssetImportTask()
t.filename, t.destination_path, t.destination_name = GEAR_FBX, GEAR_DIR, "SK_Teren_MH_Clothes"
t.automated, t.replace_existing, t.save = True, True, False
t.options = ui
tools.import_asset_tasks([t])
gear = unreal.load_asset(f"{GEAR_DIR}/SK_Teren_MH_Clothes")
if not gear:
    raise RuntimeError("clothes import failed")

# PBR instances of M_Varrum_PBR in the Varrum palette (CC0 Poly Haven maps already in the project)
mel = unreal.MaterialEditingLibrary
TX = "/Game/Varrum/LookTest/Textures"


def mi(name, p):
    path = f"{GEAR_DIR}/{name}"
    inst = unreal.load_asset(path) if eal.does_asset_exist(path) else tools.create_asset(name, GEAR_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    inst.set_editor_property("parent", unreal.load_asset("/Game/Varrum/Materials/Master/M_Varrum_PBR"))
    mel.clear_all_material_instance_parameters(inst)
    for k, v in p.items():
        if isinstance(v, str):
            mel.set_material_instance_texture_parameter_value(inst, k, unreal.load_asset(v))
        elif isinstance(v, tuple):
            mel.set_material_instance_vector_parameter_value(inst, k, unreal.LinearColor(*v))
        else:
            mel.set_material_instance_scalar_parameter_value(inst, k, float(v))
    mel.update_material_instance(inst)
    eal.save_loaded_asset(inst)
    return inst


HES = {"BaseColorMap": f"{TX}/hessian_230/T_hessian_230_diff", "NormalMap": f"{TX}/hessian_230/T_hessian_230_nor_dx", "ARMMap": f"{TX}/hessian_230/T_hessian_230_arm"}
MET = {"BaseColorMap": f"{TX}/rusty_metal_02/T_rusty_metal_02_diff", "NormalMap": f"{TX}/rusty_metal_02/T_rusty_metal_02_nor_dx", "ARMMap": f"{TX}/rusty_metal_02/T_rusty_metal_02_arm"}
MATS = {
    # undyed linen/wool: warm oatmeal, fine weave
    "Tunic": mi("MI_Teren_MH_Tunic", dict(HES, Tint=(1.05, 0.93, 0.78, 1), Desaturation=0.35, UVScale=2.5, NormalStrength=0.5, RoughnessScale=1.0, MetallicScale=0.0, GrimeAmount=0.0)),
    # dark oiled leather: weave colour removed, low normal, a little sheen
    "Leather": mi("MI_Teren_MH_Leather", dict(HES, Tint=(0.30, 0.17, 0.09, 1), Desaturation=0.3, UVScale=5.0, NormalStrength=0.2, RoughnessScale=0.6, MetallicScale=0.0, GrimeAmount=0.0)),
    # dark iron, rust mostly desaturated away
    "Metal": mi("MI_Teren_MH_Metal", dict(MET, Tint=(0.16, 0.15, 0.14, 1), Desaturation=0.7, UVScale=1.5, NormalStrength=0.6, RoughnessScale=0.9, MetallicScale=0.7, GrimeAmount=0.0)),
}
for i, m in enumerate(gear.get_editor_property("materials")):   # new SkeletalMaterial structs (editing the copies did not stick)
    n = str(m.get_editor_property("material_slot_name"))
    key = next((k for k in MATS if k.lower() in n.lower()), "Tunic")
    arr = gear.get_editor_property("materials")
    arr[i] = unreal.SkeletalMaterial(material_interface=MATS[key], material_slot_name=m.get_editor_property("material_slot_name"))
    gear.set_editor_property("materials", arr)
eal.save_loaded_asset(gear, only_if_is_dirty=False)
mats = gear.get_editor_property("materials")
log("slot materials: " + ", ".join(f"{m.get_editor_property('material_slot_name')}={m.get_editor_property('material_interface').get_name() if m.get_editor_property('material_interface') else None}" for m in mats))
b = gear.get_bounds()
log(f"clothes skel={gear.skeleton.get_path_name()} slots={[str(m.get_editor_property('material_slot_name')) for m in mats]} bounds origin={b.origin} extent={b.box_extent}")
# ---------------------------------------------------------------- 2. level swap
les.load_level(MAP)
actors = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for lbl in ("Teren_MH", "Teren_MH_Gear", "Cam_6_TerenFace", "Cam_7_TerenFull"):
    if lbl in actors:
        eas.destroy_actor(actors.pop(lbl))
stand = actors.get("StandIn_Human")
loc, rot = unreal.Vector(220, -20, 0), unreal.Rotator(roll=0, pitch=0, yaw=-82)
if stand:
    loc, rot = stand.get_actor_location(), stand.get_actor_rotation()
    stand.set_actor_hidden_in_game(True)
    stand.set_is_temporarily_hidden_in_editor(True)
    for c in stand.get_components_by_class(unreal.PrimitiveComponent):
        c.set_editor_property("visible", False)
        c.set_editor_property("hidden_in_game", True)
    log(f"StandIn_Human hidden (asset kept) at {loc} {rot}")


def chan(comp):
    lc = comp.get_editor_property("lighting_channels")
    lc.set_editor_property("channel0", True); lc.set_editor_property("channel1", True)
    comp.set_editor_property("lighting_channels", lc)


def pose(skc):
    skc.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    pd = unreal.SingleAnimationPlayData()
    pd.set_editor_property("anim_to_play", anim)
    pd.set_editor_property("saved_looping", True)
    pd.set_editor_property("saved_playing", True)
    skc.set_editor_property("animation_data", pd)


bp = unreal.load_asset(f"{BUILT}/BP_Teren")
mh = eas.spawn_actor_from_object(bp, loc, rot)
mh.set_actor_label("Teren_MH"); mh.set_folder_path("Characters")
names = [c.get_name() for c in mh.get_components_by_class(unreal.PrimitiveComponent)]
log("BP_Teren components: " + ", ".join(names))


def comp(name):  # BP instance edits re-run the construction script: always fetch the live component by name
    for c in mh.get_components_by_class(unreal.PrimitiveComponent):
        if c.get_name() == name:
            return c


for nm in names:
    chan(comp(nm))
    c = comp(nm)
    if isinstance(c, unreal.SkeletalMeshComponent):
        mesh = c.get_skeletal_mesh_asset() if hasattr(c, "get_skeletal_mesh_asset") else c.get_editor_property("skeletal_mesh")
        if mesh == body:
            pose(c)
for nm in names:
    c = comp(nm)
    lc = c.get_editor_property("lighting_channels")
    extra = ""
    if isinstance(c, unreal.SkeletalMeshComponent):
        mesh = c.get_skeletal_mesh_asset() if hasattr(c, "get_skeletal_mesh_asset") else c.get_editor_property("skeletal_mesh")
        extra = f" mesh={mesh.get_name() if mesh else None} mode={c.get_editor_property('animation_mode')}"
    log(f"  {nm}: ch1={lc.get_editor_property('channel1')}{extra}")
comps = mh.get_components_by_class(unreal.PrimitiveComponent)
ga = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, loc, rot)
ga.set_actor_label("Teren_MH_Gear"); ga.set_folder_path("Characters")
gc = ga.skeletal_mesh_component
try:
    gc.set_skeletal_mesh_asset(gear)
except Exception:
    gc.set_editor_property("skeletal_mesh", gear)
chan(gc)
pose(gc)
ga.attach_to_actor(mh, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)

# head position for the face camera
head = None
for c in comps:
    if isinstance(c, unreal.SkeletalMeshComponent) and c.does_socket_exist("head"):
        head = c.get_socket_location("head"); break
if head is None or head.z < 100:
    head = unreal.Vector(loc.x, loc.y, 163.0)
log(f"head socket {head}")

# ---------------------------------------------------------------- 3. Cam 5 grade + face camera
def cam_pp(cam, settings):
    cc = cam.camera_component
    ps = cc.get_editor_property("post_process_settings")
    for k, v in settings.items():
        try:
            ps.set_editor_property("override_" + k, True)
        except Exception:
            pass
        ps.set_editor_property(k, v)
    cc.set_editor_property("post_process_settings", ps)
    cc.set_editor_property("post_process_blend_weight", 1.0)


V4 = lambda r, g, b, a=1.0: unreal.Vector4(r, g, b, a)
PORTRAIT = {"auto_exposure_bias": -0.45, "white_temp": 6350.0, "bloom_intensity": 0.4, "bloom_threshold": 1.4,
            "color_gain_highlights": V4(1.01, 1.0, 0.97), "color_saturation": V4(1.02, 1.0, 1.0), "color_contrast": V4(1.08, 1.08, 1.08),
            "vignette_intensity": 0.3}
cam5 = actors.get("Cam_5_Teren")
if cam5:
    cam_pp(cam5, PORTRAIT)
    log("Cam_5_Teren: portrait grade override " + str({k: str(v) for k, v in PORTRAIT.items()}))
key = actors.get("Teren_SoftKey")
if key:
    lc = key.spot_light_component
    lc.set_intensity(3.2); lc.set_light_color(unreal.LinearColor(1.0, 0.82, 0.68, 1))
    log("Teren_SoftKey 5.0 -> 3.2, less orange")

# 3/4 close-up from the character's left-front (MetaHuman faces local +Y)
fwd = unreal.MathLibrary.get_right_vector(rot)
yaw_f = math.degrees(math.atan2(fwd.y, fwd.x))
a = math.radians(yaw_f + 35.0)
dist = 120.0
cpos = unreal.Vector(head.x + dist * math.cos(a), head.y + dist * math.sin(a), head.z + 11.0)
look = unreal.Vector(head.x - cpos.x, head.y - cpos.y, head.z + 9.0 - cpos.z)
crot = unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(look.z, math.hypot(look.x, look.y))), yaw=math.degrees(math.atan2(look.y, look.x)))
fc = eas.spawn_actor_from_class(unreal.CameraActor, cpos, crot)
fc.camera_component.set_editor_property("field_of_view", 30.0)
fc.camera_component.set_editor_property("constrain_aspect_ratio", False)
fc.set_actor_label("Cam_6_TerenFace"); fc.set_folder_path("Cameras")
cam_pp(fc, PORTRAIT)
log(f"Cam_6_TerenFace at {cpos} rot {crot} (character facing yaw {yaw_f:.1f})")

# full-body front view (mh_Teren_full.png): straight on, slightly off-axis to his left, whole figure in frame
a7 = math.radians(yaw_f + 8.0)
d7 = 370.0
cp7 = unreal.Vector(loc.x + d7 * math.cos(a7), loc.y + d7 * math.sin(a7), 100.0)
lk7 = unreal.Vector(loc.x - cp7.x, loc.y - cp7.y, 92.0 - cp7.z)
cr7 = unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(lk7.z, math.hypot(lk7.x, lk7.y))), yaw=math.degrees(math.atan2(lk7.y, lk7.x)))
c7 = eas.spawn_actor_from_class(unreal.CameraActor, cp7, cr7)
c7.camera_component.set_editor_property("field_of_view", 50.0)
c7.camera_component.set_editor_property("constrain_aspect_ratio", False)
c7.set_actor_label("Cam_7_TerenFull"); c7.set_folder_path("Cameras")
cam_pp(c7, PORTRAIT)
log(f"Cam_7_TerenFull at {cp7} rot {cr7}")

les.save_current_level()
log("DONE")
