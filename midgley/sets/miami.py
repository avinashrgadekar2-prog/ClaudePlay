"""SET 2: Miami hotel terrace, 1923, day. Midgley sent away to recover from lead poisoning.
Pale blue sky, warm sunlit stone, blue-violet shadows, cobalt sea, palms, gulls.
Layers: sky (.3), sea (.45), palms (.7), terrace (.9), chair (1.0)."""
import math

import numpy as np

from kit.ink import (INK, FINE, K, P, Pen, blob, clipped, cracks, dash_row, dots, ellipse_pts, fine, halfplane, ink,
                     outline, path_el, shape, sparkle, ticks, RNG)
from kit import palette as C

BOX = (-260, -260, 1340, 2180)
HORIZON = 900


def sky():
    pen = Pen("miami.sky")
    x0, y0, x1, y1 = BOX
    out = [path_el(np.array([(x0, y0), (x1, y0), (x1, HORIZON + 20), (x0, HORIZON + 20)]), C.SKY)]
    # sun with a soft halo
    for r, op in ((240, 0.12), (170, 0.18), (120, 0.3)):
        out.append(path_el(ellipse_pts(860, 150, r, r, n=24), C.GOLD_L, op))
    out.append(shape(ellipse_pts(860, 150, 80, 80, n=18), C.GOLD_L, w=3.2, seed=pen.s()))
    for (cx, cy, s) in ((150, 300, 1.0), (620, 520, 0.8), (-60, 640, 0.7)):
        cl = np.array([(cx - 170 * s, cy + 30 * s), (cx - 120 * s, cy - 30 * s), (cx - 40 * s, cy - 60 * s), (cx + 40 * s, cy - 40 * s),
                       (cx + 120 * s, cy - 50 * s), (cx + 180 * s, cy + 10 * s), (cx + 150 * s, cy + 40 * s)], float)
        out.append(blob(cl, C.LILAC_L, seed=pen.s()))
        out.append(clipped(cl, [path_el(np.array([(cx - 300, cy + 12 * s), (cx + 300, cy + 12 * s), (cx + 300, cy + 200),
                                                  (cx - 300, cy + 200)]), C.LILAC, 1.0)]))
        out.append(outline(cl, w=3.2, seed=pen.s(), breaks=2))
    return "".join(out)


def sea():
    pen = Pen("miami.sea")
    x0, y0, x1, y1 = BOX
    s = np.array([(x0, HORIZON), (x1, HORIZON), (x1, 1620), (x0, 1620)], float)
    out = [path_el(s, C.COBALT)]
    bands = [path_el(np.array([(x0, HORIZON), (x1, HORIZON), (x1, HORIZON + 60), (x0, HORIZON + 60)]), C.COBALT_L)]
    for k in range(8):
        y = HORIZON + 80 + k * 50
        bands.append(dash_row([(x0, y), (540, y + 6), (x1, y)], spacing=26 + k * 6, length=12 + k * 3, w=2.4, ang=0,
                              col=C.COBALT_L, op=0.9, seed=pen.s()))
    out.append(clipped(s, bands))
    out.append(ink([(x0, HORIZON), (x1, HORIZON + 2)], w=3.0, seed=pen.s(), taper=(0.01, 0.01)))
    # sun path glints on the water
    for k in range(6):
        out.append(sparkle(820 + (k % 3) * 40 - 40, HORIZON + 30 + k * 30, r=10 + k * 2, seed=pen.s()))
    # distant sailboat
    out.append(shape(np.array([(120, HORIZON - 4), (200, HORIZON - 4), (190, HORIZON + 14), (130, HORIZON + 14)]), C.GOLD_D,
                     w=2.6, seed=pen.s(), smooth=False))
    out.append(shape(np.array([(160, HORIZON - 8), (160, HORIZON - 100), (210, HORIZON - 10)]), C.LILAC_L, w=2.6,
                     seed=pen.s(), smooth=False))
    return "".join(out)


def _palm(bx, by, tx, ty, seed):
    pen = Pen(f"miami.palm.{seed}")
    out = []
    trunk_c = [(bx, by), ((bx + tx) / 2 + 60, (by + ty) / 2), (tx, ty)]
    from kit.ink import crspline, normals, arclen
    c = crspline(np.array(trunk_c, float), step=4)
    s, L = arclen(c)
    n = normals(c)
    w = 44 - 20 * s
    poly = np.vstack([c + n * (w / 2)[:, None], (c - n * (w / 2)[:, None])[::-1]])
    out.append(blob(poly, C.GOLD_D, seed=pen.s()))
    out.append(clipped(poly, [path_el(np.vstack([c, (c - n * (w / 2 + 4)[:, None])[::-1]]), "#7d521c")]))
    for k in range(4, len(c) - 4, 7):
        p, nn = c[k], n[k]
        out.append(ink([p + nn * w[k] * 0.5, p - nn * w[k] * 0.1 + [0, 4], p - nn * w[k] * 0.5], w=2.4, seed=pen.s(),
                       taper=(0.2, 0.2)))
    out.append(outline(poly, w=3.8, seed=pen.s(), breaks=2))
    return "".join(out)


def frond(length=260, droop=0.5, seed=0):
    """one palm frond: pivot (0,0), grows to +x. Cobalt leaflets, separate part so it can sway."""
    pen = Pen(f"miami.frond.{seed}")
    out = []
    spine = [(0, 0), (length * 0.4, -length * 0.12), (length * 0.75, length * 0.05 * droop * 4), (length, length * 0.45 * droop)]
    from kit.ink import crspline, normals, arclen
    c = crspline(np.array(spine, float), step=4)
    s, L = arclen(c)
    n = normals(c)
    rng = RNG(seed)
    for k in range(3, len(c) - 1, 3):
        p = c[k]
        ll = 70 * math.sin(math.pi * (0.15 + 0.85 * s[k])) + 12
        for side in (-1, 1):
            d = n[k] * side
            tip = p + d * ll + (c[min(len(c) - 1, k + 4)] - p) * 1.2
            leaf = np.array([p, p + d * ll * 0.5 + [0, -4], tip, p + d * ll * 0.45 + [0, 6]], float)
            out.append(path_el(leaf, C.COBALT_D if side > 0 else C.COBALT))
            out.append(ink([p, p + d * ll * 0.5, tip], w=2.0, seed=int(rng.integers(1e9)), taper=(0.1, 0.8)))
    out.append(ink(c[::3], w=4.0, seed=pen.s(), taper=(0.05, 0.6)))
    return "".join(out)


FROND_BOX = (-20, -140, 320, 260)
PALM_TOPS = [(300, 340), (1120, 260)]


def palms():
    return _palm(120, 1500, 300, 340, 1) + _palm(1000, 1500, 1120, 260, 2)


def terrace():
    pen = Pen("miami.terrace")
    x0, y0, x1, y1 = BOX
    out = []
    # balustrade: lilac stone, blue-violet shade, broken course lines and cracks
    rail = np.array([(x0, 1180), (x1, 1180), (x1, 1240), (x0, 1240)], float)
    out.append(shape(rail, C.LILAC, w=4.0, seed=pen.s(), smooth=False))
    out.append(path_el(np.array([(x0, 1222), (x1, 1222), (x1, 1240), (x0, 1240)]), C.LILAC_D))
    for x in range(-240, 1340, 90):
        bal = np.array([(x, 1240), (x + 46, 1240), (x + 40, 1280), (x + 52, 1340), (x + 36, 1420), (x + 46, 1440),
                        (x, 1440), (x + 10, 1420), (x - 6, 1340), (x + 6, 1280)], float)
        out.append(blob(bal, C.LILAC, seed=pen.s()))
        out.append(clipped(bal, [path_el(halfplane(-80, (x + 26, 1200)), C.LILAC_D)]))
        out.append(outline(bal, w=3.2, seed=pen.s(), breaks=2))
    base = np.array([(x0, 1440), (x1, 1440), (x1, 1520), (x0, 1520)], float)
    out.append(shape(base, C.LILAC, w=4.0, seed=pen.s(), smooth=False))
    rng = RNG(pen.s())
    for y in (1460, 1490):
        x = x0
        while x < x1:
            L = rng.uniform(80, 160)
            out.append(fine([(x, y + rng.uniform(-2, 2)), (x + L, y + rng.uniform(-2, 2))], w=2.0, seed=int(rng.integers(1e9))))
            out.append(fine([(x + L + 10, y - 14), (x + L + 12, y + 14)], w=1.8, seed=int(rng.integers(1e9))))
            x += L + rng.uniform(16, 40)
    out.append(cracks((300, 1450), length=60, seed=pen.s(), ang=80))
    out.append(cracks((900, 1190), length=50, seed=pen.s(), ang=100))
    # sunlit tiled floor: warm, with long blue-violet shadows
    fl = np.array([(x0, 1520), (x1, 1520), (x1, y1), (x0, y1)], float)
    out.append(path_el(fl, C.GOLD_L))
    tiles = []
    for k in range(-10, 16):
        tiles.append(fine([(540 + k * 90, 1520), (540 + k * 260, y1)], w=2.0, seed=pen.s()))
    for j, y in enumerate((1580, 1670, 1790, 1950, 2150)):
        tiles.append(fine([(x0, y), (x1, y + 2)], w=2.2, seed=pen.s()))
    tiles.append(path_el(np.array([(x0, 1520), (420, 1520), (120, y1), (x0, y1)]), C.LILAC_D))
    tiles.append(path_el(np.array([(760, 1520), (x1, 1520), (x1, 1640), (900, 1700)]), C.LILAC_D))
    out.append(clipped(fl, tiles))
    return "".join(out)


def chair():
    """striped deckchair (Midgley sits in it); local frame coords"""
    pen = Pen("miami.chair")
    out = []
    # wooden frame
    for pts in ([(250, 1300), (420, 1820)], [(830, 1300), (700, 1820)], [(300, 1600), (880, 1600)],
                [(160, 1860), (420, 1500)], [(940, 1860), (700, 1500)]):
        a, b = np.array(pts, float)
        d = b - a
        d /= np.linalg.norm(d)
        nn = np.array([-d[1], d[0]]) * 12
        bar = np.array([a + nn, b + nn, b - nn, a - nn])
        out.append(shape(bar, C.GOLD_D, w=3.4, seed=pen.s(), smooth=False))
        out.append(ticks([a + (b - a) * t for t in (0.2, 0.4, 0.6, 0.8)], length=10, angle=math.degrees(math.atan2(d[1], d[0])),
                         seed=pen.s(), jitter_ang=4))
    # canvas sling: red and pale stripes
    sling = np.array([(270, 1260), (820, 1260), (800, 1560), (700, 1720), (400, 1720), (300, 1560)], float)
    out.append(blob(sling, C.LILAC_L, seed=pen.s()))
    stripes = [path_el(np.array([(x, 1200), (x + 60, 1200), (x + 60, 1800), (x, 1800)]), C.RED) for x in range(240, 840, 120)]
    out.append(clipped(sling, stripes + [path_el(halfplane(-70, (660, 1250)), C.RED_D, 0.45)]))
    out.append(outline(sling, w=4.0, seed=pen.s(), breaks=3))
    return "".join(out)


def gull(seed=0, flap=0.0):
    """small gull, pivot at body centre; flap -1..1"""
    pen = Pen(f"miami.gull.{seed}")
    k = flap * 26
    wing = [(-60, -10 - k), (-30, -20 - k * 0.6), (0, 0), (30, -20 - k * 0.6), (60, -10 - k)]
    out = [ink(wing, w=4.2, seed=pen.s(), taper=(0.4, 0.4), press=0.6)]
    out.append(path_el(ellipse_pts(0, 2, 10, 6, n=8), C.LILAC_L))
    return "".join(out)


GULL_BOX = (-70, -60, 70, 30)

LAYERS = [("sky", sky, 0.3), ("sea", sea, 0.45), ("palms", palms, 0.7), ("terrace", terrace, 0.9), ("chair", chair, 1.0)]
