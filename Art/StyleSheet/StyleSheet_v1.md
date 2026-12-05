# Varrum style sheet v1 ("painted myth")

Page: `Art/StyleSheet/StyleSheet_v1.png` (3840x2160). Individual renders (3/4 view, transparent PNG) and black-fill silhouettes are in `Art/StyleSheet/Renders/`: `Teren_34`, `Teren_sil`, `Teren_face`, `Legionary_34`, `Legionary_sil`, `House_34`, `House_sil`, `Gladius_34`, `Gladius_sil`.
Sources: `Art/Characters/Teren.blend`, `Legionary.blend`, `Art/Props/SM_Brannoc_House_A.blend`, `SM_Gladius_Father.blend`. Everything is rebuilt by the scripts in `Tools/Blender/` (`build_characters.py`, `build_props.py`, `compose_stylesheet.py`).

## Choices

- **Shape first.** Each subject has 2-3 shapes you can read in silhouette.
  - Teren: a bare sword shoulder (worker's exomis), a segmented manica on the sword arm, one shoulder plate and one greave. The asymmetry tells you "gladiator from the provinces" at range.
  - Legionary: crest, tall curved scutum, pilum.
  - House: steep, heavy thatch over a squat stone box, with the chimney breaking the line.
  - Gladius: waisted Mainz-style blade, bulb pommel.
- **Proportions.** Grounded and heroic, about 7.5 heads tall with a near-real head size. Shoulders are broad, and hands and weapons are slightly oversized (blade 58 cm). Both characters use the same base body and skeleton.
- **Painted light, one master material** (`vr_common.paint_mat`). Lighting goes through Shader-to-RGB and is banded into three tones: cool violet shade, base colour, warm highlight. A noise "brush" breaks up the band edges so they look stroked. Cavities are darkened with AO, there is a warm rim on upper surfaces, and a low-frequency colour mottle. The result is emitted flat, so the authored colour is the colour on screen. Metals add a crisp painted spec and honed edges painted light.
- **Outline.** A thin warm-black inverted hull, which helps readability at game distances.
- **Fresco and mosaic** frame the page (Pompeian red border, plaster field, tessera bands). This is the intended UI/banner language.
- **Colour by region.** Brannoc is grey-green fieldstone, moss, slate, straw thatch, timber, with forge ember as the single warm accent. Caelestra (the legion) is terracotta and legion red on sun-bleached marble. Brass and bronze stay dull, because divine gold is the only saturated gold.
- **Faces.** Large eyes with a dark lash line and a painted catch-light, heavy angled brows, simple nose and mouth. Brow angle is the main expression lever (see Teren vs legionary).

## Known v1 limits

- Colours and wear come from procedural "painted" shaders, not hand-painted UV textures.
- Bodies are smooth primitives with little anatomy.
- The legionary's crest reads small in this view.
- Stone reads somewhat mosaic-like.

These are the next pass once the direction is confirmed.

## Questions for Alex

1. **Rendering:** do you want the banded light and outline kept this strong, or softer and more painterly (smaller value steps, no outline, more brush texture), closer to a fresco than to an illustrated look?
2. **Proportion:** is Teren heroic enough? Options are pushing shoulders and hands further, or pulling back toward realistic.
3. **Brannoc:** should houses keep this cottage-like straw thatch, or go heavier, darker and more northern (slate or turf roofs, more grey-green)?
4. **References:** name any games or artists whose feel you want us closer to or further from (for example fresco painters, or illustrators of antiquity), and whether the mosaic-like wall stone is a feature or a bug.
