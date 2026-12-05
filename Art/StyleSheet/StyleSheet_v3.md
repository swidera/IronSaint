# Varrum: The Iron Saint - Style Sheet v3 (INK, LIT)

Image: `Art/StyleSheet/StyleSheet_v3.png`. Renders: `Art/StyleSheet/Renders_v3/`. Characters: `Art/Characters/*_v3.blend`.
Scripts: `Tools/Blender/vr_human.py`, `build_characters_v3.py`, `build_props_v3.py`, `compose_stylesheet_v3.py`, all run through `run_blender.ps1`.

## What changed from v2 (Alex: "a little too dark, models need to be more realistic")
- **Realistic anatomy and faces.** Every figure is an MPFB (MakeHuman) body with realistic proportions:
  - Teren: young, muscular.
  - Legionary: forties, heavier.
  - Halden: big smith in his forties.
  - Wenna: lean, fifties.
  Each face gets grim expression units (brows down, eyes slit, mouth depressed or compressed). Eyes, brows, stubble, beard, hair, scars and ink creases are added on top. Armour and cloth are extracted from the body surface, so they fit and deform with MPFB's own weights.
- **Lighter.** The shadow band is now the base colour times a cool shade tone, with hatching. Solid ink appears only in the core (L < 0.07: crevices and deep cast shadow). The key light is on the camera side, so faces stay mostly lit. There is ambient fill (world 0.9), and backgrounds are a dark smoky grey, never black.
- **Same ink identity.** Variable-weight outlines (thicker on the shadow side), inked terminator, creases and scars, grime, hammered metal with hard glints, and one accent per scene carried by the rim (Brannoc ember, arena blood red; divine gold only for the divine).

## M_Varrum_Ink v3: UE 5.8 recipe (one master material, Unlit + emissive)
| Layer | UE nodes | Parameters (MPC_VarrumInk / instance) |
|---|---|---|
| Light value L | `dot(VertexNormalWS, MPC.KeyDir)` * shadow term + `MPC.Ambient` * ambient-occlusion term (Material AO or `DistanceFieldAO`, off on 16 GB if needed) + noise wobble * 0.16 | KeyDir and Ambient (0.15) come from BP_InkSun each frame. For the shadow term, a Custom node samples the directional light's shadow; the fallback is contact shadows only. |
| 4 bands | `SmoothStep` at core 0.07, t1 0.22, t2 0.52 (width 0.012) | core = ink 0.035; shade = base * (0.42, 0.42, 0.48); mid = base * 0.66; lit = base |
| Hatching | `ScreenPosition` (ViewportUV) * aspect, diagonal triangle wave. Width ramps from 0 at t2 to 0.34 at the core; the cross-hatch covers only the last 0.05 above the core | about 120 lines per screen height (MPC) |
| Terminator | `abs(L - t1) < 0.03`, then lerp to ink at 0.55 | |
| Grime | one 1k RGBA mask, world-aligned. Channels: R blotch, G grit, B hammered facets, A scratches | GrimeAmount, GrimeScale |
| Metal | `pow(saturate(dot(ReflectionVector, KeyDir)), n)` hard threshold to near-white, plus facet lines from channel B | bMetal |
| Rim accent | `Fresnel(exp 3)` * `dot(N, MPC.RimDir)`, `SmoothStep` 0.57-0.60, lerp to `MPC.SceneAccent` | ember (Brannoc) or blood (arena) |
| Glow | `bGlow` switch outputs emissive only (embers, forge mark, divine gold) | |
| Outline | Second material slot M_Varrum_InkLine: inverted hull via WPO along the normal * `VertexColor.R` (line weight baked at export). Two-sided off, front-face culled. LOD1+ swaps to a post-process depth/normal Sobel line | 0.4-0.6 cm characters, 2 cm buildings |

**Budget for the 16 GB PC.** One master material (about 130 instructions, 3 texture samples) with instances only. Lumen is off or on its lowest setting; there is no SSR, no auto-exposure, and Virtual Shadow Maps run at low resolution. The hull doubles vertex cost on characters only (each about 60-80k tris with gear). MPFB bodies need no skin textures, because colour comes from the material parameters.

## Skeleton
SK_Varrum_Base is now MPFB's `game_engine` rig: 53 bones with UE mannequin names, plus `weapon_r`, `weapon_l` and `shield_l` sockets. Details are in `Art/Pipeline.md`. No animations existed, so nothing needs retargeting.

## Questions for Alex
1. **Brightness.** Is this the right amount of light? Or should the shade go one step darker for night and interior scenes only (core ink threshold as a per-level parameter)?
2. **Realism versus ink.** The faces are now realistic with inked creases. Do you want more drawn ink on faces (heavier contour and wrinkle lines, like the cover), or fewer?
3. **Hair and clothes.** MPFB's official CC0 asset packs (hair, eyebrows, clothes) would give more natural hair than my procedural locks. They need a one-time download (MakeHuman system assets pack, CC0) that has not been done yet. Do you want it, and can you approve that download directly?
