"""Varrum look test: open L_LookTest_Brannoc in the (rendering) editor, pilot each Cam_* actor in game view and take a
1920x1080 high-res screenshot, then quit. Run via looktest_shots.ps1 (full editor, -ExecCmds "py <this file>").
The wrapper turns off the background CPU throttle with a command-line ini override (not saved)."""
import os
import unreal

MAP = "/Game/Varrum/Maps/LookTest/L_LookTest_Brannoc" + ("_JRPG" if os.environ.get("LOOKTEST_VARIANT", "") == "jrpg" else "")
OUT = "C:/Users/alext/IronSaint/Saved/Screenshots/WindowsEditor"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
state = {"frame": 0, "step": "load", "cams": [], "i": 0, "t": 0, "busy": False}


def cmd(c):
    unreal.SystemLibrary.execute_console_command(None, c)


def tick(dt):
    s = state
    if s["busy"]:
        return
    s["busy"] = True
    try:
        step(s)
    finally:
        s["busy"] = False


def step(s):
    s["frame"] += 1
    if s["step"] == "load":
        s["step"] = "settle"; s["t"] = s["frame"]
        les.load_level(MAP)
        return
    if s["step"] == "settle" and s["frame"] - s["t"] > 600:  # let shader compiles and streaming finish
        s["cams"] = sorted([a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("Cam_")], key=lambda a: a.get_actor_label())
        for c in ("r.Streaming.FullyLoadUsedTextures 1", "r.ScreenPercentage 100"):
            cmd(c)
        unreal.log(f"LOOKTEST_SHOTS cams={len(s['cams'])}")
        s["step"] = "pilot"
        return
    if s["step"] == "pilot":
        if s["i"] >= len(s["cams"]):
            s["step"] = "quit"; s["t"] = s["frame"]
            return
        s["step"] = "wait"; s["t"] = s["frame"]
        cam = s["cams"][s["i"]]
        les.pilot_level_actor(cam)
        les.editor_set_game_view(True)
        try:
            les.editor_set_viewport_realtime(True)
        except Exception:
            pass
        les.editor_invalidate_viewports()
        return
    if s["step"] == "wait" and s["frame"] - s["t"] > 120:
        s["step"] = "after"; s["t"] = s["frame"]
        cam = s["cams"][s["i"]]
        out = f"{OUT}/{cam.get_actor_label()}.png"
        unreal.log(f"LOOKTEST_SHOT {cam.get_actor_label()}")
        try:
            unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, out, camera=cam, capture_hdr=False, delay=0.0, force_game_view=True)
        except Exception as ex:
            unreal.log_warning(f"take_high_res_screenshot failed: {ex}; falling back to HighResShot")
            cmd(f"HighResShot 1920x1080 filename={out}")
        return
    if s["step"] == "after" and s["frame"] - s["t"] > 90:
        les.eject_pilot_level_actor()
        s["i"] += 1
        s["step"] = "pilot"
        return
    if s["step"] == "quit" and s["frame"] - s["t"] > 30:
        s["step"] = "done"
        unreal.log("LOOKTEST_SHOTS_DONE")
        unreal.unregister_slate_post_tick_callback(s["handle"])
        unreal.SystemLibrary.quit_editor()


state["handle"] = unreal.register_slate_post_tick_callback(tick)



