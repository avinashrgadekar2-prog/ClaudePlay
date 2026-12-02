# Style guide: Kaliya scene

Rules for new artwork drawn in code so that it sits next to the traced artwork from *Destroyer*
(720×1280, 9:16). Measured from the reference frames (`.reanimate/tools/style.py`): palette by k-means per
region, line width and colour by morphological black-hat on dark strokes.

## Line work

- **Width:** about 2 px at 720 px frame width for outer contours, 1–1.5 px for inner detail (belly bands,
  scale rows, folds). Scale with the object when the camera zooms; never thinner than 1 px.
- **Colour:** never black. Use a darker, less saturated version of the fill it borders:
  - on gold `#794c00`, on skin/cloth `#896c3a`, on Krishna's blue `#4a5c66`
  - on the serpent's purples and blues `#1a1a4d` (cosmic scene measures `#49537d` where glow washes it)
- **Character:** slightly sketchy. Contours wobble by about ±0.6 px and sometimes leave a 1-2 px gap.
  Draw them with a light per-object jitter seeded once (not re-randomised per frame, or the lines boil).
- **Skies, glow and water light** have no outlines.

## Shading

- Flat base colour, then **soft airbrushed shading**, not hard cel steps: a darker gradient toward the side
  away from the light, a pale highlight band on the lit side.
- One strong **rim light** on the edge facing the brightest light source (magenta-pink `#e92b6f` from the
  serpent's aura, gold `#eebd50` near Krishna's divine light).
- Specular highlights are small pale streaks following the form, not round dots.

## Palette (measured)

| Use | Colours |
|---|---|
| Krishna skin | `#5fb6e6` light, `#3b84c0` shadow, cyan rim `#98eeeb` |
| Gold (crown, ornaments) | `#fcec0b` `#f2b607` `#bc8a0d`, highlight `#f8d67e` |
| Dhoti / cloth | `#fcfbd2` `#fce4a4` `#fbc063`, sash `#e4791a` |
| Scarf | teal `#607a7c` / `#2e8f8d` |
| Serpent (from the cosmic hood) | base `#8344af`, shadow `#352252`, blue `#3b4cb5`, pale `#ca7dea`, rim `#e92b6f`, deep rim `#961237` |
| Serpent eyes | white slits with a soft white-cyan glow |
| Cosmic accents | cyan `#30baf4` `#2ab7ed`, navy `#1a1a4d` `#153095`, gold `#eebd50` |
| Dusk sky (10.5 s) | `#2d1853` `#462858` `#5d396b` `#955b7c` `#b47082` |

## Effects

- **Glow:** additive (`screen` / `lighter`) radial falloff, coloured, never white-only; the brightest core
  can approach white.
- **Sparkles:** tiny 4-point white stars and dots, 1-3 px, drifting slowly and twinkling.
- **Divine light:** golden rings and a bright core, like the ring of light at the cosmic form's feet.

## Water (new, not in the reference)

The Yamuna is dark from Kaliya's poison: deep indigo-black `#120c2a` → `#2a1d55`, the dusk sky reflected as
soft purple-pink bands near the horizon. Ripples are **pale cyan highlight strokes** `#98eeeb` / `#30baf4`
without outlines, thicker near the viewer. Splashes are white-cyan blobs **with** the navy outline, a pale
highlight and sparkles, matching how solid shapes are drawn.

## Consistency checks

Compare a frame of the new scene with a reference frame side by side at 100 %:
line weight, line colour, shading softness, saturation, glow colour. New shapes must not look cleaner,
flatter or more saturated than the traced artwork around them.
