"""Ravana's body, arms, sword and the fan of nine back heads. Torso local coords: neck base (0, 0), y down.
Faces screen-left in 3/4: his left shoulder is the near one (screen-right). Light from the upper right."""
import math

import numpy as np

from kit.ink import (INK, FINE, P, Pen, blob, clipped, crspline, ellipse_pts, fine, halfplane, ink, outline, path_el,
                     shape, sparkle, ticks, dots, dash_row)
from kit import palette as C
from cast.common import limb, wrist, hand_svg

SH_NEAR = (176.0, 70.0)
SH_FAR = (-178.0, 64.0)
HEART = (-40.0, 170.0)     # where Brahma's arrow strikes: the gold medallion over the heart

TORSO = [(-90, -10), (-190, 30), (-226, 110), (-236, 220), (-250, 330), (-236, 420), (-190, 470), (150, 470),
         (196, 400), (210, 300), (214, 180), (204, 80), (170, 24), (90, -10)]


def torso(legs=True):
    pen = Pen("ravana.torso")
    out = []
    if legs:
        out.append(_legs(pen))
    t = np.array(TORSO, float)
    out.append(blob(t, C.SKIN, seed=pen.s()))
    inner = [path_el(halfplane(80, (-110, -20)), C.SKIN_D)]
    # belly: bare bronze, light on the far side of the curve
    inner.append(blob(np.array([(60, 330), (150, 320), (170, 400), (110, 440)]), C.SKIN_L, seed=pen.s()))
    # indigo cuirass over the chest, gold trim
    cu = np.array([(-196, 34), (176, 28), (206, 120), (196, 290), (40, 318), (-120, 312), (-232, 280), (-228, 100)], float)
    inner.append(blob(cu, C.INDIGO, seed=pen.s()))
    inner.append(clipped(cu, [path_el(halfplane(80, (-80, 0)), C.INDIGO_D),
                              blob(np.array([(80, 50), (170, 60), (186, 160), (120, 150)]), C.INDIGO_L, op=0.7, seed=pen.s())]))
    inner.append(ink([(-232, 280), (-120, 312), (40, 318), (196, 290)], w=12, col=C.GOLD, seed=pen.s(), press=0.1))
    inner.append(dash_row(crspline(np.array([(-226, 268), (-120, 298), (40, 304), (190, 278)], float), step=P(2)),
                          spacing=14, length=6, ang=80, col=C.GOLD_L, op=0.9))
    # scale rows on the cuirass: short ticks, never hatching
    for k in range(4):
        y = 90 + k * 50
        inner.append(dash_row(crspline(np.array([(-200, y + 10), (-40, y - 6), (180, y + 6)], float), step=P(2)),
                              spacing=26, length=10, ang=100, col=C.INDIGO_L, op=0.6))
    out.append(clipped(t, inner))
    out.append(outline(t, w=4.8, seed=pen.s(), breaks=4))
    out.append(outline(cu, w=3.6, seed=pen.s(), breaks=3))
    # navel and belly fold
    out.append(path_el(ellipse_pts(-36, 400, 8, 6, n=8), FINE, 0.85))
    out.append(fine([(-160, 360), (-60, 380), (60, 372)], w=2.0, seed=pen.s()))
    # the gold medallion over the heart
    hx, hy = HEART
    for r_, col in ((64, C.GOLD), (44, C.GOLD_L), (24, C.RED)):
        out.append(shape(ellipse_pts(hx, hy, r_, r_ * 1.02, n=16), col, w=3.2, seed=pen.s(), breaks=2))
    out.append(clipped(ellipse_pts(hx, hy, 64, 65, n=16), [path_el(halfplane(80, (hx - 10, hy - 70)), C.GOLD_D, 0.8)]))
    out.append(sparkle(hx + 18, hy - 22, r=14, seed=pen.s()))
    # belt and crimson sash
    belt = np.array([(-244, 430), (200, 424), (196, 466), (-236, 474)], float)
    out.append(shape(belt, C.RED, w=3.8, seed=pen.s(), smooth=False))
    out.append(clipped(belt, [path_el(halfplane(80, (-120, 400)), C.RED_D)]))
    out.append(ink([(-240, 450), (198, 444)], w=8, col=C.GOLD, seed=pen.s(), press=0.1))
    out.append(shape(ellipse_pts(-30, 448, 26, 22, n=12), C.GOLD, w=3, seed=pen.s(), breaks=1))
    out.append(sparkle(-24, 442, r=9, seed=pen.s()))
    # gold shoulder pads with spikes
    for (sx, sy, sgn) in ((SH_FAR[0], SH_FAR[1], -1), (SH_NEAR[0], SH_NEAR[1], 1)):
        pad = ellipse_pts(sx, sy, 74, 52, n=16, a0=math.pi, sweep=math.pi)
        pad = np.vstack([pad, [(sx + 74, sy + 6), (sx - 74, sy + 6)]])
        out.append(shape(pad, C.GOLD, w=3.6, seed=pen.s(), breaks=2))
        out.append(clipped(pad, [path_el(halfplane(80, (sx - 20, sy - 60)), C.GOLD_D)]))
        for k in range(3):
            bx = sx - 40 + k * 40
            sp = np.array([(bx - 10, sy - 40 + abs(k - 1) * 10), (bx + 2, sy - 86 + abs(k - 1) * 16),
                           (bx + 12, sy - 40 + abs(k - 1) * 10)], float)
            out.append(shape(sp, C.GOLD_L, w=2.6, seed=pen.s(), breaks=1, smooth=False))
        out.append(dots([(sx - 50, sy - 10), (sx - 20, sy - 22), (sx + 20, sy - 22), (sx + 50, sy - 10)], r=3, col=C.RED,
                        op=1.0, seed=pen.s()))
    return "".join(out)


def _legs(pen):
    out = []
    d = np.array([(-220, 440), (180, 440), (210, 560), (190, 700), (40, 704), (0, 620), (-40, 704), (-200, 700),
                  (-236, 560)], float)
    out.append(blob(d, C.RED, seed=pen.s()))
    out.append(clipped(d, [path_el(halfplane(80, (-80, 440)), C.RED_D),
                           path_el(np.array([(-260, 670), (230, 670), (230, 720), (-260, 720)]), C.GOLD)]))
    out.append(outline(d, w=4.4, seed=pen.s(), breaks=3))
    for x0 in (-150, -90, 60, 120):
        out.append(fine([(x0, 480), (x0 + 6, 580), (x0, 660)], w=1.9, seed=pen.s()))
    for fx_ in (-130, 110):
        f = np.array([(fx_ - 60, 700), (fx_ + 40, 700), (fx_ + 50, 740), (fx_ - 90, 742)], float)
        out.append(shape(f, C.SKIN_D, w=3.6, seed=pen.s(), breaks=2))
        out.append(ink([(fx_ - 60, 704), (fx_ + 40, 704)], w=9, col=C.GOLD, seed=pen.s()))
    return "".join(out)


TORSO_BOX = (-300, -120, 290, 760)
TORSO_BOX_NOLEGS = (-300, -120, 290, 500)

ARM_POSES = {
    "sword_up": [(0, 0), (-150, -40), (-250, -190)],     # far arm, sword raised out to the side
    "sword_point": [(0, 0), (-150, 60), (-300, 30)],     # far arm, sword thrust at Rama
    "fist_hip": [(0, 0), (80, 150), (10, 260)],          # near arm, fist on the hip
    "flail_far": [(0, 0), (-120, -120), (-60, -270)],
    "flail_near": [(0, 0), (120, -100), (80, -260)],
    "clutch": [(0, 0), (-20, 170), (-150, 120)],         # near arm, hand to the heart
}
ARM_BOX = (-380, -340, 300, 340)
SWORD_ROT = {"sword_up": -157, "sword_point": 163}


def arm(pose, near):
    return limb(ARM_POSES[pose], 92, 66, C.BRONZE, f"ravana.arm.{pose}.{near}", near=near, bulge=16, armlet=0.3,
                light_ang=1 if not near else -1)


def arm_wrist(pose):
    return wrist(ARM_POSES[pose], ext=10)


def hand_part(kind, lit=True, flip=False):
    return hand_svg(kind, C.BRONZE, C.NAIL, lit=lit, flip=flip, seed=53, scale=1.32, fat=1.18)


def sword():
    """Chandrahas: curved scimitar. Grip at (0, 0); blade rises toward -y and curves toward -x."""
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

# nine back heads in a row on the cape: (neck x, neck y, tilt deg, scale) in torso coords; drawn behind the torso
BACK_HEADS = [(-250, -50, -8, 0.66), (-400, -6, -14, 0.62), (-540, 50, -20, 0.58), (-664, 118, -26, 0.54),
              (250, -50, 8, 0.66), (400, -6, 14, 0.62), (540, 50, 20, 0.58), (664, 118, 26, 0.54), (776, 196, 32, 0.5)]


def cape():
    """crimson cape fanned out behind the shoulders; the back heads' necks rise out of its top edge"""
    pen = Pen("ravana.cape")
    top = [(-720, 150)] + [(x, y + 14) for (x, y, t, s) in BACK_HEADS[3::-1]] + [(0, -30)] + \
          [(x, y + 14) for (x, y, t, s) in BACK_HEADS[4:]] + [(830, 250)]
    bottom = [(700, 420), (420, 470), (200, 480), (-200, 480), (-430, 450), (-640, 380)]
    poly = np.array(top + bottom, float)
    out = [blob(poly, C.RED, seed=pen.s())]
    out.append(clipped(poly, [path_el(halfplane(80, (-140, -100)), C.RED_D),
                              blob(np.array([(420, 60), (700, 220), (680, 380), (420, 300)]), C.RED, seed=pen.s())]))
    out.append(outline(poly, w=4.6, seed=pen.s(), breaks=5))
    trim = crspline(np.array(bottom, float), step=P(2))
    out.append(ink(trim[:: max(1, len(trim) // 20)], w=12, col=C.GOLD, seed=pen.s(), press=0.1))
    out.append(dash_row(trim, spacing=16, length=6, ang=80, col=C.GOLD_L, op=0.9))
    for x0 in (-520, -300, 300, 520):
        out.append(fine([(x0, 140 + abs(x0) * 0.08), (x0 * 0.95, 300), (x0 * 0.9, 420)], w=2.0, seed=pen.s()))
    return "".join(out)


CAPE_BOX = (-760, -120, 880, 520)
