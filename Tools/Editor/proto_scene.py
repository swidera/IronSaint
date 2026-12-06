"""Varrum prototype: player/dummy/game-mode Blueprints and the L_PracticeYard map (a copy of the JRPG look-test street).
Env PROTO_TEREN = folder of the assembled Teren to use (default the new MHC_Teren_Base build if present).
Log: Saved/Logs/proto_scene.txt"""
import os
import traceback
import unreal

LOG = "C:/Users/alext/IronSaint/Saved/Logs/proto_scene.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
SDL = unreal.SubobjectDataBlueprintFunctionLibrary
P = "/Game/Varrum/Prototype"
BPS = f"{P}/Blueprints"
ANIM = f"{P}/Anim"
NEW_TEREN = "/Game/Varrum/Characters/Teren/MetaHuman/BuiltBase/Teren"
TEREN = os.environ.get("PROTO_TEREN") or (NEW_TEREN if eal.does_directory_exist(NEW_TEREN) and
                                          eal.list_assets(NEW_TEREN) else "/Game/Varrum/Characters/Teren/MetaHuman/Built/Teren")
MAP_SRC = "/Game/Varrum/Maps/LookTest/L_LookTest_Brannoc_JRPG"
MAP = "/Game/Varrum/Maps/PracticeYard/L_PracticeYard"


def find(folder, cls, contains=""):
    out = []
    for p in eal.list_assets(folder, recursive=True, include_folder=False):
        a = eal.find_asset_data(p)
        if str(a.asset_class_path.asset_name) == cls and contains.lower() in str(a.asset_name).lower():
            out.append(p.split(".")[0])
    return out


def new_bp(name, parent):
    path = f"{BPS}/{name}"
    if eal.does_asset_exist(path):
        # Reuse it (the map references it, so it can't be deleted unattended) and strip the components added last run.
        bp = unreal.load_asset(path)
        hs = sds.k2_gather_subobject_data_for_blueprint(bp)
        root = hs[0]
        for hh in reversed(hs[1:]):
            d = SDL.get_data(hh)
            if not SDL.is_inherited_component(d):
                sds.delete_subobject(root, hh, bp)
        return bp
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", parent)
    return at.create_asset(name, BPS, unreal.Blueprint, f)


def handles(bp):
    return {str(SDL.get_variable_name(SDL.get_data(h))): h for h in sds.k2_gather_subobject_data_for_blueprint(bp)}


def add_comp(bp, parent_handle, cls, name):
    p = unreal.AddNewSubobjectParams(parent_handle=parent_handle, new_class=cls, blueprint_context=bp)
    h, fail = sds.add_new_subobject(p)
    if not SDL.is_handle_valid(h):
        raise RuntimeError(f"add {name} failed: {fail}")
    sds.rename_subobject(h, unreal.Text(name))
    return h, SDL.get_object(SDL.get_data(h))


try:
    log(f"Teren source folder: {TEREN}")
    sk = find(TEREN, "SkeletalMesh")
    body = next(p for p in sk if "BodyMesh" in p and not p.endswith("_DNA"))
    face = next(p for p in sk if "FaceMesh" in p and not p.endswith("_DNA"))
    extra = [p for p in sk if p not in (body, face) and "_DNA" not in p and "Gear" not in p]
    grooms = [p for p in find(TEREN, "GroomAsset")]
    bindings = {p: None for p in grooms}
    for b in find(TEREN, "GroomBindingAsset"):
        for g in grooms:
            if b.endswith(g.split("/")[-1] + "_Binding"):
                bindings[g] = b
    # The old Teren build has two hair grooms; keep the one its BP_Teren uses (SideSweptFringe) when both exist.
    if any("SideSwept" in g for g in grooms):
        grooms = [g for g in grooms if "Hair_S_Messy" not in g and "Eyebrows_M_Natural" not in g]
    log(f"body={body}\nface={face}\nextra={extra}\ngrooms={grooms}")
    # Mirror the assembled BP_Teren (built by MetaHuman Creator) so the playable Teren looks exactly like Alex's MHC_Teren_Base:
    # same meshes, groom assets + override materials + attachment, face anim BP, outfit materials and LODSync mapping.
    # Only the body moves to the Character's own Mesh so it can run gameplay animation.
    src_bp = unreal.load_asset(f"{TEREN}/BP_Teren")
    src = {}
    for hh in sds.k2_gather_subobject_data_for_blueprint(src_bp):
        o = SDL.get_object(SDL.get_data(hh))
        if o:
            src[str(SDL.get_variable_name(SDL.get_data(hh)))] = o
    log("BP_Teren components: " + ", ".join(f"{k}:{v.get_class().get_name()}" for k, v in src.items()))
    s_body, s_face = src["Body"], src["Face"]
    outfits = [k for k, v in src.items() if isinstance(v, unreal.SkeletalMeshComponent) and k not in ("Body", "Face")
               and v.get_editor_property("skeletal_mesh_asset")]
    groom_names = [k for k, v in src.items() if isinstance(v, unreal.GroomComponent) and v.get_editor_property("groom_asset")]
    log(f"outfits={outfits} grooms={groom_names}")
    # 1080p performance target (Alex, 2026-12-06): cap the built textures at 2048 in-game. Source data stays full size,
    # so raising or clearing max_texture_size later scales back up with no rebuild.
    for t in find(TEREN, "Texture2D"):
        tex = unreal.load_asset(t)
        if max(tex.blueprint_get_size_x(), tex.blueprint_get_size_y()) > 2048:
            tex.set_editor_property("max_texture_size", 2048)
            eal.save_loaded_asset(tex)
            log(f"capped {t} at 2048")

    # ------------------------------------------------------------- player
    bp = new_bp("BP_Teren_Proto", unreal.VarrumPlayerCharacter)
    h = handles(bp)
    log("player components: " + ", ".join(h.keys()))
    mesh_h = h.get("Mesh") or h.get("CharacterMesh0")
    mesh = SDL.get_object(SDL.get_data(mesh_h))
    mesh.set_skeletal_mesh_asset(s_body.get_editor_property("skeletal_mesh_asset"))
    mesh.set_editor_property("override_materials", s_body.get_editor_property("override_materials"))
    mesh.set_editor_property("anim_class", unreal.load_asset(f"{ANIM}/MH_ABP_Unarmed").generated_class())
    mesh.set_editor_property("relative_location", unreal.Vector(0, 0, -90))
    mesh.set_editor_property("relative_rotation", unreal.Rotator(0, 0, -90))
    mesh.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    _, fc = add_comp(bp, mesh_h, unreal.SkeletalMeshComponent, "Face")
    for prop in ("skeletal_mesh_asset", "override_materials", "animation_mode", "anim_class", "relative_location", "relative_rotation"):
        fc.set_editor_property(prop, s_face.get_editor_property(prop))
    face_h = handles(bp)["Face"]
    for i, k in enumerate(outfits):
        _, ec = add_comp(bp, mesh_h, unreal.SkeletalMeshComponent, f"Outfit{i}")
        for prop in ("skeletal_mesh_asset", "override_materials"):
            ec.set_editor_property(prop, src[k].get_editor_property(prop))
    for k in groom_names:
        _, gc = add_comp(bp, face_h, unreal.GroomComponent, k)
        for prop in ("groom_asset", "binding_asset", "override_materials", "attachment_name", "relative_location",
                     "relative_rotation", "use_attach_parent_bound", "simulation_settings"):
            try:
                gc.set_editor_property(prop, src[k].get_editor_property(prop))
            except Exception as ex:
                log(f"groom {k}.{prop}: {ex}")
        # Brown hair for the playable copy (proto_hair.py makes these; the MHC build itself is untouched).
        mats = gc.get_editor_property("override_materials")
        brown = [unreal.load_asset(f"{P}/Materials/Hair/{m.get_name()}_Brown") if m and
                 eal.does_asset_exist(f"{P}/Materials/Hair/{m.get_name()}_Brown") else m for m in mats]
        if brown != list(mats):
            gc.set_editor_property("override_materials", brown)
            log(f"groom {k}: brown hair copies")
    # LODSync: same mapping as BP_Teren, with its component names translated to ours.
    rename = {"Body": "CharacterMesh0"}
    rename.update({k: f"Outfit{i}" for i, k in enumerate(outfits)})
    s_sync = next((v for v in src.values() if isinstance(v, unreal.LODSyncComponent)), None)
    if s_sync:
        _, ls = add_comp(bp, h.get("CapsuleComponent") or mesh_h, unreal.LODSyncComponent, "LODSync")
        keep = set(["Body", "Face"] + outfits + groom_names)
        cts = []
        for c in s_sync.get_editor_property("components_to_sync"):
            nm = str(c.get_editor_property("name"))
            if nm in keep:
                c2 = unreal.ComponentSync()
                c2.set_editor_property("name", rename.get(nm, nm))
                c2.set_editor_property("sync_option", c.get_editor_property("sync_option"))
                cts.append(c2)
        ls.set_editor_property("components_to_sync", cts)
        ls.set_editor_property("num_lo_ds", s_sync.get_editor_property("num_lo_ds"))
        mapping = {}
        for nm, m in s_sync.get_editor_property("custom_lod_mapping").items():
            nm = str(nm)
            if nm in keep:
                mapping[rename.get(nm, nm)] = m
        ls.set_editor_property("custom_lod_mapping", mapping)
        log(f"LODSync: {[str(c.get_editor_property('name')) for c in cts]} mapping={list(mapping.keys())} lods={s_sync.get_editor_property('num_lo_ds')}")
    cdo = unreal.get_default_object(bp.generated_class())
    cdo.set_editor_property("combat_data", unreal.load_asset(f"{P}/Data/DA_CombatData_Proto"))
    cdo.set_editor_property("dodge_montage", unreal.load_asset(f"{ANIM}/AM_Dodge"))
    cdo.set_editor_property("death_montage", unreal.load_asset(f"{ANIM}/AM_Death"))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp)
    log("BP_Teren_Proto saved")

    # ------------------------------------------------------------- training dummy (mannequin, idle)
    dbp = new_bp("BP_Dummy_Proto", unreal.VarrumTrainingDummy)
    dh = handles(dbp)
    dm = SDL.get_object(SDL.get_data(dh.get("Mesh") or dh.get("CharacterMesh0")))
    dm.set_skeletal_mesh_asset(unreal.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple"))
    dm.set_editor_property("anim_class", unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed").generated_class())
    dm.set_editor_property("relative_location", unreal.Vector(0, 0, -90))
    dm.set_editor_property("relative_rotation", unreal.Rotator(0, 0, -90))
    dcdo = unreal.get_default_object(dbp.generated_class())
    dcdo.set_editor_property("combat_data", unreal.load_asset(f"{P}/Data/DA_CombatData_Proto"))
    unreal.BlueprintEditorLibrary.compile_blueprint(dbp)
    eal.save_loaded_asset(dbp)
    log("BP_Dummy_Proto saved")

    # ------------------------------------------------------------- game mode
    gbp = new_bp("BP_GameMode_Proto", unreal.VarrumGameMode)
    gcdo = unreal.get_default_object(gbp.generated_class())
    gcdo.set_editor_property("default_pawn_class", bp.generated_class())
    unreal.BlueprintEditorLibrary.compile_blueprint(gbp)
    eal.save_loaded_asset(gbp)
    log("BP_GameMode_Proto saved")

    # ------------------------------------------------------------- map
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if not eal.does_asset_exist(MAP):
        eal.duplicate_asset(MAP_SRC, MAP)
        log("map duplicated")
    les.load_level(MAP)
    removed = []
    for a in eas.get_all_level_actors():
        lbl = a.get_actor_label()
        if any(k in lbl for k in ("Teren", "StandIn", "Dummy_", "Proto_")) or isinstance(a, unreal.PlayerStart):
            removed.append(lbl)
            eas.destroy_actor(a)
    log(f"removed: {removed}")
    ps = eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(150, 0, 110), unreal.Rotator(0, 0, 0))
    ps.set_actor_label("Proto_PlayerStart")
    for i, (x, y, yaw) in enumerate([(650, -120, 180), (780, 160, 200), (980, -20, 180)]):
        d = eas.spawn_actor_from_class(dbp.generated_class(), unreal.Vector(x, y, 100), unreal.Rotator(0, 0, yaw))
        d.set_actor_label(f"Dummy_{i + 1}")
    ws = unreal.EditorLevelLibrary.get_editor_world().get_world_settings()
    ws.set_editor_property("default_game_mode", gbp.generated_class())
    les.save_current_level()
    log("map saved")
    log("DONE")
except Exception:
    log("FAILED " + traceback.format_exc())

