"""Ravana (invented design in the old-cartoon style).
Silhouette: a huge barrel body under a fan of ten heads. Each head: round jowly face, an enormous
handlebar moustache curling into spirals, small tusks, a bulbous nose, a wide squat crown of gold flames,
heavy hoop earrings, the three ash lines of a Shiva devotee across the brow. Bronze skin.
Faces screen-left in 3/4. Light comes from the upper right, so the front of the face is in shade.
"""
import math

import numpy as np

from kit.ink import (INK, FINE, P, Pen, blob, clipped, crspline, ellipse_pts, fine, halfplane, ink,
                     jaw_warp, outline, path_el, shape, sparkle, ticks, dots)
from kit.parts import eye, brow, open_mouth, barbed
from kit import palette as C

NECK = (10.0, 196.0)
MOUTH_Y = 98.0
CHIN_Y = 176.0

SKULL = [
    (0, -150), (-60, -148), (-110, -130), (-140, -96), (-152, -50), (-150, -10), (-156, 24), (-160, 62),
    (-156, 100), (-140, 140), (-110, 166), (-60, 180), (0, 178), (50, 162), (90, 132), (118, 92), (134, 40),
    (140, -20), (132, -80), (104, -124), (60, -146),
]

EXPR = {
    "sneer": dict(eyes="smug", look=(-0.7, 0.0), brows="mean", mouth="sneer", drop=0),
    "blink": dict(eyes="blink", look=(-0.6, 0.0), brows="mean", mouth="sneer", drop=0),
    "grin": dict(eyes="joy", look=(-0.6, 0.0), brows="up", mouth="grin", drop=12),
    "laugh": dict(eyes="bliss", look=(0, 0), brows="up", mouth="laugh", drop=54),
    "roar": dict(eyes="anger", look=(-0.8, 0.0), brows="down", mouth="roar", drop=46, flare=True),
    "shock": dict(eyes="shock", look=(0, 0), brows="high", mouth="shock", drop=40, sweat=True),
    "pain": dict(eyes="squint", look=(0, 0), brows="pain", mouth="wail", drop=34, sweat=True),
}

BROWS = {
    "mean": ([(-150, -50), (-128, -58), (-104, -66)], [(-66, -70), (-36, -64), (6, -76)]),
    "down": ([(-152, -62), (-128, -56), (-104, -46)], [(-62, -46), (-34, -60), (8, -82)]),
    "up": ([(-150, -62), (-128, -72), (-104, -70)], [(-66, -78), (-36, -86), (6, -80)]),
    "high": ([(-150, -74), (-128, -90), (-104, -88)], [(-66, -94), (-36, -106), (6, -98)]),
    "pain": ([(-150, -58), (-128, -72), (-104, -86)], [(-66, -86), (-36, -72), (6, -56)]),
}


def _w(pts, drop):
    return jaw_warp(pts, MOUTH_Y, CHIN_Y, drop, cx=-90)


def crown(pen=None, gem_seed=0):
    """wide squat crown with five gold flames"""
    pen = pen or Pen("ravana.crown")
    out = []
    flames = [(-150, -96, 0.65), (-96, -170, 0.85), (-20, -210, 1.0), (56, -168, 0.85), (106, -100, 0.65)]
    for i, (fx, fy, s) in enumerate(flames):
        h = 110 * s
        fl = np.array([(fx - 34 * s, -126), (fx - 30 * s, -126 - h * 0.45), (fx - 6 * s, -126 - h * 0.8),
                       (fx + 4 * s, -126 - h * 1.05), (fx + 10 * s, -126 - h * 0.7), (fx + 30 * s, -126 - h * 0.5),
                       (fx + 36 * s, -126)], float)
        out.append(blob(fl, C.GOLD, seed=pen.s()))
        out.append(clipped(fl, [path_el(halfplane(80, (fx - 4 * s, -126 - h)), C.GOLD_D),
                                blob(np.array([(fx + 6 * s, -130 - h * 0.2), (fx + 22 * s, -128 - h * 0.45),
                                               (fx + 8 * s, -128 - h * 0.8)]), C.GOLD_L, seed=pen.s())]))
        out.append(outline(fl, w=3.4, seed=pen.s(), breaks=2))
        out.append(fine([(fx - 4 * s, -132), (fx, -126 - h * 0.55), (fx + 2 * s, -126 - h * 0.85)], w=1.8, seed=pen.s()))
    band = np.array([(-156, -112), (-110, -136), (-20, -146), (70, -138), (124, -110), (128, -84), (70, -112),
                     (-20, -118), (-110, -110), (-156, -86)], float)
    out.append(blob(band, C.GOLD, seed=pen.s()))
    out.append(clipped(band, [path_el(halfplane(80, (-60, -150)), C.GOLD_D),
                              blob(np.array([(40, -136), (110, -118), (110, -104), (40, -120)]), C.GOLD_L, seed=pen.s())]))
    out.append(outline(band, w=3.8, seed=pen.s(), breaks=3))
    for k, (gx, gy, gr) in enumerate([(-112, -122, 9), (-62, -130, 11), (-12, -132, 13), (40, -128, 11), (88, -116, 9)]):
        g = ellipse_pts(gx, gy, gr, gr * 0.9, n=10)
        out.append(shape(g, C.RED, w=2.4, seed=pen.s(), breaks=1))
        out.append(blob(ellipse_pts(gx + gr * 0.3, gy - gr * 0.3, gr * 0.3, gr * 0.28, n=6), C.GLINT, seed=pen.s()))
    out.append(sparkle(70, -126, r=11, seed=pen.s(), rot=10))
    return "".join(out)


def moustache(pen, flick=0.0):
    """enormous handlebar, both ends curling up into spirals. flick bends the tips (for laughs)."""
    out = []

    def spiral(cx, cy, r0, turns, a0, sgn):
        pts = []
        n = 26
        for i in range(n):
            u = i / (n - 1)
            a = a0 + sgn * u * turns * 2 * math.pi
            r = r0 * (1 - 0.82 * u)
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        return pts

    near = [(-118, 76), (-86, 82), (-44, 80), (-6, 68), (30, 46)] + spiral(34, 18 - flick * 10, 28, 1.05, math.pi / 2, -1)[1:]
    far = [(-128, 76), (-156, 82), (-186, 76), (-208, 56)] + spiral(-200, 30 - flick * 10, 24, 1.05, math.pi / 2, 1)[1:]
    for k, line in enumerate((far, near)):
        line = np.array(line, float)
        out.append(ink(line, w=34 if k else 28, seed=pen.s(), taper=(0.04, 0.75), peak=0.18, press=0.5, wob=0.5))
        c = crspline(line, step=P(3))
        for j, off in enumerate((-5, 2, 8)):
            seg = c[2:int(len(c) * 0.55)] + [0, off * 0.6 - 4]
            out.append(ink(seg[:: max(1, len(seg) // 8)], w=1.8, col=C.INDIGO_L, op=0.45, seed=pen.s(), taper=(0.3, 0.5)))
    # roots under the nose
    out.append(blob(np.array([(-140, 70), (-104, 68), (-98, 84), (-120, 92), (-144, 86)]), INK, seed=pen.s()))
    return "".join(out)


def head(expr="sneer", crowned=True, back=False):
    """back=True: one of the nine heads behind the main one (all in shade, simpler)"""
    E = EXPR[expr]
    pen = Pen("ravana.head")
    drop = E["drop"]
    skull = _w(np.array(SKULL, float), drop)
    sk, sk_d, sk_l = (C.SKIN_D, C.SKIN_D, C.SKIN) if back else (C.SKIN, C.SKIN_D, C.SKIN_L)
    out = []

    # ---- black curls at the back of the head, under the crown
    hair = np.array([(40, -126), (110, -108), (150, -60), (172, 10), (182, 84), (170, 150), (138, 176), (118, 150),
                     (132, 96), (140, 30), (126, -30), (90, -84)], float)
    out.append(barbed(hair, INK, seed=pen.s(), barbs=14, length=8, edge=(0.1, 0.62)))
    for k, (x, y, r) in enumerate([(172, 40, 13), (176, 104, 14), (156, 160, 14), (160, -30, 12)]):
        out.append(path_el(ellipse_pts(x, y, r, r * 0.9, n=10, rot=k), INK))
        out.append(ink(ellipse_pts(x + r * 0.1, y - r * 0.1, r * 0.55, r * 0.5, n=10, sweep=3.4, a0=k), w=1.8,
                       col=C.INDIGO, op=0.9, seed=pen.s(), taper=(0.3, 0.5)))
    # ---- thick neck
    neck = np.array([(-90, 140), (90, 120), (100, 250), (-80, 256)], float)
    neck[:2] = _w(neck[:2], drop * 0.6)
    out.append(blob(neck, sk, seed=pen.s()))
    out.append(clipped(neck, [path_el(np.array([(-120, 100), (120, 100), (120, 200 + drop * 0.5), (-120, 210 + drop * 0.5)]), sk_d)]))
    out.append(ink([(-78, 170 + drop * 0.6), (-74, 256)], w=3.8, seed=pen.s()))
    out.append(ink([(92, 130), (98, 250)], w=4.0, seed=pen.s()))

    # ---- ear and hoop (right side)
    ear = np.array([(110, -30), (138, -40), (160, -16), (162, 26), (148, 62), (124, 74), (108, 60)], float)
    out.append(blob(ear, sk, seed=pen.s()))
    out.append(blob(np.array([(118, -18), (144, -20), (148, 20), (136, 50), (120, 54), (116, 16)]), sk_d, seed=pen.s()))
    out.append(outline(ear, w=4.0, seed=pen.s(), closed=False, breaks=2))
    out.append(fine([(128, -8), (140, 8), (136, 34), (124, 44)], w=2.2, seed=pen.s()))
    hoop = ellipse_pts(134, 104, 24, 28, n=18)
    out.append(ink(np.vstack([hoop, hoop[:2]]), w=9, col=C.GOLD, seed=pen.s(), taper=(0.05, 0.05), press=0.1))
    out.append(ink(np.vstack([hoop[4:13]]), w=3, col=C.GOLD_D, seed=pen.s()))
    out.append(ink(np.vstack([hoop, hoop[:2]]) * 1.0, w=2.2, seed=pen.s(), taper=(0.1, 0.1)))
    out.append(sparkle(154, 96, r=8, seed=pen.s()))

    # ---- skull mass, hard diagonal split: face front in shade
    out.append(blob(skull, sk, jit=1.0, seed=pen.s()))
    shade = [path_el(halfplane(80, (-112, -150)), sk_d)]
    if not back:
        shade.append(blob(np.array([(30, -120), (90, -110), (124, -60), (100, -40), (60, -90)]), sk_l, seed=pen.s()))
        shade.append(blob(np.array([(96, 30), (124, 20), (120, 70), (100, 86)]), sk_l, seed=pen.s()))
    shade.append(blob(_w(np.array([(-130, 140), (-60, 160), (20, 150), (80, 120), (40, 176), (-60, 190), (-130, 166)]), drop),
                      sk_d, op=0.9, seed=pen.s()))
    out.append(clipped(skull, shade))
    out.append(outline(skull, w=4.6, seed=pen.s(), breaks=4))
    # double chin and jowl folds
    out.append(fine(_w(np.array([(-120, 150), (-80, 166), (-30, 168), (20, 156)]), drop), w=2.2, seed=pen.s()))
    out.append(ink(_w(np.array([(-40, 92), (-10, 112), (6, 140)]), drop), w=3.6, seed=pen.s(), taper=(0.3, 0.6)))
    stub = _w(np.array([(-130, 130), (-100, 142), (-70, 148), (-40, 146), (-10, 136), (30, 120), (60, 100), (-90, 130),
                        (-20, 128)]), drop)
    out.append(ticks(stub, length=5, angle=100, seed=pen.s(), w=1.6))

    # ---- tripundra: three ash lines and a red dot
    if not back:
        for k in range(3):
            y = -100 + k * 13
            out.append(ink([(-146, y + 4), (-100, y - 4), (-50, y - 6), (-4, y)], w=5.2, col=C.LILAC_L, op=0.95,
                           seed=pen.s(), taper=(0.08, 0.2), press=0.2))
        out.append(blob(ellipse_pts(-78, -86, 7, 7, n=8), C.RED, seed=pen.s()))

    # ---- brows: thick, bushy
    fb, nb = BROWS[E["brows"]]
    out.append(brow(fb, w=7.5, seed=pen.s(), bushy=2))
    out.append(brow(nb, w=9.0, seed=pen.s(), bushy=2))

    # ---- eyes: small, fierce, hooded
    look = E["look"]
    out.append(eye(-124, -22, 11.5, mood=E["eyes"], look=look, side=-1, seed=pen.s(), skin=sk, skin_d=sk_d, bags=2, lash=5.4))
    out.append(eye(-34, -20, 15.5, mood=E["eyes"], look=look, side=1, seed=pen.s(), skin=sk, skin_d=sk_d, bags=2, lash=6.2))

    # ---- nose: bulbous, flared
    nose = np.array([(-100, -20), (-110, 2), (-134, 10), (-164, 8), (-186, 22), (-192, 46), (-180, 66), (-156, 68),
                     (-140, 74), (-118, 70), (-102, 54), (-98, 20)], float)
    if E.get("flare"):
        nose[8] = (-138, 80)
        nose[9] = (-112, 74)
    out.append(blob(nose, sk_d if back else sk, seed=pen.s()))
    if not back:
        out.append(clipped(nose, [path_el(halfplane(80, (-150, -10)), sk_d),
                                  blob(np.array([(-140, 14), (-118, 8), (-110, 30), (-126, 40)]), sk_l, seed=pen.s())]))
    out.append(outline(nose, w=4.4, seed=pen.s(), breaks=2))
    out.append(path_el(ellipse_pts(-162, 58, 8 if E.get("flare") else 6, 4, n=8, rot=0.1), INK))
    out.append(dots([(-170, 34), (-158, 28), (-176, 46), (-150, 40)], r=1.3, seed=pen.s()))

    # ---- mouth
    m = E["mouth"]
    tusk_pts = []
    if m == "sneer":
        line = [(-150, 102), (-120, 106), (-80, 104), (-40, 92)]
        out.append(ink(line, w=4.6, seed=pen.s(), taper=(0.2, 0.25)))
        out.append(fine([(-130, 118), (-100, 124), (-70, 118)], w=2.2, seed=pen.s()))
        tusk_pts = [(-52, 98, 1.0)]
    else:
        if m == "grin":
            up = [(-156, 96), (-124, 100), (-84, 100), (-36, 86)]
            lo = [(-154, 102), (-124, 124), (-84, 130), (-38, 92)]
            gums, tu, tl = True, 8, 7
        elif m == "laugh":
            up = [(-160, 94), (-126, 90), (-84, 90), (-40, 86)]
            lo = [(-158, 102), (-128, 150), (-84, 160), (-42, 96)]
            gums, tu, tl = True, 8, 7
        elif m == "roar":
            up = [(-158, 98), (-128, 90), (-86, 90), (-42, 94)]
            lo = [(-156, 104), (-128, 144), (-86, 150), (-44, 100)]
            gums, tu, tl = True, 8, 8
        elif m == "shock":
            up = [(-142, 100), (-120, 96), (-90, 96), (-66, 100)]
            lo = [(-142, 104), (-122, 142), (-90, 146), (-66, 106)]
            gums, tu, tl = False, 6, 5
        else:  # wail
            up = [(-150, 106), (-122, 98), (-86, 98), (-52, 104)]
            lo = [(-148, 112), (-124, 132), (-86, 136), (-54, 110)]
            gums, tu, tl = True, 7, 6
        up = _w(np.array(up, float), drop)
        lo = _w(np.array(lo, float), drop)
        out.append(open_mouth(up, lo, seed=pen.s(), teeth_up=tu, teeth_low=tl, gums=gums, w=4.4, lip_col=sk_d, skin=sk))
        tusk_pts = [(lo[0][0] + 10, lo[0][1] + 2, 0.9), (lo[-1][0] - 8, lo[-1][1] + 2, 1.0)]
    for (tx, ty, s) in tusk_pts:
        t = np.array([(tx - 6 * s, ty + 4), (tx + 6 * s, ty + 4), (tx + 2 * s, ty - 22 * s), (tx - 1 * s, ty - 24 * s)])
        out.append(shape(t, C.LILAC_L, w=2.4, seed=pen.s(), breaks=1))

    out.append(moustache(pen, flick=1.0 if m in ("laugh", "grin") else (-0.6 if m in ("wail", "shock") else 0.0)))

    if E.get("sweat"):
        for (x, y, s) in [(-140, -40, 1.0), (40, -80, 0.9), (110, -30, 0.8)]:
            d = np.array([(x, y - 14 * s), (x + 7 * s, y + 2 * s), (x, y + 9 * s), (x - 7 * s, y + 2 * s)])
            out.append(shape(d, C.LILAC_L, w=2.4, seed=pen.s(), breaks=1))
    if crowned:
        out.append(crown())
    return "".join(out)


BOX = (-250, -330, 200, 270)


def stump(pen_name="ravana.stump"):
    """the neck with no head on it (bloodless): a smooth cap ringed with pop lines"""
    pen = Pen(pen_name)
    out = []
    neck = np.array([(-90, 150), (90, 130), (100, 250), (-80, 256)], float)
    out.append(blob(neck, C.SKIN, seed=pen.s()))
    out.append(clipped(neck, [path_el(halfplane(80, (-40, 120)), C.SKIN_D)]))
    cap = ellipse_pts(0, 142, 92, 24, n=18, rot=-0.11)
    out.append(shape(cap, C.SKIN_D, w=4, seed=pen.s(), breaks=2))
    out.append(blob(ellipse_pts(4, 144, 50, 11, n=12, rot=-0.11), C.RED_D, seed=pen.s()))
    out.append(ink([(-80, 160), (-76, 256)], w=3.8, seed=pen.s()))
    out.append(ink([(92, 140), (98, 250)], w=4.0, seed=pen.s()))
    return "".join(out)
