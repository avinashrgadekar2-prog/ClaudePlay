"""Ravana: huge, barrel-bodied, short thick legs, a fan of ten squat-crowned heads.
Silhouette across a room: the wide fan of heads over massive gold-plated shoulders.
Rig parts: body (root, origin between the feet), head(expr) main head, side_head(expr) x9,
upper/fore arms, sword. Side heads are extras-level detail: same line, fewer marks.
"""
import math

from kit import (INK, FINE, ink, fine, fill, shape, outline, ticks, dots, dash_row, ellipse_pts, disc,
                 eye, teeth, g, scroll, medallion, crack)
from palette import COBALT, SKIN, SKIN_SH, SKIN_LT, CREAM, GOLD, RED, WHITE, HORN, mix
from rama import glint

NECK = (0, -650)
SH_F = (128, -610)
SH_B = (-128, -610)
UA, FA = 150, 140
# side heads: (x, y, scale) relative to the neck socket; drawn behind the main head
SIDE = [(-112, -14, 0.80), (-200, -8, 0.78), (-286, -2, 0.76), (-370, 4, 0.74), (-452, 10, 0.72),
        (112, -14, 0.80), (200, -8, 0.78), (286, -2, 0.76), (370, 4, 0.74)]
BREAST = (0, -560)   # breastplate centre (body coords): the arrow's target


def crown(key, detail=True, horns=False):
    """Tall dome crown: band, bulb with a flame-leaf motif, teardrop finial. Main crown gets horns."""
    o = []
    if horns:
        for sx in (-1, 1):
            hn = [(sx * 50, -150), (sx * 78, -190), (sx * 84, -246), (sx * 72, -290), (sx * 92, -250),
                  (sx * 96, -196), (sx * 66, -140)]
            o.append(shape(hn, HORN, f"{key}hn{sx}", w=3.2))
            o.append(fine([(sx * 62, -156), (sx * 84, -200), (sx * 84, -250)], w=1.4, key=f"{key}hnl{sx}", op=0.5))
    bulb = [(-56, -150), (-64, -190), (-54, -232), (-30, -258), (0, -266), (30, -258), (54, -232), (64, -190),
            (56, -150)]
    o.append(shape(bulb, GOLD, key + "bl", w=3.8))
    # flame-leaf motif: nested chevrons
    for i, (hw, top) in enumerate(((44, -246), (30, -228), (16, -210))):
        lf = [(-hw, -156), (-hw * 0.5, top + 26), (0, top), (hw * 0.5, top + 26), (hw, -156)]
        o.append(fill(lf, (RED, GOLD, RED)[i], f"{key}lf{i}", jit=0.4))
        o.append(ink(lf, w=2.4 if detail else 2.0, key=f"{key}lfo{i}", taper=0.2))
    fin = [(-10, -262), (0, -298), (10, -262), (0, -256)]
    o.append(shape(fin, GOLD, key + "fn", w=2.8))
    o.append(shape(ellipse_pts(0, -266, 14, 8, 10), RED, key + "fb", w=2.4))
    base = [(-62, -132), (62, -132), (58, -158), (-58, -158)]
    o.append(shape(base, GOLD, key + "bs", w=3.6))
    o.append(shape(ellipse_pts(0, -145, 10, 9, 10), RED, key + "jw", w=2.6))
    if detail:
        o.append(disc(-3, -148, 2.4, WHITE))
        for sx in (-1, 1):
            o.append(scroll(sx * 34, -145, 6, f"{key}sc{sx}", w=1.6, flip=sx))
        o.append(dots([(-58, -196), (-40, -196), (-36, -170), (-54, -170)], 4, key + "dd", rad=1.6))
        o.append(dots([(58, -196), (40, -196), (36, -170), (54, -170)], 4, key + "de", rad=1.6))
        o.append(glint(-2, -290, 9, key + "g"))
    return "".join(o)


def long_hair(key="vlh"):
    """Long dark locks falling from behind the main head to the shoulders (neck coords)."""
    o = []
    for sx in (-1, 1):
        hr = [(sx * 40, -130), (sx * 70, -110), (sx * 92, -40), (sx * 120, 30), (sx * 110, 70), (sx * 90, 40),
              (sx * 84, 90), (sx * 60, 40), (sx * 46, -40)]
        o.append(shape(hr, INK, f"{key}{sx}", w=3))
        for i in range(3):
            o.append(fine([(sx * (60 + i * 8), -90), (sx * (80 + i * 10), 0), (sx * (86 + i * 8), 50)], w=1.4,
                          key=f"{key}s{sx}{i}", op=0.5))
    return "".join(o)


def head(expr="smug", key="vh", detail=True):
    """Main head, pivot at neck base. expr: neutral smug anger shock fall."""
    o = []
    drop = {"shock": 20, "anger": 10}.get(expr, 0)   # jaw-drop warp
    neck = [(-30, -40), (-34, 6), (34, 6), (30, -40)]
    o.append(shape(neck, SKIN, key + "nk", w=3.6))
    o.append(fill([(-30, -36), (30, -36), (32, -14), (0, -6), (-32, -14)], SKIN_SH, key + "nsh", jit=0.5))
    face = [(-52, -132), (-60, -96), (-60, -58), (-48, -30 + drop * 0.6), (-22, -12 + drop), (0, -8 + drop),
            (22, -12 + drop), (48, -30 + drop * 0.6), (60, -58), (60, -96), (52, -132), (0, -140)]
    o.append(shape(face, SKIN, key + "fc", w=4.2, parts=3))
    # ears with gold hoops
    for sx in (-1, 1):
        o.append(shape([(sx * 58, -100), (sx * 74, -106), (sx * 76, -78), (sx * 60, -66)], SKIN, f"{key}er{sx}", w=3))
        o.append(outline(ellipse_pts(sx * 72, -54, 10, 14, 10), 3.2, f"{key}hp{sx}"))
        o.append(ink(ellipse_pts(sx * 72, -54, 10, 14, 10)[2:8], w=4, key=f"{key}hpg{sx}", col=GOLD))
    # lights and shade
    o.append(fill([(-52, -132), (52, -132), (50, -122), (0, -116), (-50, -122)], SKIN_SH, key + "csh", jit=0.4))
    o.append(fill([(34, -84), (50, -88), (50, -72), (38, -70)], SKIN_LT, key + "ck", jit=0.4))
    o.append(fill([(-46, -84), (-34, -86), (-36, -72), (-48, -72)], SKIN_LT, key + "ck2", jit=0.4))
    # tripundra: three cream lines and a red dot
    for i in range(3):
        y = -128 + i * 7
        o.append(ink([(-26, y + 2), (0, y - 1), (26, y + 2)], w=3.4 if detail else 2.6, key=f"{key}tp{i}",
                     col=WHITE, taper=0.3))
    o.append(disc(0, -112, 3.4, RED))
    ey = -94
    if expr == "smug":
        o.append(eye(-24, ey, 13, key + "el", open_=0.42, look=(0.3, 0.1), white=WHITE))
        o.append(eye(24, ey, 13, key + "er", open_=0.42, look=(0.3, 0.1), white=WHITE))
        bl, br = [(-44, -110), (-26, -118), (-8, -114)], [(8, -114), (26, -120), (44, -114)]
    elif expr == "anger":
        o.append(eye(-24, ey + 2, 13, key + "el", open_=0.6, look=(0, 0), white=WHITE, slant=-0.25))
        o.append(eye(24, ey + 2, 13, key + "er", open_=0.6, look=(0, 0), white=WHITE, slant=0.25))
        bl, br = [(-46, -122), (-26, -114), (-6, -100)], [(6, -100), (26, -114), (46, -122)]
    elif expr == "shock":
        for sx in (-1, 1):
            o.append(shape(ellipse_pts(sx * 24, ey - 2, 14, 15, 12), WHITE, f"{key}sw{sx}", w=3))
            o.append(disc(sx * 24, ey - 1, 3.6, INK))
        bl, br = [(-44, -122), (-26, -132), (-8, -124)], [(8, -124), (26, -132), (44, -122)]
    elif expr == "fall":
        o.append(eye(-24, ey, 13, key + "el", open_=0))
        o.append(eye(24, ey, 13, key + "er", open_=0))
        bl, br = [(-44, -106), (-26, -112), (-8, -108)], [(8, -108), (26, -112), (44, -106)]
    else:
        o.append(eye(-24, ey, 13, key + "el", open_=0.8, white=WHITE))
        o.append(eye(24, ey, 13, key + "er", open_=0.8, white=WHITE))
        bl, br = [(-44, -112), (-26, -118), (-8, -112)], [(8, -112), (26, -118), (44, -112)]
    o.append(ink(bl, w=7, key=key + "bl", taper=0.35, press=0.5))
    o.append(ink(br, w=7, key=key + "br", taper=0.35, press=0.5))
    # big bulbous nose
    nose = [(-6, -96), (-12, -74), (-18, -64), (-8, -58), (8, -58), (18, -64), (12, -74), (6, -96)]
    o.append(fill(nose, SKIN, key + "ns", jit=0.3))
    o.append(ink([(-6, -94), (-14, -72), (-18, -64), (-8, -58)], w=3.4, key=key + "nl"))
    o.append(ink([(18, -64), (8, -58), (-2, -60)], w=2.6, key=key + "nr"))
    o.append(fill([(-14, -70), (-4, -72), (-6, -64)], SKIN_LT, key + "nlt", jit=0.2))
    # mouth, sits clear below the moustache
    if expr == "smug":
        m = [(-36, -46), (0, -40), (36, -48), (26, -32), (0, -26), (-24, -32)]
        o.append(shape(m, RED, key + "mo", w=3))
        o.append(teeth(-30, 30, -45, 8, 8, key + "tt"))
    elif expr == "anger":
        m = [(-30, -48), (30, -48), (34, -16), (0, -8), (-34, -16)]
        o.append(shape(m, INK, key + "mo", w=3))
        o.append(fill([(-20, -20), (20, -20), (24, -14), (0, -10), (-24, -14)], RED, key + "tg", jit=0.3))
        o.append(teeth(-26, 26, -48, 8, 7, key + "tt"))
        for sx in (-1, 1):
            o.append(shape([(sx * 26, -16), (sx * 20, -32), (sx * 15, -16)], WHITE, f"{key}fg{sx}", w=1.6))
    elif expr == "shock":
        m = [(-16, -44), (16, -44), (20, -20), (0, -2), (-20, -20)]
        o.append(shape(m, INK, key + "mo", w=3))
        o.append(fill([(-10, -14), (10, -14), (0, -6)], RED, key + "tg", jit=0.2))
    elif expr == "fall":
        o.append(ink([(-26, -36), (0, -40), (26, -34)], w=3.2, key=key + "mo"))
    else:
        o.append(ink([(-28, -40), (0, -36), (28, -42)], w=3.2, key=key + "mo"))
    # moustache: thick, curled, above the mouth
    for sx in (-1, 1):
        mu = [(0, -58), (sx * 22, -60), (sx * 44, -56), (sx * 60, -64), (sx * 64, -80), (sx * 54, -82),
              (sx * 58, -70), (sx * 44, -64), (sx * 22, -50), (0, -52)]
        o.append(shape(mu, INK, f"{key}mu{sx}", w=2.6))
        if detail:
            o.append(fine([(sx * 8, -55), (sx * 30, -57), (sx * 48, -63)], w=1.2, key=f"{key}mul{sx}", op=0.5))
    if detail:
        # stubble bristles and pores
        o.append(ticks([(-40, -40), (-20, -24), (20, -24), (40, -40), (20, -30), (-20, -30)], 16, key + "stb",
                       length=4, w=1.4, ang=1.5, col=FINE, op=0.8))
        o.append(dots([(-50, -80), (-36, -60), (-46, -50), (-56, -62)], 5, key + "po", rad=1.0, col=FINE))
        o.append(fine([(-38, -110 + 30), (-30, -104 + 30)], w=1.3, key=key + "w1", op=0.5))
    o.append(crown(key + "cr", detail, horns=detail))
    return "".join(o)


def side_head(expr, key):
    return head(expr, key, detail=False)


def heads_back(expr_side, key="vH", wobble=None):
    """The nine side heads (back layer, behind the body), pivot = neck socket.
    wobble: list of 9 (dx,dy,rot) offsets so they can bob and fall one by one."""
    if isinstance(expr_side, str):
        expr_side = [expr_side] * 9
    wobble = wobble or [(0, 0, 0)] * 9
    o = [long_hair(key + "lh")]
    # draw outermost first so inner heads overlap them
    order = [4, 8, 3, 7, 2, 6, 1, 5, 0]
    for i in order:
        x, y, s = SIDE[i]
        dx, dy, rt = wobble[i]
        o.append(g(side_head(expr_side[i], f"{key}s{i}"), x + dx, y + dy, rt + (-8 if x < 0 else 8) * (1 - s),
                   s))
    return "".join(o)


# ------------------------------------------------------------------ arms
def upper(side="f", key="vua"):
    k = key + side
    arm = [(-24, -8), (24, -8), (22, 80), (18, UA + 8), (-18, UA + 8), (-22, 80)]
    o = [shape(arm, SKIN, k, w=4)]
    o.append(fill([(-20, 40), (-10, 40), (-12, 130), (-17, 130)], SKIN_LT, k + "lt", jit=0.4))
    o.append(shape([(-23, 96), (23, 96), (22, 116), (-22, 116)], GOLD, k + "bd", w=3))
    o.append(dash_row([(-20, 106), (20, 106)], k + "bdd", dash=5, gap=3, w=1.6))
    return "".join(o)


def fist(key, big=1.0):
    s = big
    palm = [(-20 * s, 0), (20 * s, 0), (24 * s, 22 * s), (18 * s, 42 * s), (-16 * s, 42 * s), (-24 * s, 20 * s)]
    o = [shape(palm, SKIN, key + "p", w=3.4)]
    for i in range(3):
        o.append(fine([(-12 * s + i * 12 * s, 36 * s), (-10 * s + i * 12 * s, 43 * s)], w=1.8, key=f"{key}k{i}"))
    o.append(shape([(-20 * s, 14 * s), (-28 * s, 28 * s), (-16 * s, 34 * s), (-6 * s, 24 * s)], SKIN, key + "th", w=3))
    o.append(fill([(-14 * s, 4 * s), (14 * s, 4 * s), (12 * s, 12 * s), (-12 * s, 12 * s)], SKIN_LT, key + "lt", jit=0.3))
    return "".join(o)


def fore(side="f", key="vfa"):
    k = key + side
    arm = [(-19, -6), (19, -6), (17, FA - 14), (-16, FA - 14)]
    o = [shape(arm, SKIN, k, w=3.8)]
    o.append(fill([(-17, 8), (17, 8), (16, 26), (-16, 28)], SKIN_SH, k + "sh", jit=0.4))
    o.append(ticks([(-14, 40), (14, 40), (14, 90), (-14, 90)], 8, k + "hr", length=5, w=1.5, ang=1.2, col=FINE))
    o.append(shape([(-18, FA - 40), (18, FA - 40), (18, FA - 18), (-18, FA - 18)], GOLD, k + "cf", w=3))
    o.append(scroll(0, FA - 29, 5, k + "cs", w=1.4))
    o.append(g(fist(k + "f"), 0, FA - 16))
    return "".join(o)


# ------------------------------------------------------------------ body
def brocade(region, key, n=10, seed_off=0):
    """Gold scroll-and-medallion brocade inside a red region."""
    import numpy as np
    from kit import inside, rng
    R = np.asarray(region, float)
    r = rng(key)
    x0, y0 = R.min(0)
    x1, y1 = R.max(0)
    o = []
    k = 0
    gy = y0 + 18
    row = 0
    while gy < y1:
        gx = x0 + 18 + (24 if row % 2 else 0)
        while gx < x1:
            if inside(R, (gx, gy)) and inside(R, (gx + 10, gy)) and inside(R, (gx - 10, gy)):
                if (row + int(gx / 48)) % 2:
                    o.append(scroll(gx, gy, 7, f"{key}{k}", col=GOLD, w=2.0, flip=1 if k % 2 else -1))
                else:
                    o.append(disc(gx, gy, 4.2, GOLD))
                    for a in range(4):
                        aa = a * math.pi / 2 + 0.4
                        o.append(disc(gx + math.cos(aa) * 8, gy + math.sin(aa) * 8, 1.8, GOLD))
                k += 1
            gx += 48
        gy += 40
        row += 1
    return "".join(o)


def body(key="vb", crack_amt=0.0):
    o = []
    # legs: thick calves below a wide dhoti
    for s, x in ((-1, -56), (1, 56)):
        leg = [(x - 36, -200), (x + 36, -200), (x + 34, -120), (x + 24, -40), (x - 24, -40), (x - 34, -120)]
        o.append(shape(leg, SKIN, f"{key}lg{s}", w=4))
        o.append(fill([(x - 26, -196), (x + 26, -196), (x + 24, -160), (x - 24, -158)], SKIN_SH, f"{key}lsh{s}", jit=0.5))
        o.append(ticks([(x - 20, -150), (x + 20, -150), (x + 18, -70), (x - 18, -70)], 10, f"{key}lh{s}",
                       length=5, w=1.4, ang=1.3, col=FINE))
        o.append(shape([(x - 24, -58), (x + 24, -58), (x + 24, -38), (x - 24, -38)], GOLD, f"{key}an{s}", w=3))
        o.append(dash_row([(x - 20, -48), (x + 20, -48)], f"{key}and{s}", dash=4, gap=3, w=1.5))
        foot = [(x - 22, -40), (x + 22, -40), (x + 22 + s * 10, -16), (x + s * 50, -6), (x + s * 48, 6),
                (x - s * 14, 6), (x - 26, -12)]
        o.append(shape(foot, SKIN, f"{key}ft{s}", w=3.6))
    # wide red dhoti with gold brocade and gold border
    dh = [(-110, -400), (110, -400), (140, -300), (150, -200), (60, -186), (0, -210), (-60, -186), (-150, -200),
          (-140, -300)]
    o.append(shape(dh, RED, key + "dh", w=4.2, parts=3))
    o.append(brocade(dh, key + "dhb"))
    o.append(fill([(-150, -214), (-60, -200), (0, -224), (60, -200), (150, -214), (150, -200), (60, -186),
                   (0, -210), (-60, -186), (-150, -200)], GOLD, key + "dhg", jit=0.4))
    for i in range(5):
        o.append(fine([(-90 + i * 40, -390), (-100 + i * 46, -300), (-110 + i * 52, -214)], w=1.6, key=f"{key}df{i}",
                      op=0.6))
    # massive bare torso, V-shaped over a broad belly
    tor = [(-150, -620), (-90, -660), (90, -660), (150, -620), (164, -560), (140, -480), (112, -420),
           (108, -396), (-108, -396), (-112, -420), (-140, -480), (-164, -560)]
    o.append(shape(tor, SKIN, key + "tor", w=4.4, parts=3))
    o.append(fill([(-88, -656), (88, -656), (60, -620), (-60, -620)], SKIN_SH, key + "nsh", jit=0.5))
    o.append(fill([(60, -600), (132, -600), (124, -540), (70, -546)], SKIN_LT, key + "pec", jit=0.6))
    o.append(fill([(-108, -420), (108, -420), (108, -398), (-108, -398)], SKIN_SH, key + "wsh", jit=0.4))
    # pecs and abs: short ink marks only
    o.append(ink([(-120, -540), (-60, -526), (-14, -544)], w=3, key=key + "pc1", taper=0.4))
    o.append(ink([(14, -544), (60, -526), (120, -540)], w=3, key=key + "pc2", taper=0.4))
    for i in range(3):
        y = -508 + i * 30
        o.append(ink([(-34, y), (-6, y + 4)], w=2.4, key=f"{key}ab{i}l", taper=0.5))
        o.append(ink([(6, y + 4), (34, y)], w=2.4, key=f"{key}ab{i}r", taper=0.5))
    o.append(fine([(0, -520), (0, -430)], w=1.8, key=key + "lin"))
    o.append(dots([(-120, -500), (-60, -500), (-60, -440), (-120, -440)], 8, key + "por", rad=1.0, col=FINE))
    o.append(ticks([(-60, -600), (60, -600), (40, -560), (-40, -560)], 12, key + "chh", length=5, w=1.4, ang=1.2,
                   col=FINE, op=0.7))
    # jewelled collar
    col = [(-96, -662), (-70, -612), (0, -590), (70, -612), (96, -662), (70, -640), (0, -620), (-70, -640)]
    o.append(shape(col, GOLD, key + "col", w=3.4))
    for i in range(9):
        a = math.pi * (0.12 + 0.76 * i / 8)
        o.append(disc(math.cos(a) * 80, -652 + math.sin(a) * 50, 4.4, RED if i % 2 else INK))
    # jewel chains from collar to the pectoral plate
    for sx in (-1, 1):
        o.append(dash_row([(sx * 70, -620), (sx * 50, -560), (sx * 30, -530)], f"{key}chn{sx}", dash=4, gap=4,
                          w=2.2, col=GOLD))
    # gold breastplate disc: the target
    bx, by = BREAST
    o.append(shape(ellipse_pts(bx, by, 44, 42, 16), GOLD, key + "bp", w=4))
    o.append(outline(ellipse_pts(bx, by, 34, 32, 14), 2.2, key + "bpi"))
    o.append(medallion(bx, by, 17, key + "bpm", RED, petals=10))
    for a in range(12):
        aa = a * math.pi / 6
        o.append(disc(bx + math.cos(aa) * 39, by + math.sin(aa) * 37, 2.2, INK))
    o.append(glint(bx - 20, by - 20, 11, key + "bpg"))
    if crack_amt > 0:
        L = 96 * crack_amt
        o.append(fill(ellipse_pts(bx, by, 12, 12, 8), INK, key + "hole", jit=1.5))
        for i, a in enumerate((0.3, 1.5, 2.6, 3.7, 4.9)):
            o.append(crack(bx + math.cos(a) * 8, by + math.sin(a) * 8, a, L * (0.7 + 0.12 * (i % 3)),
                           f"{key}ck{i}", w=4.2, depth=2))
    # wide belt
    belt = [(-124, -424), (124, -424), (128, -392), (-128, -392)]
    o.append(shape(belt, GOLD, key + "bl", w=3.6))
    o.append(medallion(0, -408, 14, key + "blm", RED, petals=8))
    for sx in (-1, 1):
        for i in range(3):
            o.append(scroll(sx * (34 + i * 28), -408, 6, f"{key}bls{sx}{i}", w=1.6, flip=sx))
    # gold pauldrons widen the shoulders
    for sx in (-1, 1):
        p = [(sx * 90, -664), (sx * 150, -656), (sx * 186, -620), (sx * 182, -586), (sx * 150, -596),
             (sx * 110, -620)]
        o.append(shape(p, GOLD, f"{key}pd{sx}", w=3.8))
        for i in range(3):
            o.append(ink([(sx * (110 + i * 22), -640 + i * 6), (sx * (124 + i * 22), -612 + i * 8)], w=2.2,
                         key=f"{key}pdl{sx}{i}", taper=0.4))
        o.append(glint(sx * 140, -638, 7, f"{key}pdg{sx}"))
    return "".join(o)


def sword(key="sw"):
    """Curved moon-blade, hilt at origin, blade toward -y."""
    o = []
    bl = [(-8, -10), (-20, -120), (-12, -240), (14, -330), (20, -300), (14, -220), (12, -110), (8, -10)]
    o.append(shape(bl, CREAM, key + "bl", w=3.4))
    o.append(fine([(-4, -20), (-10, -130), (0, -240), (14, -310)], w=1.4, key=key + "fu", op=0.6))
    o.append(shape([(-30, -14), (30, -14), (28, 0), (-28, 0)], GOLD, key + "gd", w=3))
    o.append(shape([(-8, 0), (8, 0), (8, 50), (-8, 50)], RED, key + "hl", w=3))
    o.append(shape(ellipse_pts(0, 56, 9, 9, 8), GOLD, key + "pm", w=2.6))
    o.append(glint(-10, -200, 12, key + "g"))
    return "".join(o)


def chariot(key="ch"):
    """Ravana's chariot front: a gold-trimmed red car on a big spoked wheel; origin at ground centre."""
    o = []
    # wheel
    o.append(shape(ellipse_pts(150, -150, 150, 150, 20), GOLD, key + "wh", w=4.4))
    o.append(shape(ellipse_pts(150, -150, 118, 118, 18), RED, key + "wr", w=3))
    for i in range(12):
        a = i * math.pi / 6
        o.append(ink([(150 + math.cos(a) * 18, -150 + math.sin(a) * 18),
                      (150 + math.cos(a) * 116, -150 + math.sin(a) * 116)], w=5, key=f"{key}sp{i}", taper=0.1,
                     col=GOLD))
        o.append(ink([(150 + math.cos(a) * 18, -150 + math.sin(a) * 18),
                      (150 + math.cos(a) * 116, -150 + math.sin(a) * 116)], w=1.6, key=f"{key}spi{i}",
                     taper=0.2))
    o.append(medallion(150, -150, 24, key + "hb", GOLD))
    # car body
    car = [(-260, -330), (300, -330), (330, -200), (-230, -200)]
    o.append(shape(car, RED, key + "car", w=4.4))
    o.append(brocade(car, key + "cb"))
    o.append(shape([(-268, -350), (312, -350), (306, -326), (-262, -326)], GOLD, key + "rail", w=3.6))
    return "".join(o)

