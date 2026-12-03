"""The cosmic form (Vishvarupa). Krishna's own face at the centre, a pyramid of crowned faces above it, a fan of
arms holding the divine weapons, and a body that is the night sky itself: violet, full of suns, planets, stars and
a spiral galaxy, all inside a flame aura. Drawn to awe, not to amuse: no caricature here.

Body local coords: neck base (0, 0), y down. The feet stand at y ~ 1010.
"""
import math

import numpy as np

from kit.ink import (INK, FINE, P, Pen, blob, clipped, crspline, ellipse_pts, fine, halfplane, ink, outline, path_el,
                     shape, sparkle, ticks, dots, scatter_in)
from kit import palette as C
from cast.common import limb, wrist, hand_svg, tube
from cast.krishna_body import flower

COSMOS = (C.VIOLET_D, C.VIOLET, C.VIOLET_L)
TSX, TSY = 1.15, 1.32           # the torso is drawn stretched: a great chest to hold the sky
SH = 236.0                      # shoulder half-width
_TH = [(0, -8), (74, -8), (170, 22), (236, 60), (262, 130), (252, 222), (216, 304), (180, 384), (166, 446)]
TORSO = _TH + [(-x, y) for (x, y) in _TH[::-1][:-1]]


# ------------------------------------------------------------------ the sky inside him
def sun(x, y, r, pen):
    out = []
    for k in range(12):
        a = k / 12 * 2 * math.pi + 0.13
        out.append(ink([(x + math.cos(a) * r * 1.2, y + math.sin(a) * r * 1.2),
                        (x + math.cos(a) * r * (1.75 if k % 2 else 1.5), y + math.sin(a) * r * (1.75 if k % 2 else 1.5))],
                       w=max(2.0, r * 0.22), col=C.GOLD_L, seed=pen.s(), taper=(0.1, 0.8), press=0.2))
    disc = ellipse_pts(x, y, r, r, n=16)
    out.append(shape(disc, C.GOLD, w=2.6, seed=pen.s(), breaks=1))
    out.append(clipped(disc, [path_el(halfplane(75, (x - r * 0.2, y)), C.GOLD_D)]))
    out.append(blob(ellipse_pts(x + r * 0.3, y - r * 0.3, r * 0.28, r * 0.28, n=8), C.GLINT, seed=pen.s()))
    return "".join(out)


def planet(x, y, r, col, col_d, pen, ring=False):
    out = []
    disc = ellipse_pts(x, y, r, r, n=16)
    if ring:
        back = ellipse_pts(x, y, r * 1.9, r * 0.45, n=24, rot=-0.3)
        out.append(ink(np.vstack([back, back[:2]]), w=max(2.5, r * 0.16), col=C.GOLD_L, seed=pen.s(),
                       taper=(0.01, 0.01), press=0.05))
    out.append(shape(disc, col, w=2.6, seed=pen.s(), breaks=1))
    out.append(clipped(disc, [path_el(halfplane(75, (x - r * 0.1, y)), col_d)]))
    out.append(clipped(disc, [ink([(x - r, y - r * 0.2), (x + r, y + r * 0.1)], w=r * 0.2, col=col_d, op=0.6,
                                  seed=pen.s(), press=0.1)]))
    if ring:
        front = ellipse_pts(x, y, r * 1.9, r * 0.45, n=24, rot=-0.3, a0=0.1, sweep=math.pi - 0.2)
        out.append(ink(front, w=max(2.5, r * 0.16), col=C.GOLD_L, seed=pen.s(), taper=(0.05, 0.05), press=0.05))
    return "".join(out)


def galaxy(x, y, r, pen, arms=3):
    out = [path_el(ellipse_pts(x, y, r * 1.1, r * 0.75, n=24, rot=-0.4), C.VIOLET_L, 0.35)]
    for a in range(arms):
        pts = []
        for k in range(40):
            u = k / 39
            th = a * 2 * math.pi / arms + u * 3.4
            rr = r * (0.08 + 0.95 * u)
            pts.append((x + math.cos(th) * rr, y + math.sin(th) * rr * 0.68))
        out.append(ink(pts, w=r * 0.16, col=C.LILAC_L, op=0.75, seed=pen.s(), taper=(0.1, 0.9), press=0.2))
        out.append(dots(pts[6::5], r=r * 0.035, col=C.GLINT, op=1.0, seed=pen.s()))
    out.append(blob(ellipse_pts(x, y, r * 0.2, r * 0.15, n=10), C.GLINT, seed=pen.s()))
    out.append(sparkle(x, y, r=r * 0.32, seed=pen.s()))
    return "".join(out)


def starfield(poly, n, pen, big=6):
    """dots and sparkles scattered inside poly (texture: dots, never hatching)"""
    pts = scatter_in(np.asarray(poly, float), n, seed=pen.s(), margin=6)
    rng = np.random.default_rng(pen.s())
    out = [dots([tuple(p) for p in pts], r=2.6, col=C.GLINT, op=0.95, seed=pen.s())]
    small = scatter_in(np.asarray(poly, float), n, seed=pen.s(), margin=6)
    out.append(dots([tuple(p) for p in small], r=1.5, col=C.LILAC_L, op=0.8, seed=pen.s()))
    for p in pts[:big]:
        out.append(sparkle(p[0], p[1], r=rng.uniform(8, 15), seed=pen.s(), rot=rng.uniform(0, 40)))
    return "".join(out)


# ------------------------------------------------------------------ aura
def aura(pen=None, cx=0, cy=-300, r=1150):
    """a sunburst of white-gold light and a ring of flame tongues"""
    pen = pen or Pen("cosmic.aura")
    out = [path_el(ellipse_pts(cx, cy, r * 0.98, r * 0.98, n=64), C.GOLD_L, 0.5)]
    n = 40
    for k in range(n):
        a0 = k / n * 2 * math.pi
        a1 = (k + 0.5) / n * 2 * math.pi
        wedge = np.array([(cx, cy), (cx + math.cos(a0) * r, cy + math.sin(a0) * r),
                          (cx + math.cos(a1) * r, cy + math.sin(a1) * r)], float)
        out.append(path_el(wedge, C.GLINT, 0.55))
    out.append(path_el(ellipse_pts(cx, cy, r * 0.55, r * 0.55, n=48), C.GLINT, 0.55))
    # flame tongues around the rim, coral and gold, ink-edged
    for k in range(34):
        a = k / 34 * 2 * math.pi
        d = np.array([math.cos(a), math.sin(a)])
        t = np.array([-d[1], d[0]])
        base = np.array([cx, cy]) + d * r * 0.93
        L = 150 if k % 2 == 0 else 100
        tip = base + d * L + t * 30
        fl = np.array([base - t * 46, base - t * 20 + d * L * 0.5, tip, base + t * 10 + d * L * 0.45, base + t * 46],
                      float)
        out.append(shape(fl, C.RED if k % 3 == 0 else C.GOLD, w=3.2, seed=pen.s(), breaks=1))
        out.append(shape(np.array([base - t * 18, base + d * L * 0.45, base + t * 18]), C.GOLD_L, w=0, line=False,
                         seed=pen.s()))
    ring = ellipse_pts(cx, cy, r * 0.93, r * 0.93, n=96)
    out.append(ink(np.vstack([ring, ring[:2]]), w=18, col=C.GOLD, seed=pen.s(), taper=(0.01, 0.01), press=0.05))
    out.append(ink(np.vstack([ring, ring[:2]]), w=5, col=INK, seed=pen.s(), taper=(0.01, 0.01), press=0.05, op=0.8))
    return "".join(out)


AURA_BOX = (-1350, -1650, 1350, 1050)


# ------------------------------------------------------------------ body
def body():
    pen = Pen("cosmic.body")
    out = [_legs(pen), f'<g transform="scale({TSX} {TSY})">']
    t = np.array(TORSO, float)
    out.append(blob(t, C.VIOLET, seed=pen.s()))
    inner = [path_el(halfplane(75, (-150, 0)), C.VIOLET_D),
             blob(np.array([(60, 80), (210, 80), (240, 160), (170, 210), (70, 190)]), C.VIOLET_L, op=0.45, seed=pen.s()),
             starfield(t, 70, pen, big=8),
             galaxy(-30, 250, 120, pen),
             sun(150, 130, 34, pen), sun(-170, 360, 22, pen), sun(110, 380, 16, pen),
             planet(-150, 150, 30, C.TEAL, C.TEAL_D, pen, ring=True),
             planet(170, 280, 20, C.RED, C.RED_D, pen),
             planet(40, 430, 14, C.KRISHNA_L, C.KRISHNA, pen),
             planet(-60, 110, 12, C.GOLD_L, C.GOLD, pen)]
    out.append(clipped(t, inner))
    out.append(outline(t, w=5, seed=pen.s(), breaks=4))
    # gold: layered collar, the Kaustubha, a jewelled girdle, the Vaijayanti garland
    for k, (dy, w) in enumerate(((50, 20), (100, 14))):
        line = crspline(np.array([(-180, 14), (-90, dy), (0, dy + 26), (90, dy), (180, 14)], float), step=P(4))
        out.append(ink(line[::3], w=w + 6, col=INK, seed=pen.s(), taper=(0.05, 0.05), press=0.05))
        out.append(ink(line[::3], w=w, col=C.GOLD, seed=pen.s(), taper=(0.05, 0.05), press=0.05))
    gem = np.array([(0, 140), (30, 166), (0, 210), (-30, 166)], float)
    out.append(shape(ellipse_pts(0, 170, 44, 50, n=14), C.GOLD, w=3.2, seed=pen.s(), breaks=1))
    out.append(shape(gem, C.RED, w=3, seed=pen.s(), breaks=1, smooth=False))
    out.append(clipped(gem, [path_el(halfplane(75, (-4, 130)), C.RED_D)]))
    out.append(sparkle(10, 160, r=16, seed=pen.s()))
    wb = np.array([(-172, 430), (172, 430), (178, 486), (-178, 486)], float)
    out.append(shape(wb, C.GOLD, w=4, seed=pen.s(), smooth=False))
    out.append(clipped(wb, [path_el(halfplane(75, (-80, 420)), C.GOLD_D)]))
    out.append(dots([(x, 458) for x in range(-150, 160, 30)], r=5, col=C.RED, op=1.0, seed=pen.s()))
    out.append("</g>")
    path = crspline(np.array([(-200, 50), (-200, 400), (-150, 820), (-60, 1180), (0, 1210), (60, 1180), (150, 820),
                              (200, 400), (200, 50)], float), step=P(28))
    cols = [C.RED, C.GOLD_L, C.LILAC_L, C.GOLD]
    for i, (x, y) in enumerate(path):
        out.append(flower(x, y, 17, cols[i % 4], pen))
    return "".join(out)


def _legs(pen):
    out = []
    for name, j, sgn in (("cosmic.leg.l", [(-100, 610), (-130, 1000), (-140, 1400)], -1),
                         ("cosmic.leg.r", [(100, 610), (130, 1000), (140, 1400)], 1)):
        jj = np.array(j, float)
        ank = jj[-1]
        foot = np.array([ank + [-34, -8], ank + [34, -8], ank + [sgn * 20 + 44, 36], ank + [sgn * 22 + 46, 66],
                         ank + [sgn * 14, 78], ank + [sgn * 6 - 48, 66], ank + [sgn * 2 - 46, 30]], float)
        out.append(shape(foot, C.VIOLET if sgn > 0 else C.VIOLET_D, w=4, seed=pen.s(), breaks=2))
        out.append(dots([tuple(ank + [-30 + k * 15, 6]) for k in range(5)], r=4, col=C.GOLD_L, op=1.0, seed=pen.s()))
        out.append(tube(jj, [230, 214, 176, 120], C.GOLD, C.GOLD_D, name, folds=8))
        out.append(ink([ank + [-60, -6], ank + [60, -6]], w=16, col=C.RED, seed=pen.s(), press=0.1))
    fall = np.array([(-50, 630), (50, 630), (74, 1000), (50, 1350), (-50, 1350), (-74, 1000)], float)
    out.append(shape(fall, C.GOLD_L, w=4, seed=pen.s(), breaks=2))
    out.append(clipped(fall, [path_el(halfplane(75, (-30, 480)), C.GOLD)]))
    for x0 in (-24, 0, 24):
        out.append(fine([(x0, 650), (x0 * 1.3, 1000), (x0 * 1.2, 1330)], w=2.2, seed=pen.s()))
    out.append(ink([(-52, 1346), (52, 1346)], w=16, col=C.RED, seed=pen.s()))
    return "".join(out)


BODY_BOX = (-360, -60, 360, 1510)


def collar():
    """broad gold collar drawn over the join of Krishna's blue neck and the cosmic body"""
    pen = Pen("cosmic.collar")
    c = np.array([(-130, -30), (-60, -14), (0, -10), (60, -14), (130, -30), (150, 10), (80, 40), (0, 52), (-80, 40),
                  (-150, 10)], float)
    out = [shape(c, C.GOLD, w=4, seed=pen.s(), breaks=2),
           clipped(c, [path_el(halfplane(75, (-30, 0)), C.GOLD_D)])]
    out.append(dots([(x, 20 + 0.0012 * x * x * -6 + 6) for x in range(-110, 120, 22)], r=5, col=C.TEAL, op=1.0,
                    seed=pen.s()))
    out.append(sparkle(60, 4, r=11, seed=pen.s()))
    return "".join(out)


COLLAR_BOX = (-180, -60, 180, 80)


# ------------------------------------------------------------------ arms
# (side, upper-arm angle, forearm turn, item, front)  angles in screen degrees (0 = right, -90 = up), right side
FAN = [(-1, -74, -18, "lotus"), (-1, -50, -20, "conch"), (-1, -26, -22, "sword"), (-1, -2, -24, "mace"),
       (-1, 22, -28, "bow"), (-1, 46, -34, "open"), (-1, 70, -40, "open"),
       (1, -74, -18, "flame"), (1, -50, -20, "chakra"), (1, -26, -22, "trident"), (1, -2, -24, "mace"),
       (1, 22, -28, "sword"), (1, 46, -34, "open"), (1, 70, -40, "open")]
ALONG = {"chakra": "point", "lotus": "open", "flame": "open", "conch": "open"}
UPPER, FORE = 360.0, 330.0
FAN_SHOULDER = (250.0, 96.0)

# the two front arms: the raised palm (fear not) and the hand of giving
FRONT = {"abhaya": [(0, 0), (120, 260), (96, -10)], "varada": [(0, 0), (-50, 270), (0, 480)]}


def front_arm(pose, near):
    return limb(FRONT[pose], 86, 62, COSMOS, f"cosmic.front.{pose}", near=near, bulge=12, armlet=0.24,
                light_ang=-1 if near else 1)


def front_wrist(pose):
    return wrist(FRONT[pose], ext=6)


def fan_pose(sgn, a, turn):
    """joints in arm-local coords (shoulder at 0, 0); the left side is the mirror image"""
    a1 = math.radians(a)
    a2 = math.radians(a + turn)
    e = (math.cos(a1) * UPPER, math.sin(a1) * UPPER)
    w = (e[0] + math.cos(a2) * FORE, e[1] + math.sin(a2) * FORE)
    return [(sgn * x, y) for (x, y) in [(0, 0), e, w]]


def fan_arm(i):
    sgn, a, turn, item = FAN[i]
    j = fan_pose(sgn, a, turn)
    out = limb(j, 86, 60, COSMOS, f"cosmic.arm.{i}", near=True, bulge=10, armlet=0.24, light_ang=-1 if sgn > 0 else 1)
    pen = Pen(f"cosmic.armstars.{i}")
    c = crspline(np.array(j, float), step=P(30))
    rng = np.random.default_rng(i)
    pts = [tuple(p + rng.uniform(-14, 14, 2)) for p in c[1:-2]]
    return out + dots(pts, r=2.8, col=C.GLINT, op=0.95, seed=pen.s()) + "".join(
        sparkle(p[0], p[1], r=9, seed=pen.s()) for p in pts[1::3])


FAN_BOX = (-700, -700, 700, 700)


def fan_wrist(i):
    sgn, a, turn, item = FAN[i]
    return wrist(fan_pose(sgn, a, turn), ext=6)


def hand_part(kind, flip=False):
    return hand_svg(kind, COSMOS, C.GOLD_D, lit=True, flip=flip, seed=33, scale=1.25, fat=1.0)


# ------------------------------------------------------------------ the things the hands hold (grip at 0,0; axis -y)
def item(kind):
    pen = Pen(f"cosmic.item.{kind}")
    out = []
    if kind == "chakra":
        cx, cy, r = 0, -150, 110
        for k in range(16):
            a = k / 16 * 2 * math.pi
            d = np.array([math.cos(a), math.sin(a)])
            t = np.array([-d[1], d[0]])
            b = np.array([cx, cy]) + d * r * 0.92
            out.append(shape(np.array([b - t * 18, b + d * 46 + t * 10, b + t * 18]), C.RED if k % 2 else C.GOLD,
                             w=2.4, seed=pen.s(), breaks=1, smooth=False))
        disc = ellipse_pts(cx, cy, r, r, n=24)
        out.append(shape(disc, C.GOLD, w=3.6, seed=pen.s(), breaks=1))
        out.append(clipped(disc, [path_el(halfplane(75, (cx - 20, cy)), C.GOLD_D)]))
        out.append(shape(ellipse_pts(cx, cy, r * 0.72, r * 0.72, n=20), C.GOLD_L, w=2.4, seed=pen.s(), breaks=1))
        for k in range(8):
            a = k / 8 * math.pi * 2
            out.append(ink([(cx, cy), (cx + math.cos(a) * r * 0.7, cy + math.sin(a) * r * 0.7)], w=5, col=C.GOLD_D,
                           seed=pen.s(), press=0.1))
        out.append(shape(ellipse_pts(cx, cy, 18, 18, n=10), C.RED, w=2.4, seed=pen.s(), breaks=1))
        out.append(sparkle(cx + 50, cy - 50, r=16, seed=pen.s()))
        out.append(ink([(0, 40), (0, -40)], w=14, col=C.GOLD_D, seed=pen.s(), press=0.1))
    elif kind == "conch":
        sh = np.array([(0, 50), (40, 20), (52, -40), (30, -110), (0, -140), (-26, -100), (-40, -30), (-26, 30)], float)
        out.append(shape(sh, C.LILAC_L, w=3.4, seed=pen.s(), breaks=2))
        out.append(clipped(sh, [path_el(halfplane(75, (-6, 0)), C.LILAC)]))
        for k in range(4):
            y = -100 + k * 34
            out.append(fine([(-30 + k * 3, y + 10), (0, y - 6), (36 - k * 2, y + 6)], w=2.0, seed=pen.s()))
        out.append(ink([(0, -140), (8, -158), (0, -172)], w=6, seed=pen.s(), taper=(0.1, 0.8)))
        out.append(ticks([(20, -60), (24, -20), (10, 10)], length=7, angle=None, seed=pen.s()))
        out.append(sparkle(24, -90, r=10, seed=pen.s()))
    elif kind == "mace":
        out.append(ink([(0, 80), (0, -190)], w=20, col=INK, seed=pen.s(), press=0.05, taper=(0.02, 0.02)))
        out.append(ink([(0, 80), (0, -190)], w=13, col=C.GOLD_D, seed=pen.s(), press=0.05, taper=(0.02, 0.02)))
        hd = ellipse_pts(0, -250, 66, 76, n=20)
        out.append(shape(hd, C.GOLD, w=3.6, seed=pen.s(), breaks=1))
        out.append(clipped(hd, [path_el(halfplane(75, (-14, -250)), C.GOLD_D)]))
        for k in (-1, 0, 1):
            out.append(fine([(k * 40, -316 + abs(k) * 20), (k * 46, -250), (k * 40, -184 - abs(k) * 20)], w=2.2,
                            seed=pen.s()))
        out.append(shape(np.array([(-10, -326), (10, -326), (0, -360)], float), C.GOLD, w=2.4, seed=pen.s(), breaks=1,
                         smooth=False))
        out.append(sparkle(26, -276, r=13, seed=pen.s()))
    elif kind == "lotus":
        out.append(ink([(0, 70), (4, -60), (0, -150)], w=10, col=C.TEAL_D, seed=pen.s(), press=0.1))
        cx, cy = 0, -190
        for k, (a, L, col) in enumerate(((-60, 80, C.RED), (60, 80, C.RED), (-30, 96, C.SAFFRON_L),
                                         (30, 96, C.SAFFRON_L), (0, 106, C.LILAC_L))):
            ar = math.radians(a - 90)
            d = np.array([math.cos(ar), math.sin(ar)])
            t = np.array([-d[1], d[0]])
            b = np.array([cx, cy + 30])
            pet = np.array([b, b + d * L * 0.5 + t * 26, b + d * L, b + d * L * 0.5 - t * 26], float)
            out.append(shape(pet, col, w=2.8, seed=pen.s(), breaks=1))
            out.append(fine([b + d * 10, b + d * L * 0.8], w=1.6, seed=pen.s()))
        out.append(dots([(cx - 8, cy + 20), (cx + 8, cy + 20), (cx, cy + 12)], r=4, col=C.GOLD_L, op=1.0, seed=pen.s()))
    elif kind == "sword":
        blade = np.array([(-14, -40), (14, -40), (16, -300), (0, -360), (-16, -300)], float)
        out.append(shape(blade, C.LILAC_L, w=3.4, seed=pen.s(), breaks=1, smooth=False))
        out.append(clipped(blade, [path_el(np.array([(0, -40), (30, -40), (30, -380), (0, -380)]), C.LILAC)]))
        out.append(fine([(0, -50), (0, -330)], w=1.8, seed=pen.s()))
        out.append(shape(np.array([(-46, -46), (46, -46), (40, -28), (-40, -28)], float), C.GOLD, w=3, seed=pen.s(),
                         smooth=False, breaks=1))
        out.append(ink([(0, -28), (0, 60)], w=18, col=C.VIOLET_D, seed=pen.s(), press=0.05))
        out.append(shape(ellipse_pts(0, 70, 14, 14, n=10), C.GOLD, w=2.4, seed=pen.s(), breaks=1))
        out.append(sparkle(8, -240, r=14, seed=pen.s()))
    elif kind == "trident":
        out.append(ink([(0, 120), (0, -230)], w=18, col=INK, seed=pen.s(), press=0.05, taper=(0.02, 0.02)))
        out.append(ink([(0, 120), (0, -230)], w=11, col=C.GOLD_D, seed=pen.s(), press=0.05, taper=(0.02, 0.02)))
        for sx in (-1, 0, 1):
            pr = np.array([(sx * 52 - 9, -230 + abs(sx) * 10), (sx * 52 + 9, -230 + abs(sx) * 10),
                           (sx * 56, -330 + abs(sx) * 40)], float)
            out.append(shape(pr, C.LILAC_L, w=2.6, seed=pen.s(), breaks=1, smooth=False))
        out.append(ink([(-56, -228), (-30, -214), (30, -214), (56, -228)], w=12, col=C.GOLD, seed=pen.s(), press=0.1))
        out.append(sparkle(6, -300, r=12, seed=pen.s()))
    elif kind == "flame":
        fl = np.array([(-40, -20), (-56, -90), (-24, -150), (-20, -110), (4, -200), (20, -120), (40, -150), (52, -80),
                       (40, -20)], float)
        out.append(shape(fl, C.RED, w=3, seed=pen.s(), breaks=2))
        out.append(shape(fl * [0.6, 0.65] + [0, -6], C.GOLD, w=0, line=False, seed=pen.s()))
        out.append(shape(fl * [0.3, 0.35] + [0, -6], C.GOLD_L, w=0, line=False, seed=pen.s()))
    elif kind == "bow":
        from cast.arjuna_body import bow
        out.append(f'<g transform="translate(0 -60) scale(0.8)">{bow(True)}</g>')
    return "".join(out)


ITEM_BOX = (-200, -480, 200, 400)


# ------------------------------------------------------------------ faces above faces
# (x, y of the neck, scale, expression); drawn in this order (back to front). Krishna's own head goes last.
FACES = [(0, -1030, 0.42, "serene"),
         (-130, -800, 0.5, "fierce"), (130, -800, 0.5, "fierce"),
         (-220, -540, 0.58, "serene"), (220, -540, 0.58, "serene"), (0, -580, 0.6, "fierce"),
         (-330, -130, 0.62, "fierce"), (330, -130, 0.62, "fierce")]


# ------------------------------------------------------------------ the jaws (insert, full frame 1080 x 1920)
def jaws(open_k=1.0):
    """inside the mouth of Time: the cosmos in the throat, giant teeth above and below.
    open_k: 1.0 wide open, smaller closes the jaws toward the middle."""
    pen = Pen("cosmic.jaws")
    W, H = 1080, 1920
    out = [path_el(np.array([(0, 0), (W, 0), (W, H), (0, H)], float), C.VIOLET_D)]
    # the throat: rings of violet closing in on a bright void with stars
    for k, (r, col) in enumerate(((900, C.VIOLET), (640, C.VIOLET_D), (440, C.VIOLET), (260, C.MOUTH))):
        out.append(blob(ellipse_pts(540, 960, r * 0.9, r, n=36), col, seed=pen.s(), jit=2))
    out.append(starfield(ellipse_pts(540, 960, 760, 860, n=36), 70, pen, big=7))
    out.append(galaxy(540, 960, 150, pen))
    shift = (1 - open_k) * 380
    for top in (True, False):
        sg = 1 if top else -1
        y_gum = (250 + shift) if top else (H - 250 - shift)
        y_lip = 0 if top else H
        # lips (Krishna-blue skin) and gums
        lip = np.array([(-40, y_lip), (W + 40, y_lip), (W + 40, y_gum - sg * 70), (540, y_gum - sg * 120),
                        (-40, y_gum - sg * 70)], float)
        gum = np.array([(-40, y_gum - sg * 110), (W + 40, y_gum - sg * 110), (W + 40, y_gum + sg * 40),
                        (540, y_gum + sg * 10), (-40, y_gum + sg * 40)], float)
        out.append(shape(gum, C.RED, w=4.6, seed=pen.s(), breaks=2))
        out.append(clipped(gum, [path_el(halfplane(75, (300, y_gum)), C.RED_D)]))
        out.append(shape(lip, C.KRISHNA, w=5, seed=pen.s(), breaks=2))
        out.append(clipped(lip, [path_el(halfplane(75, (380, y_gum)), C.KRISHNA_D)]))
        # teeth: fangs at the sides, broad blunt teeth between
        xs = [70, 230, 400, 540, 680, 850, 1010]
        for i, x in enumerate(xs):
            fang = i in (1, 5)
            L = (430 if fang else 250) * (1 if top else 0.9)
            w = 120 if fang else 150
            base = y_gum + sg * 20
            tooth = np.array([(x - w / 2, base - sg * 30), (x + w / 2, base - sg * 30), (x + w * 0.46, base + sg * L * 0.6),
                              (x + (8 if fang else w * 0.3), base + sg * L), (x - (8 if fang else w * 0.3), base + sg * L),
                              (x - w * 0.46, base + sg * L * 0.6)], float)
            out.append(shape(tooth, C.LILAC_L, w=4.6, seed=pen.s(), breaks=2))
            out.append(clipped(tooth, [path_el(halfplane(75, (x - w * 0.12, base)), C.LILAC)]))
            out.append(ticks([(x + w * 0.2, base + sg * L * 0.3), (x + w * 0.1, base + sg * L * 0.5)], length=8,
                             angle=None, seed=pen.s()))
            if fang:
                out.append(sparkle(x + 22, base + sg * L * 0.35, r=16, seed=pen.s()))
    return "".join(out)


JAWS_BOX = (0, 0, 1080, 1920)
