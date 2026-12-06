"""Varrum prototype: attack montages from the retargeted Quaternius UAL2 sword clips, plus the matching DT_AttackSteps_Proto
timings and BP_Teren_Proto's loadout. Replaces the Unreal mannequin attack clips, which barely move once retargeted.
Light 1-3 = Sword_Regular_A(+Rec) / B(+Rec) / C, Heavy 1 = Sword_Dash, Heavy 2 = Shield_OneShot.
Log: Saved/Logs/proto_ual2_attacks.txt"""
import csv
import traceback
import unreal

LOG = "C:/Users/alext/IronSaint/Saved/Logs/proto_ual2_attacks.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


ROOT = "C:/Users/alext/IronSaint"
ANIM = "/Game/Varrum/Prototype/Anim"
U = f"{ANIM}/UAL2"
DATA = "/Game/Varrum/Prototype/Data"
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()

# montage -> (clips in order, blend in, blend out)
ATTACKS = {
    "AM_Sword_L1": (["MH_Sword_Regular_A", "MH_Sword_Regular_A_Rec"], 0.08, 0.2),
    "AM_Sword_L2": (["MH_Sword_Regular_B", "MH_Sword_Regular_B_Rec"], 0.08, 0.2),
    "AM_Sword_L3": (["MH_Sword_Regular_C"], 0.08, 0.25),
    "AM_Sword_H1": (["MH_Sword_Dash"], 0.1, 0.25),
    "AM_Sword_H2": (["MH_Shield_OneShot"], 0.08, 0.2),
}
# step row -> (montage, hit window start/end, combo open, step duration) in seconds, from the clip lengths:
# the strike part of A is 0.43 s and of B 0.53 s; the _Rec half only plays when no follow-up input arrives.
STEPS = {
    "GladiusShield_L1": ("AM_Sword_L1", 0.15, 0.38, 0.40, 0.95),
    "GladiusShield_L2": ("AM_Sword_L2", 0.18, 0.46, 0.50, 1.05),
    "GladiusShield_L3": ("AM_Sword_L3", 0.45, 0.95, 1.20, 1.70),
    "GladiusShield_H1": ("AM_Sword_H1", 0.45, 0.85, 0.95, 1.35),
    "GladiusShield_H2": ("AM_Sword_H2", 0.22, 0.45, 0.60, 0.75),
}


def make_montage(name, clips, bin_, bout):
    path = f"{U}/{name}"
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    seqs = [unreal.load_asset(f"{U}/{c}") for c in clips]
    f = unreal.AnimMontageFactory()
    f.set_editor_property("source_animation", seqs[0])
    m = at.create_asset(name, U, unreal.AnimMontage, f)
    if len(seqs) > 1:
        tracks = m.get_editor_property("slot_anim_tracks")
        track = tracks[0]
        at_ = track.get_editor_property("anim_track")
        segs = list(at_.get_editor_property("anim_segments"))
        pos = seqs[0].get_play_length()
        for s in seqs[1:]:
            seg = unreal.AnimSegment()
            seg.set_editor_property("anim_reference", s)
            seg.set_editor_property("start_pos", pos)
            seg.set_editor_property("anim_start_time", 0.0)
            seg.set_editor_property("anim_end_time", s.get_play_length())
            seg.set_editor_property("anim_play_rate", 1.0)
            seg.set_editor_property("looping_count", 1)
            segs.append(seg)
            pos += s.get_play_length()
        at_.set_editor_property("anim_segments", segs)
        track.set_editor_property("anim_track", at_)
        m.set_editor_property("slot_anim_tracks", [track] + list(tracks)[1:])
        try:
            m.set_editor_property("sequence_length", pos)
        except Exception as ex:
            log(f"{name} length: {ex}")
    for prop, t in (("blend_in", bin_), ("blend_out", bout)):
        ab = m.get_editor_property(prop)
        ab.set_editor_property("blend_time", t)
        m.set_editor_property(prop, ab)
    eal.save_loaded_asset(m)
    log(f"{name}: {clips} total={sum(s.get_play_length() for s in seqs):.2f}s play_length={m.get_play_length():.2f}s")
    return m


def import_table(csv_path, asset_name, struct_path):
    st = unreal.load_object(None, struct_path)
    s = unreal.CSVImportSettings()
    s.set_editor_property("import_row_struct", st)
    s.set_editor_property("import_type", unreal.CSVImportType.ECSV_DATA_TABLE)
    fac = unreal.CSVImportFactory()
    fac.set_editor_property("automated_import_settings", s)
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", csv_path)
    t.set_editor_property("destination_path", DATA)
    t.set_editor_property("destination_name", asset_name)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("automated", True)
    t.set_editor_property("save", True)
    t.set_editor_property("factory", fac)
    at.import_asset_tasks([t])
    a = unreal.load_asset(f"{DATA}/{asset_name}")
    rows = unreal.DataTableFunctionLibrary.get_data_table_row_names(a) if a else None
    log(f"table {asset_name}: {len(rows) if rows else 'FAILED'} rows")
    return a


try:
    for n, (clips, bi, bo) in ATTACKS.items():
        make_montage(n, clips, bi, bo)

    src = f"{ROOT}/Content/Varrum/Data/Combat/DT_AttackSteps.csv"
    with open(src, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    col = {h: i for i, h in enumerate(rows[0])}
    for r in rows[1:]:
        st = STEPS.get(r[0])
        if not st:
            continue
        m, w0, w1, combo, dur = st
        r[col["Montage"]] = f"/Script/Engine.AnimMontage'{U}/{m}.{m}'"
        r[col["bUseFallbackWindow"]] = "True"
        r[col["HitWindowStart"]] = f"{w0:.2f}"
        r[col["HitWindowEnd"]] = f"{w1:.2f}"
        r[col["InputBufferStart"]] = f"{w0 * 0.6:.2f}"
        r[col["ComboOpenTime"]] = f"{combo:.2f}"
        r[col["StepDuration"]] = f"{dur:.2f}"
    steps_csv = f"{ROOT}/Saved/ImportTemp/DT_AttackSteps_Proto.csv"
    with open(steps_csv, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
    import_table(steps_csv, "DT_AttackSteps_Proto", "/Script/Varrum.VarrumAttackStepRow")

    # Teren carries the gladius-and-shield row (no meshes yet: the fallback trace reaches forward from the hand).
    bp = unreal.load_asset("/Game/Varrum/Prototype/Blueprints/BP_Teren_Proto")
    cdo = unreal.get_default_object(bp.generated_class())
    w = cdo.get_editor_property("weapon")
    log(f"loadout before: {list(w.get_editor_property('loadout'))}")
    w.set_editor_property("loadout", ["Gladius_Common"])
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp)
    log(f"loadout after: {list(unreal.get_default_object(bp.generated_class()).get_editor_property('weapon').get_editor_property('loadout'))}")
    log("DONE")
except Exception:
    log("FAILED " + traceback.format_exc())
