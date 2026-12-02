import json, base64, gzip
meta = json.load(open("krishna-meta.json"))
def svg(f): return base64.b64encode(gzip.compress(open(f, "rb").read(), 9)).decode()
out = {"sky": {"w": 720, "h": 600, "svg": svg("sky.svg")},
       "krishna": [{"frame": int(i), **meta[i], "svg": svg(f"krishna-{int(i):04d}.svg")} for i in sorted(meta, key=int)],
       "anchor": {"x": 250, "y": 662, "note": "Krishna's feet in frame-54 coordinates"}}
s = "// Traced from Destroyer: dusk sky (frame 127) and Krishna (frames 46-56). gzip+base64 SVG.\nwindow.ASSETS=" + json.dumps(out) + ";\n"
open("/home/user/ClaudePlay/kaliya/assets.js", "w").write(s); print(round(len(s) / 1048576, 2), "MB")
