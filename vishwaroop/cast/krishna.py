"""Krishna, drawn divine (front-on): a soft oval face, large calm lotus eyes, fine arched brows, a small nose, small
coral lips with a faint smile, the Vaishnava tilak, deep shyam-blue skin, black curls to the shoulders,
fish-shaped gold earrings, and a gold crown with a peacock feather. The same head, scaled up and opened into
fanged jaws, is the centre face of the cosmic form.
Light from the upper right: a hard diagonal puts the screen-left edge of the face in shade.
"""
import math

import numpy as np

from kit.ink import (INK, FINE, P, Pen, blob, clipped, crspline, ellipse_pts, fine, halfplane, ink,
                     jaw_warp, outline, path_el, shape, sparkle, ticks, dots)
from kit.parts import eye, brow, open_mouth, barbed
from kit import palette as C

SK_D, SK, SK_L = C.KRISHNA_SKIN
NECK = (0.0, 236.0)
MOUTH_Y = 104.0
CHIN_Y = 166.0

_HALF = [(0, -156), (56, -152), (92, -132), (108, -96), (112, -44), (112, 8), (106, 56), (94, 98), (72, 134), (40, 158),
         (0, 166)]
FACE = _HALF + [(-x, y) for (x, y) in _HALF[-2:0:-1]]

EXPR = {
    "serene": dict(eyes="neutral", lid=0.3, look=(0.0, 0.2), brows=0, mouth="smile", drop=0),
    "blink": dict(eyes="blink", look=(0, 0), brows=0, mouth="smile", drop=0),
    "smile": dict(eyes="joy", lid=0.44, look=(0.0, 0.1), brows=2, mouth="grin", drop=0),
    "bliss": dict(eyes="bliss", look=(0, 0), brows=3, mouth="grin", drop=0),
    "speak": dict(eyes="neutral", lid=0.3, look=(-0.3, 0.1), brows=3, mouth="speak", drop=8),
    "fierce": dict(eyes="anger", lid=0.26, look=(0.0, 0.0), brows=-8, mouth="firm", drop=0),
    "kala": dict(eyes="neutral", lid=0.02, look=(0.0, 0.0), brows=-10, mouth="jaws", drop=64),
}


def _w(pts, drop):
    return jaw_warp(pts, MOUTH_Y, CHIN_Y, drop, cx=0)


def peacock_feather(x0, y0, ang, L, pen):
    """quill from (x0, y0) at angle ang (deg, 0 = right, -90 = up), plume and eye at the tip"""
    a = math.radians(ang)
    d = np.array([math.cos(a), math.sin(a)])
    n = np.array([-d[1], d[0]])
    base = np.array([x0, y0], float)
    tip = base + d * L
    out = [ink([base, base + d * L * 0.98], w=4.4, col=INK, seed=pen.s(), taper=(0.05, 0.6), press=0.1)]
    # plume: a teardrop of barbs
    c = base + d * L * 0.74
    plume = [c + d * L * 0.3 * math.cos(t) + n * L * 0.2 * math.sin(t) * (0.6 + 0.4 * math.cos(t)) for t in
             np.linspace(0, 2 * math.pi, 28)]
    plume = np.array(plume)
    out.append(blob(plume, C.TEAL, seed=pen.s()))
    out.append(clipped(plume, [path_el(np.array([c - n * 200 - d * 200, c - n * 200 + d * 200, c + d * 200, c - d * 200]),
                                       C.TEAL_D, 0.9)]))
    out.append(outline(plume, w=3.0, seed=pen.s(), breaks=3))
    for k in range(9):
        t = (k + 0.5) / 9 * 2 * math.pi
        p = c + d * L * 0.27 * math.cos(t) + n * L * 0.15 * math.sin(t)
        out.append(fine([c + (p - c) * 0.55, p], w=1.5, seed=pen.s()))
    e = c + d * L * 0.1
    for r, col in ((0.13, C.GOLD_L), (0.1, C.TEAL_L), (0.075, C.KRISHNA), (0.045, C.VIOLET_D)):
        pts = np.array([e + d * L * r * 1.15 * math.cos(t) + n * L * r * math.sin(t) for t in np.linspace(0, 2 * math.pi, 18)])
        out.append(blob(pts, col, seed=pen.s()))
    out.append(outline(np.array([e + d * L * 0.13 * 1.15 * math.cos(t) + n * L * 0.13 * math.sin(t)
                                 for t in np.linspace(0, 2 * math.pi, 18)]), w=2.2, seed=pen.s(), breaks=1))
    out.append(sparkle(*(e - n * L * 0.03 - d * L * 0.03), r=8, seed=pen.s()))
    return "".join(out)


def crown(pen=None, feather=True):
    """gold mukut: jewelled band, a rounded tiered dome with a lotus-bud top, peacock feather on the right"""
    pen = pen or Pen("krishna.crown")
    out = []
    if feather:
        out.append(peacock_feather(40, -180, -66, 330, pen))
    dome = np.array([(-104, -150), (-108, -196), (-90, -240), (-58, -276), (-24, -296), (0, -300), (24, -296), (58, -276),
                     (90, -240), (108, -196), (104, -150)], float)
    out.append(blob(dome, C.GOLD, seed=pen.s()))
    inner = [path_el(halfplane(75, (-40, -320)), C.GOLD_D),
             blob(np.array([(30, -284), (74, -254), (96, -204), (72, -200), (44, -250)]), C.GOLD_L, seed=pen.s())]
    for k, y in enumerate((-196, -238, -274)):
        hw = 104 - k * 22 - (k == 2) * 18
        inner.append(ink([(-hw, y + 6), (0, y - 6), (hw, y + 6)], w=8, col=C.GOLD_L, seed=pen.s(), press=0.1))
        inner.append(ink([(-hw, y + 12), (0, y), (hw, y + 12)], w=2.4, seed=pen.s()))
    # scalloped petals on the dome
    for k in range(5):
        x = -64 + k * 32
        inner.append(fine([(x - 12, -212 + abs(x) * 0.15), (x, -228 + abs(x) * 0.15), (x + 12, -212 + abs(x) * 0.15)],
                          w=1.8, seed=pen.s()))
    out.append(clipped(dome, inner))
    out.append(outline(dome, w=3.8, seed=pen.s(), breaks=3))
    # lotus-bud finial
    bud = np.array([(-18, -298), (-14, -326), (0, -350), (14, -326), (18, -298)], float)
    out.append(shape(bud, C.GOLD, w=3, seed=pen.s(), breaks=1))
    out.append(clipped(bud, [path_el(halfplane(75, (-2, -360)), C.GOLD_D)]))
    out.append(shape(ellipse_pts(0, -360, 7, 8, n=10), C.RED, w=2.2, seed=pen.s(), breaks=1))
    # central gem
    gem = np.array([(0, -262), (20, -236), (0, -208), (-20, -236)], float)
    out.append(shape(ellipse_pts(0, -236, 30, 34, n=14), C.GOLD_L, w=2.8, seed=pen.s(), breaks=2))
    out.append(shape(gem, C.TEAL, w=2.6, seed=pen.s(), breaks=1, smooth=False))
    out.append(clipped(gem, [path_el(halfplane(75, (-2, -270)), C.TEAL_D)]))
    out.append(sparkle(10, -246, r=12, seed=pen.s(), rot=10))
    # band
    band = np.array([(-118, -126), (-112, -160), (-56, -176), (0, -180), (56, -176), (112, -160), (118, -126), (56, -140),
                     (0, -144), (-56, -140)], float)
    out.append(blob(band, C.GOLD, seed=pen.s()))
    out.append(clipped(band, [path_el(halfplane(75, (-40, -200)), C.GOLD_D),
                              ink([(-100, -156), (0, -168), (100, -156)], w=4, col=C.GOLD_L, seed=pen.s())]))
    out.append(outline(band, w=3.6, seed=pen.s(), breaks=3))
    for i, (gx, gy, gr) in enumerate([(-80, -150, 7), (-40, -158, 8), (0, -160, 10), (40, -158, 8), (80, -150, 7)]):
        out.append(shape(ellipse_pts(gx, gy, gr, gr * 0.9, n=10), C.RED if i % 2 == 0 else C.TEAL, w=2.0, seed=pen.s(),
                         breaks=1))
    out.append(dots([(x, -134 - abs(x) * 0.1) for x in range(-100, 110, 20)], r=2.6, col=C.GOLD_L, op=1.0, seed=pen.s()))
    out.append(sparkle(70, -170, r=10, seed=pen.s()))
    return "".join(out)


def hair(pen):
    """black curls framing the face and falling to the shoulders"""
    out = []
    mass = np.array([(-120, -150), (120, -150), (140, -80), (146, 10), (158, 100), (166, 190), (150, 250), (112, 262),
                     (90, 200), (84, 140), (-84, 140), (-90, 200), (-112, 262), (-150, 250), (-166, 190), (-158, 100), (-146, 10), (-140, -80)], float)
    out.append(blob(mass, INK, seed=pen.s()))
    for sgn in (-1, 1):
        for k, (x, y, r) in enumerate([(140, -30, 16), (148, 40, 18), (158, 112, 20), (162, 188, 20), (140, 246, 19),
                                       (106, 250, 16)]):
            cx = sgn * x
            out.append(path_el(ellipse_pts(cx, y, r, r * 0.92, n=12), INK))
            out.append(ink(ellipse_pts(cx + r * 0.1, y - r * 0.05, r * 0.55, r * 0.5, n=12, sweep=3.6, a0=k * 0.8),
                           w=2.2, col=C.VIOLET_L if sgn > 0 else C.VIOLET, op=0.95, seed=pen.s(), taper=(0.3, 0.5)))
    # little curls on the brow under the band
    for x in (-96, -70, 70, 96):
        out.append(path_el(ellipse_pts(x, -118, 13, 12, n=10), INK))
        out.append(ink(ellipse_pts(x + 2, -118, 6, 5, n=8, sweep=3.6), w=1.8, col=C.VIOLET_L, seed=pen.s(),
                       taper=(0.3, 0.5)))
    return "".join(out)


def earring(x, y, sgn, pen, sparkle_on=True):
    """makara kundala: a gold curled fish with a coral gem"""
    out = []
    body = np.array([(x, y), (x + sgn * 16, y + 10), (x + sgn * 18, y + 30), (x + sgn * 6, y + 46), (x - sgn * 8, y + 40),
                     (x - sgn * 4, y + 26), (x + sgn * 6, y + 22)], float)
    out.append(shape(body, C.GOLD, w=2.6, seed=pen.s(), breaks=1))
    out.append(shape(ellipse_pts(x + sgn * 6, y + 32, 5, 6, n=8), C.RED, w=1.8, seed=pen.s(), breaks=1))
    out.append(ink([(x - sgn * 6, y + 42), (x - sgn * 14, y + 56)], w=3, col=C.GOLD, seed=pen.s(), taper=(0.1, 0.8)))
    if sparkle_on:
        out.append(sparkle(x + sgn * 12, y + 16, r=7, seed=pen.s()))
    return "".join(out)


def head(expr="serene", crowned=True, feather=True, simple=False):
    E = EXPR[expr]
    pen = Pen("krishna.head.simple" if simple else "krishna.head")
    drop = E["drop"]
    face = _w(np.array(FACE, float), drop)
    out = [hair(pen)]

    # ---- neck
    neck = np.array([(-46, 120), (46, 120), (54, 250), (-54, 250)], float)
    out.append(blob(neck, SK, seed=pen.s()))
    out.append(clipped(neck, [path_el(np.array([(-90, 100), (90, 100), (90, 190 + drop * 0.6), (-90, 196 + drop * 0.6)]), SK_D),
                              path_el(halfplane(75, (-30, 120)), SK_D)]))
    out.append(ink([(-46, 150), (-54, 250)], w=3.6, seed=pen.s()))
    out.append(ink([(46, 150), (54, 250)], w=3.6, seed=pen.s()))
    # three fine neck lines (a mark of beauty)
    for k in range(2):
        out.append(fine([(-24, 208 + k * 14), (0, 212 + k * 14), (24, 208 + k * 14)], w=1.6, seed=pen.s()))

    # ---- ears
    for sgn in (-1, 1):
        ex = sgn * 108
        ear = np.array([(ex, -30), (ex + sgn * 22, -36), (ex + sgn * 30, -10), (ex + sgn * 26, 30), (ex + sgn * 14, 54),
                        (ex, 48)], float)
        out.append(blob(ear, SK if sgn > 0 else SK_D, seed=pen.s()))
        out.append(outline(ear, w=3.4, seed=pen.s(), closed=False, breaks=1))
        out.append(fine([(ex + sgn * 8, -16), (ex + sgn * 18, 4), (ex + sgn * 12, 32)], w=1.8, seed=pen.s()))
        out.append(earring(ex + sgn * 14, 54, sgn, pen, sparkle_on=(sgn > 0 and not simple)))

    # ---- face mass: clean, soft
    out.append(blob(face, SK, jit=0.6, seed=pen.s()))
    shade = [path_el(halfplane(75, (-66, -160)), SK_D)]
    shade.append(blob(_w(np.array([(-90, 120), (-40, 150), (30, 154), (84, 124), (50, 168), (-50, 170)]), drop), SK_D,
                      op=0.7, seed=pen.s()))
    shade.append(blob(np.array([(40, -130), (90, -118), (104, -84), (60, -100)]), SK_L, seed=pen.s()))
    shade.append(blob(ellipse_pts(62, 44, 22, 12, n=12, rot=-0.2), SK_L, op=0.55, seed=pen.s()))
    shade.append(blob(_w(np.array([(12, 136), (40, 130), (36, 150), (14, 154)]), drop), SK_L, op=0.6, seed=pen.s()))
    out.append(clipped(face, shade))
    out.append(outline(face, w=4.0, seed=pen.s(), breaks=4))

    # ---- tilak: pale U with a coral centre line
    out.append(ink([(-16, -108), (-12, -80), (-4, -58)], w=5, col=C.LILAC_L, seed=pen.s(), taper=(0.05, 0.5)))
    out.append(ink([(16, -108), (12, -80), (4, -58)], w=5, col=C.LILAC_L, seed=pen.s(), taper=(0.05, 0.5)))
    out.append(ink([(0, -110), (0, -84), (0, -64)], w=4.4, col=C.RED, seed=pen.s(), taper=(0.05, 0.6)))

    # ---- brows: fine, long, gently arched
    b = E["brows"]
    bl = [(-14, -36 + b * 0.2), (-50, -50 - b), (-90, -42 - b * 0.4)]
    out.append(brow(bl, w=4.6, seed=pen.s(), hairs=False))
    out.append(brow([(-x, y) for (x, y) in bl], w=4.6, seed=pen.s(), hairs=False))

    # ---- eyes: large lotus almonds
    look = E["look"]
    for sgn in (-1, 1):
        out.append(eye(sgn * 50, -6, 27.0, mood=E["eyes"], look=look, side=sgn, seed=pen.s(),
                       skin=SK_D if sgn < 0 else SK, skin_d=SK_D, bags=0, squash=0.6, lash=6.0, lid=E.get("lid")))

    # ---- nose: small and straight
    out.append(ink([(-8, -20), (-10, 20), (-18, 44)], w=2.6, seed=pen.s(), taper=(0.6, 0.2)))
    out.append(ink([(-22, 54), (-10, 62), (0, 58), (10, 62), (22, 54)], w=3.0, seed=pen.s(), taper=(0.25, 0.25)))
    for sgn in (-1, 1):
        out.append(path_el(ellipse_pts(sgn * 11, 56, 4.4, 2.4, n=8, rot=sgn * 0.3), INK))

    # ---- mouth: small coral lips
    m = E["mouth"]
    if m in ("smile", "grin", "firm"):
        lift = {"smile": 4, "grin": 8, "firm": 0}[m]
        up = np.array([(-26, 96 - lift), (-10, 90), (0, 93), (10, 90), (26, 96 - lift), (10, 100), (-10, 100)], float)
        lo = np.array([(-22, 100 - lift * 0.5), (22, 100 - lift * 0.5), (14, 112), (0, 115), (-14, 112)], float)
        out.append(blob(up, C.RED, seed=pen.s()))
        out.append(blob(lo, C.RED, seed=pen.s()))
        out.append(blob(np.array([(-8, 104), (8, 104), (6, 109), (-6, 109)]), C.SAFFRON_L, op=0.7, seed=pen.s()))
        out.append(ink([(-30, 96 - lift * 1.2), (-12, 100), (12, 100), (30, 96 - lift * 1.2)], w=2.6, seed=pen.s(),
                       taper=(0.3, 0.3)))
        out.append(fine([(-10, 122), (0, 125), (10, 122)], w=1.6, seed=pen.s()))
        if m == "grin":
            for sgn in (-1, 1):
                out.append(fine([(sgn * 36, 86), (sgn * 40, 96), (sgn * 36, 104)], w=1.6, seed=pen.s()))
    elif m == "speak":
        out.append(open_mouth(_w(np.array([(-26, 96), (-10, 92), (10, 92), (26, 96)], float), drop),
                              _w(np.array([(-24, 100), (-10, 116), (10, 116), (24, 100)], float), drop),
                              seed=pen.s(), teeth_up=5, teeth_low=4, gums=False, w=3.0, lip_col=C.RED, skin=SK))
    else:  # jaws: the mouth of Time, wide open with fangs
        up = _w(np.array([(-80, 96), (-40, 86), (40, 86), (80, 96)], float), drop)
        lo = _w(np.array([(-78, 104), (-40, 170), (40, 170), (78, 104)], float), drop)
        out.append(open_mouth(up, lo, seed=pen.s(), teeth_up=9, teeth_low=8, gums=True, w=4.4, lip_col=C.RED, skin=SK))
        for sgn in (-1, 1):
            fx_ = sgn * 52
            fang = np.array([(fx_ - 9, 92), (fx_ + 9, 92), (fx_ + 2, 134)], float)
            out.append(shape(fang, C.LILAC_L, w=2.4, seed=pen.s(), breaks=1, smooth=False))
            lf = _w(np.array([(fx_ - 8, 168), (fx_ + 8, 168), (fx_, 134)], float), drop)
            out.append(shape(lf, C.LILAC_L, w=2.4, seed=pen.s(), breaks=1, smooth=False))

    if crowned:
        out.append(crown(Pen("krishna.crown.simple" if simple else "krishna.crown"), feather=feather))
    return "".join(out)


BOX = (-200, -560, 280, 300)


def halo(r=230, cx=0, cy=-90, pen=None):
    """disc of light behind his head: a pale gold disc ringed with rays"""
    pen = pen or Pen("krishna.halo")
    out = [path_el(ellipse_pts(cx, cy, r, r, n=48), C.GOLD_L, 0.55)]
    ring = ellipse_pts(cx, cy, r, r, n=60)
    out.append(ink(np.vstack([ring, ring[:2]]), w=8, col=C.GOLD, seed=pen.s(), taper=(0.01, 0.01), press=0.05))
    for k in range(40):
        a = k / 40 * 2 * math.pi
        r1 = r + (34 if k % 2 == 0 else 18)
        out.append(ink([(cx + math.cos(a) * (r + 8), cy + math.sin(a) * (r + 8)), (cx + math.cos(a) * r1, cy + math.sin(a) * r1)],
                       w=6 if k % 2 == 0 else 4, col=C.GOLD, seed=pen.s(), taper=(0.1, 0.8), press=0.2))
    return "".join(out)
