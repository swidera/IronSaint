"""
Varrum: The Iron Saint - reimport dialogue, speaker, string-table and quest data inside the Unreal Editor.

Run inside the editor (needs the Varrum C++ module compiled and the Python Editor Script Plugin enabled):
    Output Log > Cmd dropdown "Python" > py "Tools/Editor/import_dialogue.py"
or from a command line (headless):
    UnrealEditor-Cmd.exe Varrum.uproject -run=pythonscript -script="<abs path>/Tools/Editor/import_dialogue.py"

What it does (see Tools/import_dialogue.md):
  Content/Varrum/Data/Dialogue/DT_Dialogue_*.csv -> /Game/Varrum/Data/Dialogue/DT_Dialogue_*  (row struct FVarrumDialogueLine)
  Content/Varrum/Data/Dialogue/DT_Speakers.csv   -> /Game/Varrum/Data/Dialogue/DT_Speakers     (row struct FVarrumSpeakerRow)
  Content/Varrum/Data/Strings/ST_*.csv           -> /Game/Varrum/Data/Strings/ST_*             (String Table assets)
  Content/Varrum/Data/Quests/Quest_*.json        -> /Game/Varrum/Data/Quests/DA_Quest_*        (UVarrumQuestDataAsset)

The CSV files stay the source of truth. Never edit the generated assets by hand; edit the CSV/JSON and rerun.
"""

import csv
import io
import json
import os

import unreal

CONTENT_DIR = os.path.normpath(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir()))
SAVED_DIR = os.path.normpath(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()))
TEMP_DIR = os.path.join(SAVED_DIR, "ImportTemp", "Dialogue")

DIALOGUE_DISK = os.path.join(CONTENT_DIR, "Varrum", "Data", "Dialogue")
STRINGS_DISK = os.path.join(CONTENT_DIR, "Varrum", "Data", "Strings")
QUESTS_DISK = os.path.join(CONTENT_DIR, "Varrum", "Data", "Quests")

DIALOGUE_PKG = "/Game/Varrum/Data/Dialogue"
STRINGS_PKG = "/Game/Varrum/Data/Strings"
QUESTS_PKG = "/Game/Varrum/Data/Quests"

DIALOGUE_STRUCT = "/Script/Varrum.VarrumDialogueLine"
SPEAKER_STRUCT = "/Script/Varrum.VarrumSpeakerRow"

DIALOGUE_COLUMNS = ["Name", "SceneId", "Speaker", "Emotion", "NonVerbal", "AudioAsset", "Next",
                    "Choices", "SetFlag", "RequireFlag", "Camera", "Direction"]

# Enum cells that may be empty in the CSV; the engine importer needs a value name.
ENUM_DEFAULTS = {"Emotion": "Neutral", "NonVerbal": "None"}

asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
problems = []


def log(msg):
    unreal.log("[Varrum import] " + msg)


def warn(msg):
    problems.append(msg)
    unreal.log_warning("[Varrum import] " + msg)


# ---------------------------------------------------------------------------------------------------------------------
# DataTables
# ---------------------------------------------------------------------------------------------------------------------

def prepare_dialogue_csv(src_path):
    """Copies a dialogue CSV to Saved/ImportTemp with empty enum cells filled (Emotion=Neutral, NonVerbal=None)."""
    with io.open(src_path, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    if not rows:
        warn("%s is empty" % src_path)
        return None
    header = rows[0]
    if header != DIALOGUE_COLUMNS:
        warn("%s header is %s, expected %s" % (os.path.basename(src_path), header, DIALOGUE_COLUMNS))
        return None
    fixed = [header]
    for row in rows[1:]:
        if not any(cell.strip() for cell in row):
            continue
        row = row + [""] * (len(header) - len(row))
        for column, default in ENUM_DEFAULTS.items():
            i = header.index(column)
            if not row[i].strip():
                row[i] = default
        fixed.append(row)

    os.makedirs(TEMP_DIR, exist_ok=True)
    dst_path = os.path.join(TEMP_DIR, os.path.basename(src_path))
    with io.open(dst_path, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(fixed)
    return dst_path


def import_data_table(csv_path, asset_name, row_struct_path):
    row_struct = unreal.load_object(None, row_struct_path)
    if row_struct is None:
        warn("Row struct %s not found. Is the Varrum module compiled?" % row_struct_path)
        return None

    settings = unreal.CSVImportSettings()
    settings.set_editor_property("import_row_struct", row_struct)
    settings.set_editor_property("import_type", unreal.CSVImportType.ECSV_DATA_TABLE)

    factory = unreal.CSVImportFactory()
    factory.set_editor_property("automated_import_settings", settings)

    task = unreal.AssetImportTask()
    task.set_editor_property("filename", csv_path)
    task.set_editor_property("destination_path", DIALOGUE_PKG)
    task.set_editor_property("destination_name", asset_name)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", True)
    task.set_editor_property("factory", factory)
    asset_tools.import_asset_tasks([task])

    asset_path = "%s/%s" % (DIALOGUE_PKG, asset_name)
    table = unreal.EditorAssetLibrary.load_asset(asset_path)
    if table is None:
        warn("Import failed: %s" % asset_path)
        return None
    count = len(unreal.DataTableFunctionLibrary.get_data_table_row_names(table))
    log("%s: %d rows" % (asset_path, count))
    return table


def import_dialogue_tables():
    for file_name in sorted(os.listdir(DIALOGUE_DISK)):
        if not file_name.lower().endswith(".csv"):
            continue
        src = os.path.join(DIALOGUE_DISK, file_name)
        name = os.path.splitext(file_name)[0]
        if name.startswith("DT_Dialogue_"):
            prepared = prepare_dialogue_csv(src)
            if prepared:
                import_data_table(prepared, name, DIALOGUE_STRUCT)
        elif name == "DT_Speakers":
            import_data_table(src, name, SPEAKER_STRUCT)
        else:
            log("Skipped %s (unknown table type)" % file_name)


# ---------------------------------------------------------------------------------------------------------------------
# String tables
# ---------------------------------------------------------------------------------------------------------------------

def get_or_create_string_table(asset_name):
    asset_path = "%s/%s" % (STRINGS_PKG, asset_name)
    if unreal.EditorAssetLibrary.does_asset_exist(asset_path):
        return unreal.EditorAssetLibrary.load_asset(asset_path)
    try:
        factory = unreal.StringTableFactory()
    except AttributeError:
        factory = None
    if factory is None:
        warn("unreal.StringTableFactory unavailable; create %s once by hand (Miscellaneous > String Table) and rerun" % asset_path)
        return None
    return asset_tools.create_asset(asset_name, STRINGS_PKG, unreal.StringTable, factory)


def import_string_tables():
    for file_name in sorted(os.listdir(STRINGS_DISK)):
        if not (file_name.startswith("ST_") and file_name.lower().endswith(".csv")):
            continue
        name = os.path.splitext(file_name)[0]
        table = get_or_create_string_table(name)
        if table is None:
            continue
        src = os.path.join(STRINGS_DISK, file_name)
        ok = unreal.VarrumDialogueImportLibrary.import_string_table_from_csv(table, src)
        if not ok:
            warn("String table import failed: %s" % file_name)
            continue
        unreal.EditorAssetLibrary.save_loaded_asset(table, only_if_is_dirty=False)
        count = unreal.VarrumDialogueImportLibrary.get_string_table_entry_count(table)
        log("%s/%s: %d entries" % (STRINGS_PKG, name, count))


# ---------------------------------------------------------------------------------------------------------------------
# Quests
# ---------------------------------------------------------------------------------------------------------------------

def get_or_create_quest_asset(asset_name):
    asset_path = "%s/%s" % (QUESTS_PKG, asset_name)
    if unreal.EditorAssetLibrary.does_asset_exist(asset_path):
        return unreal.EditorAssetLibrary.load_asset(asset_path)
    factory = unreal.DataAssetFactory()
    factory.set_editor_property("data_asset_class", unreal.VarrumQuestDataAsset)
    return asset_tools.create_asset(asset_name, QUESTS_PKG, unreal.VarrumQuestDataAsset, factory)


def import_quests():
    if not os.path.isdir(QUESTS_DISK):
        return
    for file_name in sorted(os.listdir(QUESTS_DISK)):
        if not (file_name.startswith("Quest_") and file_name.lower().endswith(".json")):
            continue
        with io.open(os.path.join(QUESTS_DISK, file_name), "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        quest_id = data["QuestId"]
        asset = get_or_create_quest_asset("DA_Quest_%s" % quest_id)
        if asset is None:
            warn("Could not create quest asset for %s" % quest_id)
            continue

        asset.set_editor_property("quest_id", quest_id)
        asset.set_editor_property("title_key", data.get("TitleKey", ""))
        asset.set_editor_property("journal_string_table",
                                  unreal.SystemLibrary.make_soft_object_path(data.get("JournalStringTable", "")))
        asset.set_editor_property("auto_start_requirement", data.get("AutoStartRequirement", ""))
        asset.set_editor_property("start_steps", [unreal.Name(s) for s in data.get("StartSteps", [])])

        steps = []
        for s in data.get("Steps", []):
            step = unreal.VarrumQuestStep()
            step.set_editor_property("step_id", s["StepId"])
            step.set_editor_property("journal_key", s.get("JournalKey", ""))
            step.set_editor_property("completion_flag", s.get("CompletionFlag", ""))
            step.set_editor_property("next_steps", [unreal.Name(n) for n in s.get("NextSteps", [])])
            step.set_editor_property("entry_requirement", s.get("EntryRequirement", ""))
            step.set_editor_property("flags_on_enter", s.get("FlagsOnEnter", ""))
            step.set_editor_property("checkpoint_on_enter", bool(s.get("bCheckpointOnEnter", False)))
            step.set_editor_property("start_dialogue_line", s.get("StartDialogueLine", ""))
            steps.append(step)
        asset.set_editor_property("steps", steps)

        unreal.EditorAssetLibrary.save_loaded_asset(asset, only_if_is_dirty=False)
        log("%s/DA_Quest_%s: %d steps" % (QUESTS_PKG, quest_id, len(steps)))


# ---------------------------------------------------------------------------------------------------------------------

def main():
    log("Content dir: %s" % CONTENT_DIR)
    # String tables first, so DataTables and quests find their text when validated.
    import_string_tables()
    import_dialogue_tables()
    import_quests()
    if problems:
        unreal.log_warning("[Varrum import] finished with %d problem(s):" % len(problems))
        for p in problems:
            unreal.log_warning("  - " + p)
    else:
        log("finished OK. In PIE run 'Varrum.Dialogue.Validate' to check links and text.")


main()
