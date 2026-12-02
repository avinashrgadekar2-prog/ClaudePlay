# How the Chakravyuh scene's assets were made

From the Destroyer reference frames (`.reanimate/destroyer/ref/frames`, 12 fps):

1. `python3 cut_chariot.py` — cuts the chariot and its four horses out of frame 125 (10.4 s) with OpenCV GrabCut,
   guided by an outline, definite strokes and a purple-sky colour rule. Afterwards (inline in the session):
   desert pixels between the legs and spokes were made transparent, the small praying figure on the chariot
   (x 336–398, y 615–694) was cleared so the code-drawn Abhimanyu can stand there, and the inner wheel
   (centre 325, 770; radius 34) was saved separately to spin.
2. Plates: sunset sky = frame 121 rows 0–470; desert floor = frame 125 rows 830–1228.
3. Traced with `../../kaliya/tools/trace-rgba.ts` (reanimate `max` settings) and packed into `../assets.js`.

Everything else (Abhimanyu, the soldiers, the spiral formation, dust, arrows, the rail) is drawn in
`../index.html`, following `../../kaliya/STYLE.md`.
