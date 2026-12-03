"""Rama (invented design in the old-cartoon style; heroic, never comic).
Silhouette: tall V-shaped build, matted hair tied in a topknot (he is in exile), long hair to the shoulders,
long half-lidded lotus eyes, blue skin, crimson lips, Vaishnava tilak.
Faces screen-right in 3/4. Light comes from the upper right, so the back of the head is in shade.

Head local coords: units, y down; neck pivot at NECK.
"""
import math

import numpy as np

from kit.ink import (INK, FINE, P, Pen, blob, clipped, crspline, ellipse_pts, fine, halfplane, ink,
                     jaw_warp, outline, path_el, shape, sparkle, ticks, dots)
from kit.parts import eye, brow, open_mouth, barbed, hand
from kit import palette as C

SK_D, SK, SK_L = C.RAMA_SKIN
NECK = (-6.0, 176.0)
MOUTH_Y = 94.0
CHIN_Y = 146.0

FACE = [
    (-100, -96), (-70, -120), (-20, -130), (40, -126), (82, -106), (100, -72), (104, -38), (97, -16),
    (101, 10), (106, 44), (102, 72), (100, 94), (104, 114), (102, 134), (86, 152), (44, 158), (2, 146),
    (-36, 116), (-66, 72), (-94, 22), (-108, -38),
]

EXPR = {
    "calm": dict(eyes="neutral", lid=0.36, look=(0.45, 0.05), brows=(0, 0), mouth="calm", drop=0),
    "blink": dict(eyes="blink", look=(0.45, 0), brows=(0, 0), mouth="calm", drop=0),
    "aim": dict(eyes="neutral", lid=0.56, look=(0.95, 0.0), brows=(-7, -5), mouth="firm", drop=0),
    "resolve": dict(eyes="anger", lid=None, look=(0.8, 0.0), brows=(-12, -12), mouth="firm", drop=0, stern=True),
    "surprise": dict(eyes="neutral", lid=0.08, look=(0.6, -0.1), brows=(20, 16), mouth="o", drop=10),
    "speak": dict(eyes="neutral", lid=0.3, look=(0.7, 0.0), brows=(8, 6), mouth="speak", drop=14),
    "smile": dict(eyes="joy", lid=0.5, look=(0.5, 0.0), brows=(6, 6), mouth="smile", drop=0),
}


def _w(pts, drop):
    return jaw_warp(pts, MOUTH_Y, CHIN_Y, drop, cx=80)


def crown(pen=None):
    """tall stepped kirita: band on the brow, three tiers, lotus-bud finial, side flares"""
    pen = pen or Pen("rama.crown")
    out = []
    tiers = [((-92, -128), (96, -136), (78, -196), (-70, -190)),
             ((-66, -196), (76, -202), (58, -262), (-48, -256)),
             ((-44, -262), (56, -268), (38, -322), (-28, -318))]
    for i, (a, b, c, d) in enumerate(tiers):
        poly = np.array([a, b, c, d], float)
        out.append(blob(poly, C.GOLD, jit=0.4, seed=pen.s(), smooth=False))
        out.append(clipped(poly, [path_el(halfplane(108, (a[0] * 0.3 + b[0] * 0.7 - 50, a[1])), C.GOLD_D),
                                  blob(np.array([(b[0] - 26, b[1] - 4), (b[0] - 8, b[1] - 4), (c[0] - 4, c[1] + 4),
                                                 (c[0] - 18, c[1] + 4)]), C.GOLD_L, seed=pen.s(), smooth=False)]))
        out.append(outline(poly, w=3.6, seed=pen.s(), breaks=3, spline=False))
        # scalloped rim along the top of each tier
        top = np.array([d, c], float)
        n = 5 - i
        for k in range(n):
            u0, u1 = k / n, (k + 1) / n
            p0, p1 = top[0] + (top[1] - top[0]) * u0, top[0] + (top[1] - top[0]) * u1
            mid = (p0 + p1) / 2 + [0, -14]
            out.append(shape(np.array([p0, mid + [-4, 0], mid + [4, 0], p1]), C.GOLD_L if k >= n // 2 else C.GOLD,
                             w=2.4, seed=pen.s(), breaks=1))
        # gem in the middle of each tier
        gx = (a[0] + b[0] + c[0] + d[0]) / 4 + 6
        gy = (a[1] + b[1] + c[1] + d[1]) / 4
        gr = 15 - i * 3
        g = ellipse_pts(gx, gy, gr, gr * 1.1, n=12)
        out.append(shape(g, C.RED, w=2.6, seed=pen.s(), breaks=1))
        out.append(blob(ellipse_pts(gx + gr * 0.3, gy - gr * 0.35, gr * 0.3, gr * 0.3, n=6), C.GLINT, seed=pen.s()))
        out.append(dots([(a[0] + 14, gy), (b[0] - 14, gy), (gx - 30, gy + 10), (gx + 32, gy + 8)], r=2.2, seed=pen.s()))
    # finial: lotus bud on a short stem
    bud = np.array([(4, -318), (22, -340), (24, -370), (8, -404), (-10, -372), (-12, -342)], float)
    out.append(shape(bud, C.GOLD, w=3.2, seed=pen.s(), breaks=2))
    out.append(clipped(bud, [path_el(halfplane(100, (8, -330)), C.GOLD_D)]))
    out.append(fine([(6, -326), (8, -360), (8, -396)], w=1.8, seed=pen.s()))
    out.append(sparkle(14, -366, r=10, seed=pen.s(), rot=15))
    out.append(sparkle(64, -170, r=12, seed=pen.s(), rot=0))
    # the band across the brow
    band = np.array([(-104, -100), (-70, -122), (-10, -134), (50, -132), (96, -116), (104, -96), (96, -84),
                     (50, -100), (-10, -102), (-70, -92), (-104, -74)], float)
    out.append(blob(band, C.GOLD, seed=pen.s()))
    out.append(clipped(band, [path_el(halfplane(108, (-20, -110)), C.GOLD_D)]))
    out.append(outline(band, w=3.8, seed=pen.s(), breaks=3))
    out.append(dash_beads([(-92, -92), (-40, -112), (20, -118), (80, -110)], pen))
    return "".join(out)


def dash_beads(pts, pen):
    c = crspline(np.array(pts, float), step=P(2))
    out = []
    for i in range(0, len(c), max(1, len(c) // 14)):
        x, y = c[i]
        out.append(path_el(ellipse_pts(x, y, P(3.2), P(3.2), n=6), C.GOLD_L))
        out.append(path_el(ellipse_pts(x + P(0.8), y + P(0.8), P(1.3), P(1.3), n=5), C.GOLD_D))
    return "".join(out)


def jata(pen=None):
    """matted hair gathered into a topknot (he is in exile): a dark cap over the skull, a coiled bun bound with gold"""
    pen = pen or Pen("rama.jata")
    out = []
    cap = np.array([(-112, -30), (-116, -96), (-84, -138), (-24, -156), (40, -150), (84, -126), (104, -98), (84, -100),
                    (52, -110), (14, -106), (-16, -92), (-38, -64), (-52, -26), (-70, -6), (-92, -8)], float)
    out.append(barbed(cap, INK, seed=pen.s(), barbs=10, length=5, edge=(0.42, 0.62)))
    for k, off in enumerate((-18, -4, 10)):
        out.append(ink([(-96, -70 + off), (-60, -128 + off * 0.6), (0, -146 + off * 0.5), (60, -132 + off * 0.4)], w=2.2,
                       col=C.INDIGO, op=0.95, seed=pen.s(), taper=(0.4, 0.5)))
    # bun: coiled, on the crown of the head toward the back
    bx, by = -22, -196
    bun = ellipse_pts(bx, by, 58, 50, n=20)
    out.append(path_el(bun, INK))
    for k in range(4):
        r = 46 - k * 10
        out.append(ink(ellipse_pts(bx + 4, by + 2, r, r * 0.8, n=16, a0=0.6 + k * 0.9, sweep=3.6), w=2.2, col=C.INDIGO,
                       op=0.95, seed=pen.s(), taper=(0.3, 0.5)))
    # gold binding round the base of the bun, with beads
    band = np.array([(-78, -160), (-40, -150), (10, -150), (40, -160), (44, -142), (10, -130), (-40, -130), (-80, -142)],
                    float)
    out.append(shape(band, C.GOLD, w=3, seed=pen.s(), breaks=2))
    out.append(clipped(band, [path_el(halfplane(100, (-20, -170)), C.GOLD_D)]))
    for k in range(6):
        x = -66 + k * 20
        out.append(path_el(ellipse_pts(x, -141 - (0 if k % 2 else 2), 4.5, 4.5, n=7), C.GOLD_L))
        out.append(path_el(ellipse_pts(x + 1, -140, 1.6, 1.6, n=5), INK, 0.8))
    out.append(sparkle(26, -148, r=9, seed=pen.s()))
    return "".join(out)


def hair_back(pen=None):
    """long curls behind the head, falling to the shoulders"""
    pen = pen or Pen("rama.hair")
    poly = np.array([(-40, -128), (-98, -112), (-126, -60), (-136, 10), (-146, 80), (-158, 150), (-150, 214),
                     (-118, 252), (-74, 250), (-44, 224), (-36, 176), (-50, 120), (-60, 60), (-40, 0), (-10, -60)], float)
    out = [barbed(poly, INK, seed=pen.s(), barbs=16, length=7, edge=(0.15, 0.7))]
    # curl loops on the outer edge and the bottom
    for k, (x, y, r) in enumerate([(-138, 40, 16), (-148, 110, 18), (-150, 176, 18), (-132, 234, 18), (-92, 246, 17),
                                    (-56, 226, 15), (-120, -40, 14)]):
        loop = ellipse_pts(x, y, r, r * 0.9, n=12, rot=k)
        out.append(path_el(loop, INK))
        out.append(ink(ellipse_pts(x + r * 0.15, y - r * 0.1, r * 0.55, r * 0.5, n=10, sweep=3.4, a0=k), w=2.0,
                       col=C.INDIGO, op=0.9, seed=pen.s(), taper=(0.3, 0.5)))
    # sheen strokes
    for k in range(4):
        x0 = -112 + k * 10
        out.append(ink([(x0, -70 + k * 6), (x0 - 12, 20 + k * 10), (x0 - 20, 110 + k * 8)], w=2.2, col=C.INDIGO,
                       op=0.9, seed=pen.s(), taper=(0.4, 0.5)))
    return "".join(out)


def head(expr="calm", crown_on=True):
    E = EXPR[expr]
    pen = Pen("rama.head")
    drop = E["drop"]
    face = _w(np.array(FACE, float), drop)
    out = [hair_back()]

    # ---- neck
    neck = np.array([(-44, 110), (46, 128), (56, 240), (-50, 244)], float)
    neck[:2] = _w(neck[:2], drop * 0.6)
    out.append(blob(neck, SK, seed=pen.s()))
    out.append(clipped(neck, [path_el(np.array([(-80, 100), (90, 100), (90, 176 + drop * 0.5), (-80, 168 + drop * 0.5)]), SK_D),
                              path_el(halfplane(104, (-26, 150)), SK_D)]))
    out.append(ink([(-40, 128 + drop * 0.4), (-46, 244)], w=3.6, seed=pen.s()))
    out.append(ink([(50, 140 + drop * 0.6), (56, 240)], w=3.8, seed=pen.s()))
    out.append(fine([(10, 196 + drop * 0.3), (22, 204 + drop * 0.3), (16, 214 + drop * 0.3)], w=2, seed=pen.s()))

    # ---- face mass
    out.append(blob(face, SK, jit=0.9, seed=pen.s()))
    shade = [path_el(halfplane(112, (6, -120)), SK_D)]
    shade.append(blob(_w(np.array([(-30, 112), (10, 136), (60, 150), (90, 140), (70, 162), (0, 166), (-40, 140)]), drop),
                      SK_D, op=0.9, seed=pen.s()))
    shade.append(blob(np.array([(10, -28), (62, -32), (60, -16), (14, -14)]), SK_D, op=0.35, seed=pen.s()))
    shade.append(blob(np.array([(60, -110), (92, -96), (100, -56), (82, -60), (66, -90)]), SK_L, seed=pen.s()))
    shade.append(blob(np.array([(78, 22), (98, 18), (104, 46), (90, 56)]), SK_L, seed=pen.s()))
    shade.append(blob(_w(np.array([(72, 122), (94, 116), (96, 134), (80, 140)]), drop), SK_L, seed=pen.s()))
    out.append(clipped(face, shade))
    out.append(outline(face, w=4.4, seed=pen.s(), breaks=4))

    # ---- ear + makara earring
    ear = np.array([(-34, -20), (-56, -26), (-72, -8), (-74, 26), (-64, 52), (-44, 60), (-32, 50)], float)
    out.append(blob(ear, SK, seed=pen.s()))
    out.append(blob(np.array([(-44, -10), (-62, -8), (-64, 22), (-56, 42), (-44, 44), (-40, 14)]), SK_D, seed=pen.s()))
    out.append(outline(ear, w=3.8, seed=pen.s(), closed=False, breaks=2))
    out.append(fine([(-50, -4), (-60, 10), (-56, 30), (-46, 36)], w=2.2, seed=pen.s()))
    ring = ellipse_pts(-48, 72, 9, 10, n=12)
    out.append(ink(np.vstack([ring, ring[:2]]), w=4, col=C.GOLD, seed=pen.s(), taper=(0.05, 0.05)))
    pend = np.array([(-48, 82), (-40, 98), (-48, 112), (-56, 98)], float)
    out.append(shape(pend, C.GOLD, w=2.4, seed=pen.s(), breaks=1))
    out.append(sparkle(-44, 96, r=7, seed=pen.s()))

    # ---- brows: long, arched, elegant
    bl, br = E["brows"]
    near_b = [(4, -30 - bl * 0.7), (34, -44 - bl), (66, -38 - bl * 0.8)]
    far_b = [(86, -40 - br * 0.8), (102, -46 - br), (114, -40 - br * 0.7)]
    if E.get("stern"):
        near_b = [(4, -44), (34, -42), (66, -26)]
        far_b = [(84, -28), (100, -40), (114, -42)]
    out.append(brow(near_b, w=6.0, seed=pen.s()))
    out.append(brow(far_b, w=4.8, seed=pen.s()))

    # ---- eyes: long lotus almonds, hooded
    look = E["look"]
    lid = E.get("lid")
    out.append(eye(36, -6, 15.0, mood=E["eyes"], look=look, side=-1, seed=pen.s(), skin=SK, skin_d=SK_D, bags=1,
                   squash=0.6, lash=5.6, lid=lid))
    out.append(eye(104, -8, 10.0, mood=E["eyes"], look=look, side=1, seed=pen.s(), skin=SK, skin_d=SK_D, bags=1,
                   squash=0.6, lash=4.6, lid=lid))

    # ---- tilak (Vaishnava namam): pale U with a crimson centre line
    out.append(ink([(62, -100), (66, -74), (72, -54)], w=5.0, col=C.LILAC_L, seed=pen.s(), taper=(0.05, 0.5)))
    out.append(ink([(86, -100), (82, -74), (76, -54)], w=5.0, col=C.LILAC_L, seed=pen.s(), taper=(0.05, 0.5)))
    out.append(ink([(74, -100), (74, -74), (74, -58)], w=4.2, col=C.RED, seed=pen.s(), taper=(0.05, 0.6)))

    # ---- nose: long and straight, pointing screen-right
    nose = np.array([(84, -14), (94, 10), (108, 30), (124, 46), (132, 56), (128, 66), (116, 68), (106, 66),
                     (96, 70), (88, 60), (84, 30)], float)
    out.append(blob(nose, SK, seed=pen.s()))
    out.append(clipped(nose, [blob(np.array([(90, 40), (108, 50), (110, 70), (92, 76), (84, 56)]), SK_D, seed=pen.s()),
                              blob(np.array([(92, -2), (100, 14), (116, 32), (126, 46), (118, 44), (100, 24)]), SK_L,
                                   seed=pen.s())]))
    out.append(ink([(86, -10), (96, 12), (110, 32), (126, 47), (134, 57), (129, 66), (118, 68)], w=4.2, seed=pen.s(),
                   taper=(0.35, 0.2)))
    out.append(ink([(108, 66), (98, 72), (90, 64), (90, 54)], w=3.6, seed=pen.s(), taper=(0.2, 0.45)))
    out.append(path_el(ellipse_pts(114, 63, 4.5, 2.2, n=8, rot=-0.2), INK))

    # ---- cheek and jaw marks
    out.append(fine(_w(np.array([(84, 74), (76, 90), (74, 104)]), drop), w=2.0, seed=pen.s()))
    out.append(ticks([(20, 40), (40, 50), (0, 30), (56, 30)], length=5, angle=70, seed=pen.s()))
    out.append(fine(_w(np.array([(-20, 110), (14, 132), (50, 142)]), drop), w=1.8, seed=pen.s()))

    # ---- mouth
    m = E["mouth"]
    if m in ("calm", "firm", "smile"):
        if m == "calm":
            line = [(66, 92), (80, 95), (96, 94), (108, 89)]
        elif m == "firm":
            line = [(68, 95), (82, 96), (98, 95), (108, 93)]
        else:
            line = [(60, 86), (76, 95), (96, 95), (110, 86)]
        out.append(ink(line, w=4.2, seed=pen.s(), taper=(0.25, 0.25)))
        # full lower lip as a soft lit shape and a fine stroke
        lip = np.array([(76, 102), (86, 105), (94, 102), (91, 108), (80, 109)], float)
        out.append(blob(lip, C.RED, op=0.5, seed=pen.s()))
        out.append(fine([(76, 110), (86, 114), (96, 110)], w=1.8, seed=pen.s()))
        out.append(fine([(82, 84), (88, 80), (96, 83)], w=1.8, seed=pen.s()))
        if m == "smile":
            out.append(fine([(56, 80), (54, 90), (58, 98)], w=2.0, seed=pen.s()))
            out.append(ticks([(112, 84)], length=6, angle=-60, seed=pen.s(), fine_ink=False, w=2.2))
    else:
        if m == "speak":
            up = [(64, 92), (80, 88), (98, 88), (110, 90)]
            lo = [(66, 96), (80, 112), (98, 112), (108, 96)]
            tu, tl = 6, 5
        else:  # "o"
            up = [(76, 92), (86, 88), (98, 89), (104, 93)]
            lo = [(76, 96), (86, 110), (98, 110), (104, 96)]
            tu, tl = 4, 3
        up = _w(np.array(up, float), drop)
        lo = _w(np.array(lo, float), drop)
        out.append(open_mouth(up, lo, seed=pen.s(), teeth_up=tu, teeth_low=tl, gums=False, w=4.0, lip_col=SK_D, skin=SK))

    if crown_on:
        out.append(jata())
    return "".join(out)


BOX = (-180, -270, 170, 270)
