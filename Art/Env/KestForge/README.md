# Kest forge yard (first lit scene)

The Kest forge and yard in Brannoc at dawn, from M1_S02 "The Forge at Dawn". It is also where M1's fights happen, so it doubles as the practice yard.

- Map: `/Game/Varrum/Maps/KestForge/L_KestForge`
- Sequences: `/Game/Varrum/Env/KestForge/Cinematics/LS_KF_Stills` (one 16-frame shot per still) and `LS_KF_Clip` (about 20 s)
- Renders: `_renders/` (stills as PNG, the clip as MP4)

## What is in it
- **Free kits (CC0, Quaternius):** the stone house is built from Medieval Village MegaKit walls, roof and windows, joined into one mesh. Props come from the Fantasy Props MegaKit, including the anvil, workbench, dummy, weapon stand, barrels and shield sign. Trees, grass, rocks and the heather (a tinted flower) come from the Stylized Nature MegaKit. In Unreal they are under `/Game/Varrum/Env/Kits`.
- **Made here (Blender, `Tools/Blender/kf_build.py`):**
  - the open smithy: timber posts, braces and rafters under a sod roof
  - the stone hearth with hood and chimney, plus the coal bed and a glowing ploughshare on the anvil
  - the leather bellows and the quench tub
  - Halden's memorial stone, carved with the forge mark: a hammer through a ring with three sparks
  - a Roman milestone by the lane, inscribed IMP CAES / BRANNOC / M P XII
  - dry-stone walls with upright capstones, and the gateposts
  - a log pile
  - the yard ground, the surrounding terrain and the hills
- **Materials:** `MI_KF_*` instances of `M_Varrum_PBR`, using the kits' hand-painted textures. Most are world-aligned, with grime near the ground and wet ground in the yard.

## Lighting (no ray tracing, fully dynamic)
- **Sun:** a low morning sun, 15° up, from the north-east behind the house and smithy, at 3700 K, casting cascaded shadows.
- **Sky:** Sky Atmosphere, volumetric clouds, and a movable sky light with real-time capture. Shadowed sides get distance-field and screen-space AO.
- **Fog:** height fog with a warm sun lobe, and light volumetric fog.
- **Forge light:** point lights for the fire and its spill, a glow from the hot iron, and warm light at the house door.
- **Fill:** a cool, shadowless fill from the camera side for the whole yard.
- **Light on Teren only:** a warm key and a cool rim on lighting channel 1, spawned in each shot of the sequences.
- **Grade:** manual exposure, warm highlights, cool violet shadows, slightly desaturated, soft bloom and a vignette.
- **Why not baked:** the Lightmass bakes came out black on every shadowed face, and the game will want a moving sun anyway. `KF_BAKED=1` on `kf_build_level.py` brings back static meshes and stationary lights for a bake with `Tools/Editor/kf_bake.ps1`, if that is worth revisiting.

## Rebuild from scratch
1. `blender -b --factory-startup --python Tools/Blender/kf_build.py`: models the pieces, exports `*.glb` and writes `layout.json`. It also renders the `_preview/` images.
2. `Tools/Editor/kf_import_kits.py`: imports the kit meshes. Then run `kf_fix_kit_materials.py`, because the Interchange import leaves the kit materials black with no textures; it re-points them at `M_Varrum_PBR` with the glTF's own maps and cut-out leaves. Then run `kf_dedupe_kits.py` so each kit has one copy of each texture and material.
3. `Tools/Editor/kf_import_pieces.py`: makes the textures and `MI_KF_*`, then imports the pieces.
4. `Tools/Editor/kf_build_level.py`: builds the map and both sequences.
5. `Tools/Editor/kf_render.ps1 -Seq Stills` and `-Seq Clip`: renders with Movie Render Queue to `Saved/MovieRenders`. `Tools/Blender/ubc_frames_to_mp4.py` joins the clip frames into the MP4.

Run the editor scripts with `Tools/Editor/run_editor_script.ps1`, with `VARRUM_UPROJECT` set to `Varrum_NoCode.uproject`, because Smart App Control blocks the game's code module on this PC.
