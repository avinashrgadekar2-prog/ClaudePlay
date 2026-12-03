"""Rama, drawn divine rather than comic: a smooth oval face, large calm lotus eyes, fine arched brows, a small
straight nose, small crimson lips with a faint smile, the Vaishnava tilak, blue skin, black hair in a topknot
with long locks to the shoulders, and a thin gold halo. The caricature in this film goes on Ravana.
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
MOUTH_Y = 90.0
CHIN_Y = 130.0

# smooth oval in 3/4: gentle forehead, a short straight nose in the profile, soft rounded chin and jaw
FACE = [
    (-100, -96), (-70, -122), (-20, -134), (40, -130), (80, -112), (98, -82), (102, -48), (100, -22), (104, 2),
    (111, 26), (116, 42), (113, 51), (104, 55), (105, 66), (107, 78), (103, 86), (104, 94), (99, 106), (87, 119),
    (64, 130), (30, 132), (-10, 114), (-48, 80), (-82, 36), (-102, -20),
]

EXPR = {
    "calm": dict(eyes="neutral", lid=0.32, look=(0.5, 0.1), brows=(0, 0), mouth="calm", drop=0),
    "blink": dict(eyes="blink", look=(0.45, 0), brows=(0, 0), mouth="calm", drop=0),
    "aim": dict(eyes="neutral", lid=0.38, look=(0.95, 0.0), brows=(-3, -2), mouth="firm", drop=0),
    "resolve": dict(eyes="neutral", lid=0.36, look=(0.9, 0.0), brows=(-6, -5), mouth="firm", drop=0),
    "surprise": dict(eyes="neutral", lid=0.16, look=(0.6, -0.1), brows=(12, 10), mouth="o", drop=8),
    "speak": dict(eyes="neutral", lid=0.28, look=(0.7, 0.0), brows=(4, 3), mouth="speak", drop=8),
    "smile": dict(eyes="joy", lid=0.48, look=(0.5, 0.0), brows=(3, 3), mouth="smile", drop=0),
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


def halo(pen=None):
    """thin gold halo ring with small petal ticks, centred behind the head"""
    pen = pen or Pen("rama.halo")
    out = []
    cx, cy, r = -6, -58, 196
    ring = ellipse_pts(cx, cy, r, r, n=60)
    out.append(ink(np.vstack([ring, ring[:2]]), w=11, col=C.GOLD_D, op=0.9, seed=pen.s(), taper=(0.01, 0.01), press=0.05,
                   wob=0.3))
    out.append(ink(np.vstack([ring, ring[:2]]), w=6, col=C.GOLD_L, seed=pen.s(), taper=(0.01, 0.01), press=0.05, wob=0.3))
    for k in range(36):
        a = k / 36 * 2 * math.pi
        p0 = (cx + math.cos(a) * (r + 10), cy + math.sin(a) * (r + 10))
        p1 = (cx + math.cos(a) * (r + 26), cy + math.sin(a) * (r + 26))
        out.append(ink([p0, p1], w=5 if k % 2 == 0 else 3, col=C.GOLD, seed=pen.s(), taper=(0.1, 0.8), press=0.2))
    return "".join(out)


def head(expr="calm", crown_on=True, halo_on=True):
    E = EXPR[expr]
    pen = Pen("rama.head")
    drop = E["drop"]
    face = _w(np.array(FACE, float), drop)
    out = [halo()] if halo_on else []
    out.append(hair_back())

    # ---- neck: long and smooth
    neck = np.array([(-32, 104), (32, 118), (42, 240), (-38, 244)], float)
    neck[:2] = _w(neck[:2], drop * 0.6)
    out.append(blob(neck, SK, seed=pen.s()))
    out.append(clipped(neck, [path_el(np.array([(-80, 100), (90, 100), (90, 166 + drop * 0.5), (-80, 160 + drop * 0.5)]), SK_D),
                              path_el(halfplane(104, (-22, 150)), SK_D)]))
    out.append(ink([(-30, 122 + drop * 0.4), (-38, 244)], w=3.6, seed=pen.s()))
    out.append(ink([(34, 130 + drop * 0.6), (42, 240)], w=3.8, seed=pen.s()))

    # ---- face mass: clean, no stubble, no folds
    out.append(blob(face, SK, jit=0.6, seed=pen.s()))
    shade = [path_el(halfplane(112, (-4, -120)), SK_D)]
    shade.append(blob(_w(np.array([(-20, 104), (20, 124), (60, 132), (86, 120), (70, 142), (0, 148), (-30, 126)]), drop),
                      SK_D, op=0.8, seed=pen.s()))
    shade.append(blob(np.array([(58, -112), (92, -96), (100, -56), (82, -60), (66, -90)]), SK_L, seed=pen.s()))
    shade.append(blob(ellipse_pts(52, 38, 16, 8, n=12, rot=-0.35), SK_L, op=0.45, seed=pen.s()))
    shade.append(blob(_w(np.array([(72, 106), (92, 100), (92, 116), (78, 122)]), drop), SK_L, seed=pen.s()))
    out.append(clipped(face, shade))
    out.append(outline(face, w=4.0, seed=pen.s(), breaks=4))

    # ---- ear + gold drop with a pearl
    ear = np.array([(-34, -16), (-54, -22), (-68, -6), (-70, 24), (-60, 48), (-42, 54), (-32, 44)], float)
    out.append(blob(ear, SK, seed=pen.s()))
    out.append(blob(np.array([(-44, -6), (-60, -4), (-60, 22), (-52, 38), (-42, 40), (-38, 12)]), SK_D, seed=pen.s()))
    out.append(outline(ear, w=3.6, seed=pen.s(), closed=False, breaks=2))
    out.append(fine([(-48, 0), (-56, 12), (-52, 28)], w=2.0, seed=pen.s()))
    out.append(ink([(-46, 56), (-46, 72)], w=3.4, col=C.GOLD, seed=pen.s()))
    out.append(shape(ellipse_pts(-46, 76, 6, 5, n=10), C.GOLD, w=2.2, seed=pen.s(), breaks=1))
    out.append(shape(ellipse_pts(-46, 90, 7, 8, n=10), C.LILAC_L, w=2.2, seed=pen.s(), breaks=1))
    out.append(sparkle(-42, 86, r=6, seed=pen.s()))

    # ---- brows: fine, long, gently arched (no hair ticks)
    bl, br = E["brows"]
    near_b = [(6, -32 - bl * 0.6), (36, -46 - bl), (72, -40 - bl * 0.8)]
    far_b = [(86, -42 - br * 0.8), (98, -46 - br), (108, -40 - br * 0.6)]
    out.append(brow(near_b, w=4.4, seed=pen.s(), hairs=False))
    out.append(brow(far_b, w=3.4, seed=pen.s(), hairs=False))

    # ---- eyes: large lotus almonds, calm, no bags
    look = E["look"]
    lid = E.get("lid")
    out.append(eye(42, -8, 21.0, mood=E["eyes"], look=look, side=-1, seed=pen.s(), skin=SK, skin_d=SK_D, bags=0,
                   squash=0.6, lash=5.4, lid=lid))
    out.append(eye(97, -10, 11.5, mood=E["eyes"], look=look, side=1, seed=pen.s(), skin=SK, skin_d=SK_D, bags=0,
                   squash=0.6, lash=4.2, lid=lid))

    # ---- tilak (Vaishnava namam): pale U with a crimson centre line
    out.append(ink([(60, -104), (63, -80), (70, -60)], w=4.6, col=C.LILAC_L, seed=pen.s(), taper=(0.05, 0.5)))
    out.append(ink([(84, -104), (81, -80), (74, -60)], w=4.6, col=C.LILAC_L, seed=pen.s(), taper=(0.05, 0.5)))
    out.append(ink([(72, -104), (72, -80), (72, -64)], w=4.0, col=C.RED, seed=pen.s(), taper=(0.05, 0.6)))

    # ---- nose: short and straight, one shade plane and a nostril
    out.append(clipped(face, [blob(np.array([(96, 34), (108, 46), (104, 54), (96, 52)]), SK_D, op=0.6, seed=pen.s())]))
    out.append(fine([(92, -4), (96, 18), (98, 34)], w=1.8, seed=pen.s()))
    out.append(ink([(96, 50), (102, 55), (108, 52)], w=2.6, seed=pen.s(), taper=(0.3, 0.3)))
    out.append(path_el(ellipse_pts(103, 50, 3.4, 1.8, n=8, rot=-0.2), INK))

    # ---- mouth: small crimson bow lips
    m = E["mouth"]
    if m in ("calm", "firm", "smile"):
        lift = {"calm": 2, "firm": 0, "smile": 6}[m]
        upper = np.array([(78, 84 - lift * 0.4), (86, 80), (92, 83), (97, 80), (104, 84), (96, 87), (85, 87)], float)
        lower = np.array([(80, 88), (102, 87), (98, 95), (89, 98), (82, 95)], float)
        out.append(blob(upper, C.RED, seed=pen.s()))
        out.append(blob(lower, C.RED, seed=pen.s()))
        out.append(blob(np.array([(86, 90), (96, 90), (94, 93), (88, 94)]), C.SAFFRON_L, op=0.7, seed=pen.s()))
        out.append(ink([(76, 85 - lift), (84, 87), (92, 88), (104, 86)], w=2.8, seed=pen.s(), taper=(0.3, 0.3)))
        out.append(fine([(84, 100), (90, 102), (96, 100)], w=1.6, seed=pen.s()))
        if m == "smile":
            out.append(fine([(72, 78), (70, 86), (73, 92)], w=1.8, seed=pen.s()))
    else:
        if m == "speak":
            up = [(76, 86), (86, 83), (96, 83), (104, 86)]
            lo = [(77, 89), (86, 100), (96, 100), (103, 89)]
            tu, tl = 5, 4
        else:  # "o"
            up = [(82, 86), (89, 82), (96, 83), (101, 87)]
            lo = [(82, 90), (89, 102), (96, 102), (101, 90)]
            tu, tl = 3, 2
        up = _w(np.array(up, float), drop)
        lo = _w(np.array(lo, float), drop)
        out.append(open_mouth(up, lo, seed=pen.s(), teeth_up=tu, teeth_low=tl, gums=False, w=3.0, lip_col=C.RED, skin=SK))

    if crown_on:
        out.append(jata())
    return "".join(out)


BOX = (-240, -290, 230, 270)
