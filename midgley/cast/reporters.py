"""The press. Two original caricatures, both facing screen-right toward Midgley.

GUS (huge): pear-shaped newsman, gold plaid suit, dark fedora with a press card,
  tiny eyes, button nose, enormous jowls and double chin, stubble, a cigar.
PIP (short): little photographer, cobalt tweed flat cap, giant walrus moustache,
  red knit sweater vest, box camera and a flash-powder pan held high.
"""
import math

import numpy as np

from kit.ink import (INK, FINE, K, P, Pen, blob, clipped, crspline, dash_row, dots, ellipse_pts, fine, halfplane,
                     ink, jaw_warp, outline, path_el, shape, sparkle, ticks, scatter_in, RNG)
from kit.parts import eye, brow, open_mouth, barbed, hand
from kit import palette as C


def _stubble(poly, n, seed):
    return ticks(scatter_in(poly, n, seed=seed), length=4, angle=100, seed=seed + 1, w=1.5)


# ================================================================== GUS
GUS_NECK = (10, 196)
GUS_EXPR = {
    "neutral": dict(eyes="neutral", look=(0.5, 0), brows=(0, 0), mouth="cigar", drop=0),
    "blink": dict(eyes="blink", look=(0.5, 0), brows=(0, 0), mouth="cigar", drop=0),
    "shock": dict(eyes="shock", look=(0.4, 0), brows=(24, 24), mouth="shock", drop=40),
    "grimace": dict(eyes="anger", look=(0.6, 0.1), brows=(-10, -10), mouth="grimace", drop=6),
}
GUS_SKULL = [(-40, -118), (40, -124), (104, -104), (140, -60), (152, -10), (160, 40), (162, 86), (146, 122), (112, 150),
             (60, 170), (0, 176), (-60, 164), (-108, 132), (-138, 84), (-150, 20), (-144, -40), (-112, -92)]


def gus_head(expr="neutral"):
    E = GUS_EXPR[expr]
    pen = Pen("gus.head")
    drop = E["drop"]
    W = lambda pts: jaw_warp(np.asarray(pts, float), 84, 176, drop, cx=80)
    out = []
    neck = np.array([(-70, 120), (90, 130), (96, 230), (-76, 230)], float)
    out.append(blob(neck, C.SKIN_D, seed=pen.s()))
    # ear
    ear = np.array([(-130, -10), (-160, -16), (-172, 16), (-160, 50), (-134, 56)], float)
    out.append(shape(ear, C.SKIN, w=3.8, seed=pen.s(), breaks=2))
    out.append(fine([(-150, 4), (-158, 22), (-146, 40)], w=2.2, seed=pen.s()))
    skull = W(GUS_SKULL)
    out.append(blob(skull, C.SKIN, seed=pen.s(), jit=1.1))
    sh = [path_el(halfplane(-66, (112, -100)), C.SKIN_D),
          blob(W([(-80, 130), (0, 150), (90, 146), (150, 116), (150, 190), (-90, 190)]), C.SKIN_D, seed=pen.s()),
          blob(np.array([(-120, -40), (-60, -60), (-40, -20), (-110, 10)]), C.SKIN_L, seed=pen.s())]
    out.append(clipped(skull, sh))
    out.append(outline(skull, w=4.6, seed=pen.s(), breaks=4))
    # jowl lobes + double chin
    out.append(ink(W([(140, 70), (148, 108), (132, 138)]), w=3.8, seed=pen.s()))
    out.append(ink(W([(-120, 90), (-110, 130), (-80, 150)]), w=3.6, seed=pen.s()))
    out.append(fine(W([(-20, 158), (30, 166), (80, 160)]), w=2.2, seed=pen.s()))
    out.append(ink(W([(-50, 182), (20, 194), (90, 184)]), w=3.6, seed=pen.s()))
    out.append(fine(W([(-30, 200), (30, 210), (80, 202)]), w=2.0, seed=pen.s()))
    out.append(_stubble(W([(-110, 70), (150, 70), (150, 170), (-110, 170)]), 70, pen.s()))
    # brows (bushy)
    bl, br = E["brows"]
    near_b = [(8, -32 - bl), (40, -44 - bl), (72, -36 - bl * 0.8)]
    far_b = [(96, -34 - br * 0.8), (118, -42 - br), (138, -32 - br)]
    if expr == "grimace":
        near_b = [(8, -46), (40, -36), (72, -22)]
        far_b = [(96, -22), (118, -34), (138, -40)]
    out.append(brow(near_b, w=7.0, seed=pen.s(), bushy=1))
    out.append(brow(far_b, w=6.0, seed=pen.s(), bushy=1))
    out.append(eye(40, -6, 9, mood=E["eyes"], look=E["look"], side=-1, seed=pen.s(), bags=3, lash=5))
    out.append(eye(114, -8, 7, mood=E["eyes"], look=E["look"], side=1, seed=pen.s(), bags=2, lash=4.5))
    # button nose
    nose = np.array([(78, 12), (106, 6), (128, 26), (126, 50), (100, 58), (76, 48)], float)
    out.append(blob(nose, C.SKIN, seed=pen.s()))
    out.append(clipped(nose, [blob(np.array([(70, 36), (130, 36), (130, 64), (70, 64)]), C.SKIN_D, seed=pen.s()),
                              blob(np.array([(96, 12), (114, 14), (116, 26), (100, 26)]), C.SKIN_L, seed=pen.s())]))
    out.append(outline(nose, w=4.0, seed=pen.s(), breaks=2))
    out.append(path_el(ellipse_pts(92, 48, 5, 3, n=8), INK))
    out.append(path_el(ellipse_pts(116, 46, 4, 2.6, n=8), INK))
    out.append(dots([(100, 24), (108, 30), (92, 30), (118, 34)], r=1.2, seed=pen.s()))
    # nose-to-jowl folds
    out.append(ink(W([(74, 44), (52, 74), (46, 110), (56, 136)]), w=3.8, seed=pen.s()))
    out.append(fine(W([(132, 50), (146, 80), (146, 104)]), w=2.2, seed=pen.s()))
    m = E["mouth"]
    if m in ("cigar", "grimace"):
        line = W([(62, 88), (90, 92), (120, 90), (134, 84)])
        if m == "grimace":
            up = W([(56, 84), (80, 80), (110, 80), (138, 82)])
            lo = W([(58, 92), (82, 98), (112, 98), (136, 90)])
            out.append(open_mouth(up, lo, seed=pen.s(), teeth_up=8, teeth_low=8, gums=False, w=4.0))
        else:
            out.append(ink(line, w=4.4, seed=pen.s()))
            out.append(fine(W([(74, 104), (96, 110), (118, 104)]), w=2.2, seed=pen.s()))
            # cigar stub in the corner of the mouth, ember, ash
            cig = np.array([(124, 80), (196, 66), (200, 80), (128, 94)], float)
            out.append(shape(cig, C.GOLD_D, w=3.2, seed=pen.s(), smooth=False))
            out.append(path_el(np.array([(150, 76), (160, 74), (162, 88), (152, 90)]), C.RED))
            out.append(shape(np.array([(196, 66), (212, 64), (214, 78), (200, 80)]), C.LILAC_D, w=2.4, seed=pen.s(), smooth=False))
            out.append(path_el(ellipse_pts(214, 71, 3, 6, n=6), C.RED))
            out.append(ticks([(170, 76), (182, 74), (140, 84)], length=5, angle=80, seed=pen.s()))
    else:
        up = W([(64, 86), (88, 80), (116, 82), (134, 88)])
        lo = W([(62, 92), (84, 126), (116, 126), (132, 94)])
        out.append(open_mouth(up, lo, seed=pen.s(), teeth_up=6, teeth_low=6, gums=False, w=4.2))
    # fedora: crown, red band, press card, wide brim
    crown = np.array([(-124, -94), (-116, -176), (-66, -208), (40, -214), (112, -188), (132, -98)], float)
    out.append(blob(crown, C.COBALT_D, seed=pen.s()))
    out.append(clipped(crown, [path_el(halfplane(-75, (30, -200)), "#14205a"),
                               dash_row([(-100, -150), (0, -170), (110, -150)], spacing=12, length=6, w=1.8, ang=70,
                                        col=C.COBALT_L, op=0.5, seed=pen.s())]))
    out.append(outline(crown, w=4.2, seed=pen.s(), breaks=3))
    out.append(fine([(-40, -196), (0, -184), (50, -196)], w=2.4, seed=pen.s()))
    band = np.array([(-122, -102), (130, -106), (128, -130), (-120, -126)], float)
    out.append(shape(band, C.RED, w=3.0, seed=pen.s(), smooth=False))
    card = np.array([(58, -156), (112, -164), (118, -116), (64, -108)], float)
    out.append(shape(card, C.LILAC_L, w=2.8, seed=pen.s(), smooth=False))
    out.append(f'<text x="0" y="0" transform="translate(66,-124) rotate(-8)" font-family="DejaVu Sans" '
               f'font-weight="bold" font-size="13" fill="{INK}">PRESS</text>')
    brim = np.array([(-204, -86), (-150, -110), (0, -118), (150, -110), (214, -82), (172, -66), (0, -76), (-172, -68)], float)
    out.append(shape(brim, C.COBALT_D, w=4.0, seed=pen.s()))
    out.append(clipped(brim, [path_el(np.array([(-220, -86), (230, -90), (230, -40), (-220, -40)]), "#14205a")]))
    # brim shadow over the forehead
    out.append(clipped(skull, [path_el(np.array([(-160, -80), (170, -84), (170, -58), (60, -50), (-160, -54)]), C.SKIN_D)]))
    return "".join(out)


GUS_HEAD_BOX = (-230, -240, 240, 240)


def _plaid(poly, x0, x1, y0, y1, seed):
    rng = RNG(seed)
    items = []
    for x in np.arange(x0, x1, 46):
        items.append(path_el(np.array([(x, y0), (x + 14, y0), (x + 14, y1), (x, y1)]), C.GOLD_D, 0.55))
        items.append(ink([(x + 30, y0), (x + 30 + rng.uniform(-3, 3), (y0 + y1) / 2), (x + 30, y1)], w=2.2, col=C.RED, op=0.8,
                         seed=int(rng.integers(1e9)), taper=(0.01, 0.01), press=0.1))
    for y in np.arange(y0, y1, 46):
        items.append(path_el(np.array([(x0, y), (x1, y), (x1, y + 14), (x0, y + 14)]), C.GOLD_D, 0.45))
        items.append(ink([(x0, y + 30), ((x0 + x1) / 2, y + 30 + rng.uniform(-3, 3)), (x1, y + 30)], w=2.2, col=C.RED,
                         op=0.8, seed=int(rng.integers(1e9)), taper=(0.01, 0.01), press=0.1))
    return clipped(poly, items)


NOTE_HAND = dict(  # holds the notepad: back of the hand, fingers over the pad edge
    palm=[(-30, -6), (30, -6), (42, 34), (38, 68), (-36, 70), (-42, 34)],
    fingers=[((-26, 64), 100, [18, 14, 11], [0, 30, 30], 19),
             ((-8, 68), 92, [20, 15, 11], [0, 30, 30], 20),
             ((10, 68), 86, [19, 14, 11], [0, 30, 30], 19),
             ((26, 62), 78, [15, 11, 9], [0, 30, 30], 16)],
    thumb=((-36, 26), 130, [18, 16, 12], [0, 10, 10], 21),
    back=True, knuckles=[(-24, 62), (-6, 66), (10, 66), (26, 60)], thumb_over=False,
    palm_shade=[(14, -10), (70, -10), (70, 100), (40, 100)],
)
PENCIL_HAND = dict(
    palm=[(-30, -6), (30, -6), (42, 34), (38, 66), (-36, 68), (-42, 34)],
    fingers=[((-26, 62), 140, [16, 13, 10], [0, -70, -60], 19, {"over": True}),
             ((-8, 66), 120, [18, 14, 10], [0, -76, -60], 20, {"over": True}),
             ((10, 66), 105, [17, 13, 10], [0, -78, -60], 19, {"over": True}),
             ((26, 60), 92, [14, 11, 9], [0, -78, -58], 16, {"over": True})],
    thumb=((-36, 28), 110, [18, 16, 12], [0, -10, -20], 21),
    back=True, knuckles=[(-24, 60), (-6, 64), (10, 64), (26, 58)], thumb_over=True,
)


def gus_body():
    pen = Pen("gus.body")
    out = []
    # stumpy legs
    for x in (-70, 60):
        leg = np.array([(x - 50, 400), (x + 50, 400), (x + 46, 560), (x - 46, 560)], float)
        out.append(blob(leg, C.GOLD, seed=pen.s()))
        out.append(_plaid(leg, x - 60, x + 60, 400, 570, pen.s()))
        out.append(outline(leg, w=4.0, seed=pen.s(), breaks=2, spline=False))
        shoe = np.array([(x - 52, 556), (x + 56, 554), (x + 84, 580), (x + 80, 596), (x - 54, 596)], float)
        out.append(shape(shoe, C.GOLD_D, w=3.8, seed=pen.s()))
        out.append(sparkle(x + 50, 572, r=7, seed=pen.s()))
    body = np.array([(-60, -6), (-150, 30), (-190, 120), (-214, 250), (-200, 380), (-130, 440), (0, 456), (130, 440),
                     (204, 370), (214, 240), (186, 110), (150, 30), (64, -6)], float)
    out.append(blob(body, C.GOLD, seed=pen.s()))
    out.append(_plaid(body, -230, 230, -20, 470, pen.s()))
    out.append(clipped(body, [path_el(halfplane(-100, (-120, 0)), C.GOLD_D, 0.0),
                              path_el(halfplane(96, (120, 0)), C.GOLD_D, 0.75)]))
    shirt = np.array([(-40, -2), (50, -2), (30, 170), (0, 240), (-26, 170)], float)
    out.append(blob(shirt, C.LILAC, seed=pen.s()))
    tie = np.array([(-6, 10), (12, 10), (22, 190), (4, 220), (-14, 190)], float)
    out.append(shape(tie, C.COBALT, w=3.0, seed=pen.s()))
    out.append(clipped(tie, [ink([(-20, 40 + k * 36), (30, 20 + k * 36)], w=5, col=C.RED, seed=pen.s()) for k in range(6)]))
    for side in (-1, 1):
        lap = np.array([(side * 40, -2), (side * 80, 20), (side * 70, 140), (0, 250), (side * 30, 160)], float)
        out.append(shape(lap, C.GOLD_D, w=3.6, seed=pen.s()))
    out.append(outline(body, w=4.6, seed=pen.s(), breaks=4))
    out.append(ticks([(-160, 300), (-150, 320), (150, 310), (160, 330), (0, 400), (30, 410)], length=12, angle=80, seed=pen.s()))
    for y in (300, 360):
        out.append(blob(ellipse_pts(4, y, 6, 6, n=8), C.LILAC_D, seed=pen.s()))
        out.append(ink(ellipse_pts(4, y, 6, 6, n=8), w=1.8, closed=True, seed=pen.s()))
    # arms: far arm down holding the notepad at the belly; near arm crossing with the pencil
    far_arm = np.array([(150, 40), (196, 120), (200, 230), (150, 250), (130, 220), (150, 140)], float)
    out.append(shape(far_arm, C.GOLD, w=4.0, seed=pen.s()))
    out.append(_plaid(far_arm, 120, 220, 30, 260, pen.s()))
    out.append(outline(far_arm, w=4.0, seed=pen.s(), breaks=2))
    pad = np.array([(70, 170), (190, 150), (200, 280), (80, 300)], float)
    out.append(shape(pad, C.LILAC_L, w=3.6, seed=pen.s(), smooth=False))
    for k in range(5):
        y = 196 + k * 18
        out.append(fine([(92, y + 4), (140, y - 4 + k), (182, y - 10)], w=1.6, seed=pen.s()))
    out.append(dash_row([(74, 172), (186, 152)], spacing=8, length=6, w=2.4, ang=90, col=INK, op=1, seed=pen.s()))
    out.append(f'<g transform="translate(170,230) rotate(-80)">{hand(NOTE_HAND, seed=31, lit=False)}</g>')
    near_arm = np.array([(-150, 40), (-196, 140), (-150, 230), (-60, 240), (40, 220), (40, 190), (-80, 180), (-120, 120)],
                        float)
    out.append(shape(near_arm, C.GOLD, w=4.2, seed=pen.s()))
    out.append(_plaid(near_arm, -210, 60, 30, 250, pen.s()))
    out.append(outline(near_arm, w=4.2, seed=pen.s(), breaks=3))
    out.append(ticks([(-150, 200), (-140, 210), (-160, 190)], length=10, angle=30, seed=pen.s()))
    return "".join(out)


GUS_BODY_BOX = (-240, -30, 300, 610)


def gus_pencil_hand():
    """separate part so the pencil can scribble. Local: wrist at (0, 0)."""
    pen = Pen("gus.pencil")
    out = []
    pencil = np.array([(-10, 40), (70, 120), (80, 112), (0, 30)], float)
    out.append(shape(pencil, C.GOLD, w=3.0, seed=pen.s(), smooth=False))
    out.append(path_el(np.array([(70, 120), (90, 134), (80, 112)]), C.SKIN_L))
    out.append(path_el(np.array([(84, 130), (90, 134), (86, 126)]), INK))
    out.append(path_el(np.array([(-10, 40), (0, 30), (-8, 22), (-18, 32)]), C.RED))
    out.append(hand(PENCIL_HAND, seed=41, lit=True))
    return "".join(out)


GUS_PENCIL_BOX = (-80, -20, 110, 150)


# ================================================================== PIP
PIP_NECK = (0, 150)
PIP_EXPR = {
    "neutral": dict(eyes="neutral", look=(0.5, 0), brows=(0, 0), drop=0),
    "squint": dict(eyes="squint", look=(0.5, 0), brows=(-8, -8), drop=0),
    "shock": dict(eyes="shock", look=(0.3, -0.2), brows=(20, 20), drop=36),
    "blink": dict(eyes="blink", look=(0.5, 0), brows=(0, 0), drop=0),
}
PIP_SKULL = [(-20, -100), (50, -104), (100, -80), (122, -30), (128, 30), (118, 80), (86, 116), (30, 132), (-30, 126),
             (-80, 96), (-104, 40), (-108, -20), (-80, -80)]


def pip_head(expr="neutral"):
    E = PIP_EXPR[expr]
    pen = Pen("pip.head")
    drop = E["drop"]
    W = lambda pts: jaw_warp(np.asarray(pts, float), 70, 132, drop, cx=60)
    out = []
    neck = np.array([(-40, 100), (60, 104), (64, 170), (-44, 170)], float)
    out.append(blob(neck, C.SKIN_D, seed=pen.s()))
    ear = np.array([(-92, -10), (-130, -24), (-146, 14), (-130, 54), (-94, 54)], float)
    out.append(shape(ear, C.SKIN, w=3.8, seed=pen.s(), breaks=2))
    out.append(blob(np.array([(-104, 0), (-130, -6), (-134, 20), (-122, 40), (-102, 36)]), C.SKIN_D, seed=pen.s()))
    out.append(fine([(-118, 0), (-128, 20), (-116, 36)], w=2.0, seed=pen.s()))
    skull = W(PIP_SKULL)
    out.append(blob(skull, C.SKIN, seed=pen.s()))
    out.append(clipped(skull, [path_el(halfplane(-66, (100, -60)), C.SKIN_D),
                               blob(W([(-60, 100), (90, 110), (90, 150), (-60, 150)]), C.SKIN_D, seed=pen.s())]))
    out.append(outline(skull, w=4.4, seed=pen.s(), breaks=3))
    out.append(_stubble(W([(-80, 60), (120, 60), (120, 130), (-80, 130)]), 40, pen.s()))
    bl, br = E["brows"]
    out.append(brow([(10, -26 - bl), (40, -36 - bl), (66, -28 - bl)], w=6.4, seed=pen.s(), bushy=1))
    out.append(brow([(88, -28 - br), (106, -34 - br), (122, -24 - br)], w=5.4, seed=pen.s(), bushy=1))
    out.append(eye(40, 0, 8, mood=E["eyes"], look=E["look"], side=-1, seed=pen.s(), bags=2, lash=4.6))
    out.append(eye(106, -2, 6.5, mood=E["eyes"], look=E["look"], side=1, seed=pen.s(), bags=2, lash=4.2))
    if expr == "squint":
        out.append(ticks([(10, 0), (8, 10), (130, 0), (132, 10)], length=8, angle=10, seed=pen.s(), fine_ink=False, w=2))
    # mouth only shows when the jaw drops below the moustache
    if drop > 0:
        up = W([(54, 76), (76, 72), (104, 72), (124, 78)])
        lo = W([(56, 82), (76, 112), (104, 112), (122, 84)])
        out.append(open_mouth(up, lo, seed=pen.s(), teeth_up=5, teeth_low=6, w=4.0))
    else:
        out.append(fine(W([(60, 110), (88, 116), (112, 110)]), w=2.2, seed=pen.s()))
    # bulb nose
    nose = ellipse_pts(92, 30, 30, 26, n=12)
    out.append(blob(nose, C.SKIN, seed=pen.s()))
    out.append(clipped(nose, [blob(np.array([(60, 40), (124, 36), (124, 60), (60, 60)]), C.SKIN_D, seed=pen.s()),
                              blob(ellipse_pts(100, 18, 9, 6, n=8), C.SKIN_L, seed=pen.s())]))
    out.append(outline(nose, w=4.0, seed=pen.s(), breaks=2))
    out.append(dots([(80, 22), (90, 30), (104, 34), (84, 38), (110, 24)], r=1.3, seed=pen.s()))
    # walrus moustache, solid black, barbed droop
    mu = np.array([(34, 56), (62, 48), (92, 52), (122, 50), (150, 62), (160, 92), (146, 104), (130, 88), (112, 96),
                   (92, 88), (70, 98), (48, 92), (30, 104), (22, 82)], float)
    if drop > 0:
        mu[:, 1] -= 6
    out.append(barbed(mu, INK, seed=pen.s(), barbs=16, length=9, edge=(0.3, 0.98)))
    out.append(ink([(60, 60), (90, 70), (120, 64)], w=2.2, col=C.COBALT_L, op=0.7, seed=pen.s()))
    # flat cap: cobalt tweed, brim shading the eyes
    cap = np.array([(-112, -24), (-108, -82), (-50, -122), (50, -128), (112, -100), (134, -52), (176, -42), (186, -24),
                    (120, -16), (-104, -12)], float)
    out.append(blob(cap, C.COBALT, seed=pen.s()))
    rows = [dash_row([(-100, y), (20, y - 14), (130, y - 4)], spacing=8, length=5, w=1.8, ang=60, col=C.COBALT_L,
                     op=0.65, seed=pen.s()) for y in (-100, -84, -68, -52, -36)]
    out.append(clipped(cap, rows + [path_el(halfplane(-72, (40, -120)), C.COBALT_D, 0.85)]))
    out.append(outline(cap, w=4.2, seed=pen.s(), breaks=3))
    out.append(ink([(-100, -30), (40, -40), (130, -40)], w=3.0, seed=pen.s()))
    out.append(blob(ellipse_pts(40, -124, 10, 5, n=8), C.COBALT_D, seed=pen.s()))
    out.append(clipped(skull, [path_el(np.array([(-120, -20), (180, -24), (180, -6), (-120, -2)]), C.SKIN_D)]))
    return "".join(out)


PIP_HEAD_BOX = (-160, -150, 200, 180)


def pip_body():
    pen = Pen("pip.body")
    out = []
    for x in (-40, 40):
        leg = np.array([(x - 34, 220), (x + 34, 220), (x + 32, 330), (x - 32, 330)], float)
        out.append(shape(leg, C.COBALT_D, w=3.8, seed=pen.s(), smooth=False))
        shoe = np.array([(x - 36, 324), (x + 40, 322), (x + 66, 344), (x + 60, 358), (x - 38, 358)], float)
        out.append(shape(shoe, INK, w=3.4, seed=pen.s()))
        out.append(sparkle(x + 40, 338, r=6, seed=pen.s()))
    body = np.array([(-50, -4), (-96, 20), (-112, 110), (-104, 236), (0, 250), (104, 236), (112, 110), (96, 20), (50, -4)], float)
    out.append(blob(body, C.LILAC, seed=pen.s()))
    vest = np.array([(-30, 4), (-92, 40), (-100, 120), (-96, 236), (0, 248), (96, 236), (100, 120), (92, 40), (30, 4),
                     (0, 90)], float)
    out.append(blob(vest, C.RED, seed=pen.s()))
    knit = [dash_row([(-110, y), (0, y + 6), (110, y)], spacing=7, length=6, w=2.0, ang=65, col=C.RED_D, op=0.9,
                     seed=pen.s()) for y in range(40, 250, 14)]
    out.append(clipped(vest, knit + [path_el(halfplane(-96, (50, 0)), C.RED_D, 0.6)]))
    out.append(outline(vest, w=4.2, seed=pen.s(), breaks=3))
    out.append(dash_row([(-28, 8), (0, 86), (28, 8)], spacing=5, length=5, w=2.2, ang=90, col=C.RED_D, op=1, seed=pen.s()))
    # box camera held at the chest by the near hand
    cam = np.array([(10, 90), (120, 84), (124, 180), (14, 186)], float)
    out.append(shape(cam, INK, w=3.4, seed=pen.s(), smooth=False))
    bell = np.array([(120, 100), (170, 108), (170, 166), (122, 172)], float)
    out.append(shape(bell, C.COBALT_D, w=3.4, seed=pen.s(), smooth=False))
    for k in range(4):
        x = 128 + k * 11
        out.append(fine([(x, 104 + k), (x, 170 - k)], w=1.6, op=0.9, seed=pen.s()))
    lens = ellipse_pts(178, 136, 16, 22, n=12)
    out.append(shape(lens, C.GOLD, w=3.2, seed=pen.s()))
    out.append(blob(ellipse_pts(180, 136, 9, 13, n=10), INK, seed=pen.s()))
    out.append(sparkle(174, 126, r=9, seed=pen.s()))
    out.append(ink([(30, 100), (100, 96)], w=2.2, col=C.COBALT_L, op=0.6, seed=pen.s()))
    hh = dict(
        palm=[(-28, -6), (28, -6), (38, 30), (34, 62), (-32, 64), (-38, 30)],
        fingers=[((-24, 60), 96, [17, 13, 10], [0, 30, 30], 18), ((-7, 63), 90, [19, 14, 10], [0, 30, 30], 19),
                 ((9, 63), 84, [18, 13, 10], [0, 30, 30], 18), ((24, 57), 76, [14, 10, 8], [0, 30, 30], 15)],
        thumb=((-34, 24), 130, [17, 14, 11], [0, 10, 10], 20), back=True,
        knuckles=[(-22, 58), (-6, 62), (9, 62), (24, 56)], thumb_over=False,
        palm_shade=[(12, -10), (60, -10), (60, 90), (30, 90)])
    sleeve = np.array([(-96, 30), (-120, 120), (-60, 170), (10, 150), (10, 120), (-60, 130), (-80, 70)], float)
    out.append(shape(sleeve, C.LILAC, w=4.0, seed=pen.s()))
    out.append(clipped(sleeve, [path_el(halfplane(10, (0, 120)), C.LILAC_D)]))
    out.append(f'<g transform="translate(20,128) rotate(-90)">{hand(hh, seed=51, lit=True)}</g>')
    return "".join(out)


PIP_BODY_BOX = (-140, -20, 210, 370)


def pip_flash_arm(lit=False):
    """raised arm with the flash-powder pan. Local: shoulder at (0, 0); arm goes up."""
    pen = Pen("pip.flasharm")
    out = []
    arm = np.array([(-20, 10), (20, 6), (34, -120), (40, -190), (10, -196), (0, -120)], float)
    out.append(shape(arm, C.LILAC, w=4.0, seed=pen.s()))
    out.append(clipped(arm, [path_el(halfplane(80, (20, 0)), C.LILAC_D)]))
    fore = np.array([(14, -180), (40, -186), (44, -260), (16, -262)], float)
    out.append(shape(fore, C.SKIN, w=3.8, seed=pen.s()))
    out.append(ticks([(26, -200), (30, -220), (24, -240), (34, -230)], length=6, angle=80, seed=pen.s()))
    # handle + trough
    out.append(shape(np.array([(22, -250), (34, -250), (34, -340), (22, -340)]), C.GOLD_D, w=3.0, seed=pen.s(), smooth=False))
    trough = np.array([(-40, -340), (100, -346), (96, -326), (-36, -322)], float)
    out.append(shape(trough, C.GOLD, w=3.2, seed=pen.s(), smooth=False))
    out.append(sparkle(70, -340, r=9, seed=pen.s()))
    fist = dict(
        palm=[(-24, -6), (24, -6), (32, 28), (28, 52), (-26, 54), (-32, 28)],
        fingers=[((-20, 50), 150, [14, 11, 9], [0, -80, -70], 16, {"over": True}),
                 ((-6, 52), 130, [15, 12, 9], [0, -80, -66], 17, {"over": True}),
                 ((8, 52), 115, [15, 11, 9], [0, -80, -64], 16, {"over": True}),
                 ((20, 48), 100, [12, 9, 8], [0, -78, -60], 14, {"over": True})],
        thumb=((-28, 22), 120, [15, 13, 10], [0, -30, -40], 17), back=True, thumb_over=False,
        knuckles=[(-20, 48), (-6, 50), (8, 50), (20, 46)])
    out.append(f'<g transform="translate(30,-250) rotate(180)">{hand(fist, seed=61, lit=lit)}</g>')
    return "".join(out)


PIP_FLASH_BOX = (-70, -380, 130, 40)
