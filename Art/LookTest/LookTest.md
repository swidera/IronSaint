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

## MetaHuman Teren (2026-12-05): in the JRPG map, body shape still stale (needs one re-rig)
Alex chose MetaHuman for Teren ("Go meta human"). Core Data is installed (`Content/Optional`, about 5.8 GB; list it in the uninstall notes). MHC_Teren is rigged, has its textures, and is assembled. It now stands in `L_LookTest_Brannoc_JRPG` in place of the MPFB stand-in.

**Open problem: the built body is the old default body.** The rig (Epic cloud auto-rig, joints and blend shapes) was made before the final body settings, and assembly uses the rigged body. So the built Teren has the face, skin, eyes and hair below, but the earlier soft default body (about 170 cm, soft chest). It shows through the tunic in Cam 5.
- `MHC_Teren` itself holds the correct body: 178 cm, lean athletic.
- **Fix (needs Alex, about 2 minutes):** open MHC_Teren in MetaHuman Creator, re-run **Rig > Create Full Rig** (or Joints Only), save and close Unreal.
- Then run `powershell -File Tools\Editor\mh_teren_rebuild_all.ps1`. It re-assembles, refits the gear, swaps the level, re-shoots and re-measures.
- The agent's own re-rig call was refused by its permission check (the call uses Alex's Epic session), so it was not retried.

### Character (MHC_Teren, recipe `Tools/Editor/mh_teren_recipe.json`, applied by `mh_teren_setup.py`)
- **Face.** A blend of the Victor 0.5, Kelvin 0.3 and Mateo 0.2 presets. Landmark sculpt: eyes 1.3x larger, narrower V-jaw, chin forward and down, narrower nose and mouth, fuller cheekbones.
  - This was picked from about 30 variants rendered in a studio (`mh_studio_shots.py`).
- **Skin.** Warm olive (u 0.45, v 0.40), texture set from the Mateo preset, no freckles, soft lip tint.
- **Eyes.** Brown with a hazel secondary colour (u 0.8 / 0.7, v 0.07 / 0.2), not red and not amber.
- **Grooms.** Hair `Hair_S_Messy`, brows `Eyebrows_M_Dense`, lashes `Eyelashes_S_Fine`, melanin 0.92 with redness 0.25. No peach fuzz and no stubble: both read as dirt on the jaw.
- **Body (in MHC_Teren; not yet in the build).** 178 cm, chest 99, waist 77, hip 92, inseam 82, across-shoulder 39, muscularity 0.7.

### Game asset (`/Game/Varrum/Characters/Teren/MetaHuman/Built/Teren`, shared parts in `/Game/Varrum/Characters/MetaHumanCommon`)
- **Assembly.** UE Optimized, **Medium** (`mh_teren_build_full.py`). It needs the full editor, because the TextureGraph is not available in a commandlet.
- **Meshes.**
  - Body: 3 LODs, 8568 / 3974 / 1239 verts.
  - Face: 3 LODs, 4067 / 903 / 243 verts. Medium drops the dense face LODs.
- **Hair and brows.** Forced to **cards on every LOD** (no strands at runtime) by `mh_teren_post.py`.
- **Textures.** Capped at 2048.
- **Animation.** `A_Teren_MH_Stand`: the arms lowered from the A-pose to a relaxed stand.
- **Gear.** `Gear/SK_Teren_MH_Gear`, on `metahuman_base_skel` with `MI_LT_TerenJ_Gear`, the same v4 atlas.
  - It is refit in Blender by `Tools/Blender/mh_fit_gear.py`: the MPFB rig is posed to the MetaHuman, each gear vertex keeps its offset outside the body with a 1 cm minimum, and weights are transferred from the MetaHuman body.
  - Previews: `Art/Export/Characters/Teren/MH/gear_fit_*.png`.
- **Level** (`mh_teren_level.py`):
  - `StandIn_Human` is hidden; the asset is kept.
  - `Teren_MH` (BP_Teren) and `Teren_MH_Gear` stand on the same spot, on lighting channels 0+1.
  - Everything changed is movable, so **no re-bake** was needed.
- **Cam 5 grade fix.** The camera now has its own post-process: exposure -0.45, white balance 6350 K, bloom 0.4 (threshold 1.4), neutral highlights, contrast 1.08. `Teren_SoftKey` went from 5.0 to 3.2 and is less orange.
- **New camera.** `Cam_6_TerenFace`, a 3/4 face close-up.

### Shots
`Art/LookTest/Shots/`:
- `mh_Cam_1_OverShoulder_jrpg.png`
- `mh_Cam_2_Forge_jrpg.png`
- `mh_Cam_3_Reverse_jrpg.png`
- `mh_Cam_4_Cart_jrpg.png`
- `mh_Cam_5_Teren_jrpg.png`
- `mh_Teren_face.png` (same as `mh_Cam_6_TerenFace_jrpg.png`)
- `mh_L_LookTest_Brannoc_JRPG_game.png` (`-game` grab)

### Performance (`-game`, 1920x1080, same setup as the table above)
| | JRPG, MPFB Teren | JRPG, MetaHuman Teren |
|---|---|---|
| FPS | 170 | 155 |
| Frame | 5.88 ms | 6.44 ms |
| GPU | 5.54 ms | 6.00 ms |
| Game thread | 1.44 ms | 2.56 ms |
| Draw / RHI thread | 5.87 / 1.01 ms | 6.43 / 1.34 ms |
| Draw calls | 278 | 287 |
| Process working set (avg / peak) | 3023 / 3163 MB | 3429 / 3597 MB |
| Private bytes | 4004 MB | 4556 MB |
| VRAM (`stat unit`) | 910 MB | 1.06 GB |

One MetaHuman costs about +0.6 ms of frame time, +1.1 ms of game thread (the face and body post-process AnimBPs and the groom updates), about +0.4 GB of RAM and +0.15 GB of VRAM. That is fine for the hero character. A crowd of them is not.

**Editor memory.** An Optimized assembly peaks at about **9.7-10 GB** of editor working set. On 16 GB, close everything else first. Other MetaHuman editor jobs peak at about 4.4-4.7 GB.

### Against the reference (`Art/StyleSheet/Reference_Alex_03_jrpg.png`), honestly
- **Better than MPFB.** The face, eyes and skin are in a different league: real PBR skin, believable eyes, a clean young face with brown eyes.
  - The Cam 5 grade is now neutral instead of orange and over-bright.
- **Gaps.**
  1. **Body.** Stale, as above: soft chest and belly under the tunic, and a few cm too short. This is the biggest visible problem, and it is fixed by the re-rig.
  2. **Face style.** It is still a realistic MetaHuman young man, not the idealised JRPG face of the reference. The eyes are only modestly larger, and the jaw and cheek planes are not as clean.
     - MetaHuman's face model resists stronger stylisation. Pushing the landmarks further gave uncanny results.
  3. **Hair.** At Medium, the card groom reads as flat and painted at close range, with a hard hairline. It has nothing of the reference's voluminous, glossy, layered hair.
     - Options:
       - (a) build at **High** for the hero, which gives denser cards and a fuller face LOD0, at the cost of more memory;
       - (b) a custom card groom;
       - (c) a stylised hair mesh.
  4. **Tunic fit.** It follows the (stale) body closely. Folds from the v4 mesh survive, but it reads tighter than a worn tunic should. Re-check after the re-rig, and raise `GEAR_CLEAR` if needed.
  5. **Body skin under the gear** is not deleted yet. A gear-only mask on the body material, or hiding sections, is the next memory and clipping saving.

### Scratch assets
`/Game/Varrum/Characters/Teren/MetaHuman/_Scratch/` holds the face and body test variants (MHC_T_*) and an unrigged copy, MHC_T_Unrig. They are big (each MHC is tens of MB). Delete the folder once the face is approved. Renders are in `Saved/MH/r1..r7`.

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
