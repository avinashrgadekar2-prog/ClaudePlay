"""SET 3: 'He sold it to the world.' Night, timeless. A 1920s petrol pump with a glowing
globe in the foreground; behind it the curve of the Earth with a line of tiny cars.
Night rule: lit surfaces salmon/pink, shadow cobalt, pale moon with a soft halo.
Layers: sky (.2), earth (.5), ground (.9), pump (1.0)."""
import math

import numpy as np

from kit.ink import (INK, FINE, K, P, Pen, blob, clipped, crspline, dash_row, dots, ellipse_pts, fine, halfplane, ink,
                     outline, path_el, shape, sparkle, ticks, RNG)
from kit import palette as C

BOX = (-260, -260, 1340, 2180)
EARTH_C = (540.0, 3100.0)
EARTH_R = 2300.0


def sky():
    pen = Pen("night.sky")
    x0, y0, x1, y1 = BOX
    out = [path_el(np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), C.COBALT_D)]
    for r, op in ((260, 0.08), (190, 0.12), (140, 0.18)):
        out.append(path_el(ellipse_pts(240, 260, r, r, n=28), C.LILAC, op))
    moon = ellipse_pts(240, 260, 96, 96, n=20)
    out.append(shape(moon, C.LILAC_L, w=3.4, seed=pen.s()))
    out.append(clipped(moon, [blob(ellipse_pts(270, 230, 20, 16, n=8), C.LILAC, seed=pen.s()),
                              blob(ellipse_pts(206, 300, 26, 18, n=8), C.LILAC, seed=pen.s()),
                              blob(ellipse_pts(290, 310, 12, 10, n=8), C.LILAC, seed=pen.s())]))
    return "".join(out)


def stars(phase=0.0):
    """separate layer so stars can twinkle"""
    rng = RNG(77)
    out = []
    for i in range(70):
        x, y = rng.uniform(-240, 1320), rng.uniform(-240, 1100)
        if (x - 240) ** 2 + (y - 260) ** 2 < 200 ** 2:
            continue
        tw = 0.5 + 0.5 * math.sin(phase * 2 * math.pi + i * 1.7)
        r = rng.uniform(1.6, 3.4) * (0.6 + 0.6 * tw)
        out.append(path_el(ellipse_pts(x, y, r, r, n=6), C.LILAC_L, 0.5 + 0.5 * tw))
        if i % 9 == 0:
            from kit.ink import sparkle as sp
            out.append(sp(x, y, r=6 + 8 * tw, col=C.LILAC_L, rot=i * 10))
    return "".join(out)


def _arc(r, a0, a1, n=80):
    a = np.linspace(a0, a1, n)
    return np.stack([EARTH_C[0] + np.cos(a) * r, EARTH_C[1] + np.sin(a) * r], 1)


def earth():
    pen = Pen("night.earth")
    out = []
    a0, a1 = math.radians(180 + 8), math.radians(360 - 8)
    rim = _arc(EARTH_R, a0, a1)
    land = np.vstack([rim, [(1400, 2300), (-300, 2300)]])
    out.append(path_el(land, C.COBALT))
    # salmon moonlit rim along the curve, cobalt below (hard edge)
    band = np.vstack([rim, _arc(EARTH_R - 26, a1, a0)])
    out.append(path_el(band, C.SKIN))
    # continents suggested with darker cobalt shapes, ticks
    out.append(clipped(land, [blob(np.array([(-200, 960), (100, 900), (300, 980), (200, 1100), (-100, 1120)]), C.COBALT_D,
                                   seed=pen.s()),
                              blob(np.array([(600, 880), (900, 860), (1200, 940), (1000, 1060), (700, 1020)]), C.COBALT_D,
                                   seed=pen.s()),
                              ticks([(x, 1000 + (x % 70)) for x in range(-200, 1300, 45)], length=8, angle=0, seed=pen.s())]))
    out.append(ink(rim[::3], w=4.2, seed=pen.s(), taper=(0.02, 0.02)))
    # a line of tiny cars along the curve, headlights glinting, nose to tail
    rng = RNG(5)
    for i, a in enumerate(np.linspace(math.radians(196), math.radians(344), 26)):
        r = EARTH_R + 2
        x, y = EARTH_C[0] + math.cos(a) * r, EARTH_C[1] + math.sin(a) * r
        rot = math.degrees(a) + 90
        car = car_svg(i)
        out.append(f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale(0.55)">{car}</g>')
    return "".join(out)


def car_svg(i=0):
    """tiny 1920s car, ground contact at y=0, facing +x"""
    pen = Pen(f"night.car.{i % 5}")
    body_col = [C.RED, C.GOLD, C.LILAC, C.RED_D, C.SKIN][i % 5]
    out = []
    body = np.array([(-46, -14), (-40, -34), (-14, -36), (-8, -58), (24, -58), (30, -34), (48, -30), (50, -14)], float)
    out.append(shape(body, body_col, w=3.2, seed=pen.s(), smooth=False))
    out.append(path_el(np.array([(-2, -54), (20, -54), (24, -36), (-4, -36)]), C.LILAC_L))
    for x in (-28, 32):
        out.append(shape(ellipse_pts(x, -10, 12, 12, n=10), INK, w=2.4, seed=pen.s()))
        out.append(path_el(ellipse_pts(x, -10, 4, 4, n=6), C.LILAC_D))
    out.append(path_el(ellipse_pts(50, -24, 5, 5, n=6), C.GOLD_L))
    return "".join(out)


def ground():
    pen = Pen("night.ground")
    x0, y0, x1, y1 = BOX
    out = []
    pav = np.array([(x0, 1560), (x1, 1500), (x1, y1), (x0, y1)], float)
    out.append(path_el(pav, C.SKIN))
    out.append(clipped(pav, [path_el(np.array([(x0, 1560), (380, 1540), (900, y1), (x0, y1)]), C.COBALT_D),
                             dash_row([(x0, 1700), (x1, 1660)], spacing=40, length=24, w=3, ang=0, col=C.SKIN_D, op=0.9,
                                      seed=pen.s()),
                             ticks([(x, 1800 + (x * 37) % 300) for x in range(-200, 1300, 60)], length=10, angle=10,
                                   seed=pen.s())]))
    out.append(ink([(x0, 1560), (x1, 1500)], w=4.0, seed=pen.s(), taper=(0.01, 0.01)))
    return "".join(out)


def pump(glow=1.0):
    """1920s visible-register pump: red body, gold trim, glass globe. Local: base centre (0,0) at ground."""
    pen = Pen("night.pump")
    out = []
    # glow halo behind the globe
    for r, op in ((150, 0.10), (110, 0.16)):
        out.append(path_el(ellipse_pts(0, -1060, r, r, n=20), C.GOLD_L, op * glow))
    base = np.array([(-120, 0), (120, 0), (110, -60), (-110, -60)], float)
    out.append(shape(base, C.RED_D, w=4.0, seed=pen.s(), smooth=False))
    col = np.array([(-90, -60), (90, -60), (80, -760), (-80, -760)], float)
    out.append(shape(col, C.RED, w=4.2, seed=pen.s(), smooth=False))
    out.append(clipped(col, [path_el(halfplane(-88, (34, -700)), C.COBALT, 0.55),
                             path_el(halfplane(-88, (40, -700)), C.RED_D, 0.6)]))
    # dial
    out.append(shape(ellipse_pts(-6, -560, 52, 52, n=16), C.LILAC_L, w=3.6, seed=pen.s()))
    for k in range(10):
        a = math.radians(k * 36 - 90)
        out.append(ink([(-6 + math.cos(a) * 38, -560 + math.sin(a) * 38), (-6 + math.cos(a) * 48, -560 + math.sin(a) * 48)],
                       w=2.2, seed=pen.s(), taper=(0.1, 0.1)))
    out.append(ink([(-6, -560), (20, -592)], w=4, col=C.RED_D, seed=pen.s()))
    out.append(sparkle(-28, -584, r=10, seed=pen.s()))
    # gold bands
    for y in (-200, -420, -720):
        band = np.array([(-96, y - 14), (96, y - 14), (96, y + 14), (-96, y + 14)], float)
        out.append(shape(band, C.GOLD, w=3.2, seed=pen.s(), smooth=False))
    # visible glass cylinder with fuel (gold), graduations
    cyl = np.array([(-70, -760), (70, -760), (70, -960), (-70, -960)], float)
    out.append(path_el(cyl, C.LILAC_L, 0.5))
    out.append(path_el(np.array([(-70, -760), (70, -760), (70, -880), (-70, -880)]), C.GOLD, 0.85))
    out.append(ticks([(0, -790 - k * 30) for k in range(6)], length=30, angle=0, seed=pen.s(), fine_ink=False, w=2.2))
    out.append(outline(cyl, w=3.8, seed=pen.s(), breaks=2, spline=False))
    out.append(sparkle(-44, -930, r=12, seed=pen.s()))
    cap = np.array([(-84, -960), (84, -960), (70, -990), (-70, -990)], float)
    out.append(shape(cap, C.GOLD_D, w=3.4, seed=pen.s(), smooth=False))
    # glowing globe with the brand of the day
    globe = ellipse_pts(0, -1070, 84, 80, n=20)
    out.append(shape(globe, C.LILAC_L, w=4.0, seed=pen.s()))
    out.append(clipped(globe, [path_el(halfplane(-80, (40, -1100)), C.LILAC, 0.8)]))
    out.append(path_el(np.array([(-80, -1092), (80, -1092), (80, -1046), (-80, -1046)]), C.RED))
    out.append(f'<text x="0" y="-1056" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="34" '
               f'fill="{C.LILAC_L}">ETHYL</text>')
    out.append(sparkle(-44, -1118, r=14, seed=pen.s()))
    # hose + nozzle hanging on the side
    hose = [(80, -680), (150, -640), (170, -420), (130, -240), (150, -120)]
    out.append(ink(hose, w=16, seed=pen.s(), taper=(0.02, 0.02), press=0.05))
    out.append(ink([(p[0] - 3, p[1]) for p in hose], w=3, col=C.COBALT_L, op=0.6, seed=pen.s(), taper=(0.1, 0.1)))
    noz = np.array([(140, -140), (166, -140), (176, -40), (196, -20), (180, -10), (146, -60)], float)
    out.append(shape(noz, C.GOLD_D, w=3.4, seed=pen.s(), smooth=False))
    out.append(sparkle(180, -30, r=8, seed=pen.s()))
    return "".join(out)


PUMP_BOX = (-180, -1240, 240, 30)
PUMP_AT = (800.0, 1640.0)

LAYERS = [("sky", sky, 0.2), ("stars", stars, 0.2), ("earth", earth, 0.5), ("ground", ground, 0.9)]
