"""Render the Kest forge sequences with Movie Render Queue, then quit. Full editor only (kf_render.ps1 runs it).
KF_SEQ = comma list of Stills,Clip (default both). Stills: PNG, 8 spatial samples. Clip: JPG frames, 2 temporal samples.
Output: Saved/MovieRenders/KestForge_<seq>/. Log: Saved/Logs/kf_render.txt"""
import os
import traceback
import unreal

ROOT = "C:/Users/alext/IronSaint"
LOG = ROOT + "/Saved/Logs/kf_render.txt"
MAP = "/Game/Varrum/Maps/KestForge/L_KestForge"
CIN = "/Game/Varrum/Env/KestForge/Cinematics"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")
    unreal.log(f"KF_RENDER {m}")


WHICH = [s for s in os.environ.get("KF_SEQ", "Stills,Clip").split(",") if s]
G = {"ticks": 0, "handle": None, "exec": None}


def finished(executor, ok):
    log(f"finished ok={ok}")
    unreal.SystemLibrary.quit_editor()


def start():
    subsys = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
    q = subsys.get_queue()
    q.delete_all_jobs()
    for name in WHICH:
        out = f"{ROOT}/Saved/MovieRenders/KestForge_{name}"
        os.makedirs(out, exist_ok=True)
        for f in os.listdir(out):
            os.remove(os.path.join(out, f))
        job = q.allocate_new_job(unreal.MoviePipelineExecutorJob)
        job.job_name = name
        seq = f"{CIN}/LS_KF_{name}"
        job.sequence = unreal.SoftObjectPath(seq + "." + seq.split("/")[-1])
        job.map = unreal.SoftObjectPath(MAP + "." + MAP.split("/")[-1])
        cfg = job.get_configuration()
        o = cfg.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
        o.output_resolution = unreal.IntPoint(1920, 1080)
        o.output_directory = unreal.DirectoryPath(out)
        o.file_name_format = "f_{frame_number}"
        o.zero_pad_frame_numbers = 4
        cfg.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPassBase)
        aa = cfg.find_or_add_setting_by_class(unreal.MoviePipelineAntiAliasingSetting)
        if name == "Stills":
            cfg.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_PNG)
            aa.spatial_sample_count = 6
            aa.temporal_sample_count = 1
        else:
            cfg.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_JPG)
            aa.spatial_sample_count = 1
            aa.temporal_sample_count = 3
        aa.override_anti_aliasing = True
        aa.anti_aliasing_method = unreal.AntiAliasingMethod.AAM_TSR
        aa.engine_warm_up_count = 48
        aa.render_warm_up_count = 48
        try:
            cv = cfg.find_or_add_setting_by_class(unreal.MoviePipelineConsoleVariableSetting)
            cv.add_or_update_console_variable("r.VolumetricFog.GridPixelSize", 8)
            cv.add_or_update_console_variable("r.VolumetricFog.GridSizeZ", 128)
            cv.add_or_update_console_variable("r.Shadow.MaxCSMResolution", 4096)
        except Exception as ex:
            log(f"cvars: {ex}")
        log(f"job {name} -> {out}")
    G["exec"] = subsys.render_queue_with_executor(unreal.MoviePipelinePIEExecutor)
    G["exec"].on_executor_finished_delegate.add_callable(finished)
    log("render started")


def tick(dt):
    G["ticks"] += 1
    if G["ticks"] == 120:
        unreal.unregister_slate_post_tick_callback(G["handle"])
        try:
            start()
        except Exception:
            log("FAILED " + traceback.format_exc())
            unreal.SystemLibrary.quit_editor()


G["handle"] = unreal.register_slate_post_tick_callback(tick)
