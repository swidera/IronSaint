"""Varrum prototype: montages from the retargeted mocap, prototype combat tables (CSV -> DataTable) and DA_CombatData_Proto.
Source of truth for tables: Content/Varrum/Data/Combat/*.csv (Weapons/AttackSteps get prototype copies with montages filled,
written by this script to Saved/ImportTemp). Output: /Game/Varrum/Prototype/{Anim,Data}. Log: Saved/Logs/proto_build.txt"""
import csv
import os
import traceback
import unreal

LOG = "C:/Users/alext/IronSaint/Saved/Logs/proto_build.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


ROOT = "C:/Users/alext/IronSaint"
ANIM = "/Game/Varrum/Prototype/Anim"
DATA = "/Game/Varrum/Prototype/Data"
TMP = f"{ROOT}/Saved/ImportTemp"
os.makedirs(TMP, exist_ok=True)
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()

# montage name -> (source sequence, blend in, blend out)
MONTAGES = {
    "AM_Light_1": ("MH_MM_Attack_01", 0.1, 0.2),
    "AM_Light_2": ("MH_MM_Attack_02", 0.1, 0.2),
    "AM_Light_3": ("MH_MM_Attack_03", 0.1, 0.25),
    "AM_Heavy_1": ("MH_MM_ChargedAttack", 0.12, 0.25),
    "AM_Dodge": ("MH_MM_Dash", 0.05, 0.2),
    "AM_Death": ("MH_MM_Death_Front_01", 0.15, 0.0),
}


def make_montage(name, seq_name, bin_, bout):
    path = f"{ANIM}/{name}"
    seq = unreal.load_asset(f"{ANIM}/{seq_name}")
    if name == "AM_Dodge":  # the dodge ability moves the capsule itself; the clip plays in place
        seq.set_editor_property("enable_root_motion", False)
        eal.save_loaded_asset(seq)
    if eal.does_asset_exist(path):
        m = unreal.load_asset(path)
    else:
        f = unreal.AnimMontageFactory()
        f.set_editor_property("source_animation", seq)
        m = at.create_asset(name, ANIM, unreal.AnimMontage, f)
    try:
        for prop, t in (("blend_in", bin_), ("blend_out", bout)):
            b = m.get_editor_property(prop)
            b.set_editor_property("blend_time", t)
            m.set_editor_property(prop, b)
    except Exception as ex:
        log(f"  blend set {name}: {ex}")
    if name == "AM_Death":
        m.set_editor_property("enable_auto_blend_out", False)
    eal.save_loaded_asset(m)
    length = seq.get_play_length()
    log(f"montage {name} <- {seq_name} length={length:.3f}s root_motion={seq.get_editor_property('enable_root_motion')}")
    return m, length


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
    lengths = {}
    for n, (s, bi, bo) in MONTAGES.items():
        _, lengths[n] = make_montage(n, s, bi, bo)

    # Attack steps: hit window at ~35-55% of the clip, combo opens at ~60%, step ends at ~85% (blend-out covers the rest).
    src = f"{ROOT}/Content/Varrum/Data/Combat/DT_AttackSteps.csv"
    with open(src, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    hdr = rows[0]
    col = {h: i for i, h in enumerate(hdr)}
    step_map = {"GladiusShield_L1": "AM_Light_1", "GladiusShield_L2": "AM_Light_2", "GladiusShield_L3": "AM_Light_3",
                "GladiusShield_H1": "AM_Heavy_1", "GladiusShield_H2": "AM_Light_3"}
    windows = {"AM_Light_1": (0.30, 0.48), "AM_Light_2": (0.30, 0.48), "AM_Light_3": (0.32, 0.52), "AM_Heavy_1": (0.45, 0.62)}
    for r in rows[1:]:
        m = step_map.get(r[0])
        if not m:
            continue
        L = lengths[m]
        w0, w1 = windows[m]
        r[col["Montage"]] = f"/Script/Engine.AnimMontage'{ANIM}/{m}.{m}'"
        r[col["bUseFallbackWindow"]] = "True"
        r[col["HitWindowStart"]] = f"{L * w0:.2f}"
        r[col["HitWindowEnd"]] = f"{L * w1:.2f}"
        r[col["InputBufferStart"]] = f"{L * 0.15:.2f}"
        r[col["ComboOpenTime"]] = f"{L * 0.58:.2f}"
        r[col["StepDuration"]] = f"{L * 0.85:.2f}"
    steps_csv = f"{TMP}/DT_AttackSteps_Proto.csv"
    with open(steps_csv, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)

    # Weapons: unarmed stand-in on the gladius row (no meshes; the fallback trace reaches forward from the hand).
    src = f"{ROOT}/Content/Varrum/Data/Combat/DT_Weapons.csv"
    with open(src, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    col = {h: i for i, h in enumerate(rows[0])}
    for r in rows[1:]:
        if r[0] == "Gladius_Common":
            r[col["TraceRadius"]] = "18"
            r[col["FallbackTraceLength"]] = "70"
    weapons_csv = f"{TMP}/DT_Weapons_Proto.csv"
    with open(weapons_csv, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)

    C = f"{ROOT}/Content/Varrum/Data/Combat"
    tables = {
        "Weapons": import_table(weapons_csv, "DT_Weapons_Proto", "/Script/Varrum.VarrumWeaponRow"),
        "AttackSteps": import_table(steps_csv, "DT_AttackSteps_Proto", "/Script/Varrum.VarrumAttackStepRow"),
        "Spells": import_table(f"{C}/DT_Spells.csv", "DT_Spells_Proto", "/Script/Varrum.VarrumSpellRow"),
        "CombatTuning": import_table(f"{C}/DT_CombatTuning.csv", "DT_CombatTuning_Proto", "/Script/Varrum.VarrumCombatTuningRow"),
        "Difficulty": import_table(f"{C}/DT_Difficulty.csv", "DT_Difficulty_Proto", "/Script/Varrum.VarrumDifficultyRow"),
        "CharacterStats": import_table(f"{C}/DT_CharacterStats.csv", "DT_CharacterStats_Proto", "/Script/Varrum.VarrumCharacterStatsRow"),
    }
    da_path = f"{DATA}/DA_CombatData_Proto"
    da = unreal.load_asset(da_path) if eal.does_asset_exist(da_path) else \
        at.create_asset("DA_CombatData_Proto", DATA, unreal.VarrumCombatData, unreal.DataAssetFactory())
    for k, v in tables.items():
        prop = {"Weapons": "weapons", "AttackSteps": "attack_steps", "Spells": "spells", "CombatTuning": "combat_tuning",
                "Difficulty": "difficulty", "CharacterStats": "character_stats"}[k]
        if v:
            da.set_editor_property(prop, v)
    eal.save_loaded_asset(da)
    log("DA_CombatData_Proto saved")
    log("DONE")
except Exception:
    log("FAILED " + traceback.format_exc())
