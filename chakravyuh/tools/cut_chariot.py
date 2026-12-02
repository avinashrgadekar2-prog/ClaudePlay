import cv2, numpy as np
im = cv2.imread("/home/user/ClaudePlay/.reanimate/destroyer/ref/frames/0125.png"); H, W = im.shape[:2]
mask = np.full((H, W), cv2.GC_BGD, np.uint8)
mask[572:822, 0:522] = cv2.GC_PR_BGD
# probable foreground: generous outline of chariot + horses
D = lambda pts: np.array([(x / 2, y / 2 + 580) for x, y in pts], np.int32)
outline = D([(0, 220), (300, 210), (420, 260), (560, 250), (600, 175), (640, 175), (680, 100), (640, 40), (660, 0), (840, 0), (900, 20), (960, 240), (1030, 340), (1030, 400), (900, 420), (860, 470), (560, 470), (500, 420), (480, 470), (0, 470)])
fg = np.zeros((H, W), np.uint8); cv2.fillPoly(fg, [outline], 255); mask[fg > 0] = cv2.GC_PR_FGD
# definite foreground strokes: wheel, body, pole, parasol, horses' bodies
core = np.zeros((H, W), np.uint8)
cv2.circle(core, (325, 770), 40, 255, 6); cv2.circle(core, (325, 770), 10, 255, -1)
for a, b in [((290, 740), (480, 700)), ((440, 650), (455, 590)), ((330, 588), (410, 588)), ((10, 720), (230, 720)), ((40, 740), (200, 740)), ((240, 735), (300, 735)), ((360, 650), (370, 690))]:
  cv2.line(core, a, b, 255, 5)
mask[core > 0] = cv2.GC_FGD
# the sky between the horses' heads and the parasol pole is background (purple: blue > red > green)
b, g, r = [im[:, :, k].astype(int) for k in range(3)]
sky = (b > g + 18) & (r > g + 5) & (np.arange(H)[:, None] < 712)
sky[:, 470:] = False; sky[615:712, 335:395] = False          # keep the warrior and the rear of the chariot
mask[sky & (core == 0)] = cv2.GC_BGD
bgpoly = np.zeros((H, W), np.uint8); cv2.fillPoly(bgpoly, [np.array([(205, 576), (312, 576), (312, 600), (330, 612), (330, 650), (292, 664), (270, 690), (215, 690)], np.int32)], 255)
mask[(bgpoly > 0) & (core == 0)] = cv2.GC_BGD
bg = np.zeros((1, 65)); fgm = np.zeros((1, 65))
cv2.grabCut(im, mask, None, bg, fgm, 10, cv2.GC_INIT_WITH_MASK)
m = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3)))
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
keep = np.zeros_like(m)
for k in range(1, n):
  if st[k, cv2.CC_STAT_AREA] > 400: keep[lab == k] = 255
x, y, w, h = cv2.boundingRect(keep); print("bbox", x, y, w, h)
rgba = cv2.cvtColor(im, cv2.COLOR_BGR2BGRA); rgba[:, :, 3] = cv2.GaussianBlur(keep, (3, 3), 0)
cv2.imwrite("chariot.png", rgba[y:y + h, x:x + w])
open("chariot-meta.txt", "w").write(f"{x} {y} {w} {h}\n")
a = rgba[y:y + h, x:x + w]; al = a[:, :, 3:] / 255
cv2.imwrite("check.png", cv2.resize((a[:, :, :3] * al + np.array([60, 140, 60]) * (1 - al)).astype(np.uint8), None, fx=2, fy=2))
