"""Varrum: render MetaHuman Character assets (preview actors) in a simple studio, one at a time.
Full (rendering) editor only: run via mh_studio_shots.ps1 (-ExecCmds "py <this file>").
Job file (env MH_STUDIO_JOB, JSON): {"items": [{"asset": "/Game/..MHC_X", "out": "C:/.../x", "views": ["face34", "full"]}]}
Writes <out>_<view>.png at 1024x1024 (face) / 1024x1536 (full). The preview actors are transient, nothing is saved."""
import json, math, os
import unreal

JOB = json.load(open(os.environ.get("MH_STUDIO_JOB", "C:/Users/alext/IronSaint/Saved/mh_studio_job.json")))
LOG = "C:/Users/alext/IronSaint/Saved/Logs/mh_studio_shots.txt"
open(LOG, "w").close()
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
VIEWS = {  # yaw offset around the head (deg, 0 = straight on), distance cm, height offset, fov, res
    "face34": (32.0, 75.0, 0.0, 30.0, (1024, 1024)),
    "face": (0.0, 75.0, 0.0, 30.0, (1024, 1024)),
    "full": (20.0, 420.0, -75.0, 30.0, (1024, 1536)),
}
st = {"f": 0, "step": "level", "i": 0, "v": 0, "t": 0, "actor": None, "char": None, "head": None, "cam": None, "busy": False}


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")
    unreal.log(f"MH_STUDIO {m}")


def build_studio():
    unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
    def light(cls, loc, r):
        return eas.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(roll=0, pitch=r[0], yaw=r[1]))
    sun = light(unreal.DirectionalLight, (0, 0, 500), (-35, -125))  # key from camera-left, above
    c = sun.light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_intensity(8.0)
    c.set_editor_property("use_temperature", True); c.set_editor_property("temperature", 5600.0)
    rim = light(unreal.DirectionalLight, (0, 0, 500), (-15, 60))  # warm back rim
    c = rim.light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_intensity(5.0)
    c.set_light_color(unreal.LinearColor(1.0, 0.75, 0.55, 1)); c.set_cast_shadows(False)
    sky = light(unreal.SkyLight, (0, 0, 300), (0, 0))
    sc = sky.light_component; sc.set_mobility(unreal.ComponentMobility.MOVABLE)
    sc.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
    cube = unreal.load_asset("/Engine/MapTemplates/Sky/SunsetAmbientCubemap") or unreal.load_asset("/Engine/EngineSky/T_Sky_Blue")
    if cube:
        sc.set_editor_property("cubemap", cube)
    sc.set_intensity(2.0); sc.recapture_sky()
    floor = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0))
    floor.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane"))
    floor.set_actor_scale3d(unreal.Vector(30, 30, 1))
    bg = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, -600, 0))
    bg.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane"))
    bg.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=0), False); bg.set_actor_scale3d(unreal.Vector(30, 30, 1))
    bg.set_actor_rotation(unreal.Rotator(roll=90, pitch=0, yaw=0), False)


def head_location(actor):
    best = None
    for comp in actor.get_components_by_class(unreal.SkeletalMeshComponent):
        for bone in ("FACIAL_C_FacialRoot", "head"):
            try:
                if comp.get_bone_index(bone) >= 0:
                    loc = comp.get_socket_location(bone)
                    if best is None or bone == "FACIAL_C_FacialRoot":
                        best = loc
            except Exception:
                pass
    return best


def tick(dt):
    if st["busy"]:
        return
    st["busy"] = True
    try:
        step()
    except Exception as ex:
        log(f"ERROR {ex}")
        st["step"] = "next"
    finally:
        st["busy"] = False


def step():
    st["f"] += 1
    f = st["f"]
    if st["step"] == "level":
        build_studio(); st["step"] = "spawn"; st["t"] = f
        return
    if st["step"] == "spawn" and f - st["t"] > 30:
        if st["i"] >= len(JOB["items"]):
            st["step"] = "quit"; st["t"] = f
            return
        it = JOB["items"][st["i"]]
        ch = unreal.load_asset(it["asset"])
        if ch:
            ch.preview_material_type = unreal.MetaHumanCharacterSkinPreviewMaterial.EDITABLE
        if not ch or not sub.try_add_object_to_edit(ch):
            log(f"cannot edit {it['asset']}"); st["i"] += 1
            return
        st["char"] = ch
        for fn in ("assemble_for_preview", "run_character_editor_pipeline_for_preview"):
            try:
                getattr(sub, fn)(ch)
                log(f"{fn} ok")
                break
            except Exception as ex:
                log(f"{fn}: {ex}")
        st["actor"] = sub.spawn_meta_human_actor(ch, True)
        st["actor"].set_actor_location(unreal.Vector(0, 0, 0), False, False)
        log(f"spawned {it['asset']} -> {st['actor'].get_name()} comps={[c.get_name() for c in st['actor'].get_components_by_class(unreal.SkeletalMeshComponent)]}")
        st["step"] = "settle"; st["t"] = f; st["v"] = 0
        return
    if st["step"] == "settle" and f - st["t"] > 420:
        st["head"] = head_location(st["actor"]) or unreal.Vector(0, 0, 165)
        log(f"head at {st['head']}")
        st["step"] = "view"
        return
    if st["step"] == "view":
        it = JOB["items"][st["i"]]
        views = it.get("views", ["face34", "full"])
        if st["v"] >= len(views):
            st["step"] = "next"
            return
        name = views[st["v"]]
        yaw_off, dist, dz, fov, res = VIEWS[name]
        h = st["head"]
        a = math.radians(90.0 + yaw_off)  # the MetaHuman faces +Y
        loc = unreal.Vector(h.x + dist * math.cos(a), h.y + dist * math.sin(a), h.z + dz)
        rot = unreal.MathLibrary.find_look_at_rotation(loc, unreal.Vector(h.x, h.y, h.z + dz))
        if st["cam"]:
            eas.destroy_actor(st["cam"])
        cam = eas.spawn_actor_from_class(unreal.CameraActor, loc, rot)
        cam.camera_component.set_editor_property("field_of_view", fov)
        cam.camera_component.set_editor_property("constrain_aspect_ratio", False)
        st["cam"] = cam
        out = f"{it['out']}_{name}.png"
        unreal.AutomationLibrary.take_high_res_screenshot(res[0], res[1], out, camera=cam, capture_hdr=False, delay=0.0, force_game_view=True)
        log(f"shot {out}")
        st["v"] += 1; st["step"] = "wait"; st["t"] = f
        return
    if st["step"] == "wait" and f - st["t"] > 60:
        st["step"] = "view"
        return
    if st["step"] == "next":
        if st["actor"]:
            eas.destroy_actor(st["actor"]); st["actor"] = None
        if st["char"] is not None and sub.is_object_added_for_editing(st["char"]):
            sub.remove_object_to_edit(st["char"])
        st["char"] = None
        unreal.SystemLibrary.collect_garbage()
        st["i"] += 1; st["step"] = "spawn"; st["t"] = f
        return
    if st["step"] == "quit" and f - st["t"] > 30:
        st["step"] = "done"
        log("DONE")
        unreal.unregister_slate_post_tick_callback(st["h"])
        unreal.SystemLibrary.quit_editor()


st["h"] = unreal.register_slate_post_tick_callback(tick)

