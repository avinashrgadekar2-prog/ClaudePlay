"""Ravana's body, front-on: broad, muscular and loaded with gold. Torso local coords: neck base (0, 0), y down.
SH_NEAR is screen-right (lit, his left shoulder), SH_FAR screen-left (shade, his right, the sword arm).
The nine other heads stand in a straight row either side of the main one: four to the left, five to the right,
smaller toward the ends, each inner head overlapping the one outside it. Light from the upper right."""
import math

import numpy as np

from kit.ink import (INK, FINE, P, Pen, blob, clipped, crspline, ellipse_pts, fine, halfplane, ink, outline, path_el,
                     shape, sparkle, ticks, dots, dash_row)
from kit import palette as C
from cast.common import limb, wrist, hand_svg, tube

SH_NEAR = (206.0, 70.0)
SH_FAR = (-206.0, 70.0)
HEART = (0.0, 214.0)       # where Brahma's arrow strikes: the gold heart medallion

_TH = [(0, -6), (74, -6), (150, 22), (214, 58), (238, 110), (232, 190), (200, 260), (164, 320), (150, 400)]
TORSO = _TH + [(-x, y) for (x, y) in _TH[::-1][:-1]]


def torso(legs=True):
    pen = Pen("ravana.torso")
    out = []
    if legs:
        out.append(_legs(pen))
    t = np.array(TORSO, float)
    out.append(blob(t, C.SKIN, seed=pen.s()))
    inner = [path_el(halfplane(75, (-70, -10)), C.SKIN_D)]
    # light on the lit pec and the lit side of the belly
    inner.append(blob(np.array([(40, 70), (150, 70), (196, 130), (150, 176), (60, 160)]), C.SKIN_L, seed=pen.s()))
    inner.append(blob(np.array([(30, 236), (80, 230), (84, 340), (36, 350)]), C.SKIN_L, op=0.85, seed=pen.s()))
    out.append(clipped(t, inner))
    out.append(outline(t, w=4.8, seed=pen.s(), breaks=4))
    # muscles: pec undersides, sternum, ab blocks as short strokes and ticks
    for sgn in (-1, 1):
        out.append(ink([(sgn * 206, 150), (sgn * 140, 192), (sgn * 60, 190), (sgn * 12, 170)], w=3.8, seed=pen.s(),
                       taper=(0.3, 0.3)))
        for y in (250, 300, 350):
            out.append(fine([(sgn * 14, y - 6), (sgn * 56, y), (sgn * 72, y - 10)], w=2.2, seed=pen.s()))
        out.append(fine([(sgn * 84, 236), (sgn * 94, 300), (sgn * 90, 360)], w=2.0, seed=pen.s()))
        out.append(fine([(sgn * 176, 210), (sgn * 150, 240), (sgn * 140, 270)], w=2.0, seed=pen.s()))
    out.append(fine([(0, 90), (0, 160)], w=2.0, seed=pen.s()))
    out.append(fine([(0, 220), (2, 360)], w=2.0, seed=pen.s()))
    out.append(ticks([(-110, 110), (-140, 130), (-40, 280), (-36, 330), (120, 214), (60, 280)], length=7, angle=None,
                     seed=pen.s()))
    out.append(path_el(ellipse_pts(0, 384, 8, 6, n=8), FINE, 0.85))
    # broad gold collar with a row of rubies and bead fringe
    col_out = np.array([(-150, 16), (-100, 70), (-40, 96), (40, 96), (100, 70), (150, 16), (120, 2), (60, 40), (0, 50),
                        (-60, 40), (-120, 2)], float)
    out.append(shape(col_out, C.GOLD, w=3.6, seed=pen.s(), breaks=2))
    out.append(clipped(col_out, [path_el(halfplane(75, (-40, -10)), C.GOLD_D),
                                 ink([(-120, 30), (-60, 66), (0, 74), (60, 66), (120, 30)], w=5, col=C.GOLD_L,
                                     seed=pen.s())]))
    for k, x in enumerate((-96, -50, 0, 50, 96)):
        y = 70 - abs(x) * 0.28 + 6
        out.append(shape(ellipse_pts(x, y, 9, 10, n=10), C.RED, w=2.2, seed=pen.s(), breaks=1))
    fr = crspline(np.array([(-140, 40), (-80, 92), (0, 110), (80, 92), (140, 40)], float), step=P(13))
    out.append(dots([(x, y + 6) for x, y in fr], r=4, col=C.GOLD_L, op=1.0, seed=pen.s()))
    # two long chains looping down to the heart medallion
    for sgn, sag in ((-1, 0), (1, 0), (-1, 40), (1, 40)):
        ch = crspline(np.array([(sgn * 150, 40), (sgn * (110 - sag * 0.3), 150 + sag), (sgn * 40, HEART[1] - 10 + sag * 0.6),
                                (0, HEART[1] - 30 + sag)], float), step=P(10))
        for (x, y) in ch:
            out.append(path_el(ellipse_pts(x, y, P(4.6), P(4.6), n=7), INK))
            out.append(path_el(ellipse_pts(x - P(0.8), y - P(0.8), P(3), P(3), n=6), C.GOLD))
    # the heart medallion
    hx, hy = HEART
    heart = np.array([(hx, hy + 54), (hx - 44, hy + 10), (hx - 46, hy - 22), (hx - 24, hy - 40), (hx, hy - 26),
                      (hx + 24, hy - 40), (hx + 46, hy - 22), (hx + 44, hy + 10)], float)
    out.append(shape(heart, C.GOLD, w=3.6, seed=pen.s(), breaks=2))
    out.append(clipped(heart, [path_el(halfplane(75, (hx - 10, hy - 60)), C.GOLD_D)]))
    gem = ellipse_pts(hx, hy - 2, 18, 20, n=12)
    out.append(shape(gem, C.RED, w=2.6, seed=pen.s(), breaks=1))
    out.append(clipped(gem, [path_el(halfplane(75, (hx - 4, hy - 30)), C.RED_D)]))
    out.append(sparkle(hx + 10, hy - 14, r=13, seed=pen.s()))
    # gold belt, saffron waist cloth knotted at the front
    wc = np.array([(-160, 388), (160, 388), (176, 450), (-176, 450)], float)
    out.append(shape(wc, C.SAFFRON, w=3.8, seed=pen.s(), smooth=False))
    out.append(clipped(wc, [path_el(halfplane(75, (-60, 380)), C.RED)]))
    for x0 in (-120, -60, 50, 110):
        out.append(fine([(x0, 400), (x0 + 10, 420), (x0 + 6, 444)], w=1.8, seed=pen.s()))
    belt = np.array([(-158, 374), (158, 374), (162, 400), (-162, 400)], float)
    out.append(shape(belt, C.GOLD, w=3.4, seed=pen.s(), smooth=False))
    out.append(clipped(belt, [path_el(halfplane(75, (-40, 360)), C.GOLD_D)]))
    out.append(dash_row(crspline(np.array([(-150, 387), (150, 387)], float), step=P(2)), spacing=16, length=6, ang=90,
                        col=FINE))
    clasp = ellipse_pts(0, 388, 30, 24, n=14)
    out.append(shape(clasp, C.GOLD_L, w=3, seed=pen.s(), breaks=1))
    out.append(shape(ellipse_pts(0, 388, 12, 11, n=10), C.RED, w=2.2, seed=pen.s(), breaks=1))
    out.append(sparkle(8, 380, r=10, seed=pen.s()))
    if legs:
        fall = np.array([(-34, 446), (34, 446), (48, 600), (20, 640), (-20, 640), (-44, 600)], float)
        out.append(shape(fall, C.SAFFRON, w=3.6, seed=pen.s(), breaks=2))
        out.append(clipped(fall, [path_el(halfplane(75, (-14, 440)), C.RED)]))
        out.append(ink([(-46, 620), (0, 646), (46, 620)], w=8, col=C.GOLD, seed=pen.s()))
        for x0 in (-14, 12):
            out.append(fine([(x0, 460), (x0 + 4, 540), (x0, 620)], w=1.8, seed=pen.s()))
    return "".join(out)


def _legs(pen):
    """wide planted stance in a puffy crimson dhoti with gold hems; curled gold shoes"""
    out = []
    for name, j, sgn in (("ravana.leg.l", [(-80, 420), (-190, 600), (-230, 790)], -1),
                         ("ravana.leg.r", [(80, 420), (190, 600), (230, 790)], 1)):
        jj = np.array(j, float)
        ank = jj[-1]
        # gold shoe with a curled toe pointing outward
        shoe = np.array([ank + [-50, 10], ank + [50, 10], ank + [sgn * 90, 40], ank + [sgn * 120, 20], ank + [sgn * 110, 54],
                         ank + [-sgn * 56, 60]], float)
        out.append(shape(shoe, C.GOLD, w=3.6, seed=pen.s(), breaks=2))
        out.append(clipped(shoe, [path_el(halfplane(75, (ank[0] - 10, ank[1])), C.GOLD_D)]))
        out.append(sparkle(ank[0] + sgn * 60, ank[1] + 30, r=9, seed=pen.s()))
        calf = np.array([ank + [-30, -50], ank + [30, -50], ank + [34, 14], ank + [-34, 14]], float)
        out.append(shape(calf, C.SKIN if sgn > 0 else C.SKIN_D, w=3.6, seed=pen.s(), breaks=2))
        out.append(ink([ank + [-34, 0], ank + [34, 0]], w=8, col=C.GOLD, seed=pen.s()))
        d = jj[-1] - jj[-2]
        d /= np.linalg.norm(d)
        out.append(tube(np.vstack([jj[:-1], jj[-1] - d * 44]), [190, 200, 170, 130, 96], C.RED, C.RED_D, name, folds=5))
        cuff = jj[-1] - d * 46
        out.append(ink([cuff + [-52, 0], cuff + [52, 0]], w=14, col=C.GOLD, seed=pen.s(), press=0.1))
        out.append(ink([cuff + [-52, 9], cuff + [52, 9]], w=2.4, seed=pen.s()))
    return "".join(out)


TORSO_BOX = (-370, -60, 370, 880)
TORSO_BOX_NOLEGS = (-260, -60, 260, 470)

ARM_POSES = {
    "hip_near": [(0, 0), (124, 150), (14, 280)],          # fist on the hip, elbow out (screen-right arm)
    "hip_far": [(0, 0), (-124, 150), (-14, 280)],           # same, screen-left arm
    "sword_down": [(0, 0), (-70, 160), (-130, 310)],       # screen-left arm, sword held down and out
    "sword_up": [(0, 0), (-150, -40), (-200, -230)],       # screen-left arm, sword raised
    "sword_point": [(0, 0), (-160, 50), (-320, 40)],       # screen-left arm thrust at Rama
    "clutch": [(0, 0), (40, 170), (-150, 140)],            # screen-right hand to the heart
    "flail_far": [(0, 0), (-150, -70), (-250, -230)],
    "flail_near": [(0, 0), (150, -70), (250, -230)],
}
ARM_BOX = (-420, -330, 420, 400)


def _blade_rot(pose, angle):
    """sword rotation (deg) so the blade points at `angle` (deg, screen) given the forearm of `pose`"""
    j = np.array(ARM_POSES[pose], float)
    d = j[-1] - j[-2]
    return angle - math.degrees(math.atan2(d[1], d[0])) + 180


SWORD_ROT = {"sword_down": _blade_rot("sword_down", 116), "sword_up": _blade_rot("sword_up", -98),
             "sword_point": _blade_rot("sword_point", 180)}


def arm(pose, near):
    return limb(ARM_POSES[pose], 96, 70, C.BRONZE, f"ravana.arm.{pose}.{near}", near=near, bulge=18, armlet=0.26,
                light_ang=-1 if near else 1)


def arm_wrist(pose):
    return wrist(ARM_POSES[pose], ext=10)


def hand_part(kind, lit=True, flip=False):
    return hand_svg(kind, C.BRONZE, C.NAIL, lit=lit, flip=flip, seed=53, scale=1.32, fat=1.18)


def epaulette(sgn):
    """gold shoulder cap with a bead fringe, centred on the shoulder joint"""
    pen = Pen(f"ravana.epaulette.{sgn}")
    out = []
    cap = ellipse_pts(0, 0, 76, 56, n=18, a0=math.pi, sweep=math.pi)
    cap = np.vstack([cap, [(sgn * 70, 26), (0, 40), (-sgn * 70, 26)]])
    out.append(shape(cap, C.GOLD, w=3.6, seed=pen.s(), breaks=2))
    out.append(clipped(cap, [path_el(halfplane(75, (-24, -60)), C.GOLD_D),
                             ink([(-50, -30), (0, -46), (50, -30)], w=5, col=C.GOLD_L, seed=pen.s())]))
    for k in range(3):
        x = -40 + k * 40
        out.append(shape(np.array([(x - 12, -30 + abs(k - 1) * 10), (x, -70 + abs(k - 1) * 14), (x + 12, -30 + abs(k - 1) * 10)],
                                  float), C.GOLD_L, w=2.4, seed=pen.s(), breaks=1, smooth=False))
    out.append(shape(ellipse_pts(0, -6, 12, 12, n=10), C.RED, w=2.2, seed=pen.s(), breaks=1))
    for k in range(7):
        x = -66 + k * 22
        y = 30 + 10 * math.sin(k / 6 * math.pi)
        out.append(ink([(x, y), (x, y + 22)], w=2.2, seed=pen.s()))
        out.append(shape(ellipse_pts(x, y + 28, 6, 7, n=8), C.GOLD if k % 2 else C.RED, w=2.0, seed=pen.s(), breaks=1))
    if sgn > 0:
        out.append(sparkle(30, -30, r=11, seed=pen.s()))
    return "".join(out)


EPAULETTE_BOX = (-100, -90, 100, 80)


def sword():
    """Chandrahas, the moon-blade: curved scimitar. Grip at (0, 0); blade rises toward -y and curves toward -x."""
    pen = Pen("prop.sword")
    out = []
    blade = np.array([(-14, -40), (16, -40), (20, -200), (6, -380), (-40, -540), (-96, -640), (-60, -520),
                      (-30, -380), (-20, -200)], float)
    out.append(blob(blade, C.LILAC, seed=pen.s()))
    out.append(clipped(blade, [path_el(halfplane(80, (-10, -700)), C.INDIGO_L),
                               ink([(10, -60), (8, -300), (-30, -500), (-80, -620)], w=4, col=C.LILAC_L, seed=pen.s())]))
    out.append(outline(blade, w=4.0, seed=pen.s(), breaks=2))
    out.append(fine([(0, -60), (-4, -300), (-44, -520)], w=1.8, seed=pen.s()))
    guard = np.array([(-46, -46), (52, -46), (58, -30), (-52, -30)], float)
    out.append(shape(guard, C.GOLD, w=3.2, seed=pen.s(), smooth=False))
    hilt = np.array([(-12, -30), (12, -30), (14, 60), (-14, 60)], float)
    out.append(shape(hilt, C.RED, w=3, seed=pen.s(), smooth=False))
    out.append(shape(ellipse_pts(0, 74, 18, 16, n=10), C.GOLD, w=3, seed=pen.s(), breaks=1))
    out.append(sparkle(-50, -560, r=18, seed=pen.s(), rot=20))
    out.append(sparkle(10, -200, r=10, seed=pen.s()))
    return "".join(out)


SWORD_BOX = (-130, -680, 80, 110)

# the nine other heads: (x, face-row y, scale, turn) in torso coords, listed outermost first so that the
# inner heads overlap the outer ones. Row y is the neck-base y each head is placed at.
SIDE_HEADS = [(-760, 0.52, -0.7), (-620, 0.59, -0.6), (-470, 0.66, -0.45), (-300, 0.74, -0.3),
              (880, 0.47, 0.75), (760, 0.52, 0.7), (620, 0.59, 0.6), (470, 0.66, 0.45), (300, 0.74, 0.3)]
ROW_Y = -282.0      # where the faces' centre line sits (the main head's face centre)


def side_heads():
    """(x, neck y, scale, turn) for each side head so their faces line up with the main face"""
    out = []
    for (x, s, turn) in SIDE_HEADS:
        out.append((x, ROW_Y + 280 * s + 22 * (1 - s), s, turn))
    return out
