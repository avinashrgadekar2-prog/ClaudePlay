"""Midgley's body rig: torso (cobalt pinstripe three-piece), collar + red bow tie,
sleeves per pose, hands per pose (one lit, one in shade), the poison bottle.

Torso local: neck base at (0, 0). Far shoulder (screen-left) and near shoulder below.
Arm local: shoulder at (0, 0). Hand local: wrist at (0, 0), fingers toward +y.
"""
import math

import numpy as np

from kit.ink import (INK, FINE, K, P, Pen, blob, clipped, crspline, dash_row, dots, ellipse_pts, fine, halfplane,
                     ink, normals, outline, path_el, shape, sparkle, ticks, arclen, RNG)
from kit.parts import hand, finger
from kit import palette as C

SH_FAR = (-84.0, 40.0)
SH_NEAR = (90.0, 44.0)
HIP = (0.0, 360.0)


def pinstripes(poly, x0, x1, y0, y1, gap=22, seed=0, col=C.LILAC, op=0.45):
    rows = []
    rng = RNG(seed)
    x = x0
    while x < x1:
        rows.append(dash_row([(x, y0), (x + rng.uniform(-3, 3), (y0 + y1) / 2), (x + 4, y1)], spacing=9, length=5,
                             w=1.6, ang=0, seed=int(rng.integers(1e9)), col=col, op=op))
        x += gap
    return clipped(poly, rows)


def torso(legs=True, light="left"):
    pen = Pen("midgley.torso")
    out = []
    jacket = np.array([(-38, -4), (-74, 14), (-96, 44), (-104, 130), (-100, 250), (-98, 356), (-50, 380),
                       (20, 384), (98, 364), (104, 250), (108, 128), (100, 50), (80, 18), (42, -4)], float)
    if legs:
        # trousers: two thin legs, crease line, lilac spats, black shoes
        for side, x in ((-1, -34), (1, 40)):
            leg = np.array([(x - 30, 350), (x + 30, 350), (x + 26 + side * 4, 760), (x - 24 + side * 4, 760)], float)
            out.append(blob(leg, C.COBALT, seed=pen.s()))
            out.append(clipped(leg, [path_el(halfplane(-84, (x + 10, 300)), C.COBALT_D),
                                     pinstripes(leg, x - 34, x + 34, 350, 760, seed=pen.s())]))
            out.append(outline(leg, w=3.8, seed=pen.s(), breaks=2, spline=False))
            out.append(fine([(x + 2, 380), (x + 4 * side + 2, 740)], w=1.8, seed=pen.s()))
            spat = np.array([(x - 26 + side * 4, 730), (x + 28 + side * 4, 730), (x + 32 + side * 4, 790),
                             (x - 30 + side * 4, 792)], float)
            out.append(shape(spat, C.LILAC, w=3.4, seed=pen.s(), smooth=False))
            out.append(dots([(x + side * 4 + 18, 750), (x + side * 4 + 18, 770)], r=2.5, col=INK, op=1, seed=pen.s()))
            shoe = np.array([(x - 72 + side * 4, 800), (x - 60 + side * 4, 782), (x + 30 + side * 4, 784),
                             (x + 36 + side * 4, 812), (x - 70 + side * 4, 814)], float)
            out.append(shape(shoe, INK, w=3.4, seed=pen.s()))
            out.append(sparkle(x - 46 + side * 4, 794, r=7, seed=pen.s()))
            out.append(ink([(x - 50 + side * 4, 790), (x - 20 + side * 4, 787)], w=2.2, col=C.COBALT_L, seed=pen.s()))
    # shirt + waistcoat in the V
    vee = np.array([(-34, -2), (40, -2), (30, 120), (-2, 250), (-30, 120)], float)
    out.append(blob(jacket, C.COBALT, seed=pen.s()))
    inner = [path_el(halfplane(-80, (36, 0)), C.COBALT_D), pinstripes(jacket, -110, 110, -10, 390, seed=pen.s())]
    out.append(clipped(jacket, inner))
    out.append(blob(vee, C.LILAC, seed=pen.s()))
    wc = np.array([(-26, 50), (26, 50), (20, 150), (-2, 250), (-24, 150)], float)
    out.append(blob(wc, C.COBALT_D, seed=pen.s()))
    for y in (90, 130, 170, 210):
        out.append(blob(ellipse_pts(-2 + (y - 90) * -0.01, y, 4.5, 4.5, n=8), C.GOLD, seed=pen.s(), jit=0.2))
        out.append(ink(ellipse_pts(-2, y, 4.5, 4.5, n=8), w=1.6, closed=True, seed=pen.s()))
    # watch chain: gold dashes looping across the waistcoat, glint on the fob
    out.append(dash_row([(-2, 150), (20, 172), (44, 160)], spacing=4, length=4, w=2.6, ang=90, col=C.GOLD_D, op=1, seed=pen.s()))
    out.append(sparkle(44, 158, r=8, seed=pen.s()))
    out.append(fine([(-20, 60), (-8, 80)], w=1.6, seed=pen.s()))
    # lapels
    lapL = np.array([(-34, -2), (-58, 20), (-48, 110), (-4, 250), (-28, 120), (-40, 40)], float)
    lapR = np.array([(40, -2), (62, 22), (56, 110), (0, 252), (30, 120), (42, 40)], float)
    out.append(shape(lapL, C.COBALT, w=3.4, seed=pen.s()))
    out.append(shape(lapR, C.COBALT_D, w=3.4, seed=pen.s()))
    out.append(outline(jacket, w=4.2, seed=pen.s(), breaks=4))
    # pocket square (red) + pocket line
    out.append(shape(np.array([(50, 120), (62, 104), (70, 118), (80, 106), (84, 124)], float), C.RED, w=2.6, seed=pen.s()))
    out.append(ink([(44, 126), (90, 124)], w=3.2, seed=pen.s()))
    out.append(ink([(-86, 290), (-40, 296)], w=3.0, seed=pen.s()))
    out.append(ink([(40, 296), (90, 290)], w=3.0, seed=pen.s()))
    # cloth folds as short ticks at waist
    out.append(ticks([(-70, 240), (-60, 260), (70, 250), (60, 268), (-20, 330), (30, 336)], length=10, angle=80, seed=pen.s()))
    return "".join(out)


TORSO_BOX = (-130, -20, 135, 830)
TORSO_BOX_NOLEGS = (-130, -20, 135, 400)


def collar():
    """shirt collar wings + red bow tie; sits over the head's neck seam."""
    pen = Pen("midgley.collar")
    out = []
    band = np.array([(-46, -18), (50, -22), (52, 6), (-44, 10)], float)
    out.append(shape(band, C.LILAC, w=3.2, seed=pen.s(), smooth=False))
    for side in (-1, 1):
        wing = np.array([(side * 4, 0), (side * 44, -14), (side * 36, 22)], float)
        out.append(shape(wing, C.LILAC_L, w=3.0, seed=pen.s(), smooth=False))
    bow = [np.array([(0, 2), (-38, -16), (-44, 6), (-36, 24), (0, 10)], float),
           np.array([(0, 2), (40, -14), (46, 8), (38, 26), (0, 10)], float)]
    for b in bow:
        out.append(shape(b, C.RED, w=3.2, seed=pen.s()))
        out.append(clipped(b, [path_el(halfplane(-80, (14, 0)), C.RED_D)]))
    knot = ellipse_pts(0, 6, 9, 11, n=10)
    out.append(shape(knot, C.RED_D, w=3.0, seed=pen.s()))
    out.append(dots([(-26, -2), (-20, 12), (24, 0), (30, 14), (-32, 8), (34, 6)], r=2.2, col=C.LILAC_L, op=0.9, seed=pen.s()))
    return "".join(out)


COLLAR_BOX = (-60, -40, 62, 40)


# ------------------------------------------------------------------ sleeves
def sleeve(joints, w0=58, w1=44, seed="sleeve", near=True):
    """joints: shoulder, elbow, wrist (arm local). Returns svg; wrist cuff included."""
    pen = Pen("midgley." + seed)
    j = np.array(joints, float)
    c = crspline(j, step=P(2))
    s, L = arclen(c)
    n = normals(c)
    wid = w0 + (w1 - w0) * s
    # elbow fullness
    wid += 6 * np.exp(-((s - 0.5) / 0.12) ** 2)
    left = c + n * (wid / 2)[:, None]
    right = c - n * (wid / 2)[:, None]
    # rounded shoulder cap
    d0 = c[1] - c[0]
    d0 /= np.linalg.norm(d0)
    cap = [c[0] + np.array([-d0[1], d0[0]]) * (wid[0] / 2) * math.cos(t) - d0 * (wid[0] / 2) * math.sin(t)
           for t in np.linspace(0, math.pi, 8)]
    poly = np.vstack([np.array(cap[::-1]), left, right[::-1]])
    poly = np.vstack([right[::-1][-1:], np.array(cap), left, right[::-1]])
    out = [blob(poly, C.COBALT if near else C.COBALT_D, seed=pen.s(), jit=0.5)]
    sh = np.vstack([c - n * (wid / 2 + 2)[:, None], (c - n * (wid * 0.05)[:, None])[::-1]])
    out.append(clipped(poly, [path_el(sh, C.COBALT_D if near else "#16235a"),
                              pinstripes(poly, -400, 400, -400, 400, gap=20, seed=pen.s(), op=0.35)]))
    k = max(1, len(left) // 12)
    out.append(ink(left[::k], w=4.0, seed=pen.s(), taper=(0.1, 0.1)))
    out.append(ink(right[::k], w=3.8, seed=pen.s(), taper=(0.1, 0.1)))
    # elbow crease ticks
    ie = int(len(c) * 0.5)
    p, nn = c[ie], n[ie]
    t_ = np.array([nn[1], -nn[0]])
    for q in (-0.3, 0.0, 0.3):
        a = p + nn * wid[ie] * q
        out.append(fine([a - t_ * 6 + nn * 4, a + t_ * 6], w=1.8, seed=pen.s()))
    # cuff
    e = c[-1]
    dn = c[-1] - c[-4]
    dn /= np.linalg.norm(dn)
    nn = np.array([-dn[1], dn[0]])
    cw = wid[-1] / 2 * 0.86
    cuff = np.array([e - nn * cw - dn * 4, e + nn * cw - dn * 4, e + nn * cw * 0.95 + dn * 12, e - nn * cw * 0.95 + dn * 12])
    out.append(shape(cuff, C.LILAC, w=3.0, seed=pen.s(), smooth=False))
    out.append(blob(ellipse_pts(*(e + dn * 4 + nn * cw * 0.5), 4, 4, n=8), C.GOLD, jit=0.1, seed=pen.s()))
    out.append(sparkle(*(e + dn * 4 + nn * cw * 0.5), r=6, seed=pen.s()))
    return "".join(out)


ARM_POSES = {
    # name: (joints in arm-local coords)
    "hang": [(0, 0), (6, 150), (12, 280)],
    "fore_up": [(0, 0), (16, 150), (-100, 150)],
    "pour": [(0, 0), (-40, 130), (-60, 10)],
    "nose": [(0, 0), (-26, 138), (-70, 10)],
    "spread_far": [(0, 0), (-90, 110), (-190, 110)],
    "spread_near": [(0, 0), (90, 110), (196, 100)],
    "cup": [(0, 0), (12, 148), (-110, 166)],
    "limp": [(0, 0), (30, 140), (80, 250)],
    "cup_far": [(0, 0), (-40, 130), (-84, 236)],
    "pour_near": [(0, 0), (-30, 132), (-158, 150)],
    "nose_near": [(0, 0), (-60, 112), (-176, 44)],
}


def arm(pose, near=True):
    return sleeve(ARM_POSES[pose], seed=f"sleeve.{pose}.{near}", near=near)


ARM_BOX = (-260, -60, 260, 340)


def wrist(pose):
    """(x, y, angle) of the wrist in arm-local coords; angle so that hand +y follows the forearm."""
    j = np.array(ARM_POSES[pose], float)
    d = j[-1] - j[-2]
    ang = math.degrees(math.atan2(d[1], d[0])) - 90
    return j[-1][0] + d[0] / np.linalg.norm(d) * 8, j[-1][1] + d[1] / np.linalg.norm(d) * 8, ang


# ------------------------------------------------------------------ hands
OPEN = dict(
    palm=[(-30, -6), (30, -6), (44, 28), (42, 62), (28, 80), (-30, 82), (-44, 58), (-46, 24)],
    fingers=[((-27, 76), 104, [21, 14, 11], [0, 3, 5], 20),
             ((-8, 80), 96, [23, 15, 12], [0, 3, 4], 21),
             ((11, 79), 87, [22, 14, 11], [0, -2, -4], 20, {"ring": True}),
             ((28, 72), 74, [16, 11, 9], [0, -4, -6], 17)],
    thumb=((38, 22), 24, [22, 16, 12], [0, 16, 14], 22),
    back=False, crease=[[(-32, 48), (0, 38), (32, 46)], [(-14, 64), (14, 58), (36, 62)], [(22, 8), (10, 34), (-6, 62)]],
    palm_shade=[(14, -10), (70, -10), (70, 100), (36, 100)],
)
CUP = dict(
    palm=[(-30, -6), (30, -6), (42, 30), (40, 62), (26, 76), (-30, 78), (-42, 56), (-44, 24)],
    fingers=[((-26, 72), 100, [20, 13, 10], [0, -24, -28], 20),
             ((-8, 76), 94, [22, 15, 11], [0, -26, -30], 21),
             ((10, 75), 86, [21, 14, 10], [0, -28, -30], 20, {"ring": True}),
             ((26, 68), 76, [16, 11, 9], [0, -26, -28], 17)],
    thumb=((36, 18), 30, [20, 15, 11], [0, -18, -22], 22),
    back=False, crease=[[(-30, 46), (0, 38), (30, 44)], [(18, 10), (8, 34), (-4, 60)]],
    palm_shade=[(12, -10), (70, -10), (70, 100), (34, 100)],
)
GRIP = dict(  # back of the hand, fingers wrapped toward the viewer around something at y~84
    palm=[(-32, -6), (32, -6), (44, 34), (40, 70), (-38, 72), (-44, 34)],
    fingers=[((-28, 66), 150, [17, 14, 11], [0, -80, -70], 20, {"over": True}),
             ((-10, 70), 130, [19, 15, 11], [0, -80, -66], 21, {"over": True}),
             ((9, 70), 115, [18, 14, 11], [0, -80, -64], 20, {"over": True, "ring": True}),
             ((26, 64), 100, [15, 11, 9], [0, -78, -60], 17, {"over": True})],
    thumb=((-38, 30), 120, [20, 17, 13], [0, -30, -40], 22),
    back=True, knuckles=[(-26, 64), (-8, 68), (10, 68), (26, 62)], thumb_over=False,
    palm_shade=[(16, -10), (70, -10), (70, 100), (40, 100)],
)
LIMP = dict(
    palm=[(-28, -6), (28, -6), (40, 42), (34, 74), (-32, 76), (-40, 40)],
    fingers=[((-24, 70), 100, [20, 14, 11], [0, 14, 16], 19),
             ((-7, 74), 92, [22, 15, 12], [0, 16, 18], 20),
             ((10, 74), 86, [21, 14, 11], [0, 18, 20], 19, {"ring": True}),
             ((25, 68), 78, [16, 11, 9], [0, 20, 22], 16)],
    thumb=((-34, 30), 120, [19, 15, 12], [0, -18, -10], 21),
    back=True, knuckles=[(-22, 66), (-6, 70), (10, 70), (24, 64)], thumb_over=False,
)
HANDS = {"open": OPEN, "cup": CUP, "grip": GRIP, "limp": LIMP}
HAND_BOX = (-110, -30, 110, 190)


def hand_part(kind, lit=True, flip=False):
    return hand(HANDS[kind], seed=7 if lit else 8, lit=lit, flip=flip)


# ------------------------------------------------------------------ props
def bottle(tilt_open=False, label=True):
    """Squat chemical bottle, amber glass, skull label, cork. Local: neck grip point at (0, 0), base toward +y."""
    pen = Pen("prop.bottle")
    out = []
    body = np.array([(-52, 46), (-22, 24), (-15, 8), (-15, -30), (15, -30), (15, 8), (22, 24), (52, 46), (56, 140),
                     (46, 160), (-46, 160), (-56, 140)], float)
    out.append(blob(body, C.GOLD, seed=pen.s()))
    out.append(clipped(body, [path_el(halfplane(-84, (14, 0)), C.GOLD_D),
                              blob(np.array([(-44, 60), (-32, 52), (-30, 140), (-42, 144)]), C.GOLD_L, seed=pen.s())]))
    out.append(outline(body, w=3.8, seed=pen.s(), breaks=3))
    if not tilt_open:
        cork = np.array([(-12, -30), (12, -30), (16, -52), (-16, -52)], float)
        out.append(shape(cork, C.GOLD_D, w=3, seed=pen.s(), smooth=False))
        out.append(ticks([(-6, -50), (4, -54), (0, -46)], length=5, seed=pen.s()))
    else:
        out.append(ink(ellipse_pts(0, -30, 15, 4, n=10), w=2.6, closed=True, seed=pen.s()))
    if label:
        lab = np.array([(-40, 66), (40, 66), (42, 134), (-40, 136)], float)
        out.append(shape(lab, C.LILAC_L, w=2.8, seed=pen.s(), smooth=False))
        # skull and crossbones
        out.append(ink([(-18, 122), (18, 98)], w=5, col=C.RED, seed=pen.s()))
        out.append(ink([(-18, 98), (18, 122)], w=5, col=C.RED, seed=pen.s()))
        sk = ellipse_pts(0, 98, 13, 12, n=10)
        out.append(shape(sk, C.RED, w=2.2, seed=pen.s()))
        out.append(blob(np.array([(-7, 106), (7, 106), (6, 116), (-6, 116)]), C.RED, seed=pen.s()))
        out.append(path_el(ellipse_pts(-5, 97, 3.4, 3.8, n=6), C.LILAC_L))
        out.append(path_el(ellipse_pts(5, 97, 3.4, 3.8, n=6), C.LILAC_L))
        out.append(fine([(-32, 76), (32, 76)], w=1.8, seed=pen.s()))
    out.append(sparkle(-36, 52, r=12, seed=pen.s()))
    return "".join(out)


BOTTLE_BOX = (-60, -80, 60, 185)


def blanket():
    """knitted blanket over the seated, poisoned Midgley. Local: neck at (0, 0)."""
    pen = Pen("midgley.blanket")
    out = []
    bl = np.array([(-120, 150), (-40, 120), (60, 130), (130, 150), (180, 300), (240, 520), (200, 600), (-60, 620),
                   (-150, 560), (-140, 340)], float)
    out.append(blob(bl, C.LILAC, seed=pen.s()))
    rows = [dash_row([(-170, y), (40, y - 14), (260, y)], spacing=8, length=6, w=2.0, ang=60, col=C.LILAC_D, op=0.95,
                     seed=pen.s()) for y in range(140, 640, 16)]
    stripes = [path_el(np.array([(-200, y), (300, y - 20), (300, y + 22), (-200, y + 42)]), C.RED) for y in (250, 470)]
    out.append(clipped(bl, stripes + rows + [path_el(halfplane(-70, (80, 100)), C.LILAC_D, 0.6)]))
    out.append(outline(bl, w=4.2, seed=pen.s(), breaks=3))
    out.append(dash_row([(-60, 622), (80, 616), (200, 604)], spacing=9, length=14, w=2.4, ang=90, col=C.RED, op=1, seed=pen.s()))
    for (a, b) in (((-40, 200), (-20, 560)), ((80, 210), (150, 560))):
        out.append(ink([a, ((a[0] + b[0]) / 2 + 10, (a[1] + b[1]) / 2), b], w=2.6, col=C.LILAC_D, seed=pen.s()))
    return "".join(out)


BLANKET_BOX = (-200, 90, 280, 660)
