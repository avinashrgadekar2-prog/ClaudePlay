"""Rama's body, arms, hands and bow. Torso local coords: neck base at (0, 0), y down. Faces screen-right in 3/4:
his right shoulder is the near one (screen-left), his left the far one (screen-right)."""
import math

import numpy as np

from kit.ink import (INK, FINE, P, Pen, blob, clipped, crspline, ellipse_pts, fine, halfplane, ink, outline, path_el,
                     shape, sparkle, ticks, dots, dash_row)
from kit import palette as C
from cast.common import limb, wrist, hand_svg

SK_D, SK, SK_L = C.RAMA_SKIN
SH_NEAR = (-104.0, 44.0)
SH_FAR = (92.0, 36.0)

TORSO = [(-56, -8), (-112, 18), (-136, 60), (-132, 140), (-110, 220), (-84, 296), (64, 300), (86, 230), (104, 160),
         (116, 104), (110, 50), (84, 14), (40, -6)]


def quiver():
    pen = Pen("rama.quiver")
    out = []
    q = np.array([(-150, -70), (-112, -92), (40, 250), (8, 270)], float)
    for k, (x, y, col) in enumerate([(-150, -120, C.RED), (-132, -132, C.GOLD), (-114, -128, C.RED), (-160, -100, C.GOLD)]):
        f = np.array([(x, y + 34), (x - 12, y), (x - 4, y - 26), (x + 8, y), (x + 12, y + 34)], float)
        out.append(ink([(x, y + 40), (x + 6, y + 80)], w=3.4, seed=pen.s()))
        out.append(shape(f, col, w=2.6, seed=pen.s(), breaks=1))
        out.append(fine([(x - 2, y - 18), (x, y + 30)], w=1.4, seed=pen.s()))
    out.append(shape(q, C.RED_D, w=3.8, seed=pen.s(), smooth=False))
    out.append(shape(np.array([(-156, -64), (-106, -98), (-96, -78), (-146, -46)], float), C.GOLD, w=3, seed=pen.s(), smooth=False))
    for u in (0.4, 0.7):
        a = q[0] + (q[3] - q[0]) * u
        b = q[1] + (q[2] - q[1]) * u
        out.append(ink([a, b], w=6, col=C.GOLD, seed=pen.s()))
    return "".join(out)


def torso(legs=True):
    pen = Pen("rama.torso")
    out = [quiver()]
    t = np.array(TORSO, float)
    out.append(blob(t, SK, seed=pen.s()))
    inner = [path_el(halfplane(100, (-30, -20)), SK_D)]
    inner.append(blob(np.array([(30, 40), (92, 50), (104, 110), (60, 128), (20, 104)]), SK_L, seed=pen.s()))
    inner.append(blob(np.array([(20, 180), (60, 176), (70, 240), (30, 250)]), SK_L, op=0.7, seed=pen.s()))
    out.append(clipped(t, inner))
    out.append(outline(t, w=4.4, seed=pen.s(), breaks=3))
    # chest and belly marks
    out.append(fine([(-60, 120), (-10, 138), (40, 132), (90, 118)], w=2.2, seed=pen.s()))
    out.append(fine([(10, 150), (12, 200), (8, 250)], w=1.8, seed=pen.s()))
    out.append(ticks([(-20, 180), (40, 180), (-16, 220), (40, 222)], length=8, angle=0, seed=pen.s()))
    out.append(path_el(ellipse_pts(14, 262, 5, 4, n=8), FINE, 0.8))
    # sacred thread: near shoulder to far hip
    for k in range(3):
        out.append(ink([(-112 + k * 4, 30 + k * 3), (-20, 140 + k * 3), (70, 290 + k * 2)], w=2.0, col=C.LILAC_L,
                       seed=pen.s(), taper=(0.05, 0.05), press=0.1))
    # gold collar necklace with a teal-stone pendant, and a long bead chain
    col = [(-66, 2), (-30, 50), (10, 64), (50, 50), (80, 14)]
    out.append(ink(col, w=16, col=C.GOLD, seed=pen.s(), taper=(0.1, 0.1), press=0.1))
    out.append(ink([(p[0], p[1] + 6) for p in col], w=3, col=C.GOLD_D, seed=pen.s()))
    out.append(ink([(p[0], p[1] - 7) for p in col], w=2.4, seed=pen.s()))
    out.append(ink([(p[0], p[1] + 9) for p in col], w=2.4, seed=pen.s()))
    pend = np.array([(0, 66), (22, 66), (24, 92), (11, 108), (-2, 92)], float)
    out.append(shape(pend, C.GOLD, w=2.8, seed=pen.s(), breaks=1))
    out.append(shape(ellipse_pts(11, 84, 7, 9, n=10), C.TEAL_L, w=2, seed=pen.s(), breaks=1))
    out.append(sparkle(14, 80, r=8, seed=pen.s()))
    chain = crspline(np.array([(-80, 10), (-50, 120), (10, 170), (66, 120), (92, 30)], float), step=P(9))
    for i, (x, y) in enumerate(chain):
        out.append(path_el(ellipse_pts(x, y, P(4.2), P(4.2), n=7), C.RED if i % 3 == 0 else C.GOLD_L))
        out.append(path_el(ellipse_pts(x + P(1), y + P(1), P(1.5), P(1.5), n=5), INK, 0.7))
    # crimson sash and gold belt at the waist
    sash = np.array([(-92, 280), (70, 284), (74, 322), (-90, 318)], float)
    out.append(shape(sash, C.RED, w=3.6, seed=pen.s(), smooth=False))
    out.append(clipped(sash, [path_el(halfplane(100, (-10, 270)), C.RED_D)]))
    out.append(ink([(-90, 300), (70, 304)], w=7, col=C.GOLD, seed=pen.s(), press=0.1))
    knot = np.array([(30, 300), (58, 318), (64, 380), (40, 420), (26, 360)], float)
    if legs:
        out.insert(1, dhoti(pen))
    out.append(shape(knot, C.RED, w=3, seed=pen.s(), breaks=2))
    out.append(fine([(36, 330), (44, 380), (40, 410)], w=1.8, seed=pen.s()))
    return "".join(out)


def dhoti(pen):
    out = []
    d = np.array([(-92, 300), (70, 300), (96, 420), (110, 600), (118, 760), (40, 770), (10, 640), (-10, 770),
                  (-96, 764), (-104, 600), (-112, 420)], float)
    out.append(blob(d, C.GOLD_L, seed=pen.s()))
    out.append(clipped(d, [path_el(halfplane(96, (-30, 300)), C.GOLD),
                           path_el(np.array([(-120, 730), (130, 730), (130, 780), (-120, 780)]), C.RED)]))
    out.append(outline(d, w=4.2, seed=pen.s(), breaks=4))
    for x0 in (-60, -30, 0, 30):
        out.append(fine([(x0, 330), (x0 + 6, 480), (x0 + 2, 640)], w=1.9, seed=pen.s()))
    out.append(ink([(-6, 320), (2, 480), (6, 640), (10, 760)], w=3.2, seed=pen.s()))
    out.append(dash_row(crspline(np.array([(-96, 736), (-10, 742), (40, 740), (116, 730)], float), step=P(2)),
                        spacing=12, length=6, ang=70, col=C.GOLD_L, op=0.9))
    # feet with anklets
    for fx in (-56, 76):
        f = np.array([(fx - 30, 770), (fx + 20, 770), (fx + 60, 796), (fx + 56, 810), (fx - 34, 810)], float)
        out.append(shape(f, SK, w=3.6, seed=pen.s(), breaks=2))
        out.append(ink([(fx - 30, 772), (fx + 22, 772)], w=6, col=C.GOLD, seed=pen.s()))
    return "".join(out)


TORSO_BOX = (-190, -150, 140, 830)
TORSO_BOX_NOLEGS = (-190, -150, 140, 440)

ARM_POSES = {
    "draw": [(0, 0), (-128, -86), (24, -92)],      # near arm: elbow high and back, hand at the cheek
    "release": [(0, 0), (-120, -80), (-250, -40)],  # near arm flung back after the shot
    "bow_out": [(0, 0), (150, -8), (300, -14)],     # far arm straight out toward the target
    "rest_near": [(0, 0), (-20, 150), (-10, 290)],
    "rest_far": [(0, 0), (30, 150), (50, 280)],
}
ARM_BOX = (-330, -200, 360, 340)


def arm(pose, near):
    return limb(ARM_POSES[pose], 64, 44, C.RAMA_SKIN, f"rama.arm.{pose}.{near}", near=near, bulge=8)


def arm_wrist(pose):
    return wrist(ARM_POSES[pose])


def hand_part(kind, lit=True, flip=False):
    return hand_svg(kind, C.RAMA_SKIN, C.NAIL_TEAL, lit=lit, flip=flip, seed=31)


# ------------------------------------------------------------------ the bow (Kodanda)
def bow_tips(draw=1.0):
    """tips of the bow in bow-local coords (grip at 0,0; bow upright; belly toward -x)."""
    bend = 40 + 50 * draw
    return np.array([-bend * 0.9, -470.0]), np.array([-bend * 0.9, 470.0])


def bow(draw=1.0):
    pen = Pen("prop.bow")
    out = []
    top, bot = bow_tips(draw)
    bend = 40 + 50 * draw
    for sgn in (-1, 1):
        tip = top if sgn < 0 else bot
        limb_pts = np.array([(6, 0), (14, sgn * 120), (6, sgn * 260), (-bend * 0.4, sgn * 380), tip,
                             (tip[0] + 22, tip[1] + sgn * 26)], float)
        c = crspline(limb_pts, step=P(2))
        out.append(ink(c[:: max(1, len(c) // 30)], w=22, col=INK, seed=pen.s(), taper=(0.02, 0.5), press=0.2, peak=0.1))
        out.append(ink(c[:: max(1, len(c) // 30)], w=14, col=C.GOLD, seed=pen.s(), taper=(0.02, 0.5), press=0.2, peak=0.1))
        out.append(ink((c + [4, 0])[:: max(1, len(c) // 30)][: len(c) // 2], w=4, col=C.GOLD_L, seed=pen.s(), taper=(0.1, 0.6)))
        for u in (0.25, 0.5, 0.75):
            p = c[int(len(c) * u)]
            out.append(ink([p + [-10, 0], p + [10, 0]], w=5, col=C.RED, seed=pen.s()))
        out.append(sparkle(*(c[int(len(c) * 0.62)] + [4, 0]), r=9, seed=pen.s()))
    grip = np.array([(-12, -50), (16, -50), (20, 50), (-10, 50)], float)
    out.append(shape(grip, C.RED, w=3.2, seed=pen.s(), smooth=False))
    out.append(clipped(grip, [ink([(-14, y), (22, y + 10)], w=2.0, col=C.RED_D, seed=pen.s()) for y in range(-50, 50, 12)]))
    return "".join(out)


BOW_BOX = (-160, -520, 80, 520)


def arrow(length=520, brahma=False):
    """arrow along +x, nock at (0, 0)"""
    pen = Pen("prop.arrow.%s" % brahma)
    out = []
    if brahma:
        out.append(path_el(ellipse_pts(length * 0.55, 0, length * 0.62, 34, n=24), C.GOLD_L, 0.45))
        out.append(path_el(ellipse_pts(length * 0.55, 0, length * 0.55, 18, n=24), C.GLINT, 0.5))
    out.append(ink([(0, 0), (length, 0)], w=8, col=INK, seed=pen.s(), taper=(0.02, 0.02), press=0.1))
    out.append(ink([(4, -1), (length - 4, -1)], w=4, col=C.GOLD_L if brahma else C.GOLD, seed=pen.s(), taper=(0.02, 0.02)))
    for sgn in (-1, 1):
        f = np.array([(6, 0), (60, 0), (40, sgn * 26), (0, sgn * 24)], float)
        out.append(shape(f, C.RED, w=2.6, seed=pen.s(), breaks=1, smooth=False))
        out.append(fine([(10, sgn * 6), (44, sgn * 18)], w=1.4, seed=pen.s()))
    head = np.array([(length - 6, -14), (length + 46, 0), (length - 6, 14), (length + 4, 0)], float)
    out.append(shape(head, C.GOLD, w=3, seed=pen.s(), breaks=1, smooth=False))
    out.append(sparkle(length + 20, -2, r=12 if brahma else 8, seed=pen.s()))
    return "".join(out)


def arrow_box(length=520):
    return (-20, -60, length + 80, 60)
