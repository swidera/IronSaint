# Agent build guide (from the Full Game Plan, read 2026-12-05)

Authority order: Alex's latest feedback, then the Early Playtest breakdown (newer, wins for Cycle 0 scope, W0-W10, 16 GB profile, no-parry combat, dialogue bubble), then the Full Game Plan, then the design proposal. Where none answers, draft the likely answer, mark it **[Alex: feedback]**, keep building.

## IDs and naming
- Content IDs: P1, M1-M37, S1-S28, A0-A13, trials T-Earth-1 to T-Fire-3.
- Story flags: `Q_<id>_<state>` for quest state (e.g. `Q_P1_Complete`, `Q_M1_Started`), `CHOICE_<province>_<option>` for choices (e.g. `CHOICE_Frontier_Clans`). The epilogue reads only `CHOICE_` flags, skill-tree totals and companion outcomes.
- Asset prefixes: BP_, WBP_, ABP_, SK_, SM_, M_, MI_, NS_, DA_, DT_ (plus ST_ for string tables). Folders under /Content/Varrum/ by type (Characters, Weapons, Spells, Enemies, Bosses, Quests, UI, Audio, Data) and Maps/ by area.

## Data, not hard-coding
- Quests are data assets on one quest graph; every step has a journal line; every choice sets a named flag.
- Spells are GAS abilities with a tier level 1-3; tier 3 swaps the effect, not the input.
- Weapons are data-table rows per family and tier; enemies and bosses use data assets for stats and phases.
- Balance numbers live in data tables so Alex can tune without code.

## Build now for what comes later
- Voice-over: stable line ID, speaker, emotion, empty audio slot; subtitles and timing run from line data; face rigs support lip-sync curves.
- Final art: everything through the shared stylized master material and modular kit.
- Score: music plays through named state cues (explore, combat, Favor tiers, boss phases).
- Localization: all player-facing text in string tables; none in Blueprints or textures.
- Consoles: Enhanced Input, gamepad first; UI scales 720p-4K.
- Stretch weapons: families are data rows on the shared skeleton.

## Definition of done
- Quest: playable start to finish; flags set and read; journal text written; dialogue follows the voice guide; automated flag test passes.
- Enemy or boss: full moveset with hit reactions; AI uses attack tokens; tuned on Normal; runs at target on the low preset.
- Spell tier: works with every weapon family; combos fire; readable VFX on low.
- Area: streams within the 16 GB budget; before/after states if the area has a choice.
- Scene: lists its emotional target; Alex has read the script.

## Hand-off to Alex
Every hand-off states what changed, what to test, how long it takes, and any [Alex: feedback] questions. Each test request under 30 minutes.
