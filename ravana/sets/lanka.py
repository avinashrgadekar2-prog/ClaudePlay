"""The battlefield before golden Lanka, day. World units ~ px at zoom 1 on a 1080x1920 frame.
Light: warm sun high on the right; blue-violet shadows fall to the left, split by hard diagonals."""
import math

import numpy as np

from kit.ink import (INK, FINE, P, Pen, blob, clipped, crspline, ellipse_pts, fine, halfplane, ink, outline, path_el,
                     shape, sparkle, ticks, dots, dash_row, scatter_in, cracks, RNG)
from kit import palette as C

BOX = (-320, -320, 1400, 2240)
HORIZON = 1040
SUN = (860, 300)


def sky():
    pen = Pen("lanka.sky")
    x0, y0, x1, y1 = BOX
    out = [path_el(np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), C.SKY)]
    out.append(path_el(np.array([(x0, 760), (x1, 700), (x1, 1300), (x0, 1300)]), C.LILAC, 0.75))
    # sun: disc, halo rings, soft rays
    sx, sy = SUN
    for k, (r, op) in enumerate(((330, 0.18), (240, 0.26), (170, 0.4))):
        out.append(path_el(ellipse_pts(sx, sy, r, r, n=40), C.GOLD_L, op))
    for i in range(14):
        a = i * 2 * math.pi / 14 + 0.1
        a2 = a + 0.07
        out.append(path_el(np.array([(sx + math.cos(a) * 120, sy + math.sin(a) * 120),
                                     (sx + math.cos(a) * 900, sy + math.sin(a) * 900),
                                     (sx + math.cos(a2) * 900, sy + math.sin(a2) * 900)]), C.GOLD_L, 0.16))
    out.append(shape(ellipse_pts(sx, sy, 96, 96, n=30), C.GOLD_L, w=3.0, seed=pen.s(), breaks=3, col=C.GOLD_D))
    out.append(blob(ellipse_pts(sx + 20, sy - 22, 46, 40, n=20), C.GLINT, op=0.7, seed=pen.s()))
    # flat clouds: lit tops, blue-violet bellies, broken ink edges
    for (cx, cy, w, h) in ((180, 420, 300, 70), (620, 620, 240, 56), (1060, 820, 280, 60), (-120, 760, 200, 46),
                           (420, 180, 220, 50)):
        lobes = []
        rng = RNG(int(cx * 7 + cy))
        for k in range(5):
            lx = cx - w / 2 + k * w / 4 + rng.uniform(-14, 14)
            lobes.append((lx, cy - h * (0.5 + 0.5 * math.sin(math.pi * k / 4)) + rng.uniform(-6, 6)))
        poly = np.array([(cx - w / 2 - 30, cy + h * 0.4)] + lobes + [(cx + w / 2 + 30, cy + h * 0.4)], float)
        out.append(blob(poly, C.LILAC_L, seed=pen.s()))
        out.append(clipped(poly, [path_el(np.array([(cx - w, cy + 4), (cx + w, cy - 8), (cx + w, cy + h), (cx - w, cy + h)]),
                                          C.LILAC)]))
        out.append(outline(poly, w=3.0, seed=pen.s(), breaks=3, col=C.INDIGO_L))
    return "".join(out)


def _tower(x, base, w, h, tiers, pen, dome=False):
    """stepped gold gopuram: straight-sided tiers stepping in, arched windows, a barrel roof with pot finials
    (or an onion dome). Shade on the left: light from the right."""
    out = []
    y = base
    th = h / (tiers + 0.6)
    for k in range(tiers):
        tw = w * (1 - 0.13 * k)
        poly = np.array([(x - tw / 2, y), (x + tw / 2, y), (x + tw / 2, y - th), (x - tw / 2, y - th)], float)
        out.append(blob(poly, C.GOLD, seed=pen.s(), smooth=False, jit=0.3))
        inner = [path_el(np.array([(x - tw / 2, y), (x - tw * 0.18, y), (x - tw * 0.18, y - th), (x - tw / 2, y - th)]),
                         C.GOLD_D),
                 path_el(np.array([(x + tw * 0.22, y), (x + tw * 0.34, y), (x + tw * 0.34, y - th), (x + tw * 0.22, y - th)]),
                         C.GOLD_L)]
        n_win = max(1, int(tw / 34))
        for j in range(n_win):
            wx = x - tw / 2 + tw * (j + 0.5) / n_win
            arch = np.array([(wx - 5, y - th * 0.15), (wx + 5, y - th * 0.15), (wx + 5, y - th * 0.55), (wx, y - th * 0.72),
                             (wx - 5, y - th * 0.55)])
            inner.append(path_el(arch, C.INDIGO_D))
        out.append(clipped(poly, inner))
        out.append(outline(poly, w=2.6, seed=pen.s(), breaks=2, spline=False))
        # cornice ledge
        out.append(ink([(x - tw / 2 - 6, y - th), (x + tw / 2 + 6, y - th)], w=6, col=C.GOLD_L, seed=pen.s(), press=0.1))
        out.append(ink([(x - tw / 2 - 6, y - th + 3), (x + tw / 2 + 6, y - th + 3)], w=2.2, seed=pen.s()))
        y -= th
    tw = w * (1 - 0.13 * tiers)
    if dome:
        d = ellipse_pts(x, y, tw * 0.5, tw * 0.55, n=18, a0=math.pi, sweep=math.pi)
        d = np.vstack([d, [(x, y - tw * 0.95)]])
        out.append(shape(d, C.GOLD_L, w=2.6, seed=pen.s(), breaks=2))
        out.append(clipped(d, [path_el(halfplane(80, (x - 4, y - tw)), C.GOLD)]))
        top = y - tw * 0.95
    else:
        roof = np.array([(x - tw / 2, y), (x + tw / 2, y), (x + tw * 0.42, y - th * 0.7), (x - tw * 0.42, y - th * 0.7)], float)
        out.append(shape(roof, C.GOLD_L, w=2.6, seed=pen.s(), breaks=2, smooth=False))
        for j in (-1, 0, 1):
            px_ = x + j * tw * 0.28
            pot = ellipse_pts(px_, y - th * 0.7 - 6, 6, 7, n=8)
            out.append(shape(pot, C.GOLD, w=2, seed=pen.s(), breaks=1))
            out.append(ink([(px_, y - th * 0.7 - 12), (px_, y - th * 0.7 - 22)], w=2.6, seed=pen.s()))
        top = y - th * 0.7 - 22
    return "".join(out), top


def lanka():
    """golden city on its hill, the sea on the left, at the horizon"""
    pen = Pen("lanka.city")
    out = []
    # sea
    sea = np.array([(-320, HORIZON - 40), (500, HORIZON - 40), (500, HORIZON + 40), (-320, HORIZON + 40)], float)
    out.append(path_el(sea, C.TEAL))
    for k in range(9):
        y = HORIZON - 30 + k * 8
        out.append(dash_row(np.array([(-300 + k * 13, y), (480, y)]), spacing=34, length=14, ang=0, col=C.TEAL_L, op=0.8))
    # the hill
    hill = np.array([(260, HORIZON + 30), (380, 940), (520, 860), (700, 820), (880, 850), (1060, 900), (1260, 960),
                     (1400, 1000), (1400, HORIZON + 30)], float)
    out.append(blob(hill, C.INDIGO_L, seed=pen.s()))
    out.append(clipped(hill, [path_el(halfplane(100, (700, 820)), C.INDIGO)]))
    out.append(outline(hill, w=3.2, seed=pen.s(), breaks=3, col=C.INDIGO_D))
    # wall with crenellations along the hill
    wall_top = 880
    wall = np.array([(420, 960), (1340, 960), (1340, wall_top + 40), (420, wall_top + 40)], float)
    out.append(blob(wall, C.GOLD, seed=pen.s(), smooth=False, jit=0.3))
    out.append(clipped(wall, [path_el(np.array([(420, wall_top + 40), (700, wall_top + 40), (620, 960), (420, 960)]), C.GOLD_D)]))
    for xx in range(430, 1340, 28):
        out.append(path_el(np.array([(xx, wall_top + 42), (xx + 16, wall_top + 42), (xx + 16, wall_top + 28), (xx, wall_top + 28)]),
                           C.GOLD_D if xx < 700 else C.GOLD))
    out.append(outline(wall, w=2.6, seed=pen.s(), breaks=3, spline=False))
    # towers
    for (x, h, w, tiers, dome) in ((520, 220, 110, 4, False), (640, 300, 130, 5, False), (760, 380, 150, 6, False),
                                   (880, 260, 110, 4, True), (990, 330, 140, 5, False), (1110, 210, 100, 3, True),
                                   (1220, 250, 110, 4, False)):
        svg, top = _tower(x, wall_top + 30, w, h, tiers, pen, dome)
        out.append(svg)
        out.append(sparkle(x + w * 0.2, wall_top + 30 - h * 0.6, r=10, seed=pen.s()))
    return "".join(out)


TOWER_FLAGS = [(640, 640), (760, 560), (990, 620), (1220, 690)]   # flag poles (top points) for animated flags


def plain():
    """the battlefield floor from the horizon down; hard diagonal shadows"""
    pen = Pen("lanka.plain")
    x0, y0, x1, y1 = BOX
    out = []
    g = np.array([(x0, HORIZON + 20), (x1, HORIZON + 20), (x1, y1), (x0, y1)], float)
    out.append(path_el(g, C.GOLD_L))
    bands = [path_el(np.array([(x0, 1300), (600, 1180), (x1, 1150), (x1, 1240), (700, 1290), (x0, 1420)]), C.INDIGO_L, 0.85),
             path_el(np.array([(x0, 1640), (900, 1500), (x1, 1480), (x1, 1560), (1000, 1600), (x0, 1820)]), C.INDIGO_L, 0.85),
             path_el(np.array([(x0, 2000), (x1, 1860), (x1, y1), (x0, y1)]), C.INDIGO_L, 0.9),
             path_el(np.array([(x0, HORIZON + 20), (x1, HORIZON + 20), (x1, HORIZON + 60), (x0, HORIZON + 80)]), C.GOLD, 0.9)]
    out.extend(bands)
    # distant armies: rows of spear ticks and banners on the horizon line
    rng = RNG(5)
    for row, (yy, n, L) in enumerate(((HORIZON + 50, 80, 22), (HORIZON + 90, 60, 30))):
        pts = [(rng.uniform(-300, 1380), yy + rng.uniform(-6, 6)) for _ in range(n)]
        out.append(ticks(pts, length=L, angle=-80, seed=pen.s(), w=2.0, fine_ink=False, jitter_ang=10))
        out.append(dots(pts, r=4 + row, col=C.INDIGO, op=0.9, seed=pen.s()))
    # cracked earth and dust ticks
    for (sx, sy) in ((120, 1360), (820, 1420), (300, 1760), (980, 1900), (560, 2080)):
        out.append(cracks((sx, sy), length=70, branches=2, seed=pen.s(), ang=rng.uniform(-30, 30)))
    for k in range(10):
        p = (rng.uniform(-200, 1300), rng.uniform(1150, 2200))
        out.append(dash_row(np.array([p, (p[0] + 90, p[1] - 6)]), spacing=12, length=6, ang=70, col=FINE))
    return "".join(out)


def debris():
    """mid-ground: a broken wheel half sunk, spent arrows stuck in the earth, a dropped shield"""
    pen = Pen("lanka.debris")
    out = []
    # broken wheel
    cx, cy, r = 180, 1560, 120
    rim = ellipse_pts(cx, cy, r, r * 0.92, n=30, a0=math.pi * 0.95, sweep=math.pi * 1.1)
    out.append(ink(rim, w=18, col=C.GOLD_D, seed=pen.s(), taper=(0.05, 0.05), press=0.1))
    out.append(ink(rim, w=3, seed=pen.s()))
    for k in range(5):
        a = math.pi + k * math.pi / 5 + 0.2
        out.append(ink([(cx, cy), (cx + math.cos(a) * r, cy + math.sin(a) * r * 0.92)], w=9, col=C.GOLD_D, seed=pen.s(),
                       taper=(0.1, 0.1)))
    out.append(shape(ellipse_pts(cx, cy, 24, 22, n=12), C.GOLD, w=3, seed=pen.s(), breaks=1))
    out.append(path_el(np.array([(cx - r - 30, cy + 6), (cx + r + 30, cy + 2), (cx + r + 40, cy + 30), (cx - r - 40, cy + 34)]),
                       C.GOLD_L))
    # stuck arrows
    for k, (x, y, a) in enumerate(((560, 1460, -64), (610, 1476, -78), (900, 1640, -110), (930, 1650, -96), (380, 1820, -70),
                                   (760, 1880, -118), (1010, 1420, -84))):
        L = 120
        ar = math.radians(a)
        tip = np.array([x, y])
        tail = tip + np.array([math.cos(ar), math.sin(ar)]) * L
        out.append(ink([tip, tail], w=5, seed=pen.s(), taper=(0.05, 0.05)))
        f = tail + np.array([math.cos(ar), math.sin(ar)]) * 4
        nrm = np.array([-math.sin(ar), math.cos(ar)])
        fl = np.array([tail - np.array([math.cos(ar), math.sin(ar)]) * 28, f + nrm * 12, f - nrm * 12])
        out.append(shape(fl, C.RED, w=2.2, seed=pen.s(), breaks=1, smooth=False))
        out.append(path_el(ellipse_pts(x, y + 3, 14, 4, n=8), C.INDIGO_L, 0.9))
    # dropped round shield
    sh = ellipse_pts(840, 1790, 90, 40, n=24, rot=-0.08)
    out.append(shape(sh, C.RED, w=3.6, seed=pen.s(), breaks=2))
    out.append(clipped(sh, [path_el(halfplane(80, (830, 1740)), C.RED_D)]))
    out.append(shape(ellipse_pts(840, 1786, 22, 12, n=12), C.GOLD, w=2.6, seed=pen.s(), breaks=1))
    out.append(sparkle(860, 1780, r=12, seed=pen.s()))
    return "".join(out)


def foreground():
    """big rocks at the very front edges (pushed out of focus by the camera)"""
    pen = Pen("lanka.fg")
    out = []
    for (pts, dark) in (([(-320, 2240), (-320, 1980), (-200, 1900), (-40, 1940), (60, 2060), (80, 2240)], False),
                        ([(980, 2240), (1040, 2040), (1180, 1980), (1400, 2000), (1400, 2240)], True)):
        p = np.array(pts, float)
        out.append(blob(p, C.INDIGO if dark else C.INDIGO_L, seed=pen.s()))
        out.append(clipped(p, [path_el(halfplane(-70, (p[:, 0].mean(), p[:, 1].min())), C.INDIGO_D if dark else C.INDIGO)]))
        out.append(outline(p, w=4.4, seed=pen.s(), breaks=3))
        out.append(ticks(scatter_in(p, 8, seed=pen.s()), length=8, angle=30, seed=pen.s()))
    return "".join(out)


LAYERS = [("sky", sky, 0.12), ("lanka", lanka, 0.3), ("plain", plain, 0.6), ("debris", debris, 0.85),
          ("fg", foreground, 1.3)]


# ------------------------------------------------------------------ background life
def vulture(seed=0, flap=0.0):
    """small circling vulture silhouette; flap -1..1"""
    pen = Pen(f"lanka.vulture.{seed}")
    out = []
    lift = flap * 26
    body = np.array([(-26, 0), (0, -8), (30, -2), (46, 4), (30, 8), (0, 10)], float)
    for sgn in (-1, 1):
        wing = np.array([(-8, 0), (10, 0), (-10 + sgn * 0, -6 - lift), (-50, -30 - lift * 1.4), (-90, -18 - lift * 1.6),
                         (-60, 4), (-30, 6)], float)
        wing[:, 0] *= -sgn * 0 + 1
        if sgn > 0:
            wing[:, 0] = -wing[:, 0]
        out.append(blob(wing, C.INDIGO_D, seed=pen.s()))
        out.append(ticks([wing[4], wing[3]], length=10, angle=200 if sgn < 0 else -20, seed=pen.s(), fine_ink=False, w=2))
    out.append(blob(body, C.INDIGO_D, seed=pen.s()))
    out.append(blob(ellipse_pts(42, 0, 7, 6, n=8), C.LILAC, seed=pen.s()))
    return "".join(out)


VULTURE_BOX = (-110, -80, 110, 40)


def flag(phase=0.0, length=90):
    """crimson pennant on a pole top at (0, 0), streaming to the right; phase animates the ripple"""
    pen = Pen("lanka.flag")
    pts_top, pts_bot = [], []
    for i in range(9):
        u = i / 8
        x = u * length
        w = 26 * (1 - u * 0.8)
        wy = math.sin(u * 5 - phase * 6.28) * 8 * u
        pts_top.append((x, -w / 2 + wy))
        pts_bot.append((x, w / 2 + wy))
    poly = np.array(pts_top + pts_bot[::-1], float)
    out = [ink([(0, -20), (0, 110)], w=4, seed=pen.s())]
    out.append(shape(poly, C.RED, w=2.4, seed=pen.s(), breaks=2))
    return "".join(out)


FLAG_BOX = (-20, -50, 120, 120)
