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
