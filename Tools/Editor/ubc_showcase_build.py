"""Build a small showcase for the test Teren: map L_Teren_UBC_Showcase (cobbled yard, dawn sun, no ray tracing)
and level sequence LS_Teren_UBC_Showcase where he idles, walks, jogs, sprints, then runs sword moves, with a
following camera. Headless-safe (commandlet). Log: Saved/Logs/ubc_showcase_build.txt"""
import math
import traceback
import unreal

LOG = "C:/Users/alext/IronSaint/Saved/Logs/ubc_showcase_build.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


DST = "/Game/Varrum/Characters/Teren_UBC"
MAP = DST + "/Showcase/L_Teren_UBC_Showcase"
SEQ_NAME = "LS_Teren_UBC_Showcase"
MESH = DST + "/Teren_UBC/SkeletalMeshes/Teren_UBC"
A1 = DST + "/Anim/UAL1/"
A2 = DST + "/Anim/UAL2/"
FPS = 30
eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
at = unreal.AssetToolsHelpers.get_asset_tools()

# ground speeds measured from the clips' foot contact (m/s), Blender ubc foot_speed check
SPEED = {"UAL1_Walk_Loop": 0.98, "UAL1_Jog_Fwd_Loop": 5.4, "UAL1_Sprint_Loop": 8.3}


def anim(name):
    return unreal.load_asset((A1 if name.startswith("UAL1") else A2) + name)


def spawn(cls, loc, rot=(0, 0, 0)):
    return eas.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2]))


def key(ch, frame, value):
    ch.add_key(unreal.FrameNumber(int(frame)), float(value), interpolation=unreal.MovieSceneKeyInterpolation.LINEAR)


try:
    # ---------- map ----------
    if eal.does_asset_exist(MAP):
        eal.delete_asset(MAP)
    les.new_level(MAP)
    sun = spawn(unreal.DirectionalLight, (0, 0, 800), (0, -28, -140))
    c = sun.light_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_intensity(9.0)
    c.set_editor_property("use_temperature", True); c.set_editor_property("temperature", 5300.0)
    c.set_editor_property("atmosphere_sun_light", True)
    spawn(unreal.SkyAtmosphere, (0, 0, 0))
    sky = spawn(unreal.SkyLight, (0, 0, 300))
    sc = sky.light_component
    sc.set_mobility(unreal.ComponentMobility.MOVABLE); sc.set_editor_property("real_time_capture", True)
    sc.set_intensity(1.2)
    fog = spawn(unreal.ExponentialHeightFog, (0, 0, 0))
    fog.component.set_editor_property("fog_density", 0.012)
    ppv = spawn(unreal.PostProcessVolume, (0, 0, 0))
    ppv.set_editor_property("unbound", True)
    pps = ppv.get_editor_property("settings")
    for k, v in (("override_auto_exposure_method", True), ("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL),
                 ("override_auto_exposure_bias", True), ("auto_exposure_bias", 10.4),
                 ("override_motion_blur_amount", True), ("motion_blur_amount", 0.0),
                 ("override_bloom_intensity", True), ("bloom_intensity", 0.4),
                 ("override_vignette_intensity", True), ("vignette_intensity", 0.35)):
        try:
            pps.set_editor_property(k, v)
        except Exception as ex:
            log(f"ppv {k}: {ex}")
    ppv.set_editor_property("settings", pps)
    plane = unreal.load_asset("/Engine/BasicShapes/Plane")
    cobble = unreal.load_asset("/Game/Varrum/LookTest/Materials/MI_LT_Cobble")
    for i in range(8):                       # 8 tiles of 10 m along the run
        fl = spawn(unreal.StaticMeshActor, (-1000 + i * 1000, 0, 0))
        fl.static_mesh_component.set_static_mesh(plane)
        fl.set_actor_scale3d(unreal.Vector(10, 30, 1))
        if cobble:
            fl.static_mesh_component.set_material(0, cobble)
    props = [("/Game/Varrum/LookTest/Meshes/wine_barrel_01/SM_wine_barrel_01", (250, 260, 0)),
             ("/Game/Varrum/LookTest/Meshes/wooden_crate_01/SM_wooden_crate_01", (900, 330, 0)),
             ("/Game/Varrum/LookTest/Meshes/wooden_barrels_01/SM_wooden_barrels_01", (2600, 360, 0)),
             ("/Game/Varrum/LookTest/Meshes/boulder_01/SM_boulder_01", (4600, 420, 0))]
    for path, loc in props:
        m = unreal.load_asset(path)
        if m:
            pa = spawn(unreal.StaticMeshActor, loc)
            pa.static_mesh_component.set_static_mesh(m)
        else:
            log(f"prop missing {path}")

    # ---------- Teren ----------
    teren = spawn(unreal.SkeletalMeshActor, (0, 0, 0))
    teren.set_actor_label("Teren_UBC")
    smc = teren.skeletal_mesh_component
    smc.set_skeletal_mesh_asset(unreal.load_asset(MESH))
    smc.set_mobility(unreal.ComponentMobility.MOVABLE)
    smc.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    smc.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    # face him down +X: toes point along (ball - foot)
    d = smc.get_socket_location("ball_l") - smc.get_socket_location("foot_l")
    yaw0 = math.degrees(math.atan2(d.y, d.x))
    yaw = -yaw0
    teren.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=yaw), False)
    log(f"toe dir {d} -> actor yaw {yaw:.1f}")

    # ---------- timeline ----------
    plan = [("UAL1_Idle_Loop", 3.5), ("UAL1_Walk_Loop", 5.0), ("UAL1_Jog_Fwd_Loop", 3.0), ("UAL1_Sprint_Loop", 2.0),
            ("UAL1_Jog_Fwd_Loop", 0.5), ("UAL1_Walk_Loop", 0.6), ("UAL1_Sword_Idle", 1.5),
            ("UAL2_Sword_Regular_Combo", None), ("UAL2_Sword_Heavy_Combo", None), ("UAL2_Sword_Dash", None),
            ("UAL1_Sword_Idle", 2.0)]
    segs = []
    f = 0
    x = 0.0
    for nm, secs in plan:
        a = anim(nm)
        if not a:
            log(f"missing anim {nm}"); continue
        n = int(round((secs if secs else a.get_play_length()) * FPS))
        x1 = x + SPEED.get(nm, 0.0) * 100.0 * n / FPS
        segs.append((nm, a, f, f + n, x, x1))
        f += n; x = x1
    END = f
    log(f"segments: {[(s[0], s[2], s[3], round(s[4]), round(s[5])) for s in segs]}")

    # ---------- sequence ----------
    seq_path = f"{DST}/Showcase/{SEQ_NAME}"
    if eal.does_asset_exist(seq_path):
        eal.delete_asset(seq_path)
    seq = at.create_asset(SEQ_NAME, f"{DST}/Showcase", unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
    seq.set_display_rate(unreal.FrameRate(FPS, 1))
    seq.set_playback_start(0); seq.set_playback_end(END)
    tb = seq.add_spawnable_from_instance(teren)
    eas.destroy_actor(teren)
    tr = tb.add_track(unreal.MovieSceneSkeletalAnimationTrack)
    BL = 6                                        # frames of blend between clips
    for i, (nm, a, s, e, x0, x1) in enumerate(segs):
        sec = tr.add_section()
        sec.set_range(s - BL if i else -2, e)
        sec.set_row_index(i % 2)
        p = sec.get_editor_property("params")
        p.set_editor_property("animation", a)
        sec.set_editor_property("params", p)
        try:
            ez = sec.get_editor_property("easing")
            if i == 1:
                log("easing props: " + ", ".join(a for a in dir(ez) if not a.startswith("_")))
            if i:
                ez.set_editor_property("manual_ease_in", True)
                ez.set_editor_property("manual_ease_in_duration", int(BL * seq.get_tick_resolution().numerator / FPS))
            sec.set_editor_property("easing", ez)
        except Exception as ex:
            log(f"easing: {ex}")
    xt = tb.add_track(unreal.MovieScene3DTransformTrack)
    xs = xt.add_section(); xs.set_range(0, END)
    ch = xs.get_all_channels()                    # loc x y z, rot x(roll) y(pitch) z(yaw), scale x y z
    for nm, a, s, e, x0, x1 in segs:
        key(ch[0], s, x0); key(ch[0], e, x1)
    key(ch[1], 0, 0); key(ch[2], 0, 0); key(ch[5], 0, yaw)
    for i in (6, 7, 8):
        key(ch[i], 0, 1)

    # camera: close on the face, pulls back and tracks him down the yard, then circles the sword work
    cam = spawn(unreal.CineCameraActor, (150, -160, 160))
    cam.set_actor_label("ShowcaseCam")
    cc = cam.get_cine_camera_component()
    cc.set_editor_property("current_focal_length", 35.0)
    fs = cc.get_editor_property("focus_settings"); fs.set_editor_property("focus_method", unreal.CameraFocusMethod.DISABLE)
    cc.set_editor_property("focus_settings", fs)
    cb = seq.add_spawnable_from_instance(cam)
    eas.destroy_actor(cam)
    ct = cb.add_track(unreal.MovieScene3DTransformTrack)
    cs = ct.add_section(); cs.set_range(0, END)
    cch = cs.get_all_channels()
    sword_start = next(s[2] for s in segs if s[0] == "UAL1_Sword_Idle")
    xe = segs[-1][5]
    # follow keys: sit ahead-left of him while he moves
    follow = []
    for nm, a, s, e, x0, x1 in segs[1:6]:
        lead = 260 if "Walk" in nm else 420
        follow += [(s + 20, x0 + lead, -380 if "Walk" in nm else -520, 150), (e, x1 + lead, -380 if "Walk" in nm else -520, 150)]
    keys = [(0, 170, -150, 160), (int(2.5 * FPS), 210, -230, 155)] + follow + [
        (sword_start + 10, xe + 380, -380, 160), (sword_start + 150, xe + 520, 0, 165),
        (END - 60, xe + 300, 420, 160), (END, xe + 330, 380, 170)]
    keys.sort(key=lambda k: k[0])

    def teren_x(fr):
        for nm, a, s0, e0, x0, x1 in segs:
            if s0 <= fr <= e0:
                return x0 + (x1 - x0) * (fr - s0) / max(e0 - s0, 1)
        return segs[-1][5]

    last = -1
    prev_yaw = [None]
    for fr, kx, ky, kz in keys:
        if fr <= last:
            continue
        last = fr
        key(cch[0], fr, kx); key(cch[1], fr, ky); key(cch[2], fr, kz)
        tx = teren_x(fr)
        dx, dy, dz = tx - kx, 0 - ky, 120 - kz
        yw = math.degrees(math.atan2(dy, dx))
        while prev_yaw[0] is not None and yw - prev_yaw[0] > 180:
            yw -= 360
        while prev_yaw[0] is not None and yw - prev_yaw[0] < -180:
            yw += 360
        prev_yaw[0] = yw
        key(cch[5], fr, yw)
        key(cch[4], fr, math.degrees(math.atan2(dz, math.hypot(dx, dy))))
    cut = seq.add_track(unreal.MovieSceneCameraCutTrack)
    csec = cut.add_section(); csec.set_range(0, END)
    bid = None
    for fn in (lambda: seq.get_binding_id(cb), lambda: unreal.MovieSceneSequenceExtensions.get_binding_id(seq, cb),
               lambda: cb.get_binding_id() if hasattr(cb, "get_binding_id") else None):
        try:
            bid = fn()
            if bid:
                break
        except Exception as ex:
            log(f"binding id try: {ex}")
    csec.set_camera_binding_id(bid)
    log(f"camera keys {len(keys)}; END={END} frames ({END / FPS:.1f}s)")
    eal.save_loaded_asset(seq)
    les.save_current_level()
    log("DONE")
except Exception:
    log("FAILED " + traceback.format_exc())
