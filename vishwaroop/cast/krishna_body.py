"""Krishna's body, front-on: slender and graceful. Torso local coords: neck base (0, 0), y down.
Yellow silk (pitambara) dhoti, a yellow shawl over the shoulders, a teal sash, layered gold necklaces with the
Kaustubha jewel, and the long Vaijayanti garland of flowers. SH_NEAR is screen-right (lit), SH_FAR screen-left."""
import math

import numpy as np

from kit.ink import (INK, FINE, P, Pen, blob, clipped, crspline, ellipse_pts, fine, halfplane, ink, outline, path_el,
                     shape, sparkle, ticks, dots, dash_row)
from kit import palette as C
from cast.common import limb, wrist, hand_svg, tube

SK_D, SK, SK_L = C.KRISHNA_SKIN
SH_NEAR = (170.0, 62.0)
SH_FAR = (-170.0, 62.0)

_TH = [(0, -6), (58, -6), (126, 20), (172, 56), (184, 110), (172, 190), (146, 258), (120, 318), (112, 360)]
TORSO = _TH + [(-x, y) for (x, y) in _TH[::-1][:-1]]


def flower(x, y, r, col, pen):
    pts = []
    for k in range(10):
        a = k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.55
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    return shape(np.array(pts), col, w=1.8, seed=pen.s(), breaks=1) + path_el(ellipse_pts(x, y, r * 0.3, r * 0.3, n=6),
                                                                            C.GOLD_D if col != C.GOLD else C.RED)


def garland(pen, length=640):
    """Vaijayanti mala: flowers and leaves from both shoulders down to the knees"""
    out = []
    path = crspline(np.array([(-120, 30), (-110, 200), (-80, 420), (-30, length - 40), (0, length), (30, length - 40),
                              (80, 420), (110, 200), (120, 30)], float), step=P(15))
    cols = [C.RED, C.GOLD_L, C.LILAC_L, C.GOLD]
    for i, (x, y) in enumerate(path):
        if i % 3 == 1:
            a = math.atan2(*(path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)])[::-1])
            lf = np.array([(x, y), (x + math.cos(a + 1.2) * 22, y + math.sin(a + 1.2) * 22),
                           (x + math.cos(a + 0.7) * 30, y + math.sin(a + 0.7) * 30)], float)
            out.append(shape(lf, C.TEAL, w=1.6, seed=pen.s(), breaks=1))
        out.append(flower(x, y, 11, cols[i % 4], pen))
    return "".join(out)


def torso(legs=True, garland_on=True):
    pen = Pen("krishna.torso")
    out = []
    # the yellow shawl behind the shoulders, its ends falling behind the arms
    for sgn in (-1, 1):
        sh = np.array([(sgn * 120, 10), (sgn * 196, 40), (sgn * 226, 200), (sgn * 250, 420), (sgn * 214, 440),
                       (sgn * 180, 230), (sgn * 150, 80)], float)
        out.append(shape(sh, C.GOLD, w=3.4, seed=pen.s(), breaks=2))
        out.append(clipped(sh, [path_el(halfplane(75, (sgn * 200 - 30, 0)), C.GOLD_D)]))
        out.append(fine([(sgn * 196, 80), (sgn * 214, 240), (sgn * 230, 400)], w=1.8, seed=pen.s()))
    if legs:
        out.append(_legs(pen))
    t = np.array(TORSO, float)
    out.append(blob(t, SK, seed=pen.s()))
    inner = [path_el(halfplane(75, (-110, -10)), SK_D),
             blob(np.array([(40, 60), (140, 64), (166, 116), (120, 160), (50, 150)]), SK_L, seed=pen.s()),
             blob(np.array([(30, 220), (74, 216), (78, 320), (36, 330)]), SK_L, op=0.7, seed=pen.s())]
    out.append(clipped(t, inner))
    out.append(outline(t, w=4.4, seed=pen.s(), breaks=4))
    for sgn in (-1, 1):
        out.append(ink([(sgn * 168, 140), (sgn * 110, 172), (sgn * 40, 168), (sgn * 10, 150)], w=3.0, seed=pen.s(),
                       taper=(0.4, 0.4)))
    out.append(fine([(0, 200), (2, 320)], w=1.8, seed=pen.s()))
    out.append(path_el(ellipse_pts(0, 340, 7, 5, n=8), FINE, 0.85))
    # layered gold necklaces and the Kaustubha jewel
    for k, (dy, w) in enumerate(((40, 12), (80, 9))):
        line = crspline(np.array([(-112, 8), (-60, dy), (0, dy + 18), (60, dy), (112, 8)], float), step=P(4))
        out.append(ink(line[::3], w=w + 4, col=INK, seed=pen.s(), taper=(0.05, 0.05), press=0.05))
        out.append(ink(line[::3], w=w, col=C.GOLD, seed=pen.s(), taper=(0.05, 0.05), press=0.05))
    gem = np.array([(0, 112), (24, 132), (0, 168), (-24, 132)], float)
    out.append(shape(ellipse_pts(0, 136, 34, 38, n=14), C.GOLD, w=3, seed=pen.s(), breaks=1))
    out.append(shape(gem, C.RED, w=2.6, seed=pen.s(), breaks=1, smooth=False))
    out.append(clipped(gem, [path_el(halfplane(75, (-4, 100)), C.RED_D)]))
    out.append(sparkle(8, 128, r=12, seed=pen.s()))
    # teal sash and the yellow waistband
    wb = np.array([(-118, 340), (118, 340), (124, 384), (-124, 384)], float)
    out.append(shape(wb, C.GOLD, w=3.4, seed=pen.s(), smooth=False))
    out.append(clipped(wb, [path_el(halfplane(75, (-60, 330)), C.GOLD_D)]))
    sash = np.array([(-120, 360), (120, 356), (110, 386), (-116, 392)], float)
    out.append(shape(sash, C.TEAL, w=3, seed=pen.s(), smooth=False))
    out.append(clipped(sash, [path_el(halfplane(75, (-50, 340)), C.TEAL_D)]))
    knot = np.array([(60, 372), (90, 380), (100, 480), (74, 520), (60, 440)], float)
    out.append(shape(knot, C.TEAL, w=3, seed=pen.s(), breaks=2))
    out.append(clipped(knot, [path_el(halfplane(75, (70, 370)), C.TEAL_D)]))
    if garland_on:
        out.append(garland(pen, length=640 if legs else 420))
    return "".join(out)


def _legs(pen):
    """pitambara: yellow silk dhoti to the ankles, a pleated fall at the front, coral border; feet with anklets"""
    out = []
    for name, j, sgn in (("krishna.leg.l", [(-56, 380), (-74, 600), (-74, 790)], -1),
                         ("krishna.leg.r", [(56, 380), (74, 600), (74, 790)], 1)):
        jj = np.array(j, float)
        ank = jj[-1]
        # bare foot seen from the front, toes toward us and turned a little outward
        foot = np.array([ank + [-24, -6], ank + [24, -6], ank + [sgn * 14 + 30, 26], ank + [sgn * 16 + 32, 48],
                         ank + [sgn * 10, 58], ank + [sgn * 4 - 34, 50], ank + [sgn * 2 - 32, 24]], float)
        out.append(shape(foot, SK if sgn > 0 else SK_D, w=3.4, seed=pen.s(), breaks=2))
        out.append(clipped(foot, [path_el(halfplane(75, tuple(ank + [-10, 0])), SK_D)]))
        for k in range(4):
            tx = ank[0] + sgn * 10 - 22 + k * 15
            out.append(fine([(tx, ank[1] + 44), (tx + 1, ank[1] + 54)], w=1.7, seed=pen.s()))
        out.append(dots([tuple(ank + [-24 + k * 12, 4]) for k in range(5)], r=3.0, col=C.GOLD_L, op=1.0, seed=pen.s()))
        out.append(tube(jj, [150, 136, 110, 76], C.GOLD, C.GOLD_D, name, folds=5))
        out.append(ink([ank + [-40, -4], ank + [40, -4]], w=10, col=C.RED, seed=pen.s(), press=0.1))
    fall = np.array([(-30, 384), (30, 384), (44, 600), (30, 760), (-30, 760), (-44, 600)], float)
    out.append(shape(fall, C.GOLD_L, w=3.4, seed=pen.s(), breaks=2))
    out.append(clipped(fall, [path_el(halfplane(75, (-20, 380)), C.GOLD)]))
    for x0 in (-16, 0, 16):
        out.append(fine([(x0, 400), (x0 * 1.3, 580), (x0 * 1.2, 750)], w=1.7, seed=pen.s()))
    out.append(ink([(-32, 756), (32, 756)], w=10, col=C.RED, seed=pen.s()))
    return "".join(out)


TORSO_BOX = (-280, -40, 280, 870)
TORSO_BOX_NOLEGS = (-280, -40, 280, 540)

ARM_POSES = {
    "abhaya": [(0, 0), (70, 150), (54, -6)],          # screen-right hand raised, palm out: fear not
    "reveal": [(0, 0), (110, -90), (140, -270)],      # arm flung up as the form appears
    "reins": [(0, 0), (-30, 150), (40, 260)],         # screen-left hand low, holding the reins
    "rest": [(0, 0), (16, 160), (10, 300)],
    "rest_far": [(0, 0), (-16, 160), (-10, 300)],
}
ARM_BOX = (-300, -360, 300, 360)


def arm(pose, near):
    return limb(ARM_POSES[pose], 58, 42, C.KRISHNA_SKIN, f"krishna.arm.{pose}.{near}", near=near, bulge=6, armlet=0.26,
                light_ang=-1 if near else 1)


def arm_wrist(pose):
    return wrist(ARM_POSES[pose], ext=6)


def hand_part(kind, lit=True, flip=False):
    return hand_svg(kind, C.KRISHNA_SKIN, C.NAIL_BLUE, lit=lit, flip=flip, seed=91, scale=1.0, fat=0.94)
