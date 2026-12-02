# Drawn or rendered video references

Use this when the reference is a video of artwork — a cartoon, an illustration, motion graphics with painted
characters, an AI-generated clip — rather than a recording of a UI. Code cannot redraw painted characters by
hand: a hand-written canvas or SVG version of a 15 s cartoon stalled at ~60 % mean mismatch after six
rounds (everything was in the right place at the right time, but drawn shapes differ from painted ones on
almost every pixel). The pipeline below gets the look from the reference itself, deterministically.

## Pipeline

```bash
S=<skill>/scripts
bun $S/frames.ts --in clip.mp4 --out ref/frames --fps 12            # reference frames (keep this fps throughout)
bun $S/video-shots.ts --frames ref/frames --fps 12 --out ref/shots.json   # cuts + camera per frame
bun $S/video-build.ts --frames ref/frames --shots ref/shots.json --out <project>/<name> --quality max --title "<Name>"
bun $S/render.ts --url file://<abs>/<project>/<name>/index.html --out clone-1 --frames <n> --fps 12
bun $S/compare.ts --ref ref/frames --clone clone-1/frames --out compare-1 --pixel-threshold 0.15
```

- **video-shots.ts** finds cuts (no zoom/pan of the previous frame explains the frame) and measures the
  camera of every frame as a similarity (scale + offset) against the first frame of its shot. Static shots
  get an exactly still camera.
- **video-trace.ts** (called by video-build) traces a frame into colour vector SVG with fixed settings
  (vtracer via `@neplex/vectorizer`). Traces are cached as `.svg.gz`, so re-runs only trace what is missing.
- **video-build.ts** picks key frames per shot (always the first and last frame of each shot), traces them
  and writes `index.html` + `data/*.js`. Between keys the page moves each key with the measured camera and
  cross-fades to the next one. It opens from `file://`, prepares every key once into a lossless image cache
  (progress bar), then plays at display rate. `await window.renderAt(t)` draws an exact frame for capture.
- **render.ts** captures any page exposing `renderAt(t)` at `t = (i-1)/fps`, matching `frames.ts` numbering.

## Quality presets

Measured on a 15.6 s, 720×1280, AI-generated cartoon where every pixel moves on every frame
(pixel threshold 0.15; the skill recommends 0.15 for video references because of compression noise):

| `--quality` | key frames | tracing detail | mean mismatch | vector data |
|---|---|---|---|---|
| `max` (default) | every frame that changed (`--still 2.5`) | colour precision 8 | **1.64 %** measured (worst frame 3.3 %) | 207 MB for 168 keys (~1.2 MB per key gzipped) |
| `high` | every 2nd | 8 | best case ≥ 2.9 % from motion alone | about half of max |
| `balanced` | every 6th | 7 | ≈ 10 % | ~0.7 MB per key |
| `light` | every 12th | 7 | 20.6 % measured | 13.7 MB for 18 keys |

The same clip drawn by hand in canvas code (no tracing) measured 60.6 %.

Motion between keys is the main loss once keys are sparse (best case with perfect keys, same clip: every 2nd
frame 2.9 %, 3rd 4.8 %, 6th 8.5 %, 12th 13.3 %). Clips whose artwork holds still between moves (classic
limited animation, motion graphics) lose much less at the lighter presets than AI-generated clips that
shimmer everywhere.

Say what the chosen preset costs before building: `max` output is large (over GitHub's 100 MB push limit
in total for anything longer than a few seconds), so keep it out of git or use Git LFS, and tell the user.

## Notes

- Keep one fps for frames, shots, build and render. Sources at 24/30 fps can be extracted at that rate for
  smoother playback; size scales with the number of key frames.
- Preparing takes about 0.3 s per key in a software-rendered browser (81 s for 168 keys; faster on a
  desktop GPU); playback after that is a blit per frame.
- `--still` (default 2.5, mean absolute RGB difference 0-255) skips tracing frames that barely changed since
  the last key. Tracing every frame independently adds visible shimmer on near-still shots (measured on the
  clip's final shot: reference 1.56 change per frame, every-frame trace 3.30, with `--still 2.5` 1.87).
  The compare report's "end of motion" can then differ by under a second on shots that settle slowly: its
  cut-off sits at the noise level. Check the activity columns rather than trusting that one number.
- A logo or watermark burned into the source is part of the pixels and gets traced like everything else;
  crop it with `frames.ts --crop` if the user does not want it.
- Sound is not part of the page.
