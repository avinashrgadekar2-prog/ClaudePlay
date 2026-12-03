"""Kurukshetra at morning: a flat, endless plain of pale earth under a pale blue sky, the sun high on the right.
Two armies face each other as long lines of banners, parasols, elephants and chariots, tiny against the sky.
Light: warm sun from the upper right; blue-violet shadows to the left, hard diagonals.
World units ~ px at zoom 1 on a 1080x1920 frame."""
import math

import numpy as np

from kit.ink import (INK, FINE, P, Pen, blob, clipped, crspline, ellipse_pts, fine, halfplane, ink, outline, path_el,
                     shape, sparkle, ticks, dots, dash_row, scatter_in, RNG)
from kit import palette as C

BOX = (-400, -400, 1480, 2400)
HORIZON = 1180
SUN = (900, 240)


def sky():
    pen = Pen("kuru.sky")
    x0, y0, x1, y1 = BOX
    out = [path_el(np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), C.SKY)]
    out.append(path_el(np.array([(x0, 900), (x1, 860), (x1, 1400), (x0, 1400)]), C.LILAC, 0.6))
    sx, sy = SUN
    for r, op in ((300, 0.2), (210, 0.3), (150, 0.45)):
        out.append(path_el(ellipse_pts(sx, sy, r, r, n=40), C.GOLD_L, op))
    out.append(shape(ellipse_pts(sx, sy, 86, 86, n=30), C.GOLD_L, w=3.0, seed=pen.s(), breaks=3, col=C.GOLD_D))
    out.append(blob(ellipse_pts(sx + 18, sy - 20, 40, 36, n=20), C.GLINT, op=0.7, seed=pen.s()))
    # long thin cloud streaks (not the round puffs of other films)
    for (cx, cy, w) in ((160, 360, 520), (700, 560, 420), (-80, 700, 360), (1100, 760, 380), (400, 120, 300)):
        rng = RNG(int(cx * 3 + cy))
        poly = np.array([(cx - w / 2, cy + 10), (cx - w * 0.3, cy - 14 + rng.uniform(-4, 4)),
                         (cx + w * 0.1, cy - 22 + rng.uniform(-4, 4)), (cx + w * 0.4, cy - 10),
                         (cx + w / 2, cy + 8), (cx, cy + 16)], float)
        out.append(blob(poly, C.LILAC_L, seed=pen.s()))
        out.append(clipped(poly, [path_el(np.array([(cx - w, cy + 2), (cx + w, cy - 4), (cx + w, cy + 40),
                                                    (cx - w, cy + 40)]), C.LILAC)]))
        out.append(outline(poly, w=2.6, seed=pen.s(), breaks=3, col=C.VIOLET_L))
    # birds, far off (texture ticks)
    for (bx, by) in ((300, 520), (340, 500), (380, 530), (820, 640)):
        out.append(ink([(bx - 12, by - 4), (bx, by + 2), (bx + 12, by - 6)], w=2.4, seed=pen.s(), taper=(0.2, 0.2)))
    return "".join(out)


def _army_row(y, x0, x1, scale, col, col_d, pen, flags=True, rng_seed=1):
    """one rank of an army in silhouette: chariots, elephants with howdahs, parasols and banners on poles"""
    out = []
    rng = RNG(rng_seed)
    ground = np.array([(x0 - 40, y), (x1 + 40, y), (x1 + 40, y + 26 * scale), (x0 - 40, y + 26 * scale)], float)
    out.append(path_el(ground, col, 0.45))
    x = x0
    while x < x1:
        kind = rng.choice(["chariot", "elephant", "foot", "foot", "parasol"])
        s = scale * rng.uniform(0.85, 1.15)
        if kind == "elephant":
            body = np.array([(x - 40 * s, y), (x - 44 * s, y - 50 * s), (x - 20 * s, y - 70 * s), (x + 30 * s, y - 68 * s),
                             (x + 52 * s, y - 46 * s), (x + 60 * s, y - 10 * s), (x + 48 * s, y), (x + 30 * s, y - 20 * s),
                             (x - 20 * s, y - 20 * s)], float)
            out.append(blob(body, col, seed=pen.s()))
            out.append(path_el(np.array([(x - 20 * s, y - 70 * s), (x + 20 * s, y - 70 * s), (x + 16 * s, y - 100 * s),
                                         (x - 16 * s, y - 100 * s)]), C.RED_D))
            x += 110 * s
        elif kind == "chariot":
            out.append(path_el(ellipse_pts(x, y - 18 * s, 18 * s, 18 * s, n=10), col_d))
            out.append(path_el(np.array([(x - 30 * s, y - 20 * s), (x + 20 * s, y - 20 * s), (x + 14 * s, y - 56 * s),
                                         (x - 24 * s, y - 56 * s)]), col))
            for k in range(2):
                hx = x + (44 + k * 14) * s
                out.append(path_el(np.array([(hx - 10 * s, y), (hx - 12 * s, y - 34 * s), (hx + 16 * s, y - 44 * s),
                                             (hx + 18 * s, y - 30 * s), (hx + 8 * s, y)]), C.LILAC_L if k else col))
            x += 100 * s
        elif kind == "parasol":
            out.append(ink([(x, y), (x, y - 90 * s)], w=3 * s, col=col_d, seed=pen.s(), press=0.1))
            out.append(path_el(np.array([(x - 30 * s, y - 84 * s), (x, y - 106 * s), (x + 30 * s, y - 84 * s)]),
                               C.GOLD if rng.uniform() > 0.5 else C.LILAC_L))
            x += 50 * s
        else:
            for k in range(3):
                fx_ = x + k * 14 * s
                out.append(path_el(np.array([(fx_ - 6 * s, y), (fx_ - 6 * s, y - 34 * s), (fx_ + 6 * s, y - 34 * s),
                                             (fx_ + 6 * s, y)]), col))
                out.append(path_el(ellipse_pts(fx_, y - 40 * s, 6 * s, 7 * s, n=6), col))
                out.append(ink([(fx_ + 8 * s, y - 10 * s), (fx_ + 10 * s, y - 70 * s)], w=2 * s, col=col_d,
                               seed=pen.s(), press=0.1))
            x += 50 * s
        if flags and rng.uniform() > 0.45:
            px_ = x - 20 * s
            top = y - 150 * s * rng.uniform(0.8, 1.2)
            out.append(ink([(px_, y - 20 * s), (px_, top)], w=3 * s, col=col_d, seed=pen.s(), press=0.1))
            fc = rng.choice([C.RED, C.GOLD, C.TEAL, C.LILAC_L])
            out.append(path_el(np.array([(px_, top), (px_ + 44 * s, top + 10 * s), (px_, top + 22 * s)]), fc))
    return "".join(out)


def armies():
    """the far ranks at the horizon: both armies drawn up across the plain"""
    pen = Pen("kuru.armies")
    out = []
    out.append(_army_row(HORIZON - 30, BOX[0], BOX[2], 0.45, C.VIOLET_L, C.LILAC, pen, rng_seed=3))
    out.append(_army_row(HORIZON - 6, BOX[0] + 30, BOX[2], 0.6, C.VIOLET_L, C.VIOLET_L, pen, rng_seed=7))
    out.append(path_el(np.array([(BOX[0], HORIZON - 40), (BOX[2], HORIZON - 52), (BOX[2], HORIZON + 10),
                                 (BOX[0], HORIZON + 10)]), C.LILAC_L, 0.35))
    return "".join(out)


def plain():
    pen = Pen("kuru.plain")
    x0, y0, x1, y1 = BOX
    out = []
    g = np.array([(x0, HORIZON), (x1, HORIZON - 10), (x1, y1), (x0, y1)], float)
    out.append(path_el(g, C.SKIN_L))
    # bands of earth: paler toward the horizon, warmer near; hard-edged diagonal shade from the right sun
    out.append(clipped(g, [path_el(np.array([(x0, HORIZON + 260), (x1, HORIZON + 200), (x1, y1), (x0, y1)]), C.SKIN, 0.55),
                           path_el(halfplane(-20, (x0, HORIZON + 620)), C.SKIN_D, 0.25)]))
    # nearer ranks, larger, with dust between
    out.append(_army_row(HORIZON + 90, x0 - 20, x1, 0.9, C.VIOLET, C.VIOLET_D, pen, rng_seed=11))
    # ruts and texture ticks on the ground
    rng = RNG(5)
    pts = [(rng.uniform(x0, x1), rng.uniform(HORIZON + 160, y1)) for _ in range(120)]
    out.append(ticks(pts, length=8, angle=170, seed=pen.s(), w=2.0))
    out.append(dots([(rng.uniform(x0, x1), rng.uniform(HORIZON + 60, y1)) for _ in range(160)], r=2.2, col=C.SKIN_D,
                    op=0.7, seed=pen.s()))
    for k in range(5):
        y = HORIZON + 300 + k * 220
        out.append(fine([(x0, y), (x0 + 400, y - 30), (x1, y - 60 - k * 10)], w=2.0, seed=pen.s(), op=0.5))
    return "".join(out)


def foreground():
    """grass tufts and stones close to camera"""
    pen = Pen("kuru.fg")
    out = []
    rng = RNG(9)
    for k in range(9):
        x = -300 + k * 200 + rng.uniform(-40, 40)
        y = 2200 + rng.uniform(-60, 120)
        for j in range(5):
            a = math.radians(-90 + (j - 2) * 16)
            L = rng.uniform(50, 90)
            out.append(ink([(x + j * 6, y), (x + j * 6 + math.cos(a) * L, y + math.sin(a) * L)], w=6,
                           col=C.TEAL_D if j % 2 else C.TEAL, seed=pen.s(), taper=(0.1, 0.9)))
        st = ellipse_pts(x + 60, y + 20, 40, 22, n=10)
        out.append(shape(st, C.LILAC, w=3, seed=pen.s(), breaks=2))
        out.append(clipped(st, [path_el(halfplane(75, (x + 70, y)), C.VIOLET_L)]))
    return "".join(out)


LAYERS = [("sky", sky, 0.12), ("armies", armies, 0.35), ("plain", plain, 0.6), ("foreground", foreground, 1.0)]


def pennant(phase=0.0, length=60, col=None):
    """a small fluttering pennant (pole at x=0, top at y=0)"""
    pen = Pen("kuru.pennant")
    top, bot = [], []
    for k in range(7):
        u = k / 6
        x = u * length
        wv = math.sin(phase * 2 * math.pi + u * 5) * 6 * u
        top.append((x, wv - (1 - u) * 10))
        bot.append((x, wv + (1 - u) * 10 + 4))
    poly = np.array(top + bot[::-1], float)
    return shape(poly, col or C.RED, w=2.2, seed=pen.s(), breaks=1)


PENNANT_BOX = (-20, -40, 120, 40)
