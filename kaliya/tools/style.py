import cv2, numpy as np, json, sys
R = "/home/user/ClaudePlay/.reanimate/destroyer/ref/frames/%04d.png"
def load(i): return cv2.imread(R % i)
regions = {
  "krishna (4.4s)":      (54, (60, 60, 340, 640)),
  "arjuna close-up (5.5s)": (67, (150, 150, 600, 1100)),
  "chariot gold (0s)":   (1, (180, 600, 600, 1100)),
  "sky sunset (0s)":     (1, (0, 0, 400, 400)),
  "sky dusk (10.5s)":    (127, (0, 0, 720, 600)),
  "cosmic hood (14s)":   (170, (150, 20, 620, 260)),
  "cosmic body (14s)":   (170, (100, 300, 620, 1000)),
}
out = {}
for name, (i, (x0, y0, x1, y1)) in regions.items():
  im = load(i)[y0:y1, x0:x1]
  px = im.reshape(-1, 3).astype(np.float32)
  crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5)
  _, lab, cen = cv2.kmeans(px, 8, None, crit, 3, cv2.KMEANS_PP_CENTERS)
  cnt = np.bincount(lab.ravel(), minlength=8) / len(lab)
  order = np.argsort(-cnt)
  pal = [("#%02x%02x%02x" % tuple(int(v) for v in cen[k][::-1]), round(float(cnt[k]) * 100, 1)) for k in order]
  # line work: dark thin strokes. dark = luminance below 25th percentile of local area and below 90
  g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
  blackhat = cv2.morphologyEx(g, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
  lines = (blackhat > 40).astype(np.uint8)
  dist = cv2.distanceTransform(lines, cv2.DIST_L2, 3)
  sk = dist[(dist > 0) & (cv2.dilate(dist, np.ones((3, 3))) == dist)]
  width = float(np.median(sk) * 2) if len(sk) else 0
  linecol = im[lines > 0]
  lc = "#%02x%02x%02x" % tuple(int(v) for v in np.median(linecol, axis=0)[::-1]) if len(linecol) else None
  out[name] = {"palette": pal, "line_px": round(width, 1), "line_colour": lc, "line_coverage_pct": round(float(lines.mean()) * 100, 1)}
json.dump(out, open("style-measure.json", "w"), indent=1)
for k, v in out.items(): print(k, "| line", v["line_px"], "px", v["line_colour"], f'{v["line_coverage_pct"]}% |', " ".join(c for c, _ in v["palette"]))
# swatch image
H = 40; img = np.full((H * len(out), 8 * 60 + 260, 3), 20, np.uint8)
for r, (k, v) in enumerate(out.items()):
  cv2.putText(img, k, (6, r * H + 26), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (230, 230, 230), 1)
  for c, (hx, _) in enumerate(v["palette"]):
    rgb = tuple(int(hx[j:j + 2], 16) for j in (5, 3, 1)); img[r * H + 4:r * H + H - 4, 260 + c * 60:260 + c * 60 + 56] = rgb
cv2.imwrite("palette.png", img)
