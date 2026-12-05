"""Varrum: full-editor wrapper for mh_teren_build.py (TextureGraph only runs in the full editor). Waits for the editor to
settle, runs the build, saves every dirty package, then quits. Run: run_editor_full.ps1 -Script <this file>"""
import runpy
import unreal

st = {"f": 0, "done": False}


def tick(dt):
    st["f"] += 1
    if st["done"] or st["f"] < 300:
        return
    st["done"] = True
    try:
        runpy.run_path("C:/Users/alext/IronSaint/Tools/Editor/mh_teren_build.py")
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(False, True)
        unreal.log("MH_BUILD saved dirty packages")
    except Exception as ex:
        unreal.log_error(f"MH_BUILD failed: {ex}")
    finally:
        unreal.unregister_slate_post_tick_callback(st["h"])
        unreal.SystemLibrary.quit_editor()


st["h"] = unreal.register_slate_post_tick_callback(tick)

