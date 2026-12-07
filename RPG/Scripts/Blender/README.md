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
| `skins01_cc0.zip`, `hair01_cc0.zip` | installed, not used (the hair is generated strands, not a hair pack) |

The outfit uses no MakeHuman clothes: `teren_outfit.py` models every piece to fit the body. The old trousers and `shoes03` boots return if you remove `"outfit"` from `teren_face.json`.

## Files
- `teren_build.py`: the main build. It reads `teren_face.json`, then builds the body, face targets, eyes, brows, lashes, teeth, strand hair, stubble and lights, renders the stills and saves the .blend.
- `teren_face.json`: every tunable value: body/face targets, skin tint, hair, beard area, lighting and outfit switch.
- `teren_outfit.py`: the tunic / gladiator outfit (cuirass, shoulder guard, belt, leather strips, linen skirt, arm guard, wrist wraps, sandals), run from `teren_build.py`.
- `teren_face_v21.json`: settings snapshot from v21, before Alex's v22 changes.
- `run.sh`: runner (`run.sh face|all [tag]`). The Blender path in it is for the Windows PC; change `B=` elsewhere.
- `probe_mpfb.py`: lists the available MakeHuman targets into `RPG/_Downloads/targets.txt`.

## Running
```
blender -b --factory-startup --python teren_build.py -- all v25     # all four stills + .blend
blender -b --factory-startup --python teren_build.py -- face test   # face close-ups only
TEREN_FAST=1 ...                                                     # 8% hair density, for quick tests
```
Stills are written to `RPG/Art/Characters/Teren/Teren_{Face_Front,Face_34,Body_Front,Body_34}_<tag>.png`.

## Notes
- The saved .blend references the skin and eye textures by absolute path in the MPFB user data folder (the textures are not packed in). On another machine, install the packs above and re-run the build rather than opening the .blend directly.
- Not rigged and not animated yet: Alex approves the look first.
