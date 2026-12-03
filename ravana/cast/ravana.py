"""Ravana, drawn front-on after the traditional iconography (an original drawing in the old-cartoon style).
Each head: a broad square-jawed face, thick V brows, the three ash lines of a Shiva devotee with a red mark,
a straight strong nose, an enormous moustache curling up into spirals, long black hair falling behind,
heavy gold hoops, and a tall pointed gold crown with saffron flame wings. Bronze skin.
Light from the upper right: a hard diagonal puts the screen-left side of the face in shade.
turn (-1..1) slides the features sideways so the side heads in the row can glance outward.
"""
import math

import numpy as np

from kit.ink import (INK, FINE, P, Pen, blob, clipped, crspline, ellipse_pts, fine, halfplane, ink,
                     jaw_warp, outline, path_el, shape, sparkle, ticks, dots)
from kit.parts import eye, brow, open_mouth, barbed
from kit import palette as C

NECK = (0.0, 280.0)
MOUTH_Y = 112.0
CHIN_Y = 212.0

_HALF = [(0, -176), (62, -172), (104, -150), (120, -104), (124, -50), (132, 6), (130, 58), (122, 108), (108, 152),
         (82, 188), (42, 210), (0, 216)]
SKULL = _HALF + [(-x, y) for (x, y) in _HALF[-2:0:-1]]

EXPR = {
    "sneer": dict(eyes="anger", lid=0.36, look=(-0.7, 0.0), brows="mean", mouth="sneer", drop=0),
    "blink": dict(eyes="blink", look=(-0.6, 0.0), brows="mean", mouth="sneer", drop=0),
    "grin": dict(eyes="joy", lid=0.44, look=(-0.6, 0.0), brows="mean", mouth="grin", drop=10),
    "laugh": dict(eyes="bliss", look=(0, 0), brows="up", mouth="laugh", drop=50),
    "roar": dict(eyes="anger", lid=0.3, look=(-0.8, 0.0), brows="down", mouth="roar", drop=44, flare=True),
    "shock": dict(eyes="shock", look=(0, 0), brows="high", mouth="shock", drop=40, sweat=True),
    "pain": dict(eyes="squint", look=(0, 0), brows="pain", mouth="wail", drop=34, sweat=True),
}

# brows inner -> outer, screen-left one; the other is its mirror
BROWS = {
    "mean": [(-16, -38), (-60, -52), (-112, -74)],
    "down": [(-14, -26), (-60, -46), (-112, -80)],
    "up": [(-18, -60), (-62, -70), (-112, -68)],
    "high": [(-20, -78), (-64, -96), (-112, -82)],
    "pain": [(-18, -76), (-62, -64), (-112, -46)],
}


def _w(pts, drop):
    return jaw_warp(pts, MOUTH_Y, CHIN_Y, drop, cx=0)


def _mx(pts):
    return [(-x, y) for (x, y) in pts]


def crown(pen=None, simple=False):
    """tall pointed gold crown: jewelled band, tiered spire with a ruby, saffron flame wings either side"""
    pen = pen or Pen("ravana.crown")
    out = []
    # flame wings (behind the spire)
    for sgn in (-1, 1):
        fw = np.array([(sgn * 96, -160), (sgn * 150, -168), (sgn * 196, -214), (sgn * 214, -276), (sgn * 192, -252),
                       (sgn * 176, -298), (sgn * 150, -246), (sgn * 128, -284), (sgn * 104, -228)], float)
        out.append(blob(fw, C.SAFFRON, seed=pen.s()))
        out.append(clipped(fw, [path_el(halfplane(75, (sgn * 150 - 20, -300)), C.RED),
                                ink([(sgn * 112, -176), (sgn * 160, -196), (sgn * 196, -240)], w=5, col=C.SAFFRON_L,
                                    seed=pen.s(), taper=(0.3, 0.4))]))
        out.append(outline(fw, w=3.6, seed=pen.s(), breaks=2))
        out.append(fine([(sgn * 116, -186), (sgn * 150, -220), (sgn * 166, -262)], w=1.8, seed=pen.s()))
    # spire
    sp = np.array([(-112, -150), (-104, -214), (-80, -262), (-52, -318), (-24, -372), (0, -410), (24, -372),
                   (52, -318), (80, -262), (104, -214), (112, -150)], float)
    out.append(blob(sp, C.GOLD, seed=pen.s()))
    inner = [path_el(halfplane(75, (-30, -420)), C.GOLD_D),
             blob(np.array([(30, -360), (70, -290), (96, -220), (70, -200), (40, -280)]), C.GOLD_L, seed=pen.s())]
    for k, y in enumerate((-214, -262, -318)):
        half = 104 - k * 26
        inner.append(ink([(-half - 6, y + 4), (0, y - 8), (half + 6, y + 4)], w=9, col=C.GOLD_L, seed=pen.s(), press=0.1))
        inner.append(ink([(-half - 6, y + 10), (0, y - 2), (half + 6, y + 10)], w=2.6, seed=pen.s()))
    out.append(clipped(sp, inner))
    out.append(outline(sp, w=4.0, seed=pen.s(), breaks=3))
    # finial
    out.append(shape(ellipse_pts(0, -420, 14, 16, n=10), C.GOLD, w=2.8, seed=pen.s(), breaks=1))
    out.append(shape(np.array([(-6, -432), (0, -470), (6, -432)], float), C.GOLD_L, w=2.4, seed=pen.s(), breaks=1,
                     smooth=False))
    # the big ruby
    rb = np.array([(0, -276), (26, -240), (0, -200), (-26, -240)], float)
    out.append(shape(ellipse_pts(0, -240, 40, 46, n=16), C.GOLD_L, w=3, seed=pen.s(), breaks=2))
    out.append(shape(rb, C.RED, w=3, seed=pen.s(), breaks=1, smooth=False))
    out.append(clipped(rb, [path_el(halfplane(75, (-4, -290)), C.RED_D)]))
    out.append(blob(np.array([(6, -262), (16, -246), (8, -244)]), C.GLINT, seed=pen.s()))
    if not simple:
        out.append(sparkle(14, -258, r=14, seed=pen.s(), rot=12))
        out.append(sparkle(70, -300, r=10, seed=pen.s()))
    # band
    band = np.array([(-130, -132), (-120, -168), (-60, -184), (0, -188), (60, -184), (120, -168), (130, -132),
                     (60, -146), (0, -150), (-60, -146)], float)
    out.append(blob(band, C.GOLD, seed=pen.s()))
    out.append(clipped(band, [path_el(halfplane(75, (-40, -200)), C.GOLD_D),
                              ink([(-110, -162), (0, -176), (110, -162)], w=4, col=C.GOLD_L, seed=pen.s())]))
    out.append(outline(band, w=3.8, seed=pen.s(), breaks=3))
    for (gx, gy, gr) in [(-90, -156, 8), (-46, -164, 9), (0, -168, 11), (46, -164, 9), (90, -156, 8)]:
        out.append(shape(ellipse_pts(gx, gy, gr, gr * 0.9, n=10), C.RED, w=2.2, seed=pen.s(), breaks=1))
    out.append(dots([(x, -140 - abs(x) * 0.1) for x in range(-110, 120, 22)], r=3, col=C.GOLD_L, op=1.0, seed=pen.s()))
    return "".join(out)


def moustache(pen, flick=0.0, f=lambda p: p):
    """huge moustache: two thick sweeps from under the nose, each ending in a tight upward spiral.
    flick lifts the curls (laughs), negative droops them (shock). f: feature warp for turned heads."""
    out = []

    def spiral(cx, cy, r0, turns, a0, sgn):
        pts = []
        n = 26
        for i in range(n):
            u = i / (n - 1)
            a = a0 + sgn * u * turns * 2 * math.pi
            r = r0 * (1 - 0.8 * u)
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        return pts

    for sgn in (-1, 1):
        cy = 56 - flick * 18
        sweep = [(sgn * 4, 72), (sgn * 44, 82), (sgn * 90, 96), (sgn * 124, 92)]
        sp = spiral(sgn * 128, cy, 36, 1.2, math.pi / 2, -sgn)
        line = np.array(f(sweep + sp[1:]), float)
        out.append(ink(line, w=46, seed=pen.s(), taper=(0.04, 0.86), peak=0.12, press=0.5, wob=0.5))
        c = crspline(line, step=P(3))
        for off in (-6, 3):
            seg = c[2:int(len(c) * 0.45)] + [0, off * 0.6 - 4]
            out.append(ink(seg[:: max(1, len(seg) // 8)], w=1.8, col=C.INDIGO_L, op=0.5, seed=pen.s(), taper=(0.3, 0.5)))
    out.append(blob(np.array(f([(-34, 66), (34, 66), (30, 84), (0, 80), (-30, 84)]), float), INK, seed=pen.s()))
    return "".join(out)


def head(expr="sneer", turn=0.0, side=False):
    """side=True: a head in the row beside the main one (simpler crown, smaller lash weight)."""
    E = EXPR[expr]
    pen = Pen("ravana.head.side" if side else "ravana.head")
    drop = E["drop"]
    sk, sk_d, sk_l = C.SKIN, C.SKIN_D, C.SKIN_L
    squeeze = 1 - 0.16 * abs(turn)

    def f(pts):
        a = np.array(pts, float)
        a[:, 0] = a[:, 0] * squeeze + turn * 34
        return a

    def fw(pts):
        return f(_w(np.array(pts, float), drop))

    out = []
    skull = _w(np.array(SKULL, float), drop)

    # ---- long black hair falling behind the face to the shoulders
    hair = np.array([(-150, -150), (150, -150), (176, -60), (184, 60), (190, 180), (178, 290), (120, 300), (110, 210),
                     (-110, 210), (-120, 300), (-178, 290), (-190, 180), (-184, 60), (-176, -60)], float)
    out.append(barbed(hair, INK, seed=pen.s(), barbs=16, length=10))
    for (x, y) in [(-170, 120), (-160, 230), (170, 130), (164, 236), (-150, 20), (152, 30)]:
        out.append(ink([(x, y - 40), (x + 6, y), (x, y + 40)], w=2.2, col=C.INDIGO, op=0.9, seed=pen.s(), taper=(0.3, 0.4)))

    # ---- thick neck
    neck = np.array([(-74, 140), (74, 140), (82, 290), (-82, 290)], float)
    out.append(blob(neck, sk, seed=pen.s()))
    out.append(clipped(neck, [path_el(np.array([(-140, 100), (140, 100), (140, 220 + drop * 0.6), (-140, 230 + drop * 0.6)]),
                                      sk_d),
                              path_el(halfplane(75, (-30, 100)), sk_d)]))
    out.append(ink([(-74, 160), (-82, 290)], w=4.0, seed=pen.s()))
    out.append(ink([(74, 160), (82, 290)], w=4.0, seed=pen.s()))
    out.append(fine([(-30, 240 + drop * 0.3), (-20, 270)], w=1.8, seed=pen.s()))

    # ---- ears and gold hoops
    for sgn in (-1, 1):
        ex = f([(sgn * 124, 0)])[0][0] - turn * 20
        ear = np.array([(ex, -30), (ex + sgn * 26, -38), (ex + sgn * 36, -8), (ex + sgn * 32, 40), (ex + sgn * 18, 70),
                        (ex, 64)], float)
        out.append(blob(ear, sk if sgn > 0 else sk_d, seed=pen.s()))
        out.append(outline(ear, w=3.8, seed=pen.s(), closed=False, breaks=1))
        out.append(fine([(ex + sgn * 10, -14), (ex + sgn * 22, 6), (ex + sgn * 16, 40)], w=2.0, seed=pen.s()))
        hx, hy = ex + sgn * 22, 116
        hoop = ellipse_pts(hx, hy, 26, 32, n=18)
        out.append(ink(np.vstack([hoop, hoop[:2]]), w=12, col=INK, seed=pen.s(), taper=(0.02, 0.02), press=0.05))
        out.append(ink(np.vstack([hoop, hoop[:2]]), w=7, col=C.GOLD, seed=pen.s(), taper=(0.02, 0.02), press=0.05))
        out.append(ink(hoop[3:10], w=2.6, col=C.GOLD_D, seed=pen.s()))
        if sgn > 0 and not side:
            out.append(sparkle(hx + 18, hy - 8, r=9, seed=pen.s()))

    # ---- face: hard diagonal split, screen-left in shade
    out.append(blob(skull, sk, jit=1.0, seed=pen.s()))
    shade = [path_el(halfplane(75, (-40 + turn * 20, -176)), sk_d)]
    shade.append(blob(fw([(52, -30), (110, -36), (122, 30), (96, 60), (64, 20)]), sk_l, seed=pen.s()))
    shade.append(blob(fw([(30, -140), (90, -130), (104, -100), (40, -110)]), sk_l, op=0.9, seed=pen.s()))
    shade.append(blob(_w(np.array([(-130, 150), (-60, 176), (20, 180), (110, 150), (60, 206), (-60, 214)]), drop), sk_d,
                      op=0.9, seed=pen.s()))
    out.append(clipped(skull, shade))
    out.append(outline(skull, w=4.8, seed=pen.s(), breaks=4))
    # jaw, chin cleft, stubble ticks
    out.append(fine(_w(np.array([(-96, 150), (-60, 184), (-20, 196)]), drop), w=2.2, seed=pen.s()))
    out.append(fine(fw([(0, 186), (0, 202)]), w=2.4, seed=pen.s()))
    stub = fw([(-90, 140), (-60, 160), (-30, 170), (20, 170), (50, 162), (84, 140), (-70, 132), (70, 132), (-40, 150),
               (40, 150)])
    out.append(ticks(stub, length=5, angle=100, seed=pen.s(), w=1.6))

    # ---- tripundra: three ash lines and a red mark
    for k in range(3):
        y = -118 + k * 14
        out.append(ink(f([(-90, y + 8), (-44, y), (0, y - 2), (44, y), (90, y + 8)]), w=6.4, col=C.LILAC_L, op=0.95,
                       seed=pen.s(), taper=(0.08, 0.08), press=0.2))
    out.append(shape(f([(0, -128), (8, -112), (0, -84), (-8, -112)]), C.RED, w=2.2, seed=pen.s(), breaks=1))

    # ---- brows: thick V
    bl = BROWS[E["brows"]]
    out.append(brow(f(bl), w=11 if not side else 10, seed=pen.s(), bushy=2))
    out.append(brow(f(_mx(bl)), w=11 if not side else 10, seed=pen.s(), bushy=2))

    # ---- eyes: almond, hooded, lilac whites
    look = (E["look"][0] + turn * 0.6, E["look"][1])
    r = 20.0 if not side else 19.0
    ln = f([(-56, -8)])[0]
    rn = f([(56, -8)])[0]
    out.append(eye(ln[0], ln[1], r * (1 - 0.12 * max(0, turn)), mood=E["eyes"], look=look, side=-1, seed=pen.s(),
                   skin=sk_d, skin_d=sk_d, bags=1, lash=7.0, squash=0.62, lid=E.get("lid")))
    out.append(eye(rn[0], rn[1], r * (1 - 0.12 * max(0, -turn)), mood=E["eyes"], look=look, side=1, seed=pen.s(),
                   skin=sk, skin_d=sk_d, bags=1, lash=7.0, squash=0.62, lid=E.get("lid")))

    # ---- nose: straight and strong
    flare = 8 if E.get("flare") else 0
    nose = f([(-12, -34), (12, -34), (18, 16), (32 + flare, 42), (36 + flare, 60), (18, 72), (0, 66), (-18, 72),
              (-36 - flare, 60), (-32 - flare, 42), (-18, 16)])
    out.append(blob(nose, sk, seed=pen.s()))
    out.append(clipped(nose, [path_el(halfplane(75, (f([(-4, -40)])[0][0], -40)), sk_d),
                              blob(f([(6, -10), (14, 20), (24, 46), (12, 50)]), sk_l, seed=pen.s())]))
    out.append(ink(f([(-12, -30), (-16, 14), (-30, 40)]), w=3.6, seed=pen.s(), taper=(0.6, 0.2)))
    out.append(ink(f([(-36 - flare, 54), (-20, 72), (0, 66), (20, 72), (36 + flare, 54)]), w=4.0, seed=pen.s(),
                   taper=(0.2, 0.2)))
    out.append(ink(f([(30 + flare, 38), (38 + flare, 54)]), w=3.0, seed=pen.s(), taper=(0.3, 0.3)))
    for sgn in (-1, 1):
        out.append(path_el(ellipse_pts(*f([(sgn * 17, 62)])[0], 7 + flare * 0.4, 4, n=8, rot=sgn * 0.3), INK))
    out.append(fine(f([(-40, 34), (-52, 60), (-58, 80)]), w=2.0, seed=pen.s()))
    out.append(fine(f([(40, 34), (52, 60), (58, 80)]), w=2.0, seed=pen.s()))

    # ---- mouth (under the moustache)
    m = E["mouth"]
    if m == "sneer":
        out.append(ink(f([(-40, 134), (-10, 134), (24, 128), (44, 116)]), w=5.0, seed=pen.s(), taper=(0.2, 0.25)))
        lip = f([(-30, 140), (0, 138), (28, 134), (22, 150), (0, 156), (-24, 152)])
        out.append(blob(lip, sk_d, seed=pen.s()))
        out.append(fine(f([(-24, 154), (0, 159), (24, 152)]), w=2.2, seed=pen.s()))
    else:
        if m == "grin":
            up, lo, gums, tu, tl = [(-66, 108), (-30, 112), (30, 112), (66, 104)], [(-64, 114), (-30, 140), (30, 142),
                                                                                    (64, 110)], True, 8, 7
        elif m == "laugh":
            up, lo, gums, tu, tl = [(-66, 104), (-30, 100), (30, 100), (66, 104)], [(-64, 112), (-30, 160), (30, 160),
                                                                                    (64, 112)], True, 8, 7
        elif m == "roar":
            up, lo, gums, tu, tl = [(-64, 110), (-30, 98), (30, 98), (64, 110)], [(-62, 116), (-30, 158), (30, 158),
                                                                                  (62, 116)], True, 8, 8
        elif m == "shock":
            up, lo, gums, tu, tl = [(-40, 110), (-16, 104), (16, 104), (40, 110)], [(-40, 116), (-16, 158), (16, 158),
                                                                                    (40, 116)], False, 5, 4
        else:  # wail
            up, lo, gums, tu, tl = [(-56, 116), (-24, 104), (24, 104), (56, 116)], [(-54, 122), (-24, 146), (24, 146),
                                                                                    (54, 122)], True, 7, 6
        out.append(open_mouth(fw(up), fw(lo), seed=pen.s(), teeth_up=tu, teeth_low=tl, gums=gums, w=4.4, lip_col=sk_d,
                              skin=sk))

    out.append(moustache(pen, flick=1.0 if m in ("laugh", "grin") else (-0.7 if m in ("wail", "shock") else 0.0), f=f))

    if E.get("sweat"):
        for (x, y, s) in [(-112, -40, 1.0), (96, -90, 0.9), (118, 20, 0.8)]:
            d = np.array([(x, y - 14 * s), (x + 7 * s, y + 2 * s), (x, y + 9 * s), (x - 7 * s, y + 2 * s)])
            out.append(shape(d, C.LILAC_L, w=2.4, seed=pen.s(), breaks=1))
    out.append(crown(Pen("ravana.crown.side" if side else "ravana.crown"), simple=side))
    return "".join(out)


BOX = (-240, -490, 240, 320)


def stump(pen_name="ravana.stump"):
    """the neck with no head on it (bloodless): a smooth cap with a dark core"""
    pen = Pen(pen_name)
    out = []
    neck = np.array([(-74, 170), (74, 170), (82, 290), (-82, 290)], float)
    out.append(blob(neck, C.SKIN, seed=pen.s()))
    out.append(clipped(neck, [path_el(halfplane(75, (-30, 100)), C.SKIN_D)]))
    cap = ellipse_pts(0, 170, 76, 22, n=18)
    out.append(shape(cap, C.SKIN_D, w=4, seed=pen.s(), breaks=2))
    out.append(blob(ellipse_pts(0, 172, 40, 10, n=12), C.RED_D, seed=pen.s()))
    out.append(ink([(-74, 170), (-82, 290)], w=4.0, seed=pen.s()))
    out.append(ink([(74, 170), (82, 290)], w=4.0, seed=pen.s()))
    return "".join(out)
