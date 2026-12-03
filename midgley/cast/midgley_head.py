"""Thomas Midgley Jr. (caricature, invented design, not a likeness).
Silhouette: tall, thin, enormous domed 'genius' cranium, patent-leather centre-parted hair,
round wire spectacles, pencil moustache, long fleshy nose. Stacked bags under the eyes
(lead poisoning). Faces screen-left in 3/4.

Head local coords: units, y down; neck pivot at NECK.
"""
import numpy as np

from kit.ink import (INK, FINE, K, P, Pen, blob, clipped, crspline, ellipse_pts, fine, halfplane, ink,
                     jaw_warp, outline, path_el, shape, sparkle, ticks, dots, group)
from kit.parts import eye, brow, open_mouth, barbed
from kit import palette as C

NECK = (5.0, 172.0)
MOUTH_Y = 96.0
CHIN_Y = 156.0

SKULL = [
    (20, -218), (-38, -216), (-70, -206), (-98, -194), (-128, -158), (-147, -100), (-146, -48),
    (-139, -14), (-129, 8), (-134, 34), (-128, 66), (-119, 96), (-106, 122), (-82, 146), (-52, 158),
    (-12, 155), (40, 140), (78, 110), (100, 66), (113, 12), (127, -48), (127, -118), (108, -170), (70, -206),
]

EXPR = {
    "neutral": dict(eyes="neutral", look=(-0.45, 0.0), brows=(0, 0), mouth="closed", drop=0),
    "blink": dict(eyes="blink", look=(-0.45, 0.0), brows=(0, 0), mouth="closed", drop=0),
    "smug": dict(eyes="smug", look=(-0.6, 0.1), brows=(-6, 10), mouth="smirk", drop=0),
    "joy": dict(eyes="joy", look=(-0.5, -0.1), brows=(10, 10), mouth="grin", drop=16),
    "shock": dict(eyes="shock", look=(0, 0), brows=(26, 26), mouth="shock", drop=46, wrinkles=4),
    "anger": dict(eyes="anger", look=(-0.6, 0.1), brows=(-14, -14), mouth="snarl", drop=6, flare=True),
    "sniff": dict(eyes="bliss", look=(0, 0), brows=(14, 8), mouth="pursed", drop=0, flare=True, wrinkles=2),
    "sick": dict(eyes="sick", look=(-0.2, 0.6), brows=(8, -2), mouth="slack", drop=12, sweat=True, tilt_brow=True),
    "fear": dict(eyes="fear", look=(0.5, 0.0), brows=(22, 18), mouth="fear", drop=30, sweat=True, wrinkles=3),
}


def _w(pts, drop):
    return jaw_warp(pts, MOUTH_Y, CHIN_Y, drop, cx=-60)


def head(expr="neutral", light="left"):
    """returns svg body (units). light: 'left' (window from screen-left), 'night' (cobalt shade)"""
    E = EXPR[expr]
    pen = Pen("midgley.head")
    drop = E["drop"]
    skull = _w(np.array(SKULL, float), drop)
    shade_col = C.SKIN_D
    out = []

    # ---- neck (behind)
    neck = np.array([(-44, 132), (48, 118), (54, 230), (-36, 236)], float)
    neck[:2] = _w(neck[:2], drop * 0.6)
    out.append(blob(neck, C.SKIN, seed=pen.s()))
    out.append(clipped(neck, [path_el(np.array([(-80, 100), (80, 100), (80, 175 + drop * 0.5), (-80, 185 + drop * 0.5)]), shade_col)]))
    out.append(ink([(-34, 150 + drop * 0.6), (-30, 236)], w=3.5, seed=pen.s()))
    out.append(ink([(48, 128), (52, 230)], w=3.8, seed=pen.s()))
    out.append(fine([(-6, 186 + drop * 0.3), (2, 196 + drop * 0.3), (-4, 204 + drop * 0.3)], w=2, seed=pen.s()))

    # ---- ear (behind skull edge, right side)
    ear = np.array([(100, -34), (122, -40), (140, -22), (142, 12), (130, 44), (110, 58), (98, 50)], float)
    out.append(blob(ear, C.SKIN, seed=pen.s()))
    out.append(blob(np.array([(108, -22), (128, -22), (132, 10), (122, 36), (110, 40), (106, 10)]), C.SKIN_D, seed=pen.s()))
    out.append(outline(ear, w=3.8, seed=pen.s(), closed=False, breaks=2))
    out.append(fine([(116, -14), (126, 0), (122, 22), (112, 30)], w=2.2, seed=pen.s()))
    out.append(fine([(112, 4), (118, 12)], w=2, seed=pen.s()))

    # ---- skull mass
    out.append(blob(skull, C.SKIN, jit=1.0, seed=pen.s()))
    # hard diagonal light split: shade on the side away from the window
    shade = [path_el(halfplane(-76, (40, -120)), shade_col)]
    # eye-socket and under-cheek shade
    shade.append(blob(np.array([(-62, -24), (8, -30), (14, 18), (-20, 26), (-58, 16)]), shade_col, op=0.55, seed=pen.s()))
    shade.append(blob(_w(np.array([(-104, 118), (-60, 136), (-10, 140), (30, 124), (10, 160), (-60, 164), (-100, 140)]), drop),
                      shade_col, op=0.9, seed=pen.s()))
    # light tone where bone catches light
    shade.append(blob(np.array([(-128, -120), (-96, -150), (-66, -140), (-80, -108), (-120, -96)]), C.SKIN_L, seed=pen.s()))
    shade.append(blob(np.array([(-138, 22), (-118, 18), (-112, 44), (-128, 52)]), C.SKIN_L, seed=pen.s()))
    out.append(clipped(skull, shade))
    out.append(outline(skull, w=4.4, seed=pen.s(), breaks=4))

    # forehead wrinkles that follow the skull
    nw = E.get("wrinkles", 1)
    for k in range(nw):
        y = -78 - k * 15 - E["brows"][0] * 0.5
        out.append(fine([(-128, y + 6), (-90, y - 3), (-45, y - 4), (0, y + 2)], w=1.9, seed=pen.s()))

    # ---- hair: slick patent-leather cap, centre part, cobalt sheen
    hair_outer = [(-138, -146), (-118, -176), (-90, -200), (-60, -214), (-30, -224), (20, -226), (72, -214),
                  (112, -176), (133, -120), (134, -50), (124, -6)]
    hair_inner = [(110, -14), (106, -64), (88, -118), (52, -160), (14, -178), (-20, -172), (-36, -186),
                  (-60, -184), (-96, -172), (-124, -150)]
    hair = np.array(hair_outer + hair_inner, float)
    out.append(barbed(hair, INK, seed=pen.s(), barbs=12, length=6, edge=(0.55, 0.98)))
    for k, off in enumerate((-24, -6, 12, 30)):
        out.append(ink([(-6 + off * 0.5, -212 + abs(off) * 0.1), (40 + off * 0.9, -196 + off * 0.5),
                        (92 + off * 0.6, -150 + off * 1.2)], w=2.3, col=C.COBALT_L, op=0.8, seed=pen.s(), taper=(0.4, 0.5)))
    for k, off in enumerate((-12, 6)):
        out.append(ink([(-40 + off, -214), (-70 + off, -200), (-104 + off * 0.5, -178)], w=2.1, col=C.COBALT_L,
                       op=0.7, seed=pen.s(), taper=(0.4, 0.5)))
    # the centre part: a thin skin-coloured parting line
    out.append(ink([(-30, -184), (-18, -206), (-6, -226)], w=3.2, col=C.SKIN, seed=pen.s(), taper=(0.1, 0.6)))
    # sideburn ticks
    out.append(ticks([(108, -20), (112, -8), (106, 2)], length=7, angle=95, seed=pen.s(), fine_ink=False, w=2.2))

    # ---- brows
    bl, br = E["brows"]
    far_b = [(-132, -30 - bl * 0.6), (-112, -40 - bl), (-88, -38 - bl * 0.9)]
    near_b = [(-60, -40 - br * 0.9), (-32, -48 - br), (4, -40 - br * 0.7)]
    if expr == "anger":
        far_b = [(-132, -42), (-110, -34), (-84, -22)]
        near_b = [(-60, -20), (-30, -34), (6, -46)]
    if E.get("tilt_brow"):
        near_b = [(-60, -48), (-30, -46), (4, -32)]
        far_b = [(-132, -30), (-110, -40), (-88, -46)]
    out.append(brow(far_b, w=5.0, seed=pen.s()))
    out.append(brow(near_b, w=6.0, seed=pen.s()))

    # ---- eyes
    look = E["look"]
    out.append(eye(-102, 2, 9.5, mood=E["eyes"], look=look, side=-1, seed=pen.s(), bags=3, lash=4.6))
    out.append(eye(-30, 4, 11.5, mood=E["eyes"], look=look, side=1, seed=pen.s(), bags=3, lash=5.2))

    # ---- nose (long, fleshy, pointing screen-left)
    nose = np.array([(-64, -12), (-72, 16), (-92, 40), (-124, 52), (-150, 56), (-160, 70), (-150, 82), (-130, 82),
                     (-116, 78), (-100, 84), (-84, 78), (-74, 62), (-66, 38)], float)
    if E.get("flare"):
        nose[9] = (-98, 88)
        nose[10] = (-80, 82)
    out.append(blob(nose, C.SKIN, seed=pen.s()))
    out.append(clipped(nose, [blob(np.array([(-96, 52), (-80, 44), (-70, 70), (-90, 92), (-120, 90)]), C.SKIN_D, seed=pen.s()),
                              blob(np.array([(-70, 0), (-62, 20), (-90, 46), (-140, 58), (-150, 64), (-120, 52), (-80, 30)]),
                                   C.SKIN_L, seed=pen.s())]))
    out.append(ink([(-66, -8), (-76, 20), (-100, 42), (-136, 52), (-156, 60), (-158, 76), (-146, 84), (-128, 82)],
                   w=4.2, seed=pen.s(), taper=(0.3, 0.2)))
    out.append(ink([(-112, 78), (-100, 86), (-84, 80), (-76, 66), (-80, 54)], w=3.8, seed=pen.s(), taper=(0.2, 0.4)))
    nost = ellipse_pts(-122, 76, 7 if E.get("flare") else 5, 3.4 if E.get("flare") else 2.6, n=8, rot=0.2)
    out.append(path_el(nost, INK))
    out.append(dots([(-132, 62), (-140, 66), (-126, 68), (-110, 60), (-146, 60), (-118, 66)], r=1.1, seed=pen.s()))
    out.append(sparkle(-142, 60, r=6, seed=pen.s()))

    # ---- deep nose-to-jowl folds, cheek ticks, stubble
    fold_n = _w(np.array([(-74, 70), (-50, 82), (-30, 98), (-22, 116), (-26, 132)]), drop)
    out.append(ink(fold_n, w=3.8, seed=pen.s(), taper=(0.3, 0.6)))
    out.append(fine(_w(np.array([(-14, 104), (-8, 122), (-12, 138)]), drop), w=1.8, seed=pen.s()))
    fold_f = _w(np.array([(-124, 84), (-124, 100), (-118, 116)]), drop)
    out.append(fine(fold_f, w=2.2, seed=pen.s()))
    out.append(ticks([(-40, 40), (-20, 46), (-50, 52), (0, 40), (10, 60)], length=6, angle=70, seed=pen.s()))
    stub = _w(np.array([(-90, 140), (-70, 148), (-40, 150), (-10, 146), (20, 136), (50, 118), (70, 100), (-60, 140),
                        (0, 138), (36, 126)]), drop)
    out.append(ticks(stub, length=4, angle=100, seed=pen.s(), w=1.5))

    # ---- mouth
    m = E["mouth"]
    if m in ("closed", "smirk", "pursed"):
        if m == "closed":
            line = [(-110, 100), (-86, 103), (-60, 104), (-36, 100)]
        elif m == "smirk":
            line = [(-110, 102), (-86, 104), (-60, 101), (-34, 88)]
        else:
            line = [(-90, 101), (-76, 98), (-62, 101)]
        out.append(ink(line, w=4.4, seed=pen.s(), taper=(0.2, 0.25)))
        lip = [(line[0][0] + 14, line[0][1] + 10), ((line[0][0] + line[-1][0]) / 2, line[1][1] + 14),
               (line[-1][0] - 10, line[-1][1] + 10)]
        out.append(fine(lip, w=2.2, seed=pen.s()))
        out.append(ticks([line[-1]], length=8, angle=-60, seed=pen.s(), fine_ink=False, w=2.4))
        if m == "smirk":
            out.append(fine([(-30, 84), (-26, 96), (-32, 104)], w=2.2, seed=pen.s()))
        if m == "pursed":
            out.append(ticks([(-84, 94), (-70, 92), (-82, 108), (-68, 108)], length=6, angle=90, seed=pen.s()))
    else:
        if m == "grin":
            up = [(-116, 94), (-92, 98), (-66, 98), (-32, 84)]
            lo = [(-114, 98), (-96, 120), (-66, 128), (-34, 90)]
            gums, tu, tl = True, 8, 7
        elif m == "shock":
            up = [(-104, 96), (-86, 92), (-62, 92), (-44, 97)]
            lo = [(-104, 100), (-92, 130), (-66, 140), (-44, 102)]
            gums, tu, tl = False, 6, 6
        elif m == "snarl":
            up = [(-110, 96), (-90, 90), (-64, 90), (-36, 94)]
            lo = [(-108, 104), (-90, 112), (-64, 112), (-38, 102)]
            gums, tu, tl = True, 8, 8
        elif m == "slack":
            up = [(-100, 100), (-84, 99), (-62, 99), (-46, 101)]
            lo = [(-98, 104), (-86, 116), (-64, 118), (-48, 105)]
            gums, tu, tl = False, 5, 5
        else:  # fear
            up = [(-110, 99), (-88, 95), (-60, 96), (-38, 98)]
            lo = [(-108, 104), (-90, 126), (-60, 130), (-40, 104)]
            gums, tu, tl = False, 7, 6
        up = _w(np.array(up, float), drop)
        lo = _w(np.array(lo, float), drop)
        out.append(open_mouth(up, lo, seed=pen.s(), teeth_up=tu, teeth_low=tl, gums=gums, w=4.2))

    # ---- pencil moustache (solid, barbed), sits above the lip
    mu = np.array([(-114, 92), (-96, 86), (-78, 87), (-72, 90), (-66, 87), (-48, 86), (-36, 82),
                   (-38, 86), (-52, 92), (-68, 93), (-74, 95), (-80, 93), (-98, 93)], float)
    if m == "grin" or m == "smirk":
        mu[6] = (-34, 76)
        mu[7] = (-36, 81)
    out.append(barbed(mu, INK, seed=pen.s(), barbs=12, length=4, edge=(0.0, 0.5)))

    # ---- chin crease
    out.append(fine(_w(np.array([(-80, 136), (-66, 140), (-52, 136)]), drop), w=2.0, seed=pen.s()))

    # ---- spectacles: round wire, glint on each lens
    near = ellipse_pts(-30, 1, 29, 29, n=16)
    far = ellipse_pts(-103, 0, 21, 27, n=16)
    if E["eyes"] in ("shock", "fear"):
        near = ellipse_pts(-30, -6, 30, 30, n=16)
        far = ellipse_pts(-103, -7, 21, 28, n=16)
    out.append(blob(near, C.LILAC_L, op=0.16, seed=pen.s()))
    out.append(blob(far, C.LILAC_L, op=0.16, seed=pen.s()))
    out.append(ink(np.vstack([near, near[:3]]), w=3.0, seed=pen.s(), taper=(0.1, 0.1)))
    out.append(ink(np.vstack([far, far[:3]]), w=2.8, seed=pen.s(), taper=(0.1, 0.1)))
    out.append(ink([(-82, -6), (-70, -12), (-59, -6)], w=3.0, seed=pen.s()))
    out.append(ink([(-1, -4), (40, -10), (80, -14), (104, -12)], w=2.8, seed=pen.s(), taper=(0.1, 0.4)))
    out.append(sparkle(-14, -14, r=9, seed=pen.s(), rot=10))

    # ---- sweat
    if E.get("sweat"):
        for (x, y, s) in [(-120, -60, 1.0), (-40, -90, 0.8), (40, -70, 0.9), (-150, 0, 0.7)]:
            d = np.array([(x, y - 14 * s), (x + 7 * s, y + 2 * s), (x, y + 9 * s), (x - 7 * s, y + 2 * s)])
            out.append(shape(d, C.LILAC_L, w=2.4, seed=pen.s(), breaks=1))
    return "".join(out)


BOX = (-175, -240, 160, 245)  # head drawing bounds (units)
