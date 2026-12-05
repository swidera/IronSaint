"""Varrum: full-editor trampoline. Waits ~300 frames for the editor to settle, runs the script named in env RUNPY_SCRIPT,
saves dirty content packages (env RUNPY_SAVE=0 to skip), then quits. Use with run_editor_full.ps1 -Script <this file>."""
import os, runpy, traceback
import unreal

st = {"f": 0, "done": False}


def tick(dt):
    st["f"] += 1
    if st["done"] or st["f"] < int(os.environ.get("RUNPY_WAIT", "300")):
        return
    st["done"] = True
    try:
        runpy.run_path(os.environ["RUNPY_SCRIPT"], run_name="__main__")
        if os.environ.get("RUNPY_SAVE", "1") == "1":
            unreal.EditorLoadingAndSavingUtils.save_dirty_packages(False, True)
    except Exception:
        unreal.log_error("RUNPY failed: " + traceback.format_exc())
    finally:
        unreal.unregister_slate_post_tick_callback(st["h"])
        unreal.SystemLibrary.quit_editor()


st["h"] = unreal.register_slate_post_tick_callback(tick)
