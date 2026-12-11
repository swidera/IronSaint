"""Kest forge yard at dawn (M1_S02 "The Forge at Dawn"): builds /Game/Varrum/Maps/KestForge/L_KestForge from
Art/Env/KestForge/layout.json (made by Tools/Blender/kf_build.py), lights it for a baked (CPU Lightmass) dawn with no ray
tracing, places Teren, and makes two sequences: LS_KF_Stills (one shot per still) and LS_KF_Clip (about 20 s).
Headless-safe. Rebuilds from scratch each run. Log: Saved/Logs/kf_build_level.txt"""
import os
import json
import math
import traceback
import unreal

ROOT = "C:/Users/alext/IronSaint"
LOG = ROOT + "/Saved/Logs/kf_build_level.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


MAP = "/Game/Varrum/Maps/KestForge/L_KestForge"
# Fully dynamic by default: our Lightmass bakes came out black on shadowed faces, and the game wants a moving sun later.
# KF_BAKED=1 restores static meshes + stationary lights for a Lightmass bake (Tools/Editor/kf_bake.ps1).
BAKED = os.environ.get("KF_BAKED") == "1"
CIN = "/Game/Varrum/Env/KestForge/Cinematics"
KF = "/Game/Varrum/Env/KestForge"
TEREN = "/Game/Varrum/Characters/Teren_UBC"
FPS = 30
eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
at = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
MOB = unreal.ComponentMobility

layout = json.load(open(ROOT + "/Art/Env/KestForge/layout.json"))
kit_paths = {k: v["path"] for k, v in json.load(open(ROOT + "/Saved/Logs/kf_kit_bounds.json")).items()}


def bl(x, y, z=0.0):
    """Blender metres -> Unreal vector."""
    return unreal.Vector(x * 100.0, -y * 100.0, z * 100.0)


def rot(roll=0.0, pitch=0.0, yaw=0.0):
    return unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw)


def look(frm, to):
    d = to - frm
    return rot(pitch=math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))), yaw=math.degrees(math.atan2(d.y, d.x)))


_mesh = {}


def mesh(rec):
    key = (rec["kind"], rec["name"])
    if key not in _mesh:
        if rec["kind"] == "kit":
            p = kit_paths.get(rec["name"])
        else:
            n = rec["name"]
            p = f"{KF}/Meshes/{n}/{n}/StaticMeshes/{n}"
        _mesh[key] = unreal.load_asset(p) if p else None
        if not _mesh[key]:
            log(f"missing mesh {key} ({p})")
    return _mesh[key]


FOLDERS = {"Pine": "Nature/Pines", "Tree": "Nature/Trees", "Grass": "Nature/Grass", "Clover": "Nature/Grass", "Pebble": "Nature/Rocks",
           "Rock": "Nature/Rocks", "Bush": "Nature/Plants", "Fern": "Nature/Plants", "Plant": "Nature/Plants", "Flower": "Nature/Plants",
           "SM_KF_DryWall": "Architecture/Walls", "SM_KF_Gatepost": "Architecture/Walls", "SM_KF_": "Architecture"}


def folder_for(name):
    for k, v in FOLDERS.items():
        if k in name:
            return v
    return "Props"


heather = None


def heather_mi():
    """Purple copy of the kit flower material for the heather at Halden's stone."""
    global heather
    if heather:
        return heather
    src = unreal.load_asset("/Game/Varrum/Env/Kits/Nature/Flower_4_Group/Materials/Flowers")
    if not src:
        return None
    path = f"{KF}/Materials/MI_KF_Heather"
    inst = unreal.load_asset(path) if eal.does_asset_exist(path) else \
        at.create_asset("MI_KF_Heather", f"{KF}/Materials", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    inst.set_editor_property("parent", src)
    try:  # the kit's flower material lacks the static-lighting usage flag, so baked levels fall back to the default material
        base = src.get_base_material()
        mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_STATIC_LIGHTING)
        eal.save_loaded_asset(base)
    except Exception as ex:
        log(f"heather usage flag: {ex}")
    names = [str(n) for n in mel.get_vector_parameter_names(src)]
    log(f"flower vector params: {names}")
    for n in names:
        if n == "Tint" or (n.lower() == "basecolor"):
            mel.set_material_instance_vector_parameter_value(inst, n, unreal.LinearColor(0.62, 0.32, 0.78, 1))
    mel.update_material_instance(inst)
    eal.save_loaded_asset(inst)
    heather = inst
    return inst


try:
    if eal.does_asset_exist(MAP):
        # once baked the map cannot be deleted (its BuiltData holds it), so load it and clear every actor instead
        les.load_level(MAP)
        for a in eas.get_all_level_actors():
            eas.destroy_actor(a)
    else:
        les.new_level(MAP)

    # ------------------------------------------------------------ geometry from the Blender layout
    n_placed = 0
    for rec in layout["items"]:
        m = mesh(rec)
        if not m:
            continue
        r = rec["rot"]
        a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*rec["loc"]), rot(r["roll"], r["pitch"], r["yaw"]))
        c = a.static_mesh_component
        c.set_static_mesh(m)
        a.set_actor_scale3d(unreal.Vector(*rec["scale"]))
        name = rec["name"]
        # kit props have no clean lightmap UVs (they bake black), so they are lit dynamically; our own pieces bake
        c.set_mobility(MOB.STATIC if (BAKED and name.startswith("SM_KF_")) else MOB.MOVABLE)
        a.set_folder_path(folder_for(name))
        a.set_actor_label(name)
        if rec.get("shadow") is False:
            c.set_cast_shadow(False)
        if "Grass" in name or "Clover" in name or "Pebble" in name or "Flower" in name:
            c.set_editor_property("overridden_light_map_res", 16)
            c.set_editor_property("override_light_map_res", True)
            c.set_editor_property("cast_static_shadow", "Pebble" in name)
        if "Pine" in name or "Tree" in name:
            c.set_editor_property("overridden_light_map_res", 64)
            c.set_editor_property("override_light_map_res", True)
        if name == "Flower_4_Group" and heather_mi():
            for i, sm in enumerate(m.get_editor_property("static_materials")):
                if "flower" in str(sm.get_editor_property("material_slot_name")).lower():
                    c.set_material(i, heather)
        if rec.get("far"):
            c.set_editor_property("cast_dynamic_shadow", False)
            c.set_editor_property("bounds_scale", 1.0)
        n_placed += 1
    log(f"placed {n_placed} of {len(layout['items'])}")
    MK = {k: unreal.Vector(*v) for k, v in layout["markers"].items()}

    # ------------------------------------------------------------ sky, sun, fog, clouds
    SUN_YAW, SUN_PITCH = 120.0, -15.0          # low dawn sun from the north-east, behind the house and smithy
    sun = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 1500), rot(pitch=SUN_PITCH, yaw=SUN_YAW))
    sl = sun.light_component
    sl.set_mobility(MOB.STATIONARY if BAKED else MOB.MOVABLE)
    sl.set_intensity(25.0)
    sl.set_editor_property("use_temperature", True)
    sl.set_editor_property("temperature", 3700.0)
    sl.set_editor_property("light_source_angle", 1.2)
    for k, v in (("atmosphere_sun_light", True), ("dynamic_shadow_distance_stationary_light", 4000.0),
                 ("enable_light_shaft_bloom", True), ("enable_light_shaft_occlusion", True), ("bloom_scale", 0.12),
                 ("bloom_threshold", 3.0), ("occlusion_mask_darkness", 0.5), ("dynamic_shadow_cascades", 3),
                 ("cascade_distribution_exponent", 2.5), ("volumetric_scattering_intensity", 1.6), ("cast_volumetric_shadow", True)):
        try:
            sl.set_editor_property(k, v)
        except Exception as ex:
            log(f"sun {k}: {ex}")
    try:
        lmd = sl.get_editor_property("lightmass_settings")
        lmd.set_editor_property("light_source_angle", 1.5)
        sl.set_editor_property("lightmass_settings", lmd)
    except Exception as ex:
        log(f"sun lightmass: {ex}")
    sun.set_actor_label("Sun_Dawn"); sun.set_folder_path("Lighting")

    sa = eas.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0))
    sa.set_folder_path("Lighting")
    try:
        sac = sa.get_component_by_class(unreal.SkyAtmosphereComponent)
        sac.set_editor_property("mie_scattering_scale", 0.006)
        sac.set_editor_property("mie_anisotropy", 0.85)
        sac.set_editor_property("multi_scattering_factor", 1.5)
    except Exception as ex:
        log(f"atmosphere: {ex}")
    try:
        vc = eas.spawn_actor_from_class(unreal.VolumetricCloud, unreal.Vector(0, 0, 0))
        vc.set_folder_path("Lighting")
        vcc = vc.get_component_by_class(unreal.VolumetricCloudComponent)
        vcc.set_editor_property("layer_bottom_altitude", 2.5)
        vcc.set_editor_property("layer_height", 6.0)
    except Exception as ex:
        log(f"clouds: {ex}")

    sky = eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 600))
    skl = sky.light_component
    skl.set_mobility(MOB.STATIONARY if BAKED else MOB.MOVABLE)
    skl.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_CAPTURED_SCENE)
    skl.set_intensity(2.0)
    skl.set_editor_property("real_time_capture", True)  # a commandlet capture of the scene comes out black
    skl.set_light_color(unreal.LinearColor(0.88, 0.9, 1.0, 1))
    skl.set_editor_property("lower_hemisphere_is_black", False)
    try:
        skl.set_editor_property("lower_hemisphere_color", unreal.LinearColor(0.09, 0.08, 0.07, 1))
    except Exception:
        pass
    sky.set_actor_label("SkyLight"); sky.set_folder_path("Lighting")

    fog = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, -200))
    fc = fog.component
    for k, v in (("fog_density", 0.015), ("fog_height_falloff", 0.22), ("start_distance", 600.0),
                 ("fog_inscattering_luminance", unreal.LinearColor(0.34, 0.36, 0.48, 1)),
                 ("directional_inscattering_luminance", unreal.LinearColor(1.0, 0.55, 0.25, 1)),
                 ("directional_inscattering_exponent", 5.0), ("directional_inscattering_start_distance", 800.0),
                 ("fog_max_opacity", 0.85), ("enable_volumetric_fog", True), ("volumetric_fog_scattering_distribution", 0.6),
                 ("volumetric_fog_albedo", unreal.Color(255, 240, 225, 255)), ("volumetric_fog_extinction_scale", 0.8),
                 ("volumetric_fog_distance", 4000.0), ("volumetric_fog_start_distance", 150.0)):
        try:
            fc.set_editor_property(k, v)
        except Exception as ex:
            log(f"fog {k}: {ex}")
    fog.set_actor_label("HeightFog_ValleyMist"); fog.set_folder_path("Lighting")

    # ------------------------------------------------------------ practical lights
    def point(loc, inten, color, radius, label, mob=MOB.STATIONARY, shadows=True, src=20.0, channel1=False, vol=1.0):
        p = eas.spawn_actor_from_class(unreal.PointLight, loc)
        c = p.point_light_component
        c.set_mobility(mob if BAKED else MOB.MOVABLE)
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        c.set_intensity(inten)
        c.set_light_color(unreal.LinearColor(*color))
        c.set_attenuation_radius(radius)
        c.set_cast_shadows(shadows)
        for k, v in (("source_radius", src), ("volumetric_scattering_intensity", vol)):
            try:
                c.set_editor_property(k, v)
            except Exception:
                pass
        if channel1:
            lc = c.get_editor_property("lighting_channels")
            lc.set_editor_property("channel0", False); lc.set_editor_property("channel1", True)
            c.set_editor_property("lighting_channels", lc)
        p.set_actor_label(label); p.set_folder_path("Lighting")
        return p

    hf = MK["hearth_fire"]
    point(unreal.Vector(hf.x + 95, hf.y, hf.z + 35), 10.0, (1.0, 0.42, 0.12), 900, "Forge_Fire", src=40.0, vol=3.0)
    point(unreal.Vector(hf.x + 80, hf.y, hf.z - 20), 3.0, (1.0, 0.36, 0.08), 380, "Forge_Spill", MOB.STATIC, False)
    an = MK["anvil"]
    point(unreal.Vector(an.x + 10, an.y, an.z + 125), 6.0, (1.0, 0.45, 0.12), 260, "HotIron_Glow", MOB.MOVABLE, False, 5.0)
    hd = MK["house_door"]
    point(unreal.Vector(hd.x, hd.y - 60, 200), 4.0, (1.0, 0.62, 0.3), 300, "Door_Warmth", MOB.STATIC, False)

    for loc in (bl(-4.5, 2.6, 1.8), bl(1.0, -1.0, 2.0), bl(1.0, 6.0, 2.0), bl(6.0, 2.0, 2.0)):
        rc = eas.spawn_actor_from_class(unreal.SphereReflectionCapture, loc)
        rc.capture_component.set_editor_property("influence_radius", 900.0)
        rc.set_folder_path("Lighting")

    # Lightmass importance volume around the yard (brush scaled from the default 200 uu cube)
    try:
        liv = eas.spawn_actor_from_class(unreal.LightmassImportanceVolume, bl(0, 3, 3))
        liv.set_actor_scale3d(unreal.Vector(16, 14, 4))
        liv.set_folder_path("Lighting")
        log(f"importance volume bounds: {liv.get_actor_bounds(False)}")
    except Exception as ex:
        log(f"importance volume: {ex}")

    tf = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 1600), rot(pitch=-24.0, yaw=-45.0))
    tfc = tf.light_component
    tfc.set_mobility(MOB.MOVABLE)
    tfc.set_intensity(1.5)
    tfc.set_light_color(unreal.LinearColor(1.0, 0.86, 0.74, 1))
    tfc.set_cast_shadows(False)
    try:
        tfc.set_editor_property("atmosphere_sun_light", False)
    except Exception:
        pass
    lc = tfc.get_editor_property("lighting_channels")
    tfc.set_light_color(unreal.LinearColor(0.78, 0.82, 1.0, 1))  # cool bounce fill for the whole yard and Teren
    tf.set_actor_label("Bounce_Fill"); tf.set_folder_path("Lighting")

    # ------------------------------------------------------------ post process (Varren dawn grade)
    ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
    ppv.set_editor_property("unbound", True)
    ps = ppv.get_editor_property("settings")

    def pp(name, val):
        try:
            ps.set_editor_property("override_" + name, True)
        except Exception:
            pass
        try:
            ps.set_editor_property(name, val)
        except Exception as ex:
            log(f"pp {name}: {ex}")
    V4 = lambda r, g, b, a=1.0: unreal.Vector4(r, g, b, a)
    pp("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    pp("auto_exposure_apply_physical_camera_exposure", False)
    pp("auto_exposure_bias", 0.45)
    pp("bloom_intensity", 0.7)
    pp("bloom_threshold", 1.0)
    pp("ambient_occlusion_intensity", 0.85)
    pp("ambient_occlusion_radius", 100.0)
    pp("ambient_occlusion_static_fraction", 0.5)
    pp("screen_space_reflection_intensity", 100.0)
    pp("screen_space_reflection_quality", 70.0)
    pp("screen_space_reflection_max_roughness", 0.5)
    pp("white_temp", 6000.0)
    pp("color_saturation", V4(0.96, 0.96, 0.96))
    pp("color_contrast", V4(1.1, 1.1, 1.1))
    pp("color_gain_highlights", V4(1.07, 1.0, 0.9))
    pp("color_gain_shadows", V4(0.95, 0.94, 1.08))
    pp("color_offset_shadows", V4(0.003, 0.0, 0.009, 0.0))
    pp("color_saturation_shadows", V4(0.88, 0.88, 0.88))
    pp("vignette_intensity", 0.38)
    pp("film_grain_intensity", 0.0)
    pp("scene_fringe_intensity", 0.0)
    pp("motion_blur_amount", 0.25)
    ppv.set_editor_property("settings", ps)
    ppv.set_actor_label("PP_VarrenDawn"); ppv.set_folder_path("Lighting")

    ws = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings()
    lms = ws.get_editor_property("lightmass_settings")
    for k, v in (("num_indirect_lighting_bounces", 4), ("num_sky_lighting_bounces", 2), ("indirect_lighting_quality", 2.0),
                 ("indirect_lighting_smoothness", 0.85), ("use_ambient_occlusion", True), ("direct_illumination_occlusion_fraction", 0.35),
                 ("indirect_illumination_occlusion_fraction", 1.0), ("max_occlusion_distance", 120.0), ("static_lighting_level_scale", 1.0),
                 ("volume_light_sample_placement_scale", 0.6)):
        try:
            lms.set_editor_property(k, v)
        except Exception as ex:
            log(f"lightmass {k}: {ex}")
    ws.set_editor_property("lightmass_settings", lms)

    # ------------------------------------------------------------ Teren
    MESH = unreal.load_asset(TEREN + "/Teren_UBC/SkeletalMeshes/Teren_UBC")

    def anim(name):
        return unreal.load_asset(f"{TEREN}/Anim/{name.split('_')[0]}/{name}")

    probe = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, 0, 0))
    psm = probe.skeletal_mesh_component
    psm.set_skeletal_mesh_asset(MESH)
    d = psm.get_socket_location("ball_l") - psm.get_socket_location("foot_l")
    YAW0 = math.degrees(math.atan2(d.y, d.x))
    eas.destroy_actor(probe)
    log(f"Teren toe yaw at actor yaw 0: {YAW0:.1f}")

    def face_yaw(frm, to):
        """Actor yaw that makes Teren face from 'frm' toward 'to' (Unreal vectors)."""
        return math.degrees(math.atan2(to.y - frm.y, to.x - frm.x)) - YAW0

    def teren_rig_lights(label, key_loc, key_rot, fill_loc, fill_rot):
        """Soft warm key and cool rim that light only Teren (lighting channel 1); spawnables in each sequence."""
        out = []
        for loc, r, inten, col, nm in ((key_loc, key_rot, 15.0, (1.0, 0.72, 0.5, 1), "Key"), (fill_loc, fill_rot, 12.0, (0.6, 0.68, 1.0, 1), "Rim")):
            sp = eas.spawn_actor_from_class(unreal.SpotLight, loc, r)
            spc = sp.spot_light_component
            spc.set_mobility(MOB.MOVABLE)
            spc.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            spc.set_intensity(inten); spc.set_light_color(unreal.LinearColor(*col))
            spc.set_attenuation_radius(1000.0); spc.set_cast_shadows(False)
            spc.set_editor_property("outer_cone_angle", 28.0)
            lc = spc.get_editor_property("lighting_channels")
            lc.set_editor_property("channel0", False); lc.set_editor_property("channel1", True)
            spc.set_editor_property("lighting_channels", lc)
            sp.set_actor_label(f"Teren_{nm}_{label}")
            out.append(sp)
        return out

    def new_seq(name, end):
        p = f"{CIN}/{name}"
        if eal.does_asset_exist(p):
            eal.delete_asset(p)
        s = at.create_asset(name, CIN, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
        s.set_display_rate(unreal.FrameRate(FPS, 1))
        s.set_playback_start(0); s.set_playback_end(end)
        return s

    def key(ch, frame, value, constant=False):
        ch.add_key(unreal.FrameNumber(int(frame)), float(value),
                   interpolation=unreal.MovieSceneKeyInterpolation.CONSTANT if constant else unreal.MovieSceneKeyInterpolation.AUTO)

    def binding_id(seq, b):
        for fn in (lambda: seq.get_binding_id(b), lambda: unreal.MovieSceneSequenceExtensions.get_binding_id(seq, b)):
            try:
                r = fn()
                if r:
                    return r
            except Exception:
                pass
        return None

    def teren_binding(seq):
        t = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, 0, 0))
        smc = t.skeletal_mesh_component
        smc.set_skeletal_mesh_asset(MESH)
        smc.set_mobility(MOB.MOVABLE)
        smc.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        smc.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
        lc = smc.get_editor_property("lighting_channels")
        lc.set_editor_property("channel0", True); lc.set_editor_property("channel1", True)
        smc.set_editor_property("lighting_channels", lc)
        t.set_actor_label("Teren")
        b = seq.add_spawnable_from_instance(t)
        eas.destroy_actor(t)
        return b

    def anim_sections(b, segs, blend=6):
        tr = b.add_track(unreal.MovieSceneSkeletalAnimationTrack)
        for i, (nm, s, e) in enumerate(segs):
            a = anim(nm)
            if not a:
                log(f"missing anim {nm}"); continue
            sec = tr.add_section()
            sec.set_range(s - (blend if i and blend else 0), e)
            sec.set_row_index(i % 2)
            p = sec.get_editor_property("params")
            p.set_editor_property("animation", a)
            sec.set_editor_property("params", p)
            if i and blend:
                try:
                    ez = sec.get_editor_property("easing")
                    dd = ez.to_dict()
                    if i == 1:
                        log(f"easing fields: {dd}")
                    ticks = int(blend * seq_tick_per_frame[0])
                    for k in list(dd.keys()):
                        kl = k.lower()
                        if "manual" in kl and "in" in kl and "duration" in kl:
                            ez.set_editor_property(k, ticks)
                        elif "manual" in kl and "in" in kl:
                            ez.set_editor_property(k, True)
                        elif kl in ("auto_ease_in_duration",):
                            ez.set_editor_property(k, ticks)
                    sec.set_editor_property("easing", ez)
                except Exception as ex:
                    log(f"easing: {ex}")

    seq_tick_per_frame = [1]

    def transform_keys(b, keys, end, constant=False):
        """keys: list of (frame, Vector loc, yaw)."""
        xt = b.add_track(unreal.MovieScene3DTransformTrack)
        xs = xt.add_section(); xs.set_range(-10, end + 10)
        ch = xs.get_all_channels()
        for fr, loc, yaw in keys:
            key(ch[0], fr, loc.x, constant); key(ch[1], fr, loc.y, constant); key(ch[2], fr, loc.z, constant)
            key(ch[5], fr, yaw, constant)
        for i in (3, 4):
            key(ch[i], 0, 0)
        for i in (6, 7, 8):
            key(ch[i], 0, 1)

    def camera(seq, label, fl, aperture=None, focus=None):
        cam = eas.spawn_actor_from_class(unreal.CineCameraActor, unreal.Vector(0, 0, 200))
        cam.set_actor_label(label)
        cc = cam.get_cine_camera_component()
        cc.set_editor_property("current_focal_length", fl)
        fs = cc.get_editor_property("focus_settings")
        if focus:
            fs.set_editor_property("focus_method", unreal.CameraFocusMethod.MANUAL)
            fs.set_editor_property("manual_focus_distance", focus)
        else:
            fs.set_editor_property("focus_method", unreal.CameraFocusMethod.DISABLE)
        cc.set_editor_property("focus_settings", fs)
        if aperture:
            cc.set_editor_property("current_aperture", aperture)
        cb = seq.add_spawnable_from_instance(cam)
        eas.destroy_actor(cam)
        return cb

    def cam_keys(cb, keys, end, constant=False):
        ct = cb.add_track(unreal.MovieScene3DTransformTrack)
        cs = ct.add_section(); cs.set_range(-10, end + 10)
        ch = cs.get_all_channels()
        prev = [None]
        for fr, frm, to in keys:
            r = look(frm, to)
            yw = r.yaw
            while prev[0] is not None and yw - prev[0] > 180:
                yw -= 360
            while prev[0] is not None and yw - prev[0] < -180:
                yw += 360
            prev[0] = yw
            key(ch[0], fr, frm.x, constant); key(ch[1], fr, frm.y, constant); key(ch[2], fr, frm.z, constant)
            key(ch[4], fr, r.pitch, constant); key(ch[5], fr, yw, constant)
        key(ch[3], 0, 0)

    def cuts(seq, shots):
        cut = seq.add_track(unreal.MovieSceneCameraCutTrack)
        for cb, s, e in shots:
            sec = cut.add_section(); sec.set_range(s, e)
            sec.set_camera_binding_id(binding_id(seq, cb))

    def light_binding(seq, actors):
        for a in actors:
            seq.add_spawnable_from_instance(a)
            eas.destroy_actor(a)

    # ------------------------------------------------------------ stills: one 16-frame shot each
    ANV = MK["anvil"]
    P_SMITH = bl(-5.45, 2.45)                    # behind the anvil, hearth at his back
    P_DUMMY = bl(2.35, -1.75)
    P_STONE = bl(6.05, 6.75)
    P_WALK = bl(0.2, -3.2)
    DUM = MK["dummy"]; STN = MK["stone"]
    STILLS = [
        # name, Teren pos, Teren faces, anim, camera from, camera at, focal, aperture
        ("01_Smith_At_The_Anvil", P_SMITH, ANV, "UAL1_Idle_Loop", bl(-2.75, 1.25, 1.45), bl(-5.4, 2.4, 1.42), 40.0, 2.8),
        ("02_Kest_Yard_At_Dawn", P_WALK, bl(0.0, 2.0), "UAL1_Idle_Loop", bl(11.0, -17.0, 5.0), bl(-1.0, 3.0, 1.0), 32.0, None),
        ("03_Practice_Yard", P_DUMMY, DUM, "UAL1_Sword_Idle", bl(1.7, -5.4, 1.3), bl(2.5, -1.9, 1.2), 32.0, 5.6),
        ("04_Haldens_Stone", P_STONE, bl(8.1, 5.0), "UAL1_Idle_Loop", bl(8.1, 5.0, 1.5), bl(6.3, 7.0, 1.15), 30.0, 4.0),
        ("05_Teren_Portrait", P_SMITH, ANV, "UAL1_Idle_Loop", bl(-3.85, 1.85, 1.62), bl(-5.43, 2.43, 1.66), 75.0, 2.0),
        ("06_Smithy_Wide", P_SMITH, ANV, "UAL1_Idle_Loop", bl(1.2, -2.8, 1.7), bl(-5.0, 2.8, 1.5), 24.0, None),
    ]
    SL = 16
    s_end = SL * len(STILLS)
    seq = new_seq("LS_KF_Stills", s_end)
    seq_tick_per_frame[0] = seq.get_tick_resolution().numerator / FPS
    tb = teren_binding(seq)
    tkeys, segs, shots = [], [], []
    for i, (nm, pos, faces, an_, cfrom, cat, fl, ap) in enumerate(STILLS):
        s, e = i * SL, (i + 1) * SL
        tkeys.append((s, pos, face_yaw(pos, faces)))
        segs.append((an_, s, e))
        dist = (cat - cfrom).length()
        cb = camera(seq, f"Cam_{nm}", fl, ap, dist if ap else None)
        cam_keys(cb, [(s, cfrom, cat)], s_end)
        shots.append((cb, s, e))
    transform_keys(tb, tkeys, s_end, constant=True)
    anim_sections(tb, segs, blend=0)
    cuts(seq, shots)
    eal.save_loaded_asset(seq)
    with open(ROOT + "/Saved/Logs/kf_stills.json", "w") as f:
        json.dump([[nm, i * SL + SL - 1] for i, (nm, *_r) in enumerate(STILLS)], f)

    # ------------------------------------------------------------ clip, ~20 s
    # A 0-5 s: wide push in over the wall at dawn, Teren idle at the smithy edge looking out
    # B 5-11 s: he walks out across the yard to the practice dummy, camera tracking beside him
    # C 11-20 s: sword idle, regular combo, heavy combo at the dummy, slow backlit orbit
    E0 = bl(-2.2, 2.8)                          # by the stool; the walk leaves through the open east side, clear of posts and whetstone
    walk_len = (P_DUMMY - E0).length() / 100.0
    walk_f = int(round(walk_len / 0.98 * FPS))
    A_END = 5 * FPS
    B_END = A_END + walk_f
    reg = anim("UAL2_Sword_Regular_Combo"); hvy = anim("UAL2_Sword_Heavy_Combo")
    reg_f = int(reg.get_play_length() * FPS) if reg else 60
    hvy_f = int(hvy.get_play_length() * FPS) if hvy else 60
    C1 = B_END + 25
    C2 = C1 + reg_f
    C3 = C2 + hvy_f
    END = C3 + 45
    seq = new_seq("LS_KF_Clip", END)
    seq_tick_per_frame[0] = seq.get_tick_resolution().numerator / FPS
    tb = teren_binding(seq)
    yaw_out = face_yaw(E0, P_DUMMY)
    yaw_dummy = face_yaw(P_DUMMY, DUM)
    transform_keys(tb, [(0, E0, yaw_out), (A_END, E0, yaw_out), (B_END, P_DUMMY, yaw_out), (B_END + 12, P_DUMMY, yaw_dummy)], END)
    anim_sections(tb, [("UAL1_Idle_Loop", 0, A_END), ("UAL1_Walk_Loop", A_END, B_END), ("UAL1_Sword_Idle", B_END, C1),
                       ("UAL2_Sword_Regular_Combo", C1, C2), ("UAL2_Sword_Heavy_Combo", C2, C3), ("UAL1_Sword_Idle", C3, END)])
    camA = camera(seq, "Cam_A_Establish", 28.0)
    cam_keys(camA, [(0, bl(11.5, -18.0, 5.4), bl(-1.5, 2.5, 1.0)), (A_END, bl(8.4, -13.0, 3.4), bl(-2.0, 1.5, 1.1))], END)
    camB = camera(seq, "Cam_B_Track", 35.0)
    mid = lambda t: E0 + (P_DUMMY - E0) * t
    bk = []
    for t, fr in ((0.0, A_END), (0.5, (A_END + B_END) // 2), (1.0, B_END)):
        p = mid(t)
        ox, oy = 260, 420
        bk.append((fr, unreal.Vector(p.x + ox, p.y + oy, 150), unreal.Vector(p.x - 40, p.y, 130)))
    cam_keys(camB, bk, END)
    camC = camera(seq, "Cam_C_Orbit", 32.0)
    ck = []
    ctr = (P_DUMMY + DUM) * 0.5
    for i, fr in enumerate(range(B_END, END + 1, max(1, (END - B_END) // 6))):
        ang = math.radians(150 - i * 7)                 # slow orbit from his open side, so the dummy never blocks him
        ck.append((fr, unreal.Vector(ctr.x + 520 * math.cos(ang), ctr.y + 520 * math.sin(ang), 125 + i * 4), unreal.Vector(ctr.x, ctr.y, 115)))
    cam_keys(camC, ck, END)
    cuts(seq, [(camA, 0, A_END), (camB, A_END, B_END), (camC, B_END, END)])
    eal.save_loaded_asset(seq)
    log(f"clip: A_END={A_END} B_END={B_END} C1={C1} C2={C2} C3={C3} END={END} ({END / FPS:.1f}s), walk {walk_len:.1f} m")

    # player start for a later playable pass
    eas.spawn_actor_from_class(unreal.PlayerStart, bl(-2.4, 1.0, 1.0), rot(yaw=yaw_out))
    les.save_current_level()
    log("DONE")
except Exception:
    log("FAILED " + traceback.format_exc())
