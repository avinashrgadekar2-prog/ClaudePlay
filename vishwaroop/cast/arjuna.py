"""Arjuna: the archer prince. A noble human face (not divine, not grotesque): straight nose, firm jaw, a thin curled
moustache, wheat skin, a tall conical gold kirita set with teal gems, and black waves falling to the shoulders.
He takes the film's reactions, so his face is built to stretch: shock gives lilac discs with pinprick pupils and
his hair standing on end. Faces screen-right in 3/4; light from the upper right, the back of the head in shade.

Head local coords: units, y down; neck pivot at NECK.
"""
import math

import numpy as np

from kit.ink import (INK, FINE, P, Pen, blob, clipped, crspline, ellipse_pts, fine, halfplane, ink,
                     jaw_warp, outline, path_el, shape, sparkle, ticks, dots)
from kit.parts import eye, brow, open_mouth, barbed
from kit import palette as C

SK_D, SK, SK_L = C.WHEAT
NECK = (-4.0, 196.0)
MOUTH_Y = 92.0
CHIN_Y = 142.0

# 3/4 face, a little longer and firmer than a god's: defined jaw angle, a straight nose with a clear tip
FACE = [
    (-100, -96), (-70, -122), (-20, -134), (40, -130), (80, -112), (98, -84), (101, -50), (100, -24), (106, 2),
    (116, 26), (124, 44), (120, 54), (108, 58), (108, 70), (110, 82), (105, 90), (107, 100), (103, 114), (98, 130),
    (82, 142), (48, 146), (12, 134), (-30, 104), (-70, 58), (-98, 0),
]

# brows: (outer raise, inner raise); positive = up
EXPR = {
    "resolve": dict(eyes="neutral", lid=0.38, look=(0.9, 0.0), brows=(-3, -7), mouth="firm", drop=0),
    "blink": dict(eyes="blink", look=(0.5, 0), brows=(0, 0), mouth="firm", drop=0),
    "sorrow": dict(eyes="neutral", lid=0.52, look=(0.5, 0.5), brows=(-4, 12), mouth="down", drop=0),
    "awe": dict(eyes="neutral", lid=0.08, look=(0.6, -0.8), brows=(12, 14), mouth="o", drop=14),
    "shock": dict(eyes="shock", look=(0.3, -0.3), brows=(20, 22), mouth="gasp", drop=40, hair_up=True),
    "fear": dict(eyes="fear", look=(0.4, -0.2), brows=(10, 18), mouth="grimace", drop=12, hair_up=True),
    "pray": dict(eyes="bliss", look=(0, 0), brows=(4, 6), mouth="calm", drop=0),
}


def _w(pts, drop):
    return jaw_warp(pts, MOUTH_Y, CHIN_Y, drop, cx=84)


def _sq(pts, k=0.7):
    a = np.array(pts, float)
    a[:, 1] = -112 + (a[:, 1] + 112) * k
    return a


def kirita(pen=None):
    """tall conical crown: a jewelled brow band, a ribbed cone in three bands, teal gems, a spire, ear-fans"""
    pen = pen or Pen("arjuna.kirita")
    out = []
    # ear-fan at the back of the head (behind the cone)
    fan = np.array([(-70, -150), (-150, -190), (-176, -150), (-160, -110), (-178, -80), (-130, -70), (-84, -96)], float)
    out.append(shape(fan, C.GOLD, w=3.2, seed=pen.s(), breaks=2))
    out.append(clipped(fan, [path_el(halfplane(100, (-120, -150)), C.GOLD_D)]))
    for k in range(3):
        out.append(fine([(-86, -110 - k * 14), (-150 + k * 6, -170 + k * 30)], w=1.8, seed=pen.s()))
    cone = _sq([(-92, -112), (-60, -128), (10, -136), (80, -128), (100, -112), (78, -230), (46, -330), (22, -390),
                (4, -404), (-14, -388), (-40, -330), (-72, -226)])
    out.append(blob(cone, C.GOLD, seed=pen.s(), jit=0.4))
    inner = [path_el(halfplane(106, (-6, -200)), C.GOLD_D),
             blob(_sq([(44, -136), (70, -130), (54, -250), (34, -330), (24, -322), (40, -250)]), C.GOLD_L,
                  seed=pen.s())]
    out.append(clipped(cone, inner))
    out.append(outline(cone, w=4.0, seed=pen.s(), breaks=3))
    # horizontal ridge bands with scallops, and vertical ribs
    for y0, hw in ((-200, 74), (-280, 52), (-350, 30)):
        band = _sq([(-hw - 4, y0 + 4), (0, y0 - 6), (hw + 6, y0)])
        out.append(ink(band, w=9, col=INK, seed=pen.s(), taper=(0.05, 0.05), press=0.05))
        out.append(ink(band, w=5, col=C.GOLD_L, seed=pen.s(), taper=(0.05, 0.05), press=0.05))
    for x0 in (-40, -12, 18, 46):
        out.append(fine(_sq([(x0 * 1.6, -126), (x0 * 1.1, -200), (x0 * 0.6, -280), (x0 * 0.25, -350)]), w=1.7,
                        seed=pen.s()))
    # teal gems: a big one on the front, small ones up the cone
    for (gx, gy, gr) in ((24, -168, 18), (10, -244, 12), (4, -314, 9), (-36, -170, 9), (66, -166, 8)):
        gy = -112 + (gy + 112) * 0.7
        g = ellipse_pts(gx, gy, gr * 0.8, gr, n=12)
        out.append(shape(g, C.TEAL, w=2.6, seed=pen.s(), breaks=1))
        out.append(clipped(g, [path_el(halfplane(110, (gx, gy)), C.TEAL_D)]))
        out.append(blob(ellipse_pts(gx + gr * 0.25, gy - gr * 0.4, gr * 0.25, gr * 0.25, n=6), C.GLINT, seed=pen.s()))
    out.append(dots([tuple(p) for p in _sq([(-60, -150), (-20, -190), (40, -210), (-24, -260), (30, -290), (-10, -340)])], r=2.6,
                    col=C.GOLD_D, op=1.0, seed=pen.s()))
    # spire with a teal bead
    sp = np.array([(-4, -398), (12, -398), (8, -440), (4, -460), (0, -440)], float) + [0, 88]
    out.append(shape(sp, C.GOLD, w=3, seed=pen.s(), breaks=1))
    out.append(shape(ellipse_pts(4, -378, 10, 10, n=10), C.TEAL, w=2.6, seed=pen.s(), breaks=1))
    out.append(sparkle(28, -210, r=13, seed=pen.s(), rot=10))
    out.append(sparkle(12, -382, r=10, seed=pen.s()))
    # the brow band
    band = np.array([(-104, -98), (-70, -122), (-10, -134), (50, -132), (98, -116), (106, -96), (98, -82), (50, -98),
                     (-10, -102), (-70, -90), (-104, -72)], float)
    out.append(blob(band, C.GOLD, seed=pen.s()))
    out.append(clipped(band, [path_el(halfplane(108, (-20, -110)), C.GOLD_D)]))
    out.append(outline(band, w=3.8, seed=pen.s(), breaks=3))
    for k in range(7):
        x = -88 + k * 28
        y = -98 - 26 * math.sin((k + 0.5) / 7 * math.pi) * 0.9 + (6 if x > 60 else 0)
        out.append(path_el(ellipse_pts(x, y, 5.5, 5.5, n=8), C.TEAL if k % 2 else C.RED))
    return "".join(out)


def hair_back(pen=None, up=False):
    """black waves from under the crown to the shoulders; up=True: the strands stand on end"""
    pen = pen or Pen("arjuna.hair")
    out = []
    poly = np.array([(-30, -120), (-96, -104), (-128, -50), (-140, 20), (-150, 100), (-160, 180), (-140, 232),
                     (-96, 246), (-60, 226), (-40, 170), (-52, 110), (-56, 50), (-36, -10), (-6, -70)], float)
    out.append(barbed(poly, INK, seed=pen.s(), barbs=7, length=5, edge=(0.3, 0.6)))
    for k in range(5):
        x0 = -118 + k * 14
        out.append(ink([(x0 + 10, -80 + k * 4), (x0 - 8, 0 + k * 8), (x0 + 4, 80 + k * 6), (x0 - 10, 170 + k * 4)],
                       w=2.4, col=C.VIOLET, op=0.95, seed=pen.s(), taper=(0.4, 0.5)))
    if up:
        # strands standing on end: spikes fanning out from under the crown and above the ear
        rng = np.random.default_rng(pen.s())
        for k in range(13):
            a = math.radians(-210 + k * 13 + rng.uniform(-4, 4))
            r0, r1 = 80, 190 + rng.uniform(-20, 30)
            cx, cy = -60, -100
            b0 = (cx + math.cos(a - 0.12) * r0, cy + math.sin(a - 0.12) * r0)
            b1 = (cx + math.cos(a + 0.12) * r0, cy + math.sin(a + 0.12) * r0)
            tip = (cx + math.cos(a) * r1, cy + math.sin(a) * r1)
            mid = (cx + math.cos(a + 0.05) * (r0 + r1) / 2, cy + math.sin(a + 0.05) * (r0 + r1) / 2)
            out.append(shape(np.array([b0, mid, tip, b1]), INK, w=2.0, seed=pen.s(), breaks=1))
            out.append(fine([b0, tip], w=1.6, seed=pen.s(), op=0.6))
    return "".join(out)


def moustache(pen, drop=0, sad=False):
    """thin moustache with curled tips, sitting on the upper lip"""
    out = []
    tip_l = (60, 70) if not sad else (64, 94)
    near = _w(np.array([(104, 68), (92, 70), (78, 74), (66, 76), tip_l], float), drop * 0.2)
    far = _w(np.array([(104, 68), (112, 70), (116, 76)], float), drop * 0.2)
    out.append(ink(near, w=7, seed=pen.s(), taper=(0.1, 0.85), press=0.3))
    out.append(ink(far, w=5, seed=pen.s(), taper=(0.1, 0.8), press=0.3))
    if not sad:
        out.append(ink([tip_l, (tip_l[0] - 6, tip_l[1] - 8), (tip_l[0] - 2, tip_l[1] - 14)], w=3, seed=pen.s(),
                       taper=(0.2, 0.9)))
    return "".join(out)


def head(expr="resolve", crown_on=True):
    E = EXPR[expr]
    pen = Pen("arjuna.head")
    drop = E["drop"]
    hair_up = E.get("hair_up", False)
    face = _w(np.array(FACE, float), drop)
    out = [hair_back(up=hair_up)]

    # ---- neck: a warrior's neck, thicker than a god's
    neck = np.array([(-46, 100), (40, 120), (56, 250), (-54, 254)], float)
    neck[:2] = _w(neck[:2], drop * 0.6)
    out.append(blob(neck, SK, seed=pen.s()))
    out.append(clipped(neck, [path_el(np.array([(-90, 96), (100, 96), (100, 170 + drop * 0.5), (-90, 164 + drop * 0.5)]),
                                      SK_D), path_el(halfplane(104, (-26, 160)), SK_D)]))
    out.append(ink([(-42, 120 + drop * 0.4), (-54, 254)], w=3.8, seed=pen.s()))
    out.append(ink([(42, 134 + drop * 0.6), (56, 250)], w=4.0, seed=pen.s()))
    out.append(fine([(10, 180), (14, 230)], w=1.8, seed=pen.s()))

    # ---- face mass
    out.append(blob(face, SK, jit=0.6, seed=pen.s()))
    shade = [path_el(halfplane(112, (-4, -120)), SK_D)]
    shade.append(blob(_w(np.array([(-20, 108), (20, 128), (60, 140), (92, 130), (76, 152), (0, 156), (-34, 128)]), drop),
                      SK_D, op=0.85, seed=pen.s()))
    shade.append(blob(np.array([(58, -112), (92, -96), (100, -56), (82, -60), (66, -90)]), SK_L, seed=pen.s()))
    shade.append(blob(_w(np.array([(80, 112), (98, 106), (98, 124), (84, 130)]), drop), SK_L, seed=pen.s()))
    out.append(clipped(face, shade))
    out.append(outline(face, w=4.2, seed=pen.s(), breaks=4))
    # cheekbone and jaw ticks (texture: ticks, not hatching)
    out.append(fine([(30, 40), (52, 52), (70, 50)], w=1.8, seed=pen.s()))
    out.append(ticks([(20, 96), (28, 104), (-10, 70)], length=6, angle=None, seed=pen.s()))

    # ---- ear with a gold hoop and a teal drop
    ear = np.array([(-34, -16), (-54, -22), (-68, -6), (-70, 24), (-60, 48), (-42, 54), (-32, 44)], float)
    out.append(blob(ear, SK, seed=pen.s()))
    out.append(blob(np.array([(-44, -6), (-60, -4), (-60, 22), (-52, 38), (-42, 40), (-38, 12)]), SK_D, seed=pen.s()))
    out.append(outline(ear, w=3.6, seed=pen.s(), closed=False, breaks=2))
    out.append(fine([(-48, 0), (-56, 12), (-52, 28)], w=2.0, seed=pen.s()))
    hoop = ellipse_pts(-48, 76, 16, 20, n=18)
    out.append(ink(np.vstack([hoop, hoop[:2]]), w=8, col=INK, seed=pen.s(), taper=(0.01, 0.01), press=0.05))
    out.append(ink(np.vstack([hoop, hoop[:2]]), w=4.5, col=C.GOLD, seed=pen.s(), taper=(0.01, 0.01), press=0.05))
    out.append(shape(np.array([(-48, 94), (-40, 106), (-48, 122), (-56, 106)], float), C.TEAL, w=2.4, seed=pen.s(),
                     breaks=1, smooth=False))
    out.append(sparkle(-44, 70, r=7, seed=pen.s()))

    # ---- brows: firm, straight-ish, with a few hairs (a man, not a god)
    bo, bi = E["brows"]
    near_b = [(8, -34 - bi), (38, -46 - (bi + bo) / 2), (74, -38 - bo)]
    far_b = [(88, -42 - bi * 0.8), (100, -46 - (bi + bo) / 2), (110, -40 - bo * 0.6)]
    if expr == "resolve":
        near_b = [(8, -30), (40, -44), (74, -44)]
        far_b = [(86, -46), (98, -44), (110, -36)]
    out.append(brow(near_b, w=6.0, seed=pen.s(), hairs=True))
    out.append(brow(far_b, w=4.4, seed=pen.s(), hairs=False))
    if bi > 8:
        # worry lines between the brows
        out.append(fine([(78, -58), (80, -72)], w=1.7, seed=pen.s()))
        out.append(fine([(68, -76), (88, -80)], w=1.7, seed=pen.s()))

    # ---- eyes
    look = E["look"]
    lid = E.get("lid")
    m = E["eyes"]
    nr, fr = (20.0, 11.0) if m not in ("shock", "fear") else (16.0, 9.0)
    out.append(eye(42, -8, nr, mood=m, look=look, side=-1, seed=pen.s(), skin=SK, skin_d=SK_D, bags=0,
                   squash=0.58, lash=5.4, lid=lid))
    out.append(eye(97, -10, fr, mood=m, look=look, side=1, seed=pen.s(), skin=SK, skin_d=SK_D, bags=0,
                   squash=0.58, lash=4.2, lid=lid))

    # ---- tilak: a single coral vertical mark
    out.append(ink([(78, -104), (77, -82), (76, -66)], w=5.0, col=C.RED, seed=pen.s(), taper=(0.1, 0.6)))

    # ---- nose: straight, with a clear tip and nostril
    out.append(clipped(face, [blob(np.array([(104, 30), (120, 46), (114, 56), (104, 54)]), SK_D, op=0.7, seed=pen.s())]))
    out.append(fine([(94, -4), (100, 18), (106, 34)], w=1.8, seed=pen.s()))
    out.append(ink([(102, 52), (110, 58), (118, 54)], w=2.8, seed=pen.s(), taper=(0.3, 0.3)))
    out.append(path_el(ellipse_pts(110, 52, 3.6, 2.0, n=8, rot=-0.2), INK))

    # ---- mouth
    mm = E["mouth"]
    if mm in ("firm", "calm", "down"):
        bend = {"firm": 0, "calm": 2, "down": -6}[mm]
        upper = np.array([(82, 86), (90, 84), (98, 86), (106, 84), (110, 87), (100, 90), (88, 90)], float)
        lower = np.array([(84, 91), (108, 90), (104, 98), (94, 100), (86, 97)], float)
        out.append(blob(upper, C.RED_D, op=0.75, seed=pen.s()))
        out.append(blob(lower, C.RED, op=0.7, seed=pen.s()))
        out.append(ink([(78, 89 - bend), (88, 90), (98, 90), (110, 89 - bend * 0.3)], w=3.0, seed=pen.s(),
                       taper=(0.3, 0.3)))
        out.append(fine([(88, 104), (94, 106), (100, 104)], w=1.6, seed=pen.s()))
    else:
        if mm == "o":
            up = [(86, 88), (93, 84), (100, 85), (105, 89)]
            lo = [(86, 92), (93, 104), (100, 104), (105, 92)]
            tu, tl = 3, 2
        elif mm == "gasp":
            up = [(72, 88), (84, 80), (100, 80), (112, 87)]
            lo = [(74, 96), (84, 120), (100, 120), (110, 96)]
            tu, tl = 5, 4
        else:  # grimace: wide, teeth clenched
            up = [(72, 88), (86, 84), (100, 84), (112, 88)]
            lo = [(74, 96), (86, 104), (100, 104), (110, 96)]
            tu, tl = 7, 6
        up = _w(np.array(up, float), drop)
        lo = _w(np.array(lo, float), drop)
        out.append(open_mouth(up, lo, seed=pen.s(), teeth_up=tu, teeth_low=tl, gums=False, w=3.0, lip_col=SK_D,
                              skin=SK))
    out.append(moustache(pen, drop, sad=(mm == "down")))

    if hair_up:
        # sweat beads of terror
        for (x, y) in ((92, -96), (-14, -40)):
            d = np.array([(x, y), (x + 6, y + 12), (x, y + 18), (x - 6, y + 12)], float)
            out.append(shape(d, C.LILAC_L, w=2.0, seed=pen.s(), breaks=1))
    if crown_on:
        lift = 0 if not hair_up else -24
        out.append(f'<g transform="translate(0 {lift})">' + kirita() + "</g>")
    return "".join(out)


BOX = (-250, -420, 240, 290)
