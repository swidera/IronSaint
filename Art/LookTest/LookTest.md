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

## MetaHuman Teren (2026-12-05): blocked on a download and an Epic sign-in
Alex chose MetaHuman for Teren ("Go meta human"). The plugin is now enabled. However, the character **cannot be assembled** on this install yet, so there are no `mh_*` shots. The JRPG map still uses the MPFB Teren.

### Done
- **Plugins.** `Varrum.uproject` now enables `MetaHumanCharacter` (MetaHuman Creator, beta) and `MetaHumanGenerator` (experimental, editor only). The project compiles clean, and the editor opens headless with both.
- **Teren asset.** `/Game/Varrum/Characters/Teren/MetaHuman/MHC_Teren` was created by `Tools/Editor/mh_teren_create.py`. The script is idempotent and runs through `run_editor_script.ps1 -Render`. It sets:
  - body: masculine 0.12, fat 0.22, muscularity 0.68, height 178 cm, with the neck reset to the body;
  - eyes: warm brown with a hazel secondary colour (u 0.85 / 0.70, v 0.30 / 0.45), not red.
- **Script log.** `Saved/Logs/mh_teren_create.txt`.

### What blocks the rest (needs Alex)
1. **MetaHuman Creator Core Data is not installed.** `IsOptionalContentInstalled()` returns False, and the plugin's `Content/Optional` folder is missing.
   - Without it, there are no face presets, no hair or brow grooms (wardrobe), no skin texture synthesis and no body textures.
   - Setting the skin tone crashes the editor (assert `BodyTexture`, `MetaHumanCharacterBodyTextureUtils.cpp:109`). The script now skips skin until Core Data is present.
   - **Fix:** Epic Games Launcher > Library > UE 5.8 > Options > tick **MetaHuman Creator Core Data** > Apply. Close all projects first.
   - Epic's docs do not give the download size, so check the Options dialog.
2. **Assembly needs two cloud services that sign in with an Epic account.** Epic's assembly docs say "a character must be rigged and the high-resolution textures downloaded."
   - **Auto-rig** ("Create Full Rig" / "Joints Only Rig") goes to Epic's auto-rig service.
   - **Download Texture Sources** (2K/4K/8K) goes to the texture-synthesis service.
   - Both use EOS Epic Account login (`MetaHumanCloudAuthentication.cpp`: persisted login or the account-portal browser sign-in). There is no offline path.
   - `CanBuildMetaHuman` on MHC_Teren currently fails with "Character is not rigged".
   - **Fix:** Alex signs in when the editor asks, and allows the auto-rig and texture domains if a firewall prompts.

### Plan once 1 and 2 are done (all scriptable; no further agent download)
1. **Face.** Blend two or three presets toward an idealised young face: strong jaw and cheekbones, straight nose, slightly larger eyes. Then sculpt with `TranslateFaceLandmarks` / `SetFaceModelCoefficients`.
2. **Skin, hair and makeup.** Olive skin (u 0.47, v 0.42), with the skin smoothed and roughness raised for the JRPG look. A short, voluminous dark-brown groom with the matching brows, no beard, light stubble.
3. **Rig and textures.** Joints Only rig (smaller footprint), then Download Texture Sources at 2K.
4. **Assembly.** **UE Optimized, Low or Medium.**
   - Low gives hair cards only, no correctives and no RBAN.
   - Epic quotes "under 100 MB" for Optimized, against 1-2 GB for Cine.
   - Textures capped at 2K for skin and 1K for eyes, per StyleSheet_v4.
5. **Clothing.** Refit the v4 tunic, belt, bracers and shoulder guard to the MetaHuman body in Blender, then delete the covered body skin so nothing clips. Gear stays `M_Varrum_PBR`.
6. **Level and shots.** Swap Teren into `L_LookTest_Brannoc_JRPG`, cool and darken the Cam 5 portrait grade, re-bake, and shoot `mh_Cam_<n>_<name>_jrpg.png` plus `mh_Teren_face.png`. Measure in `-game`.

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
