# Varrum: The Iron Saint - Style Sheet v4 (REALISM FIRST)

Image: `Art/StyleSheet/StyleSheet_v4.png`. Renders: `Art/StyleSheet/Renders_v4/` (Cycles). Characters: `Art/Characters/*_v4.blend`.
UE export: `Art/Export/Characters/Teren/SK_Teren_v4.fbx` plus `Textures/`. The Blender scene for the export is `Art/Characters/SK_Teren_v4.blend`.
Scripts: `Tools/Blender/vr_pbr.py`, `vr_human.py`, `build_characters_v4.py`, `export_teren_v4.py`, `compose_stylesheet_v4.py`, all run through `run_blender.ps1`.

## What changed from v3
Alex's feedback on v3 was "better realism still, coloring is good". His reference 02 (an AAA open-world town) adds "this level of realism with our artistic flair".
- **Realism first.** Every surface is physically based (Principled BSDF / UE Default Lit) and lit by a natural sun and sky in Cycles. The banded light, hatching and painted shade of M_Varrum_Ink are gone. The house and gladius panels are v3 renders kept for reference only, because the environment will be judged in Unreal.
- **Skin.** Real CC0 MakeHuman skin textures:
  - young male for Teren;
  - middle-aged male for the legionary and Halden;
  - old Eurasian female for Wenna.
  
  Each gets a per-character tint, subsurface scattering (radius 1.0/0.4/0.25), a pore and micro-wrinkle normal, and roughness variation.
- **Eyes.** CC0 textured eyeballs under a clear glass cornea (IOR 1.376), so they catch wet highlights.
- **Hair.** Scalp hair, beards and stubble are real strands in the renders: about 80k scalp strands and 20-25k stubble strands. Teren's UE version uses the fitted CC0 hair cards (`short02`). Brows and lashes are the CC0 strand meshes.
- **Age and build** come from MPFB macros and targets:
  - Teren: lean and hard, with cheekbones and a strong chin.
  - The legionary: an older veteran with a nose hump.
  - Halden: heavier and older, with a wider nose.
  - Wenna: thin and lined, at age 0.8.
- **Clothes.**
  - The tunic is draped over each body slice's convex hull, so it no longer shrink-wraps the anatomy, then sculpted with hanging folds.
  - Skin under the clothes is deleted, so nothing pokes through. This also saves triangles in UE.
  - Boots are the CC0 `shoes03` boots, re-textured as leather.
  - Metal is PBR iron and bronze with hammered normals, edge wear and dirt in the cavities.
- **Hands.** The fingers now flex around the knuckle axis, and the gladius grip runs through the closed fist.
- **The flair** (kept from v3):
  - the earthy palette;
  - one hot accent per scene, carried by a warm back-rim light (blood red for the arena, ember for Brannoc);
  - a thin warm-black ink line on silhouettes only. It is now 20% of the v3 weight.

## UE 5.8 recipe
| Piece | UE setup |
|---|---|
| Skin | `M_Varrum_Skin`: Subsurface Profile shading model, BC/N/ORM, profile `SP_Varrum_Skin` (scatter radius 1.2 cm, falloff (1.0, 0.37, 0.25)). Optional detail normal tiled 12x for pores at close range. |
| Gear | `M_Varrum_PBR`: Default Lit, BC/N/ORM (R=AO, G=roughness, B=metallic). One instance per character atlas. |
| Hair cards | `M_Varrum_HairCards`: Hair shading model, Masked (dithered opacity from BC alpha), two-sided. Groom (strands) only for cinematics. |
| Eyes | `M_Varrum_Eye`: Eye shading model with the BC texture, or Default Lit plus a clear-coat cornea on the BC alpha mask. |
| Accent rim | Not a material: a second directional light (or a rim spot on characters) in the accent colour, about 0.35 of the sun, with no shadows. One accent per level (MPC `SceneAccent`). |
| Ink line | Post-process material: depth and normal Sobel, line colour (0.045, 0.035, 0.03), 1 px at 1080p, fading out past 30 m. No inverted hulls in UE. |
| Light | Sun plus SkyAtmosphere plus a SkyLight (real time). Lumen GI on Low or off on the 16 GB PC, Virtual Shadow Maps on Low, AgX-like filmic tonemapper (UE default), auto-exposure locked. |

## Texture budget (16 GB PC: 8 GB system RAM headroom, about 4 GB VRAM for textures)
- **Hero characters** (Teren, Halden, Wenna, named NPCs): skin 2K BC + 2K N + 1K ORM, gear 2K x3, hair 2K BC + 2K N, eyes 1K. That is about 22 MB each with BC7/BC5 compression and mips.
- **Generic NPCs and legionaries:** 1K skin set and 1K gear set, sharing one atlas per outfit. About 6 MB each.
- **Skin:** the source skins are 2048. Never author skin above 2K. Faces get their close-up detail from a shared tiling pore normal (512, 0.3 MB) instead of 4K maps.
- **Streaming pool:** about 1500 MB on this PC (`r.Streaming.PoolSize=1500`). That covers 10 heroes and 40 NPCs on screen with room for the environment.

## Teren export (for the UE test scene)
- **File and skeleton:** `SK_Teren_v4.fbx`. Teren is in rest pose on MPFB's game_engine skeleton (UE mannequin bone names, root at the origin, cm, -Y forward in Blender). The sockets weapon_r, weapon_l and shield_l are exported as bones with no weights. Use the FBX settings in `Art/Pipeline.md`, then import into UE with Uniform Scale 1.0.
- **Meshes and materials:**
  - body: `M_Teren_Skin`;
  - gear atlas: `M_Teren_Gear` (cloth, leather, iron, boots, hammer);
  - hair cards: `M_Teren_Hair`;
  - eyes: `M_Teren_Eye`;
  - brows and lashes: `M_Teren_Brow`, a flat colour (0.12, 0.09, 0.07).
- **Textures** (all 2K or smaller, PNG): `T_Teren_Skin_BC/N/ORM`, `T_Teren_Gear_BC/N/ORM`, `T_Teren_Hair_BC` (alpha = opacity), `T_Teren_Hair_N`, `T_Teren_Eye_BC` (alpha = cornea).
  - BC is sRGB.
  - N is a tangent-space normal map in OpenGL convention (+Y). In UE, tick **Flip Green Channel**.
  - ORM is linear (sRGB off).
- **Not exported:** strand hair and stubble are render-only. In UE, Teren uses the hair cards, and stubble should be added as a skin BC overlay later. The gladius is not in the FBX either (use the existing prop on `weapon_r`).
- **Mesh size:** 76k tris in total. That is the body with no subdivision and the covered skin removed, plus gear (7.3k verts, 6 source materials baked into 1), hair cards, eyes, brows and lashes. There are 56 bones (53 skeleton bones plus 3 sockets). Hair cards are the largest part, so making a lighter hair LOD is the first thing to do if the triangle count matters.

## Questions for Alex
1. **Faces.** Do these read as real people at the level you want? If not, what is off: the skin, the hair or the eyes?
2. **The flair dial.** The flair is now only the palette, the warm accent rim and a thin silhouette line. Should the ink line go entirely, or be kept for gameplay readability (enemies and interactables only)?
3. **Clothes.** For hero-level cloth, the next step is real cloth-sim garments (sewn patterns in Blender), or CC0/purchased medieval clothing kits. Free packs only, or is a paid kit OK?
