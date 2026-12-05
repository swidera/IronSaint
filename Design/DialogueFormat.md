# Dialogue data format (Cycle 0)

Every spoken or shown line is data. Nothing is typed into Blueprints. Every line is ready for voice-over: when audio arrives, only the `AudioAsset` column is filled in.

## Files per scene

For a scene with id `P1_S03` (quest P1, scene 3):

1. **Readable script** in `Design/Script/<Quest>.md`. This is what Alex reads. Each scene names its emotional target at the top.
2. **String table** `Content/Varrum/Data/Strings/ST_Dialogue_<Quest>.csv`
   - Columns: `Key,SourceString,Comment`
   - `Key` is the line ID. `Comment` is a note for voice actors and translators.
3. **Dialogue table** `Content/Varrum/Data/Dialogue/DT_Dialogue_<Quest>.csv`, imported into a DataTable of row struct `FVarrumDialogueLine`.

## FVarrumDialogueLine columns

| Column | Meaning |
|---|---|
| `Name` | Line ID, same as the string key. Format `<Quest>_<Scene>_<NNN>`, e.g. `P1_S03_010`. Numbered in steps of 10 so lines can be inserted. Never reused or renumbered once shipped. |
| `SceneId` | e.g. `P1_S03` |
| `Speaker` | Speaker ID from the cast list: `HALDEN`, `TEREN`, `WENNA`, `SAINT`, `GALLO`, `COLLECTOR`, `GUARD`, `CROWD`, `NARRATOR` |
| `Emotion` | One of the 12 expressions: `Neutral, Happy, Laugh, Sad, Grief, Angry, Fury, Fear, Surprise, Disgust, Determined, Tender` |
| `NonVerbal` | Optional short sound cue: `Laugh, Chuckle, Grunt, Sigh, Gasp, Scoff, Sob, Hmm, Pain, Shout` or empty |
| `AudioAsset` | Empty now. Later the voice-over SoundWave path |
| `Next` | Next line ID, empty to end the conversation |
| `Choices` | Optional `|`-separated line IDs of player choices; when set, `Next` is ignored |
| `SetFlag` | Optional quest flag set when the line shows |
| `RequireFlag` | Optional flag; the line is skipped if the flag is not set |
| `Camera` | Optional camera cue name: `Wide, Two, CloseA, CloseB, Hands, Crowd` |
| `Direction` | Stage direction for the scene builder (not shown to the player) |

## Text rules

- One bubble shows one to three short lines. Keep each entry under about 160 characters; split longer speech into several entries.
- Plain modern English with an ancient Roman world: see the voice guide in the full plan. No thee or thou, no modern slang, no Latin the player must understand.
- Rated M. Swearing by the world's gods is the default; harder swearing is allowed where it lands.
