# How the Kaliya scene's assets were made

Run from a working folder that has the Destroyer reference frames (`.reanimate/destroyer/ref/frames`, made
with the reanimate skill's `frames.ts --fps 12`). Paths inside the scripts point at this repo's checkout.

1. `python3 style.py` — measures palette and line work per region of the artwork → `style-measure.json`;
   the results are written up in `../STYLE.md`.
2. `python3 -c "from cutout import cut, offset; ..."` — cuts Krishna out of frames 46–56: a hand-drawn outline
   plus definite strokes (head, arms, legs, scarf) guide OpenCV GrabCut; `offset()` tracks him between frames.
3. `bun trace-rgba.ts sky.png krishna-00NN.png …` — traces the cut-outs and the sky (frame 127, rows 0–600)
   into colour vector SVG with the reanimate `max` settings, keeping transparency.
4. `python3 pack.py` — gzips + base64-packs the SVGs into `../assets.js`.

Needs `pip install opencv-python-headless` and the reanimate skill's script dependencies.
