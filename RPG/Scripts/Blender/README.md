# Teren build scripts (Blender + MPFB)

Teren is built entirely by script from a MakeHuman base. Running the build again recreates the body, face, hair, stubble and outfit, renders the review stills and saves `RPG/Art/Characters/Teren/Teren_MPFB.blend`.

## Versions
- Blender **5.3.0**
- MPFB **2.0.18** (Blender extension `bl_ext.blender_org.mpfb`, from extensions.blender.org)
- Render: EEVEE, no ray tracing, AgX view transform

## MakeHuman asset packs (all CC0)
Install these into MPFB's user data folder (MPFB → Apply assets → Load pack from zip). The raw zips are not in the repo.

| Pack | Assets used |
|---|---|
| `makehuman_system_assets_cc0.zip` | skin `young_caucasian_male` (`young_lightskinned_male_diffuse.png`), eyes `high-poly` + `materials/blue_eye.png`, teeth `teeth_base` |
| `eyebrows01_cc0.zip` | `mindfront_eyebrows_05` |
| `eyelashes01_cc0.zip` | `mindfront_eyelashes_01` |
| `skins01_cc0.zip`, `hair01_cc0.zip` | installed, not used (the hair is generated hair cards, not a hair pack) |

The outfit uses no MakeHuman clothes: `teren_outfit.py` models every piece to fit the body. The old trousers and `shoes03` boots return if you remove `"outfit"` from `teren_face.json`.

## Files
- `teren_build.py`: the main build. It reads `teren_face.json`, then builds the body, face targets, eyes, brows, lashes, teeth, strand hair, stubble and lights, renders the stills and saves the .blend.
- `teren_face.json`: every tunable value: body/face targets, skin tint, hair, beard area, lighting and outfit switch.
- `teren_haircards.py`: game-style hair cards (since v28), run from `teren_build.py` when `hair.mode` is `"cards"`. It generates the strand texture `RPG/Art/Characters/Teren/Textures/Teren_HairCard_RGBA.png` (colour + alpha), lays about 500 curved cards in two layers over the scalp, and fades their borders and the hair edge (second UV `CardUV`, vertex attribute `edge`). The skin under the cards gets a dark, matte, streaked hair base, so gaps still read as hair. `hair.mode` `"strands"` brings back the v27 strand hair.
- `teren_rig.py`: rig, skinning and the Manual_Face shape key (see below), run from `teren_build.py` in `all` mode.
- `teren_posetest.py`: poses the saved rig (arms up, squat, twist, punch) and renders each pose, to check deformation.
- `teren_outfit.py`: the tunic / gladiator outfit (cuirass, shoulder guard, belt, leather strips, linen skirt, arm guard, wrist wraps, sandals), run from `teren_build.py`.
- `teren_face_v21.json`: settings snapshot from v21, before Alex's v22 changes.
- `teren_face_v27.json`: settings snapshot from v27 (strand hair, blue eyes), before the v28 hair cards.
- `run.sh`: runner (`run.sh face|all [tag]`). The Blender path in it is for the Windows PC; change `B=` elsewhere.
- `probe_mpfb.py`: lists the available MakeHuman targets into `RPG/_Downloads/targets.txt`.

## Running
```
blender -b --factory-startup --python teren_build.py -- all v25     # all four stills + .blend
blender -b --factory-startup --python teren_build.py -- face test   # face close-ups only
TEREN_FAST=1 ...                                                     # 8% strand-hair density, for quick tests (strand mode)
TEREN_CLOSE=1 ...                                                    # two hair close-ups only, for checking cards
```
Stills are written to `RPG/Art/Characters/Teren/Teren_{Face_Front,Face_34,Body_Front,Body_34}_<tag>.png`.

## Notes
- The saved .blend references the skin and eye textures by absolute path in the MPFB user data folder (the textures are not packed in). On another machine, install the packs above and re-run the build rather than opening the .blend directly.

## Jaw sculpt (v30)
`teren_jaw.py` runs inside `teren_build.py` right after the MakeHuman targets are baked. It moves the
back of the jaw (the angle below the ear) forward about 1 cm and softens the corner, with a smooth falloff.
Tune it in `teren_face.json` under `"jaw_sculpt"` (`amount: 0` turns it off). Designed and previewed in the cloud
(2026-12-06); run `run.sh all v30` on the PC to rebuild Teren_MPFB.blend with it (stubble and textures included).

## Rig (Phase 3)
`run.sh all <tag>` now also rigs Teren, so every rebuild re-fits the skeleton to whatever shape `teren_face.json` gives him.
- **Skeleton:** MPFB's Mixamo-compatible rig (`"rig": "mixamo"` in `teren_face.json`, 52 bones with fingers, `mixamorig:` names).
  Mixamo animations apply to it directly, and Godot's humanoid retargeting (`SkeletonProfileHumanoid`) maps these names automatically.
- **Skinning:** the body uses MPFB's MakeHuman weights for that rig. Outfit pieces, hair cards, brows and lashes copy their
  weights from the nearest point on the body. Then per-piece rules in `teren_rig.py` (`SKIN_RULES`, can be overridden as `"skin_rules"` in the json)
  keep the cuirass on the torso bones only, keep the belt on Hips/Spine, and soften the thigh influence on the skirts.
  Eyes and teeth are fully on `mixamorig:Head`. Stubble curves are parented to the head bone.
  Every vertex has at most 4 influences, normalized (a game-engine limit).
- **Pose check:** `blender -b RPG/Art/Characters/Teren/Teren_MPFB.blend --python teren_posetest.py -- <tag> [ArmsUp,Squat,...]`
  writes `Teren_Pose_<pose>_<Front|34>_<tag>.png`.

## Hand edits to the face (Manual_Face shape key)
The body in `Teren_MPFB.blend` has two shape keys: `Basis` (what the build generates) and `Manual_Face` (value 1).
1. Open `Teren_MPFB.blend`, select `Teren_Body`, pick the **Manual_Face** shape key (Object Data > Shape Keys) and sculpt or
   edit it in Sculpt/Edit mode. Don't edit `Basis`: the build regenerates it.
2. Save the .blend.
3. On the next `run.sh all`, the build reads `Manual_Face - Basis` from the old .blend, saves it to
   `RPG/Art/Characters/Teren/Teren_ManualFace.json` (commit this file), applies it before hair, stubble and outfit are generated
   (so they follow the edited shape), and writes it back as the `Manual_Face` key. If the .blend is missing, the json is used.
4. The rig is re-fitted every build, and the key exports to glTF/Godot as a blend shape set to 1.
To drop all hand edits, delete `Teren_ManualFace.json` and remove the `Manual_Face` key from the .blend (or delete the .blend) before rebuilding.
The offsets are stored per vertex, so they survive any change to `teren_face.json` that doesn't change the body's topology.

## Game export (`teren_export.py`)
`blender -b RPG/Art/Characters/Teren/Teren_MPFB.blend --python teren_export.py` writes `RPG/Art/Characters/Teren/Export/`:
`Teren.glb` (for Godot: skinned, Mixamo-named skeleton, Manual_Face blend shape, textures embedded),
`Teren_Mixamo.fbx` (for the Mixamo upload, textures embedded) and the baked textures in `Export/Textures/`.
- Body: no subdivision; the procedural skin (skin map, tan, scalp paint, stubble shadow) is baked by Cycles to a 2K colour map.
- Outfit: modifiers applied without subdivision, joined into one mesh, decimated (`game_export.outfit_ratio` in the json,
  default 0.45), new UVs, one 2K colour + roughness atlas baked from the procedural materials.
- Hair cards: one 1K RGBA strand texture plus a per-vertex colour (card tint; alpha = edge, side and root fades).
- Brows/lashes decimated (`brow_ratio`, `lash_ratio`). Stubble strands are not exported; the stubble shadow is in the skin bake.
- About 127k triangles in total, fine for one hero character at 1080p on an RTX 5060 Ti.
  Biggest costs are the MakeHuman brows (many tiny pieces) and the hair cards.
