# Importing dialogue data (W4)

The CSV and JSON files under `Content/Varrum/Data/` are the source of truth. The game reads Unreal assets made from them. Writers and agents edit the text files, then the import step rebuilds the assets. Never edit the generated assets by hand.

| Source file | Becomes | Type |
|---|---|---|
| `Data/Dialogue/DT_Dialogue_<Quest>.csv` | `/Game/Varrum/Data/Dialogue/DT_Dialogue_<Quest>` | DataTable, row struct `FVarrumDialogueLine` |
| `Data/Dialogue/DT_Speakers.csv` | `/Game/Varrum/Data/Dialogue/DT_Speakers` | DataTable, row struct `FVarrumSpeakerRow` |
| `Data/Strings/ST_<Name>.csv` | `/Game/Varrum/Data/Strings/ST_<Name>` | String Table |
| `Data/Quests/Quest_<Id>.json` | `/Game/Varrum/Data/Quests/DA_Quest_<Id>` | `UVarrumQuestDataAsset` |

## The quick way: the script

Requirements: the Varrum C++ module is compiled, and the **Python Editor Script Plugin** is enabled (Edit > Plugins).

In the editor: Output Log, switch the command box from `Cmd` to `Python`, then run:

```
py "Tools/Editor/import_dialogue.py"
```

Headless (for agents and the W9 automated run):

```
UnrealEditor-Cmd.exe "C:\Users\alext\IronSaint\Varrum.uproject" -run=pythonscript -script="C:\Users\alext\IronSaint\Tools\Editor\import_dialogue.py"
```

The script:

1. Imports every `ST_*.csv` into a String Table asset (created if missing). Columns `Key,SourceString,Comment`; `Comment` is kept as entry metadata for translators and voice actors. It uses `UVarrumDialogueImportLibrary::ImportStringTableFromCSV`, because Unreal's Python has no string-table write API.
2. Imports every `DT_Dialogue_*.csv` as a DataTable of `FVarrumDialogueLine`. It first copies the CSV to `Saved/ImportTemp/Dialogue/` and fills empty enum cells (`Emotion` = `Neutral`, `NonVerbal` = `None`), because the engine's CSV importer rejects empty enum values. The header must be exactly `Name,SceneId,Speaker,Emotion,NonVerbal,AudioAsset,Next,Choices,SetFlag,RequireFlag,Camera,Direction`.
3. Imports `DT_Speakers.csv` as a DataTable of `FVarrumSpeakerRow`.
4. Builds or updates `DA_Quest_<Id>` from each `Quest_<Id>.json`.
5. Saves everything and logs a row count per asset plus a list of problems.

Then, in Play In Editor, open the console (`~`) and run `Varrum.Dialogue.Validate`. It checks every line for a broken `Next` or `Choices` link, an unknown speaker, or missing text, and writes the result to the log.

## The manual way (if Python is not available)

- **DataTable:** drag the CSV into `/Game/Varrum/Data/Dialogue`, choose *DataTable*, and pick row type `VarrumDialogueLine` (or `VarrumSpeakerRow` for `DT_Speakers`). Later, right-click the asset and choose *Reimport*. The engine may log "Problem importing property" for empty `NonVerbal` cells. Those rows still import with `None`, so the warning is harmless.
- **String Table:** Content Browser, *Add > Miscellaneous > String Table*, name it exactly like the CSV (`ST_Dialogue_P1`), open it and use *Import from CSV*.

## How the game finds the data (no registration needed)

- The dialogue subsystem loads every `FVarrumDialogueLine` DataTable under `/Game/Varrum/Data/Dialogue` (Project Settings > Game > Varrum, *Dialogue|Data*). Tables can also be listed explicitly there.
- The shown text of a line is `FText::FromStringTable(<string table>, <line ID>)`. The string table comes from the naming convention: `DT_Dialogue_P1` uses `/Game/Varrum/Data/Strings/ST_Dialogue_P1`. An entry in the settings can name a different table.
- Speaker names come from `ST_Speakers` using the `DisplayNameKey` of the speaker's row in `DT_Speakers`.
- Quest assets under `/Game/Varrum/Data/Quests` are registered automatically. Journal text comes from `ST_Quests`.
- A line ID may appear in only one table. Duplicates are logged as errors, and the first table wins.

## Adding portraits and sounds later

`DT_Speakers` has two columns for these. `Portraits` maps each emotion to a Texture2D or Material, and `NonVerbalSounds` maps each sound cue to a sound asset. Fill them in the CSV using Unreal's map text format:

```
"((Neutral, ""/Game/Varrum/UI/Portraits/T_Halden_Neutral.T_Halden_Neutral""),(Happy, ""/Game/Varrum/UI/Portraits/T_Halden_Happy.T_Halden_Happy""))"
```

You can also fill them in the DataTable editor, but the next import overwrites the asset from the CSV, so copy the values back into the CSV. A missing emotion falls back to `Neutral`.

## Voice-over later

Fill the `AudioAsset` column with the SoundWave path (`/Game/Varrum/Audio/VO/P1/VO_P1_S02_010.VO_P1_S02_010`) and reimport. The line then plays that sound, and auto-advance waits for its length plus `VoiceTailSeconds`. Nothing else changes.

## Automatic "conversation done" flags

When a conversation ends normally or is skipped, the subsystem sets `Q_<StartLineId>_Done`, for example `Q_P1_S02_540_Done`. Quest steps can use these flags as completion flags without any extra `SetFlag` in the CSV. The draft quest graphs in `Data/Quests/` rely on this.
