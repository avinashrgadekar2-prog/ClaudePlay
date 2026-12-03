"""Matali's body: small, wiry, seated on the chariot's driving board. Torso local coords: neck base (0, 0).
Faces screen-left in 3/4 (turned back toward Rama). Light from the upper right."""
import math

import numpy as np

from kit.ink import (INK, FINE, P, Pen, blob, clipped, crspline, ellipse_pts, fine, halfplane, ink, outline, path_el,
                     shape, sparkle, ticks, dots, dash_row)
from kit import palette as C
from cast.common import limb, wrist, hand_svg

SH_NEAR = (64.0, 30.0)
SH_FAR = (-66.0, 26.0)
CHEST = (-10.0, 110.0)

TORSO = [(-30, -6), (-70, 14), (-86, 60), (-80, 140), (-70, 230), (64, 232), (76, 150), (80, 60), (66, 14), (30, -6)]


def torso(legs=True):
    pen = Pen("matali.torso")
    out = []
    if legs:
        out.append(_legs(pen))
    t = np.array(TORSO, float)
    out.append(blob(t, C.INDIGO, seed=pen.s()))
    out.append(clipped(t, [path_el(halfplane(84, (-40, -20)), C.INDIGO_D),
                           blob(np.array([(20, 30), (70, 40), (72, 120), (40, 110)]), C.INDIGO_L, op=0.7, seed=pen.s()),
                           ink([(-40, -4), (-10, 60), (30, -4)], w=9, col=C.GOLD, seed=pen.s()),
                           ink([(-84, 210), (70, 210)], w=9, col=C.GOLD, seed=pen.s())]))
    out.append(outline(t, w=4.2, seed=pen.s(), breaks=3))
    # ribs showing at the open neck
    out.append(blob(np.array([(-30, -2), (-10, 50), (24, -2)]), C.SKIN, seed=pen.s()))
    out.append(ticks([(-10, 12), (-6, 24), (-2, 36)], length=8, angle=0, seed=pen.s()))
    # crimson sash
    sash = np.array([(-78, 180), (70, 176), (72, 206), (-76, 212)], float)
    out.append(shape(sash, C.RED, w=3.2, seed=pen.s(), smooth=False))
    out.append(shape(np.array([(30, 196), (54, 210), (50, 270), (30, 286), (22, 240)]), C.RED, w=2.8, seed=pen.s(), breaks=2))
    return "".join(out)


def _legs(pen):
    """seated: thighs forward (screen-left), shins down"""
    out = []
    th = np.array([(-74, 214), (64, 214), (60, 270), (-150, 300), (-200, 296), (-206, 250)], float)
    out.append(shape(th, C.LILAC, w=4, seed=pen.s(), breaks=2))
    out.append(clipped(th, [path_el(halfplane(84, (-60, 200)), C.INDIGO_L)]))
    sh = np.array([(-206, 260), (-160, 266), (-170, 420), (-200, 424)], float)
    out.append(shape(sh, C.SKIN, w=3.8, seed=pen.s(), breaks=2))
    out.append(clipped(sh, [path_el(halfplane(84, (-190, 250)), C.SKIN_D)]))
    out.append(shape(np.array([(-206, 420), (-160, 420), (-150, 446), (-236, 446)]), C.SKIN_D, w=3.4, seed=pen.s(), breaks=2))
    out.append(ink([(-204, 412), (-166, 412)], w=6, col=C.GOLD, seed=pen.s()))
    return "".join(out)


TORSO_BOX = (-260, -60, 120, 470)

ARM_POSES = {
    "reins": [(0, 0), (-30, 120), (-120, 160)],
    "reins_near": [(0, 0), (20, 124), (-70, 170)],
    "point_chest": [(0, 0), (40, 130), (-30, 104)],   # near arm: jabbing a finger at his own heart
    "throw_up_near": [(0, 0), (50, -90), (30, -200)],
    "throw_up_far": [(0, 0), (-60, -90), (-40, -200)],
}
ARM_BOX = (-200, -280, 160, 260)


def arm(pose, near):
    return limb(ARM_POSES[pose], 46, 34, C.BRONZE, f"matali.arm.{pose}.{near}", near=near, armlet=None,
                light_ang=1 if not near else -1, sleeve=(C.INDIGO if near else C.INDIGO_D, C.INDIGO_D, 0.32))


def arm_wrist(pose):
    return wrist(ARM_POSES[pose], ext=6)


def hand_part(kind, lit=True, flip=False):
    return hand_svg(kind, C.BRONZE, C.NAIL, lit=lit, flip=flip, seed=71, scale=0.86, fat=0.92)
