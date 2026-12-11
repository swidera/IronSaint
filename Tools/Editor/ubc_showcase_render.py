"""Render LS_Teren_UBC_Showcase with Movie Render Queue (1920x1080, 30 fps, JPG frames) and quit.
Full editor only: run via ubc_showcase_render.ps1 (-ExecCmds "py <this file>"). Log: Saved/Logs/ubc_showcase_render.txt"""
import os
import unreal

LOG = "C:/Users/alext/IronSaint/Saved/Logs/ubc_showcase_render.txt"
OUT = "C:/Users/alext/IronSaint/Saved/MovieRenders/Teren_UBC_Showcase"
MAP = "/Game/Varrum/Characters/Teren_UBC/Showcase/L_Teren_UBC_Showcase"
SEQ = "/Game/Varrum/Characters/Teren_UBC/Showcase/LS_Teren_UBC_Showcase"
open(LOG, "w").close()
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    os.remove(os.path.join(OUT, f))


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")
    unreal.log(f"UBC_RENDER {m}")


G = {"ticks": 0, "handle": None, "exec": None}


def finished(executor, ok):
    log(f"finished ok={ok}")
    unreal.SystemLibrary.quit_editor()


def start():
    subsys = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
    q = subsys.get_queue()
    q.delete_all_jobs()
    job = q.allocate_new_job(unreal.MoviePipelineExecutorJob)
    job.sequence = unreal.SoftObjectPath(SEQ + "." + SEQ.split("/")[-1])
    job.map = unreal.SoftObjectPath(MAP + "." + MAP.split("/")[-1])
    cfg = job.get_configuration()
    o = cfg.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
    o.output_resolution = unreal.IntPoint(1920, 1080)
    o.output_directory = unreal.DirectoryPath(OUT)
    o.file_name_format = "f_{frame_number}"
    o.zero_pad_frame_numbers = 4
    cfg.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPassBase)
    cfg.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_JPG)
    aa = cfg.find_or_add_setting_by_class(unreal.MoviePipelineAntiAliasingSetting)
    aa.spatial_sample_count = 1
    aa.temporal_sample_count = 2
    aa.engine_warm_up_count = 32
    aa.render_warm_up_count = 32
    G["exec"] = subsys.render_queue_with_executor(unreal.MoviePipelinePIEExecutor)
    G["exec"].on_executor_finished_delegate.add_callable(finished)
    log("render started")


def tick(dt):
    G["ticks"] += 1
    if G["ticks"] == 120:
        unreal.unregister_slate_post_tick_callback(G["handle"])
        try:
            start()
        except Exception as ex:
            import traceback
            log("FAILED " + traceback.format_exc())
            unreal.SystemLibrary.quit_editor()


G["handle"] = unreal.register_slate_post_tick_callback(tick)
