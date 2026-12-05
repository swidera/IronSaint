# Varrum look test: Brannoc street (no ray tracing, 16 GB)

Two maps share one street, about 34 x 20 m: a cobbled street, a packed-earth forge yard, eight plaster, timber and fieldstone houses, an open forge, props, foliage and a backdrop.

- `/Game/Varrum/Maps/LookTest/L_LookTest_Brannoc`: realistic pass, midday HDRI, light outline. Frozen per the priority change.
- `/Game/Varrum/Maps/LookTest/L_LookTest_Brannoc_JRPG`: **main deliverable**. This follows Alex's "This look" target (Reference_Alex_03_jrpg).
  - Dusk HDRI, with a low sun raking down the street.
  - Stylised Teren materials: smoothed normals, gentle warm rim, slight self-lift.
  - A soft key and a cool fill that light only Teren (lighting channel 1).
  - Warm windows and lanterns.
  - Grade: gold highlights, violet shadows, bloom 0.9, vignette, no grain.

No Lumen, no hardware or software ray tracing, no Nanite and no VSM. Lighting is baked with CPU Lightmass (Production quality, about 1 minute per map).

## Shots (1920x1080, `Art/LookTest/Shots/`)
| Camera | Realistic | JRPG |
|---|---|---|
| Over-shoulder street | `final_Cam_1_OverShoulder.png` | `final_Cam_1_OverShoulder_jrpg.png` |
| Forge yard | `final_Cam_2_Forge.png` | `final_Cam_2_Forge_jrpg.png` |
| Reverse street | `final_Cam_3_Reverse.png` | `final_Cam_3_Reverse_jrpg.png` |
| Cart and props | `final_Cam_4_Cart.png` | `final_Cam_4_Cart_jrpg.png` |
| Teren portrait | `final_Cam_5_Teren.png` | `final_Cam_5_Teren_jrpg.png` |

The `-game` window grabs, with the `stat unit` overlay, are `final_L_LookTest_Brannoc_game.png` and `final_L_LookTest_Brannoc_JRPG_game.png`.

## Performance
These were measured in `-game` at 1920x1080 on the Development build (uncooked, editor binaries), with VSync off. The view is the PlayerStart over-shoulder view. Both maps rendered at a TSR screen percentage of 72.9% (1400x788 internal resolution).

| | Realistic | JRPG |
|---|---|---|
| FPS | 190 | 170 |
| Frame | 5.27 ms | 5.88 ms |
| GPU | 5.03 ms | 5.54 ms |
| Game thread | 1.48 ms | 1.44 ms |
| Draw / RHI thread | 5.26 / 0.97 ms | 5.87 / 1.01 ms |
| Draw calls | 297 | 278 |
| Primitives | 17.9 M | 21.3 M |
| Process working set (avg / peak) | 2989 / 3127 MB | 3023 / 3163 MB |
| Private bytes | 3891 MB | 4004 MB |
| VRAM | 837 MB | 910 MB |

The JRPG map costs about +0.6 ms. Most of that comes from the two movable character spot lights, the window spill point lights and stronger bloom.

The realistic `-game` grab was taken before a material fix, so Teren shows untextured there. The fix does not change the cost; the realistic shots in the table are fixed.

## 16 GB budget
Process memory is about 3.0-3.2 GB on the uncooked Development build. A cooked Shipping build should be lower. That leaves roughly 9 GB of headroom on a 16 GB machine once Windows (about 3-4 GB) is counted.

VRAM is under 1 GB. All textures are 2K or less; props are 1K.

Frame time is about 5-6 ms at 1080p, so a full town scene has about 10 ms of headroom for a 60 fps target.

## What made the biggest difference
1. **Baked CPU Lightmass GI and AO.** Stationary sun and skylight with a Production bake. Bounce light under the eaves and in the forge gives depth with no ray tracing.
2. **HDRI skylight plus an HDRI backdrop sphere.** Image-based ambient light and a matching sky.
   - For the JRPG map, the dusk HDRI with the sun azimuth matched to the HDRI sun did most of the "this look" work.
3. **Poly Haven PBR scans (CC0) with world-aligned grime.** `M_Varrum_PBR` breaks up tiling and adds dirt at the base of walls.
4. **Low sun direction.** Long shadows down the street, and the sun raking across the plaster and cobbles.
5. **Height fog with directional inscattering.**
   - JRPG: purple inscattering with an orange sun lobe.
   - The fog cutoff keeps the sky sphere clean.
6. **Manual exposure plus the grade.**
   - JRPG: gold highlights, violet shadows, saturation 1.12, contrast 1.14, bloom 0.9, vignette 0.4.
7. **Character-only rim and fill lights (lighting channel 1).** Teren reads clearly against the scene without relighting the street.

## Problems and open items
- **Teren's face and hair need the art lead's Blender pass.** UE material changes cannot reach the JRPG reference:
  - The face needs refined, idealised geometry and larger, clearer eyes. The irises read reddish-brown.
  - The hair needs smooth sculpted cards.
  - The body pokes through the tunic at the chest and shoulder.
  - The JRPG portrait (Cam 5) is front-lit by the sun and runs warm and hot.
- **Backdrop.** The far ground plane and the squashed-sphere hills read flat at the horizon (forge yard shot). A proper distant terrain or matte painting is needed.
- **Lightmap UV overlap warnings** on some Poly Haven meshes. They are harmless at this scale but need lightmap UVs generated for production.
- **Windows Firewall prompt for SwarmAgent** appeared during the bakes. It was left unanswered for Alex. The bakes ran locally anyway.
- **No per-frame CSV.** The `-csvCaptureFrames` run wrote no CSV, so the numbers above come from the `stat unit` overlay at about 30 s into the run.

## Downloads
There are 143 files, 212.4 MB in total, all CC0 from polyhaven.com through the official API. That is within the 600 MB cap, at 2K or less.

They are in `Art/ThirdParty/PolyHaven/`, which is git-ignored except `SOURCES.md`. `SOURCES.md` lists every file with its URL, size and license.

## How to rebuild (all scripts idempotent, all run under the unreal lock)
1. `Tools/Editor/fetch_polyhaven.ps1` downloads the Poly Haven CC0 assets and writes `SOURCES.md`.
2. `Tools/Editor/looktest_all.ps1 -Tag final -Quality Production` does the rest:
   - import, materials and Teren;
   - then for each variant: build the level, bake lighting, take shots.

   Use `-Only real|jrpg` to run one variant, or `-SkipAssets` to skip the asset steps.
3. `Tools/Editor/looktest_game.ps1 -Tag final -Map L_LookTest_Brannoc_JRPG` runs `-game` at 1080p, records memory and grabs the window.

## MetaHuman Teren (2026-12-05, pass 2): lean body, Blender tunic, High build
Alex chose MetaHuman for Teren ("Go meta human"). Core Data is installed (`Content/Optional`, about 5.8 GB; list it in the uninstall notes). Teren (BP_Teren) stands in `L_LookTest_Brannoc_JRPG` in place of the MPFB stand-in.

**Body: verified lean.** After Alex's re-rig (Joints Only, 17:01 UTC) the built body matches MHC_Teren. It is 178 cm, lean, with a flat chest and waist, about 160 cm to the head bone. Studio renders with the clothes hidden: `scratchpad` `body_front.png` / `body_side.png` (not kept).

**Still needs Alex: one more re-rig.** The face nudge below was made in MHC_Teren *after* that re-rig. Assembly uses the rigged face, so it is not in the build yet.
- Open MHC_Teren in MetaHuman Creator, press **Rig > Create Joints Only Rig**, save, and close Unreal.
- Then run `powershell -File Tools\Editor\mh_teren_rebuild_all.ps1`. It builds at High, posts, builds the clothes, swaps the level, re-shoots and re-measures.
- The re-rig is an Epic cloud call on Alex's session, so the agent does not call it.

### Character (MHC_Teren, recipe `Tools/Editor/mh_teren_recipe.json`, applied by `mh_teren_setup.py`)
- **Face.** A blend of the Victor 0.5, Kelvin 0.3 and Mateo 0.2 presets.
  - The landmark sculpt has a narrower V-jaw, the chin forward and down, a narrower nose and mouth, and fuller cheekbones.
  - **Pass 2 nudge (in MHC_Teren, needs the re-rig):** the eyes go from 1.3x to about 1.4x, the jaw is cleaner (in 0.7, up 0.2), and the brow is softer and lower at the inner end (new `brow` sculpt option).
  - Chosen from the studio variants N1-N4 (`Saved/MH/r8/sheet34.png`).
- **Skin.** Warm olive (u 0.45, v 0.40), the Mateo texture set, no freckles, a soft lip tint.
  - `mh_teren_post.py` softens the skin MIs: it multiplies the micro, pore, cavity and detail scalars by 0.35-0.5. Tiling parameters are left alone.
- **Eyes.** Brown with a hazel secondary colour, not red.
- **Grooms.**
  - Hair: `Hair_S_SideSweptFringe`, which is fuller and softer at the hairline than `Hair_S_Messy`.
  - Brows `Eyebrows_M_Dense`, lashes `Eyelashes_S_Fine`; melanin 0.92, redness 0.25.
  - No peach fuzz and no stubble.

### Game asset (`/Game/Varrum/Characters/Teren/MetaHuman/Built/Teren`)
- **Assembly.** UE Optimized at **High**, the hero quality (`MH_QUALITY`, default high in the rebuild script). The editor peaks at **8.2-8.7 GB**.
- **Meshes.**
  - Body: 32334 / 8568 / 3974 / 1239 verts.
  - Face: 19285 / 4067 / 903 / 243 verts.
- **Hair and brows.** Strands at LOD0-1 in the High build. `mh_teren_post.py` forces them to **cards on every LOD**. No strands at runtime.
- **Textures.** Capped at 2048.
- **Animation.** `A_Teren_MH_Stand`: relaxed arms at 13 degrees (env `MH_ARM_DEG`).
- **Post is not idempotent.** The skin softening multiplies the values, so run `mh_teren_post.py` once per build. The rebuild script does that.
- **Clothes: new, modelled on the body** (`Tools/Blender/mh_clothes.py`, which replaces the refit v4 gear).
  - The script imports the built body and face FBX (exported by `mh_export_fbx.py`) and builds a tunic from horizontal rings around the torso hull. The face mesh supplies the neck and shoulder tops.
  - **Tunic:** a round neckline at the neck base, cinched at the belt with a light blouse above it, and a skirt that only widens downward with soft folds. Short sleeves and a 0.35 cm solidify. The seam is welded at the back, and there are no holes.
  - **Belt** (box profile) and buckle, two leather **bracers**, and a three-lame iron **shoulder guard** on the left.
  - About 15.5k verts in total. The weights come from the body (the skirt blends toward the pelvis), with 22 bones, max 4 influences, and no unweighted verts.
  - It is exported as `Art/Export/Characters/Teren/MH/SK_Teren_MH_Clothes.fbx` (root bone "root", so it imports onto `metahuman_base_skel` without a skeleton merge). The source is `Art/Characters/SK_Teren_MH_Clothes.blend`; the previews are `Art/Export/Characters/Teren/MH/clothes_*.png`.
  - In UE, `Built/Teren/Clothes/SK_Teren_MH_Clothes` uses three MIs of `M_Varrum_PBR`:
    - `MI_Teren_MH_Tunic`: hessian linen, undyed.
    - `MI_Teren_MH_Leather`: dark brown.
    - `MI_Teren_MH_Metal`: dark worn iron.
- **Level** (`mh_teren_level.py`):
  - `StandIn_Human` is hidden.
  - `Teren_MH` and the attached clothes actor `Teren_MH_Gear` use lighting channels 0+1.
  - Cam 5 keeps its portrait grade (exposure -0.45, 6350 K, bloom 0.4, contrast 1.08; `Teren_SoftKey` at 3.2).
  - New cameras: `Cam_6_TerenFace` (3/4 close-up) and `Cam_7_TerenFull` (full body, front).
  - Everything is movable, so no re-bake is needed.

### Shots
`Art/LookTest/Shots/`:
- `mh_Cam_1_OverShoulder_jrpg.png`
- `mh_Cam_2_Forge_jrpg.png`
- `mh_Cam_3_Reverse_jrpg.png`
- `mh_Cam_4_Cart_jrpg.png`
- `mh_Cam_5_Teren_jrpg.png`
- `mh_Teren_face.png` (= `mh_Cam_6_TerenFace_jrpg.png`)
- `mh_Teren_full.png` (= `mh_Cam_7_TerenFull_jrpg.png`)
- `mh_L_LookTest_Brannoc_JRPG_game.png` (`-game` grab)

### Performance (`-game`, 1920x1080, same setup as the table above)
| | JRPG, MPFB Teren | MetaHuman, Medium, v4 gear | MetaHuman, High, new clothes |
|---|---|---|---|
| FPS | 170 | 155 | 155 |
| Frame | 5.88 ms | 6.44 ms | 6.44 ms |
| GPU | 5.54 ms | 6.00 ms | 6.05 ms |
| Game thread | 1.44 ms | 2.56 ms | 2.14 ms |
| Draw / RHI thread | 5.87 / 1.01 ms | 6.43 / 1.34 ms | 6.42 / 1.18 ms |
| Draw calls | 278 | 287 | 307 |
| Process working set (avg / peak) | 3023 / 3163 MB | 3429 / 3597 MB | 3483 / 3633 MB |
| Private bytes | 4004 MB | 4556 MB | 4692 MB |
| VRAM (`stat unit`) | 910 MB | 1.06 GB | 1.09 GB |

- **GPU memory (nvidia-smi).** The whole GPU went from 952 MB idle to a 2104 MB peak during `-game` (+1.15 GB, including the window and driver).
- **Cost.** The High build and the new clothes cost almost nothing over Medium in-game: the camera is at LOD1+ in the over-shoulder view, and the clothes add 3 material draws.
- **Editor memory.**
  - The High assembly peaks at 8.2-8.7 GB.
  - Other MetaHuman editor jobs peak at 4.4-4.8 GB.
  - On 16 GB, close everything else first.

### Against the reference (`Art/StyleSheet/Reference_Alex_03_jrpg.png`), honestly
- **Better.**
  - The body is lean and the right height.
  - The tunic is clean, with no lumps, holes or tears. It sits at the neck and drapes into a skirt.
  - The belt and bracers read as leather, and the guard reads as iron.
  - The hair is fuller, with a soft fringe.
- **Gaps.**
  1. **Face style** is still a realistic MetaHuman young man. The pass-2 nudge (larger eyes, cleaner jaw, softer brow) is waiting on the re-rig.
  2. **Hair** is still shorter and less voluminous than the reference. MetaHuman has no longer, layered card groom; a custom card groom is the next step.
  3. **Tunic** is plain and slightly boxy over the shoulders. It has no simulated drape (no cloth sim) and only sculpted-in folds.
  4. **Body skin under the clothes is not masked.** The MetaHuman skin material has no mask parameter, so clipping is avoided by clearance alone. Watch extreme poses.
  5. **Barefoot.** There are no sandals yet.
  6. There is a slight skin-tone seam where the face mesh meets the body at the collar (MetaHuman, visible at close range).

### Scratch and stale assets (delete when approved)
- `/Game/Varrum/Characters/Teren/MetaHuman/_Scratch/` holds MHC_T_* (including N1-N4) and MHC_T_Unrig. It is tens of MB each. Renders are in `Saved/MH/r1..r8`.
- In `Built/Teren`:
  - the old `Gear/SK_Teren_MH_Gear` (v4 refit, no longer placed);
  - the unused `Hair_S_Messy` and `Eyebrows_M_Natural` groom assets from earlier builds.
- The first High post run also halved two eye MI scalars (`Iris Concavity Scale`, `Iris Shadow Details Amount`) before the filter was fixed. A rebuild restores them.

### MetaHuman skeleton vs our MPFB game_engine rig (for retargeting)
Both rigs use UE mannequin bone names, but they follow different generations.
- **Ours.** MPFB `game_engine` (53 bones) is the UE4-mannequin layout: `root`, `pelvis`, `spine_01..03`, `neck_01`, `head`, the arm chain, three-segment fingers, and `thigh/calf/foot/ball`.
- **MetaHuman.** The MetaHuman body skeleton (`metahuman_base_skel`) is the UE5-mannequin layout:
  - `spine_01..05` and `neck_01..02`;
  - finger `*_metacarpal` and `*_metacarpal_slide` bones;
  - toes;
  - `*_twist_01/02` and `*_corrective` helper bones on the upper arm, lower arm, thigh and calf;
  - the face is a separate skeletal mesh with its own skeleton (`Face_Archetype_Skeleton`), attached at `head`.
- **Retargeting.** Animation made on our rig moves over with an IK Retargeter:
  - Use an IK Rig on `SK_Teren_v4` and the shipped MetaHuman IK Rig and retargeter (`IK_MH_IKRig` / `RTG_MH_IKRig` in the MetaHumanCharacter plugin's `Animation/Retargeting`).
  - Arm, leg, head and finger chains map one to one by name.
  - Only the spine (3 to 5 bones) and neck (1 to 2 bones) chains need resampling.
  - Twist and corrective bones are driven by the MetaHuman post-process AnimBP, so they need no keys.
  - The simplest route is to author Blender animation directly on a MetaHuman-skeleton export later. Until then, retarget at import time.
