"""Varrum prototype: montages from the retargeted UAL2 clips, wired into the prototype characters.
- AM_BlockHold (looping hold, played while State.Blocking), AM_HitReact, AM_BlockedHit for Teren
- AM_Dummy_HitReact / AM_Dummy_Stagger for the training dummies
Log: Saved/Logs/proto_ual2_montages.txt"""
import traceback
import unreal

LOG = "C:/Users/alext/IronSaint/Saved/Logs/proto_ual2_montages.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


A = "/Game/Varrum/Prototype/Anim/UAL2"
BPS = "/Game/Varrum/Prototype/Blueprints"
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()


def montage(name, seq_name, loop=False, blend_in=0.15, blend_out=0.2):
    path = f"{A}/{name}"
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    seq = unreal.load_asset(f"{A}/{seq_name}")
    f = unreal.AnimMontageFactory()
    f.set_editor_property("source_animation", seq)
    m = at.create_asset(name, A, unreal.AnimMontage, f)
    for prop, t in (("blend_in", blend_in), ("blend_out", blend_out)):
        ab = m.get_editor_property(prop)
        try:
            ab.set_editor_property("blend_time", t)
            m.set_editor_property(prop, ab)
        except Exception as ex:
            log(f"{name} {prop}: {ex}")
    slots = [str(t.get_editor_property("slot_name")) for t in m.get_editor_property("slot_anim_tracks")]
    # "Hold" montages are frozen at the guard frame by BP_Teren_Proto while State.Blocking is on (no loop needed).
    eal.save_loaded_asset(m)
    log(f"{name}: from {seq_name} len={seq.get_play_length():.2f}s slots={slots} loop={loop}")
    return m


try:
    block = montage("AM_BlockHold", "MH_Sword_Block", loop=True, blend_in=0.12, blend_out=0.15)
    hit = montage("AM_HitReact", "MH_Hit_Knockback", blend_in=0.05)
    blocked = montage("AM_BlockedHit", "MH_Idle_Shield_Break", blend_in=0.05)
    d_hit = montage("AM_Dummy_HitReact", "Manny_Hit_Knockback", blend_in=0.05)
    d_stag = montage("AM_Dummy_Stagger", "Manny_Idle_Shield_Break", blend_in=0.05)

    bp = unreal.load_asset(f"{BPS}/BP_Teren_Proto")
    cdo = unreal.get_default_object(bp.generated_class())
    cdo.set_editor_property("hit_react_montages", [hit, hit])
    cdo.set_editor_property("blocked_hit_montage", blocked)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp)
    dbp = unreal.load_asset(f"{BPS}/BP_Dummy_Proto")
    dcdo = unreal.get_default_object(dbp.generated_class())
    dcdo.set_editor_property("hit_react_montages", [d_hit, d_hit])
    dcdo.set_editor_property("stagger_montage", d_stag)
    unreal.BlueprintEditorLibrary.compile_blueprint(dbp)
    eal.save_loaded_asset(dbp)
    log("characters wired")
    for abp in ("/Game/Varrum/Prototype/Anim/MH_ABP_Unarmed", "/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed"):
        a = unreal.load_asset(abp)
        try:
            names = unreal.AnimationLibrary.get_anim_graph_slot_names(a) if hasattr(unreal.AnimationLibrary, "get_anim_graph_slot_names") else "?"
        except Exception as ex:
            names = f"err {ex}"
        log(f"{abp} slots: {names}")
    log("DONE")
except Exception:
    log("FAILED " + traceback.format_exc())


