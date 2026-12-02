import cv2, numpy as np, sys, json
R = "/home/user/ClaudePlay/.reanimate/destroyer/ref/frames/%04d.png"
OUTER = [(205,40),(250,40),(265,80),(270,140),(300,180),(330,230),(380,240),(405,255),(415,300),(410,330),(380,325),(350,300),(320,290),(330,330),(350,380),(320,395),(290,390),(285,450),(275,520),(275,600),(260,610),(225,605),(210,560),(205,480),(195,420),(190,380),(175,370),(150,375),(130,330),(125,280),(110,295),(45,300),(40,240),(60,220),(120,215),(140,180),(160,150),(170,110),(180,70)]
CORE = [(190,180),(260,180),(270,300),(260,440),(230,440),(205,300)]
def cut(i, dx=0, dy=0, out=None):
  im = cv2.imread(R % i); H, W = im.shape[:2]
  P = lambda pts: np.array([(x + 20 + dx, y + 60 + dy) for x, y in pts], np.int32)
  poly = np.zeros((H, W), np.uint8); cv2.fillPoly(poly, [P(OUTER)], 255)
  mask = np.full((H, W), cv2.GC_BGD, np.uint8)
  mask[cv2.dilate(poly, np.ones((9, 9))) > 0] = cv2.GC_PR_BGD
  mask[poly > 0] = cv2.GC_PR_FGD
  core = np.zeros((H, W), np.uint8); cv2.fillPoly(core, [P(CORE)], 255)
  o = lambda x, y: (x + 20 + dx, y + 60 + dy)
  cv2.circle(core, o(215, 125), 22, 255, -1)                       # face + crown base
  cv2.line(core, o(212, 60), o(214, 100), 255, 8)                   # crown
  for a, b in [((185, 200), (80, 245)), ((255, 195), (272, 236)), ((272, 238), (378, 250)), ((232, 430), (238, 585)), ((180, 170), (160, 330))]:
    cv2.line(core, o(*a), o(*b), 255, 5)                            # arms, legs, hanging scarf
  mask[core > 0] = cv2.GC_FGD
  gap = np.zeros((H, W), np.uint8)
  cv2.fillPoly(gap, [P([(280, 200), (322, 212), (318, 226), (286, 229), (280, 220)])], 255)   # sky between right arm and scarf
  mask[(gap > 0) & (core == 0)] = cv2.GC_BGD
  bg = np.zeros((1, 65)); fg = np.zeros((1, 65))
  cv2.grabCut(im, mask, None, bg, fg, 10, cv2.GC_INIT_WITH_MASK)
  m = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
  m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3)))
  n, lab, st, _ = cv2.connectedComponentsWithStats(m)
  if n > 1: m = np.where(lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)
  x, y, w, h = cv2.boundingRect(m)
  rgba = cv2.cvtColor(im, cv2.COLOR_BGR2BGRA); rgba[:, :, 3] = cv2.GaussianBlur(m, (3, 3), 0)
  cv2.imwrite(out or f"krishna-{i:04d}.png", rgba[y:y + h, x:x + w]); return x, y, w, h
REF = None
def offset(i):
  """where Krishna is in frame i relative to frame 54 (template match on head + torso)"""
  global REF
  if REF is None: REF = cv2.imread(R % 54)[150:420, 190:300]
  im = cv2.imread(R % i)[110:470, 150:350]
  r = cv2.matchTemplate(im, REF, cv2.TM_CCOEFF_NORMED); _, v, _, (x, y) = cv2.minMaxLoc(r)
  return x - 40, y - 40, v
def preview(files, out):
  tiles = []
  for f in files:
    a = cv2.imread(f, cv2.IMREAD_UNCHANGED); h, w = a.shape[:2]; bg = np.zeros((560, 400, 3), np.uint8); bg[:] = (90, 40, 70)
    al = a[:, :, 3:] / 255; c = (a[:, :, :3] * al + 90 * (1 - al)).astype(np.uint8)
    bg[:min(560, h), :min(400, w)] = c[:560, :400]; tiles.append(bg)
  cv2.imwrite(out, np.hstack(tiles))
if __name__ == "__main__":
  print(cut(54)); preview(["krishna-0054.png"], "check.png")
