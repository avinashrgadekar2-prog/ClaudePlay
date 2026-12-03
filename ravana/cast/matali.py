"""Matali, Indra's charioteer (invented design in the old-cartoon style).
Silhouette: small, wiry and old; a huge forked white beard down to the belly, a tall crimson turban
with a white plume, a big hooked nose, white bushy brows. Bronze skin.
Faces screen-left in 3/4. Light from the upper right; only the far strip of the face is in shade.
"""
import math

import numpy as np

from kit.ink import (INK, FINE, P, Pen, blob, clipped, crspline, ellipse_pts, fine, halfplane, ink,
                     jaw_warp, outline, path_el, shape, sparkle, ticks, dots)
from kit.parts import eye, brow, open_mouth, barbed
from kit import palette as C

NECK = (0.0, 166.0)
MOUTH_Y = 104.0
CHIN_Y = 150.0

SKULL = [
    (20, -130), (-40, -132), (-84, -110), (-104, -70), (-108, -30), (-102, 0), (-108, 30), (-104, 70),
    (-96, 110), (-70, 150), (-20, 152), (30, 122), (64, 70), (84, 10), (92, -50), (80, -100), (54, -124),
]

EXPR = {
    "neutral": dict(eyes="neutral", look=(-0.5, 0.0), brows=(0, 0), mouth="shut", drop=0),
    "blink": dict(eyes="blink", look=(-0.5, 0.0), brows=(0, 0), mouth="shut", drop=0),
    "squint": dict(eyes="squint", look=(0, 0), brows=(-8, -10), mouth="shut", drop=0),
    "shock": dict(eyes="shock", look=(0.2, -0.2), brows=(24, 22), mouth="gape", drop=44),
    "shout": dict(eyes="anger", look=(-0.8, 0.0), brows=(-10, -12), mouth="shout", drop=50),
    "grimace": dict(eyes="fear", look=(0.6, 0.0), brows=(16, 4), mouth="grimace", drop=8),
}


def _w(pts, drop):
    return jaw_warp(pts, MOUTH_Y, CHIN_Y, drop, cx=-50)


def white_brow(pts, w, seed):
    return brow(pts, w=w + 3.2, seed=seed, hairs=True, col=INK, bushy=2) + brow(pts, w=w, seed=seed, hairs=True,
                                                                                  col=C.LILAC_L, bushy=2)


def turban(pen):
    out = []
    body = np.array([(-112, -96), (-108, -160), (-86, -214), (-46, -252), (0, -270), (40, -292), (70, -322),
                     (80, -288), (98, -224), (112, -150), (100, -96), (40, -112), (-40, -116)], float)
    out.append(blob(body, C.RED, seed=pen.s()))
    wraps = [path_el(halfplane(80, (-60, -300)), C.RED_D)]
    for k in range(5):
        y = -120 - k * 34
        wraps.append(ink([(-120, y + 18), (-40, y - 10 - k * 4), (40, y - 18 - k * 6), (120, y - 8)], w=3.2, col=C.RED_D,
                         seed=pen.s(), taper=(0.1, 0.1)))
        wraps.append(ink([(-120, y + 24), (-40, y - 4 - k * 4), (40, y - 12 - k * 6), (120, y - 2)], w=2.0, col=FINE,
                         op=0.6, seed=pen.s(), taper=(0.2, 0.2)))
    out.append(clipped(body, wraps))
    out.append(outline(body, w=4.0, seed=pen.s(), breaks=3))
    # gold band and jewel
    band = np.array([(-114, -100), (-40, -122), (40, -118), (104, -100), (106, -84), (40, -100), (-40, -104), (-114, -82)])
    out.append(shape(band, C.GOLD, w=3.2, seed=pen.s(), breaks=2))
    # white egret plume
    plume = np.array([(-74, -160), (-96, -230), (-120, -300), (-126, -340), (-104, -300), (-80, -236), (-62, -170)], float)
    out.append(shape(plume, C.LILAC_L, w=3.0, seed=pen.s(), breaks=2))
    out.append(ticks([(-100, -260), (-110, -290), (-90, -230), (-116, -318)], length=8, angle=200, seed=pen.s()))
    jewel = ellipse_pts(-70, -150, 17, 20, n=12)
    out.append(shape(jewel, C.GOLD, w=3, seed=pen.s(), breaks=1))
    out.append(shape(ellipse_pts(-70, -150, 9, 11, n=10), C.TEAL, w=2.2, seed=pen.s(), breaks=1))
    out.append(sparkle(-64, -156, r=9, seed=pen.s()))
    return "".join(out)


def head(expr="neutral"):
    E = EXPR[expr]
    pen = Pen("matali.head")
    drop = E["drop"]
    skull = _w(np.array(SKULL, float), drop)
    out = []

    # ---- neck (stringy)
    neck = np.array([(-56, 120), (40, 108), (44, 230), (-46, 236)], float)
    out.append(blob(neck, C.SKIN, seed=pen.s()))
    out.append(clipped(neck, [path_el(np.array([(-80, 100), (80, 100), (80, 170), (-80, 176)]), C.SKIN_D)]))
    out.append(ink([(-44, 140), (-40, 236)], w=3.4, seed=pen.s()))
    out.append(ink([(38, 120), (42, 230)], w=3.6, seed=pen.s()))
    out.append(fine([(-10, 170), (-4, 220)], w=1.8, seed=pen.s()))
    out.append(fine([(14, 166), (18, 214)], w=1.8, seed=pen.s()))

    # ---- big ear (right side)
    ear = np.array([(62, -40), (92, -56), (116, -36), (120, 6), (110, 50), (86, 70), (66, 56)], float)
    out.append(blob(ear, C.SKIN, seed=pen.s()))
    out.append(blob(np.array([(74, -30), (102, -36), (106, 4), (96, 40), (78, 46), (72, 10)]), C.SKIN_D, seed=pen.s()))
    out.append(outline(ear, w=3.8, seed=pen.s(), closed=False, breaks=2))
    out.append(fine([(86, -24), (98, -4), (94, 24), (82, 34)], w=2.2, seed=pen.s()))
    out.append(ticks([(110, 30), (114, 14), (104, 46)], length=5, angle=0, seed=pen.s()))

    # ---- skull
    out.append(blob(skull, C.SKIN, jit=1.0, seed=pen.s()))
    shade = [path_el(halfplane(84, (-92, -140)), C.SKIN_D)]
    shade.append(blob(np.array([(30, -110), (70, -90), (84, -40), (60, -60)]), C.SKIN_L, seed=pen.s()))
    shade.append(blob(np.array([(-20, 30), (30, 20), (50, 60), (-10, 80)]), C.SKIN_D, op=0.6, seed=pen.s()))
    out.append(clipped(skull, shade))
    out.append(outline(skull, w=4.2, seed=pen.s(), breaks=4))
    # wrinkles: forehead, crow's feet, sunken cheek
    for k in range(3):
        y = -64 - k * 13 - E["brows"][1] * 0.4
        out.append(fine([(-100, y + 6), (-60, y - 2), (-10, y - 2), (30, y + 4)], w=1.9, seed=pen.s()))
    out.append(ticks([(4, -24), (8, -12), (6, 0)], length=8, angle=0, seed=pen.s()))
    out.append(fine([(0, 30), (-8, 60), (-2, 90)], w=2.2, seed=pen.s()))

    # ---- white bushy brows
    bl, br = E["brows"]
    far_b = [(-104, -42 - bl * 0.6), (-86, -50 - bl), (-66, -48 - bl * 0.9)]
    near_b = [(-56, -48 - br * 0.9), (-24, -58 - br), (14, -50 - br * 0.6)]
    if expr == "shout":
        far_b = [(-104, -54), (-86, -44), (-66, -34)]
        near_b = [(-56, -32), (-24, -48), (14, -62)]
    out.append(white_brow(far_b, 7.0, pen.s()))
    out.append(white_brow(near_b, 8.5, pen.s()))

    # ---- eyes
    look = E["look"]
    out.append(eye(-88, -16, 8.5, mood=E["eyes"], look=look, side=-1, seed=pen.s(), bags=3, lash=4.4))
    out.append(eye(-30, -16, 11.0, mood=E["eyes"], look=look, side=1, seed=pen.s(), bags=3, lash=5.0))

    # ---- hooked nose
    nose = np.array([(-74, -26), (-94, 0), (-122, 26), (-144, 54), (-150, 76), (-138, 88), (-120, 82), (-104, 88),
                     (-88, 78), (-76, 50)], float)
    out.append(blob(nose, C.SKIN, seed=pen.s()))
    out.append(clipped(nose, [path_el(halfplane(84, (-122, -10)), C.SKIN_D),
                              blob(np.array([(-84, -10), (-96, 10), (-112, 30), (-100, 30)]), C.SKIN_L, seed=pen.s())]))
    out.append(ink([(-76, -22), (-96, 2), (-124, 28), (-146, 56), (-152, 76), (-140, 88), (-124, 84)], w=4.2,
                   seed=pen.s(), taper=(0.3, 0.2)))
    out.append(ink([(-110, 86), (-96, 90), (-84, 80), (-80, 64)], w=3.6, seed=pen.s(), taper=(0.2, 0.4)))
    out.append(path_el(ellipse_pts(-118, 80, 5, 2.6, n=8), INK))

    # ---- mouth (inside the beard)
    m = E["mouth"]
    if m == "shut":
        out.append(ink([(-108, 106), (-84, 110), (-56, 106)], w=4.0, seed=pen.s()))
    else:
        if m == "gape":
            up = [(-110, 104), (-92, 100), (-66, 100), (-50, 104)]
            lo = [(-110, 108), (-94, 136), (-66, 140), (-50, 110)]
        elif m == "shout":
            up = [(-118, 102), (-96, 96), (-64, 96), (-42, 102)]
            lo = [(-116, 108), (-96, 140), (-64, 146), (-44, 110)]
        else:  # grimace: teeth clenched, wide
            up = [(-118, 104), (-96, 100), (-62, 100), (-36, 98)]
            lo = [(-116, 110), (-96, 118), (-62, 118), (-38, 104)]
        up = _w(np.array(up, float), drop)
        lo = _w(np.array(lo, float), drop)
        out.append(open_mouth(up, lo, seed=pen.s(), teeth_up=5, teeth_low=4, gums=True, w=4.0,
                              lip_col=C.SKIN_D, skin=C.SKIN))
        # an old man's gap: blank out one upper tooth
        out.append(path_el(ellipse_pts(up[1][0] + 8, up[1][1] + 6, 5, 6, n=8), C.MOUTH))

    # ---- forked white beard, hanging from the cheeks and the jaw
    beard = np.array([(-112, 112), (-96, 128), (-70, 134), (-40, 128), (-14, 112), (10, 80), (30, 60), (50, 90),
                      (46, 160), (20, 230), (-4, 300), (-4, 358), (-34, 306), (-68, 252), (-96, 310), (-132, 362),
                      (-130, 296), (-126, 230), (-122, 170)], float)
    beard = _w(beard, drop)
    out.append(barbed(beard, C.LILAC_L, seed=pen.s(), barbs=24, length=8, edge=(0.4, 1.0)))
    out.append(clipped(beard, [path_el(halfplane(84, (-110, 100)), C.LILAC),
                               blob(_w(np.array([(20, 90), (44, 110), (40, 170), (10, 200)]), drop), C.LILAC, seed=pen.s())]))
    out.append(outline(beard, w=3.8, seed=pen.s(), breaks=4))
    for k in range(7):
        x0 = -110 + k * 20
        out.append(fine(_w(np.array([(x0, 150), (x0 - 4, 200 + k * 4), (x0 - 10 - k, 250)]), drop), w=1.8, seed=pen.s()))
    # drooping moustache over the upper lip
    mu = np.array([(-130, 98), (-112, 88), (-90, 86), (-70, 88), (-46, 92), (-28, 104), (-24, 126), (-40, 114),
                   (-64, 102), (-90, 100), (-116, 104), (-132, 124), (-140, 112)], float)
    out.append(barbed(mu, C.LILAC_L, seed=pen.s(), barbs=10, length=6, edge=(0.5, 1.0)))
    out.append(outline(mu, w=3.4, seed=pen.s(), breaks=2))
    out.append(fine([(-112, 94), (-90, 92), (-60, 96)], w=1.6, seed=pen.s()))

    out.append(turban(pen))
    return "".join(out)


BOX = (-200, -350, 160, 380)
