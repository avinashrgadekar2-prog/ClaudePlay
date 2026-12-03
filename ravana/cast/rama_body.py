"""Rama's body, arms, hands and bow. Torso local coords: neck base at (0, 0), y down. Faces screen-right in 3/4:
his right shoulder is the near one (screen-left), his left the far one (screen-right)."""
import math

import numpy as np

from kit.ink import (INK, FINE, P, Pen, blob, clipped, crspline, ellipse_pts, fine, halfplane, ink, outline, path_el,
                     shape, sparkle, ticks, dots, dash_row, normals, arclen)
from kit import palette as C
from cast.common import limb, wrist, hand_svg, tube

SK_D, SK, SK_L = C.RAMA_SKIN
SH_NEAR = (-104.0, 44.0)
SH_FAR = (92.0, 36.0)

TORSO = [(-56, -8), (-112, 18), (-136, 60), (-132, 140), (-110, 220), (-84, 296), (64, 300), (86, 230), (104, 160),
         (116, 104), (110, 50), (84, 14), (40, -6)]


def quiver():
    """gold quiver on his back, gold-fletched arrows over the near shoulder"""
    pen = Pen("rama.quiver")
    out = []
    q = np.array([(-150, -70), (-112, -92), (40, 250), (8, 270)], float)
    for k, (x, y) in enumerate([(-150, -120), (-132, -134), (-114, -128), (-162, -100)]):
        f = np.array([(x, y + 34), (x - 12, y), (x - 4, y - 26), (x + 8, y), (x + 12, y + 34)], float)
        out.append(ink([(x, y + 40), (x + 6, y + 80)], w=3.4, seed=pen.s()))
        out.append(shape(f, C.GOLD_L if k % 2 else C.GOLD, w=2.6, seed=pen.s(), breaks=1))
        out.append(fine([(x - 2, y - 18), (x, y + 30)], w=1.4, seed=pen.s()))
    out.append(shape(q, C.GOLD, w=3.8, seed=pen.s(), smooth=False))
    out.append(clipped(q, [path_el(halfplane(100, (-60, -100)), C.GOLD_D)]))
    for u in (0.2, 0.5, 0.8):
        a = q[0] + (q[3] - q[0]) * u
        b = q[1] + (q[2] - q[1]) * u
        out.append(ink([a, b], w=6, col=C.RED, seed=pen.s()))
    out.append(shape(np.array([(-156, -64), (-106, -98), (-96, -78), (-146, -46)], float), C.GOLD_L, w=3, seed=pen.s(),
                     smooth=False))
    return "".join(out)


def legs_svg(pen):
    """wide archer's stance in a puffy saffron dhoti: front knee bent toward the target, back leg braced"""
    out = []
    back = [(-50, 320), (-150, 530), (-250, 720)]
    front = [(40, 320), (170, 510), (186, 720)]
    for name, j, fw in (("rama.leg.back", back, [150, 150, 120, 96, 70]), ("rama.leg.front", front, [160, 160, 126, 100, 74])):
        jj = np.array(j, float)
        # calf and foot below the gathered cuff
        ank = jj[-1]
        d = jj[-1] - jj[-2]
        d /= np.linalg.norm(d)
        calf = np.array([ank - d * 50 + [-26, 0], ank - d * 50 + [26, 0], ank + [22, 30], ank + [-20, 30]], float)
        out.append(shape(calf, SK_D if "back" in name else SK, w=3.6, seed=pen.s(), breaks=2))
        foot = np.array([ank + [-30, 18], ank + [24, 16], ank + [64, 34], ank + [98, 44], ank + [104, 54], ank + [92, 60],
                         ank + [-26, 60], ank + [-40, 44]], float)
        fc = SK_D if "back" in name else SK
        out.append(shape(foot, fc, w=3.4, seed=pen.s(), breaks=2))
        if "back" not in name:
            out.append(clipped(foot, [blob(np.array([ank + [0, 22], ank + [50, 34], ank + [40, 42], ank + [0, 34]]), SK_L,
                                           seed=pen.s())]))
        for k in range(3):
            tx = ank[0] + 74 + k * 9
            out.append(fine([(tx, ank[1] + 48), (tx + 2, ank[1] + 58)], w=1.6, seed=pen.s()))
        out.append(ink([ank + [-26, 12], ank + [26, 12]], w=6, col=C.GOLD, seed=pen.s()))
        out.append(dots([tuple(ank + [-22 + k * 11, 20]) for k in range(5)], r=2.6, col=C.GOLD_L, op=1.0, seed=pen.s()))
        out.append(tube(np.vstack([jj[:-1], jj[-1] - d * 40]), fw, C.SAFFRON if "front" in name else C.SAFFRON,
                        C.RED, name))
        cuff = jj[-1] - d * 42
        out.append(ink([cuff + [-40, 0], cuff + [40, 0]], w=10, col=C.GOLD, seed=pen.s(), press=0.1))
    # front pleated fall between the legs
    fall = np.array([(-30, 310), (40, 310), (60, 470), (30, 560), (-6, 560), (-24, 470)], float)
    out.append(shape(fall, C.SAFFRON_L, w=3.6, seed=pen.s(), breaks=2))
    for x0 in (-6, 14, 34):
        out.append(fine([(x0, 330), (x0 + 6, 440), (x0 + 2, 550)], w=1.8, seed=pen.s()))
    return "".join(out)


def torso(legs=True):
    pen = Pen("rama.torso")
    out = [quiver()]
    if legs:
        out.append(legs_svg(pen))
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
    # gold collar and a string of dark beads
    col = [(-66, 2), (-30, 50), (10, 64), (50, 50), (80, 14)]
    out.append(ink(col, w=16, col=C.GOLD, seed=pen.s(), taper=(0.1, 0.1), press=0.1))
    out.append(ink([(p[0], p[1] + 6) for p in col], w=3, col=C.GOLD_D, seed=pen.s()))
    out.append(ink([(p[0], p[1] - 7) for p in col], w=2.4, seed=pen.s()))
    out.append(ink([(p[0], p[1] + 9) for p in col], w=2.4, seed=pen.s()))
    pend = np.array([(0, 66), (22, 66), (24, 92), (11, 108), (-2, 92)], float)
    out.append(shape(pend, C.GOLD, w=2.8, seed=pen.s(), breaks=1))
    out.append(shape(ellipse_pts(11, 84, 7, 9, n=10), C.RED, w=2, seed=pen.s(), breaks=1))
    out.append(sparkle(14, 80, r=8, seed=pen.s()))
    chain_ = crspline(np.array([(-80, 10), (-50, 120), (10, 170), (66, 120), (92, 30)], float), step=P(9))
    for i, (x, y) in enumerate(chain_):
        out.append(path_el(ellipse_pts(x, y, P(4.4), P(4.4), n=7), C.RED_D))
        out.append(path_el(ellipse_pts(x - P(1.2), y - P(1.2), P(1.4), P(1.4), n=5), C.SAFFRON_L, 0.8))
    # saffron upper cloth: from the far shoulder across the chest to the near hip
    utt = np.array([(60, 6), (114, 40), (40, 160), (-60, 270), (-110, 300), (-130, 250), (-40, 170), (30, 70)], float)
    out.append(blob(utt, C.SAFFRON, seed=pen.s()))
    out.append(clipped(utt, [path_el(halfplane(100, (-10, 100)), C.RED),
                             ink([(100, 40), (10, 150), (-100, 270)], w=5, col=C.SAFFRON_L, seed=pen.s(), taper=(0.3, 0.3))]))
    out.append(outline(utt, w=4.0, seed=pen.s(), breaks=3))
    for k in range(3):
        out.append(fine([(78 - k * 26, 40 + k * 30), (20 - k * 26, 130 + k * 30), (-60 - k * 10, 230 + k * 10)], w=1.9,
                        seed=pen.s()))
    tail = np.array([(-112, 270), (-140, 300), (-196, 420), (-176, 470), (-150, 400), (-118, 320)], float)
    out.append(shape(tail, C.SAFFRON, w=3.4, seed=pen.s(), breaks=2))
    out.append(clipped(tail, [path_el(halfplane(100, (-150, 300)), C.RED)]))
    # gold sash at the waist, knotted, one end hanging
    sash = np.array([(-92, 280), (70, 284), (74, 324), (-90, 318)], float)
    out.append(shape(sash, C.GOLD, w=3.6, seed=pen.s(), smooth=False))
    out.append(clipped(sash, [path_el(halfplane(100, (-10, 270)), C.GOLD_D),
                              ink([(-90, 300), (70, 304)], w=4, col=C.GOLD_L, seed=pen.s())]))
    knot = np.array([(30, 300), (62, 318), (70, 420), (44, 470), (28, 380)], float)
    out.append(shape(knot, C.GOLD, w=3, seed=pen.s(), breaks=2))
    out.append(clipped(knot, [path_el(halfplane(100, (40, 300)), C.GOLD_D)]))
    out.append(fine([(40, 330), (50, 400), (46, 450)], w=1.8, seed=pen.s()))
    return "".join(out)


TORSO_BOX = (-320, -150, 300, 810)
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
        out.append(shape(f, C.GOLD_L, w=2.6, seed=pen.s(), breaks=1, smooth=False))
        out.append(fine([(10, sgn * 6), (44, sgn * 18)], w=1.4, seed=pen.s()))
    head = np.array([(length - 6, -14), (length + 46, 0), (length - 6, 14), (length + 4, 0)], float)
    out.append(shape(head, C.GOLD, w=3, seed=pen.s(), breaks=1, smooth=False))
    out.append(sparkle(length + 20, -2, r=12 if brahma else 8, seed=pen.s()))
    return "".join(out)


def arrow_box(length=520):
    return (-20, -60, length + 80, 60)
