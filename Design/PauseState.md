# Pause state (Alex paused the build on 2026-12-05 ~03:59 UTC)

## Editor integration (practice yard)
- Done: Tools\Editor\run_editor_script.ps1 (takes lock, runs one headless Python script, releases). One read-only probe: Python reaches editor automation APIs; MCP toolsets not registered headless. Probe exited code 1, log not checked yet.
- Not done: steps 1-6 (imports, input assets, BPs, WBPs, L_PracticeYard, verification). No assets created, no C++ changed.
- Resume plan: extend Tools\Editor\import_dialogue.py for combat tables; WBP_DialogueBubble at /Game/Varrum/UI/Dialogue/; leave attack/dodge montages unassigned (C++ falls back to data timings); add three new small C++ helper files for HUD and anim BP.

## Enemies and AI (W2)
- Done: read docs, scripts, existing C++, UE 5.8 StateTree headers. No files written.
- Designed (not written): enemy character, enemy attack/block abilities, controller with C++ state machine plus StateTree tasks; enemy subsystem (formation slots, encounter events, barks); Iron Saint as phase table (health floor; kneel/killing-blow beat starts P1_S05_010; Risen phase leads to P1_S05_110); wave spawner; CSVs for enemies, attacks, Saint phases, barks, wave sets via DA_EnemyData.
- Resume: write Source\Varrum\Enemies\VarrumEnemyTypes.h first, then compile under the lock.

## Animation (W10)
- Done: reading and planning only; no Blender run, no files. Clips keyed on control rig/skeleton only (mesh-independent).
- Decision (lead): the sicae off-hand uses a UE skeleton socket weapon_l on hand_l; no new bone, skeleton stays fixed.
- Resume: write Tools\Blender\anim_w10.py and start authoring.

## Art (style sheet v2, dark ink look)
- Done: Tools\Blender\run_blender.ps1 (one job, takes/releases blender.lock, free-RAM check). v1 superseded. Rig, FBX tests, Pipeline.md unchanged.
- Half-done: Tools\Blender\vr_ink.py written, never run (M_Varrum_Ink: hard 3-band light, screen-space hatching, inked terminator, grime, metal glints, accent rim; variable-weight outline).
- Resume: build_characters_v2.py using vr_ink -> Teren_v2.blend (grimmer faces, battered gear, mid-swing and shield-brace poses, legionary with drawn gladius) -> Renders_v2; ink house and gladius; compose_stylesheet_v2 (dark smoky); StyleSheet_v2.md with UE recipe.

## Audio
- Shortlist in Design\AudioSources.md (~146 MB, OpenGameArt, CC0 except CC-BY crowd pack). Not downloaded; waiting on Alex's OK.

# Shelved (Alex, 2026-12-06 17:05 UTC)
Alex: "we're going to save the story concept and idea and revisit later. This doesn't seem possible presently". The build toolchain on Alex's PC (Unreal 5.8 + MetaHuman Core Data, Epic Launcher, Visual Studio, Windows SDKs, Blender + MPFB, MakeHuman and Poly Haven downloads, Git and Git LFS) was uninstalled at Alex's request. This repository (story, script, design docs, data, code, art, Unreal content) is the saved copy. Plan docs: Full Game Plan and Early Playtest breakdown (Claude Docs, links in Design/Reference/).
Art state at shelving: semi-realistic JRPG target (Art/StyleSheet/Reference_Alex_03_jrpg.png); MetaHuman Teren (lean, tunic, bracers, shoulder guard) in L_LookTest_Brannoc_JRPG, about 155 fps / 3.5 GB RAM; next steps were blue eyes (Alex's call), a stronger hero face, fuller hair, sandals. Face-shape changes need a cloud re-rig in MetaHuman Creator before rebuilding (Tools/Editor/mh_teren_rebuild_all.ps1).
