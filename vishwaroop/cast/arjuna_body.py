"""Arjuna's body in 3/4, facing screen-right: a broad archer's chest under a teal cuirass rimmed with gold, gold
shoulder guards, a white dhoti with a violet sash, a quiver on his back, and the Gandiva bow.
Torso local coords: neck base (0, 0), y down. SH_NEAR is screen-left (toward us, in shade), SH_FAR screen-right."""
import math

import numpy as np

from kit.ink import (INK, FINE, P, Pen, blob, clipped, crspline, ellipse_pts, fine, halfplane, ink, outline, path_el,
                     shape, sparkle, ticks, dots)
from kit import palette as C
from cast.common import limb, wrist, hand_svg, tube

SK_D, SK, SK_L = C.WHEAT
SH_NEAR = (-150.0, 58.0)
SH_FAR = (118.0, 46.0)

TORSO = [(-50, -4), (40, -6), (108, 14), (140, 50), (152, 110), (146, 180), (126, 260), (112, 330), (106, 384),
         (-112, 384), (-122, 320), (-150, 220), (-176, 124), (-172, 62), (-132, 18)]


def quiver(pen):
    """on the back, behind the near shoulder, arrows fanning up"""
    out = []
    q = np.array([(-150, -40), (-104, -60), (-40, 300), (-86, 316)], float)
    for k, dx in enumerate((-12, 4, 20, 34)):
        x0, y0 = -126 + dx, -60
        tip = (x0 - 30 + k * 4, y0 - 120 - (k % 2) * 16)
        out.append(ink([(x0, y0), tip], w=4.5, col=INK, seed=pen.s(), taper=(0.02, 0.02), press=0.05))
        f = np.array([tip, (tip[0] - 14, tip[1] + 16), (tip[0] - 10, tip[1] + 50), (tip[0] + 2, tip[1] + 30),
                      (tip[0] + 12, tip[1] + 50), (tip[0] + 12, tip[1] + 14)], float)
        out.append(shape(f, C.LILAC_L if k % 2 else C.RED, w=2.2, seed=pen.s(), breaks=1))
    out.append(shape(q, C.VIOLET, w=3.6, seed=pen.s(), breaks=2, smooth=False))
    out.append(clipped(q, [path_el(halfplane(100, (-110, 0)), C.VIOLET_D)]))
    for t in (0.1, 0.55, 0.9):
        a = q[0] + (q[3] - q[0]) * t
        b = q[1] + (q[2] - q[1]) * t
        out.append(ink([a, b], w=10, col=INK, seed=pen.s(), press=0.05))
        out.append(ink([a, b], w=6, col=C.GOLD, seed=pen.s(), press=0.05))
    return "".join(out)


def torso(legs=False):
    pen = Pen("arjuna.torso")
    out = [quiver(pen)]
    if legs:
        out.append(_legs(pen))
    t = np.array(TORSO, float)
    out.append(blob(t, SK, seed=pen.s()))
    inner = [path_el(halfplane(104, (-20, 0)), SK_D)]
    # cuirass: teal plate over the chest and belly, gold rim, scale texture as ticks and dots
    cu = np.array([(-162, 120), (-90, 84), (-10, 104), (60, 76), (146, 80), (150, 180), (128, 260), (114, 330),
                   (108, 372), (-114, 372), (-124, 320), (-150, 220)], float)
    inner.append(path_el(cu, C.TEAL))
    inner.append(clipped(cu, [path_el(halfplane(104, (-6, 80)), C.TEAL_D),
                              blob(np.array([(70, 100), (136, 96), (140, 170), (90, 190)]), C.TEAL_L, op=0.9,
                                   seed=pen.s())]))
    out.append(clipped(t, inner))
    out.append(outline(t, w=4.4, seed=pen.s(), breaks=4))
    rim = crspline(np.array([(-162, 120), (-90, 84), (-10, 104), (60, 76), (146, 80)], float), step=P(4))
    out.append(ink(rim[::2], w=16, col=INK, seed=pen.s(), taper=(0.05, 0.05), press=0.05))
    out.append(ink(rim[::2], w=11, col=C.GOLD, seed=pen.s(), taper=(0.05, 0.05), press=0.05))
    out.append(dots([tuple(rim[i]) for i in range(4, len(rim) - 2, 6)], r=3.2, col=C.GOLD_L, op=1.0, seed=pen.s()))
    # scale rows (ticks) and the gold sun boss on the chest
    for row in range(5):
        y = 150 + row * 42
        xs = np.linspace(-120 + row * 6, 120 - row * 6, 7)
        out.append(ticks([(x + (row % 2) * 14, y) for x in xs], length=9, angle=60, seed=pen.s(), w=2.0))
    boss = ellipse_pts(30, 180, 34, 36, n=16)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        out.append(ink([(30 + math.cos(a) * 38, 180 + math.sin(a) * 40), (30 + math.cos(a) * 52, 180 + math.sin(a) * 54)],
                       w=5, col=C.GOLD_D, seed=pen.s(), taper=(0.1, 0.6)))
    out.append(shape(boss, C.GOLD, w=3.2, seed=pen.s(), breaks=1))
    out.append(clipped(boss, [path_el(halfplane(104, (24, 170)), C.GOLD_D)]))
    out.append(sparkle(42, 168, r=13, seed=pen.s()))
    # baldric strap across the chest to the quiver
    strap = np.array([(-150, 70), (-120, 60), (130, 300), (110, 326)], float)
    out.append(shape(strap, C.VIOLET, w=3, seed=pen.s(), breaks=2, smooth=False))
    out.append(dots([tuple((strap[0] + strap[3]) / 2 + (strap[1] + strap[2] - strap[0] - strap[3]) / 2 * u)
                     for u in np.linspace(0.08, 0.92, 9)], r=3.0, col=C.GOLD_L, op=1.0, seed=pen.s()))
    # belt and sash
    wb = np.array([(-114, 350), (108, 346), (110, 384), (-116, 388)], float)
    out.append(shape(wb, C.GOLD, w=3.4, seed=pen.s(), smooth=False))
    out.append(clipped(wb, [path_el(halfplane(104, (-10, 340)), C.GOLD_D)]))
    sash = np.array([(-118, 384), (110, 382), (104, 410), (-120, 414)], float)
    out.append(shape(sash, C.VIOLET, w=3, seed=pen.s(), smooth=False))
    knot = np.array([(70, 396), (100, 404), (110, 500), (84, 540), (70, 460)], float)
    out.append(shape(knot, C.VIOLET, w=3, seed=pen.s(), breaks=2))
    out.append(clipped(knot, [path_el(halfplane(104, (84, 400)), C.VIOLET_D)]))
    return "".join(out)


def _legs(pen):
    out = []
    for name, j in (("arjuna.leg.l", [(-60, 400), (-80, 600), (-90, 790)]),
                    ("arjuna.leg.r", [(50, 400), (70, 600), (76, 790)])):
        out.append(tube(np.array(j, float), [140, 120, 96, 70], C.LILAC_L, C.LILAC, name, folds=4))
        ank = np.array(j[-1], float)
        foot = np.array([ank + [-24, -6], ank + [26, -6], ank + [64, 34], ank + [60, 50], ank + [-28, 50]], float)
        out.append(shape(foot, SK, w=3.2, seed=pen.s(), breaks=2))
        out.append(ink([ank + [-36, -6], ank + [36, -6]], w=9, col=C.VIOLET, seed=pen.s(), press=0.1))
    return "".join(out)


TORSO_BOX = (-300, -240, 260, 560)
TORSO_BOX_LEGS = (-300, -240, 260, 870)

ARM_POSES = {
    "rest": [(0, 0), (-20, 170), (0, 320)],
    "rest_far": [(0, 0), (10, 160), (24, 300)],
    "drop": [(0, 0), (-70, -60), (-30, -200)],               # near hand flung up beside the face, palm open
    "awe_far": [(0, 0), (110, -40), (150, -200)],            # far hand raised toward the vision
    "bow_far": [(0, 0), (120, 90), (250, 70)],               # far arm out, gripping the bow
    "pray": [(0, 0), (-10, 180), (100, 130)],                # near hand to the chest, joined
    "pray_far": [(0, 0), (40, 170), (110, 120)],
    "cover": [(0, 0), (60, 30), (170, -100)],                # near forearm up across the face, shielding the eyes
}
ARM_BOX = (-320, -360, 320, 380)


def arm(pose, near):
    return limb(ARM_POSES[pose], 64 if near else 56, 46 if near else 40, C.WHEAT, f"arjuna.arm.{pose}.{near}",
                near=near, bulge=12, armlet=0.24, light_ang=1 if near else -1)


def arm_wrist(pose):
    return wrist(ARM_POSES[pose], ext=6)


def hand_part(kind, lit=True, flip=False):
    return hand_svg(kind, C.WHEAT, C.NAIL, lit=lit, flip=flip, seed=57, scale=1.0, fat=1.02)


def guard(sgn=1):
    """gold shoulder guard: a rounded lobed plate"""
    pen = Pen(f"arjuna.guard.{sgn}")
    g = np.array([(-70, -30), (0, -52), (70, -30), (84, 30), (50, 60), (0, 46), (-50, 60), (-84, 30)], float)
    out = [shape(g, C.GOLD, w=3.6, seed=pen.s(), breaks=2),
           clipped(g, [path_el(halfplane(104, (-10, 0)), C.GOLD_D)])]
    for k in (-1, 0, 1):
        out.append(fine([(k * 44, -40 + abs(k) * 10), (k * 50, 40)], w=1.8, seed=pen.s()))
    out.append(shape(ellipse_pts(0, 0, 12, 13, n=10), C.TEAL, w=2.4, seed=pen.s(), breaks=1))
    out.append(sparkle(20, -16, r=9, seed=pen.s()))
    return "".join(out)


def bow(string_on=True):
    """Gandiva: a tall double-curved bow, gold limbs with teal wraps; grip at (0, 0), vertical"""
    pen = Pen("arjuna.bow")
    out = []
    L = 470
    limb_c = crspline(np.array([(0, -L), (34, -L * 0.82), (40, -L * 0.5), (18, -L * 0.15), (14, 0), (18, L * 0.15),
                                (40, L * 0.5), (34, L * 0.82), (0, L)], float), step=P(3))
    n = len(limb_c)
    s = np.linspace(-1, 1, n)
    wid = 12 + 10 * (1 - np.abs(s)) ** 0.8
    d = np.gradient(limb_c, axis=0)
    nn = np.stack([-d[:, 1], d[:, 0]], 1)
    nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9
    poly = np.vstack([limb_c + nn * (wid / 2)[:, None], (limb_c - nn * (wid / 2)[:, None])[::-1]])
    if string_on:
        out.append(ink([(0, -L + 4), (-8, 0), (0, L - 4)], w=2.6, col=INK, seed=pen.s(), taper=(0.01, 0.01), press=0.05))
    out.append(blob(poly, C.GOLD, seed=pen.s(), jit=0.3))
    out.append(clipped(poly, [path_el(np.vstack([limb_c, (limb_c + nn * 20)[::-1]]), C.GOLD_D)]))
    out.append(outline(poly, w=3.4, seed=pen.s(), breaks=2))
    for u in (-0.62, -0.3, 0.3, 0.62):
        i = int((u + 1) / 2 * (n - 1))
        p, q = limb_c[i], nn[i]
        out.append(ink([p + q * 14, p - q * 14], w=9, col=C.TEAL, seed=pen.s(), press=0.05))
    # grip wrap
    out.append(shape(np.array([(2, -40), (28, -40), (28, 40), (2, 40)], float), C.VIOLET, w=3, seed=pen.s(),
                     smooth=False, breaks=1))
    for y in (-24, -8, 8, 24):
        out.append(fine([(4, y - 4), (26, y + 4)], w=1.8, seed=pen.s()))
    # horn tips
    for sg in (-1, 1):
        out.append(shape(np.array([(0, sg * L), (-14, sg * (L + 20)), (6, sg * (L + 30)), (12, sg * (L - 6))], float),
                         C.LILAC_L, w=2.4, seed=pen.s(), breaks=1))
    out.append(sparkle(36, -L * 0.5, r=11, seed=pen.s()))
    out.append(sparkle(36, L * 0.5, r=9, seed=pen.s()))
    return "".join(out)


BOW_BOX = (-60, -520, 80, 520)
