# Varrum: The Iron Saint - Style Sheet v2 (INK)

Image: `Art/StyleSheet/StyleSheet_v2.png` (3840x2160). Renders: `Art/StyleSheet/Renders_v2/`.
This replaces v1 (the painted fresco look Alex rejected). It is an original look; nothing is taken from the reference cover except the general direction (heavy ink, hard black shadows, grit, one hot accent).

## What the sheet shows
- **I Teren Kest**: grimmer and battered. A dented pauldron, a hammered manica, a knee cop and greave, a hide mantle, a smith's hammer at the hip, a scar and stubble. He is in a wind-up for an overhead cut with his father's gladius.
- **II Faces**: close-ups of Teren and the legionary, with half of each face in solid ink black.
- **III Imperial legionary**: dented lorica, a ragged crest, and a scutum held braced with the blade cocked back. The arena accent is blood red.
- **IV Brannoc stone house at dusk**: the windows, door crack, chimney mouth and rim light are ember orange; the smoke and thatch are drawn as ink strokes.
- **V The father's gladius**: nicked and pitted, with the forge mark as the only glowing ember spot.
- **VI Silhouettes**, **VII Palettes** and **VIII Rules of the look**.

## M_Varrum_Ink: one master material for UE 5.8
Blender source: `Tools/Blender/vr_ink.py`. Every node in it has a UE equivalent. All parameters live in a Material Parameter Collection (MPC_VarrumInk) plus per-instance scalars and vectors.

| Layer | Blender (prototype) | UE implementation |
|---|---|---|
| Light value L | ShaderToRGB of a Diffuse BSDF | `dot(N, KeyDir)` from MPC (the key-light direction is written each frame by the level's BP_InkSun), multiplied by a shadow term. For the shadow term, use a **Custom node** that samples the directional light's shadow (the Substrate/Toon path in 5.x), or start simpler with Unlit plus `dot` and **Contact Shadows**, and add the shadow term in a second phase. |
| Brush wobble | noise * 0.16 added to L | Tiling noise texture (256², shared) * 0.16 |
| 3 hard bands | `smoothstep` at t1=0.36, t2=0.62 | Two `SmoothStep` nodes (width 0.012). Dark band = pure ink (0.035), mid = base*0.66, lit = base |
| Hatching | Window coords, (x+y)*freq triangle wave; width grows toward t1; cross-hatch only in the last 0.05 above t1 | `ScreenPosition` (ViewportUV) * aspect; `frac`, `abs`, compare. The line count per screen height (around 120) is set in the MPC, so it does not swim with distance |
| Ink terminator | a thin line where L is close to t1 | `abs(L - t1) < 0.03`, lerped to ink |
| Grime + grit | two world-space noises | One packed RGBA grime texture (R blotch, G grit, B hammered-facet edges, A scratches), world-aligned (triplanar) and 1k |
| Metal | glossy glint threshold to near-white; dark Voronoi facet lines | `pow(saturate(dot(R, KeyDir)), n)` hard threshold, plus channel B of the grime texture |
| Accent rim | Fresnel (Facing) * `dot(N, RimDir)`, hard threshold 0.57-0.60 | `Fresnel` node * `dot(N, MPC.RimDir)`, `SmoothStep`, lerp to `MPC.SceneAccent` (ember or blood) |
| Glow (embers, divine gold) | pure emission | Material instance switch `bGlow` that outputs emissive only; bloom is off apart from a tiny bloom for divine gold |
| Outline | inverted hull (Solidify, flipped, backface culled), thicker on the side away from the key | A second material slot, M_Varrum_InkLine (unlit ink, two-sided off, WPO push along the normal by `Thickness * VertexColor.R`). Line weight is baked into vertex colour R at export. Alternatively use a post-process Sobel on depth and normals (one pass) for props in the far field |

Shading model: **Unlit** with emissive output (as in Blender). Tone mapping is the Standard/neutral transform, with no auto-exposure, no SSR, no Lumen GI on characters, and Lumen off or minimal for the test scene.

### Budget for the 16 GB PC
- One master material, around 120 instructions with 3 texture samples (base, grime pack, noise). Every asset uses a Material Instance, so the shader permutations stay small.
- The hull outline doubles the vertex cost but not the pixel cost. Characters are about 55k tris, so this is fine. LOD1+ drops the hull and falls back to the post-process line.
- No real-time GI is needed, because the look is three bands plus ink. Directional light shadows use Virtual Shadow Maps at low resolution, and hard shadows are the point.

## Questions for Alex
1. **Shadow coverage**: is the current balance right (about 50-60% of each figure in solid black, as on the sheet)? Or should it go darker, toward pure silhouette with only key planes lit?
2. **Hatching density**: keep the fine screen-space hatching as on the sheet (about 120 lines per screen height), or use bolder and fewer strokes that read at 1080p in motion?
3. **Accent rule**: is ember orange for Brannoc and blood red for the arena correct, and should the rim light always carry the accent? Or should the rim stay neutral grey and the accent appear only on props, glows and blood?
4. **Outline method for the UE test**: inverted hull with painted weight (best quality, an extra mesh pass), or a post-process ink line (cheaper, more uniform)? My recommendation is the hull on characters and the post-process line for the environment.
