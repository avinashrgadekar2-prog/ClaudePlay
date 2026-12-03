"""Lakshmana (supporting lead) and the vanara soldiers (extras).

Lakshmana: shorter and stockier than Rama, short curly hair with a gold headband, a big round shield
and a sword on his back, cream dhoti. Silhouette: round shield disc + square shoulders.
Vanara: hunched, round fur ruff, long S tail, wooden club. Single drawings with a breathing bob.
"""
import math

from kit import (INK, FINE, ink, fine, fill, shape, outline, ticks, dots, dash_row, ellipse_pts, disc,
                 eye, teeth, g, scroll, medallion)
from palette import COBALT, SKIN, SKIN_SH, SKIN_LT, CREAM, GOLD, RED, WHITE, WOOD
import rama

# ================================================================ Lakshmana
NECK = (0, -600)
SH_F = (68, -574)
SH_B = (-68, -574)
UA, FA = 128, 120


def l_head(expr="neutral", key="lh"):
    o = []
    neck = [(-22, -40), (-24, 4), (24, 4), (22, -40)]
    o.append(shape(neck, SKIN, key + "nk", w=3.4))
    o.append(fill([(-22, -36), (22, -36), (22, -18), (0, -10), (-22, -20)], SKIN_SH, key + "nsh", jit=0.5))
    # round, broad face
    face = [(-48, -128), (-54, -96), (-50, -62), (-34, -36), (-10, -24), (12, -24), (36, -36), (50, -62),
            (54, -96), (46, -128), (0, -150)]
    o.append(shape(face, SKIN, key + "fc", w=4, parts=3))
    # short cropped curly hair and a gold headband
    hr = [(-56, -110), (-58, -140), (-40, -168), (0, -178), (40, -168), (58, -140), (56, -110), (40, -128),
          (0, -136), (-40, -128)]
    o.append(shape(hr, INK, key + "hl", w=2.8))
    for i in range(7):
        x = -44 + i * 15
        o.append(fine([(x - 4, -150 - abs(x) * 0.1), (x + 2, -160 - abs(x) * 0.1), (x + 6, -152)], w=1.4,
                      key=f"{key}cu{i}", op=0.6))
    hb = [(-56, -124), (0, -138), (56, -124), (56, -112), (0, -124), (-56, -112)]
    o.append(shape(hb, GOLD, key + "hb", w=2.8))
    o.append(shape(ellipse_pts(0, -128, 7, 7, 8), RED, key + "hbj", w=2.2))
    o.append(fill([(32, -86), (46, -90), (46, -74), (34, -72)], SKIN_LT, key + "lt", jit=0.4))
    o.append(fill([(-46, -86), (-34, -88), (-36, -74), (-48, -74)], SKIN_LT, key + "lt2", jit=0.4))
    for sx in (-1, 1):
        o.append(shape([(sx * 52, -96), (sx * 64, -98), (sx * 64, -76), (sx * 52, -70)], SKIN, f"{key}er{sx}", w=3))
        o.append(shape(ellipse_pts(sx * 62, -58, 6, 8, 8), GOLD, f"{key}ea{sx}", w=2.4))
    o.append(fill([(-2, -118), (2, -118), (3, -104), (0, -100), (-3, -104)], RED, key + "tl", jit=0.2))
    ey = -94
    if expr == "joy":
        o.append(ink([(-34, ey + 2), (-21, ey - 9), (-8, ey + 2)], w=3.6, key=key + "jl"))
        o.append(ink([(8, ey + 2), (21, ey - 9), (34, ey + 2)], w=3.6, key=key + "jr"))
        m = [(-24, -56), (0, -52), (24, -56), (16, -36), (0, -30), (-16, -36)]
        o.append(shape(m, RED, key + "mo", w=3))
        o.append(teeth(-18, 18, -55, 6, 6, key + "tt"))
        by = -6
    elif expr == "shock":
        for sx in (-1, 1):
            o.append(shape(ellipse_pts(sx * 21, ey - 2, 11, 12, 10), WHITE, f"{key}sw{sx}", w=3))
            o.append(disc(sx * 21, ey - 1, 3, INK))
        o.append(shape(ellipse_pts(0, -44, 9, 12, 10), INK, key + "mo", w=2.6))
        by = -9
    else:
        o.append(eye(-21, ey, 12, key + "el", open_=0.85, look=(0.3, 0), white=WHITE))
        o.append(eye(21, ey, 12, key + "er", open_=0.85, look=(0.3, 0), white=WHITE))
        o.append(ink([(-14, -50), (0, -47), (14, -50)], w=2.8, key=key + "mo"))
        by = 0
    o.append(ink([(-36, ey - 14 + by), (-22, ey - 22 + by), (-8, ey - 16 + by)], w=4.6, key=key + "bl"))
    o.append(ink([(8, ey - 16 + by), (22, ey - 22 + by), (36, ey - 14 + by)], w=4.6, key=key + "br"))
    # short snub nose
    o.append(ink([(-2, -92), (-6, -72), (2, -66), (10, -70)], w=3, key=key + "ns"))
    o.append(dots([(-38, -70), (-24, -60), (-30, -52), (-42, -60)], 4, key + "po", rad=1.0, col=FINE))
    return "".join(o)


def l_quiver(key="lq"):
    """Back layer, body coords: a big round shield on his back and a sword hilt over the shoulder."""
    o = []
    o.append(shape([(56, -700), (70, -708), (-30, -440), (-44, -446)], CREAM, key + "sw", w=3))
    o.append(shape([(46, -712), (84, -694), (80, -684), (42, -702)], GOLD, key + "gd", w=2.6))
    o.append(shape([(60, -708), (70, -712), (80, -760), (68, -764)], RED, key + "hl", w=2.6))
    sx, sy = -40, -560
    o.append(shape(ellipse_pts(sx, sy, 96, 96, 18), RED, key + "sh", w=4))
    o.append(outline(ellipse_pts(sx, sy, 78, 78, 16), 2.6, key + "shi"))
    o.append(medallion(sx, sy, 30, key + "shm", GOLD, petals=8))
    for a in range(8):
        aa = a * math.pi / 4
        o.append(disc(sx + math.cos(aa) * 87, sy + math.sin(aa) * 87, 4, GOLD))
        o.append(scroll(sx + math.cos(aa + 0.4) * 56, sy + math.sin(aa + 0.4) * 56, 6, f"{key}sc{a}", col=GOLD, w=1.6))
    return "".join(o)


def l_body(key="lb"):
    o = []
    for s, x in ((-1, -30), (1, 30)):
        leg = [(x - 22, -230), (x + 22, -230), (x + 18, -110), (x + 14, -32), (x - 12, -32), (x - 18, -110)]
        o.append(shape(leg, SKIN, f"{key}lg{s}", w=3.6))
        o.append(fill([(x - 20, -226), (x + 20, -226), (x + 18, -196), (x - 18, -196)], SKIN_SH, f"{key}ls{s}", jit=0.4))
        o.append(shape([(x - 14, -46), (x + 14, -46), (x + 14, -32), (x - 14, -32)], GOLD, f"{key}an{s}", w=2.6))
        foot = [(x - 13, -36), (x + 13, -36), (x + 13 + s * 6, -18), (x + s * 34, -8), (x + s * 34, 4),
                (x - s * 4, 6), (x - 14, -14)]
        o.append(shape(foot, SKIN, f"{key}ft{s}", w=3.2))
    # cream dhoti with red border, sits wider and shorter than Rama's
    dh = [(-56, -410), (56, -410), (72, -320), (80, -224), (40, -214), (0, -236), (-40, -214), (-80, -224),
          (-72, -320)]
    o.append(shape(dh, CREAM, key + "dh", w=4, parts=3))
    o.append(fill([(-80, -236), (-40, -226), (0, -248), (40, -226), (80, -236), (80, -224), (40, -214), (0, -236),
                   (-40, -214), (-80, -224)], RED, key + "db", jit=0.4))
    # knit-like dash rows of the woven border pattern
    o.append(dash_row([(-70, -300), (0, -312), (70, -300)], key + "dr1", dash=5, gap=7, w=1.6, col=RED))
    o.append(dash_row([(-66, -350), (0, -360), (66, -350)], key + "dr2", dash=5, gap=7, w=1.6, col=RED))
    for i in range(3):
        o.append(fine([(-30 + i * 20, -400), (-36 + i * 24, -300), (-40 + i * 28, -230)], w=1.5, key=f"{key}df{i}",
                      op=0.6))
    # stocky torso
    tor = [(-80, -580), (-44, -604), (44, -604), (80, -580), (78, -500), (62, -440), (56, -404), (-56, -404),
           (-62, -440), (-78, -500)]
    o.append(shape(tor, SKIN, key + "tor", w=4, parts=3))
    o.append(fill([(-44, -602), (44, -602), (34, -574), (-34, -574)], SKIN_SH, key + "ns", jit=0.4))
    o.append(fill([(16, -556), (60, -560), (54, -522), (20, -526)], SKIN_LT, key + "pec", jit=0.5))
    o.append(ink([(-48, -524), (-18, -514), (-4, -526)], w=2.6, key=key + "pc1", taper=0.4))
    o.append(ink([(4, -526), (20, -514), (48, -524)], w=2.6, key=key + "pc2", taper=0.4))
    o.append(dots([(-40, -500), (40, -500), (40, -450), (-40, -450)], 6, key + "pore", rad=1, col=FINE, op=0.5))
    # quiver strap across the chest
    o.append(shape([(58, -600), (74, -588), (-46, -420), (-62, -432)], RED, key + "st", w=3))
    o.append(dash_row([(66, -594), (-54, -426)], key + "std", dash=4, gap=8, w=1.4, col=GOLD))
    # red waist sash
    o.append(shape([(-60, -420), (60, -420), (62, -398), (-62, -398)], RED, key + "bl", w=3.2))
    o.append(shape([(20, -404), (40, -404), (50, -340), (30, -344)], RED, key + "bt", w=2.6))
    # bead necklace
    for i in range(9):
        a = math.pi * (0.15 + 0.7 * i / 8)
        o.append(disc(math.cos(a) * 40, -600 + math.sin(a) * 30, 4, GOLD))
    return "".join(o)


def l_upper(side="f", key="lua"):
    k = key + side
    arm = [(-19, -6), (19, -6), (17, 70), (14, UA + 6), (-14, UA + 6), (-17, 70)]
    o = [shape(arm, SKIN, k, w=3.6)]
    o.append(fill([(-15, 26), (-7, 26), (-9, 104), (-13, 104)], SKIN_LT, k + "lt", jit=0.4))
    o.append(shape([(-19, 22), (19, 22), (18, 34), (-18, 34)], GOLD, k + "kb", w=2.8))
    return "".join(o)


def l_fore(side="f", hnd="open", key="lfa"):
    k = key + side
    arm = [(-15, -4), (15, -4), (13, FA - 10), (-12, FA - 10)]
    o = [shape(arm, SKIN, k, w=3.4)]
    o.append(fill([(-13, 8), (13, 8), (12, 24), (-12, 26)], SKIN_SH, k + "sh", jit=0.4))
    o.append(shape([(-13, FA - 28), (13, FA - 28), (13, FA - 16), (-13, FA - 16)], GOLD, k + "cf", w=2.8))
    o.append(g(_hand(hnd, k + "h"), 0, FA - 14))
    return "".join(o)


def _hand(kind, key):
    if kind == "fist":
        palm = [(-15, 0), (15, 0), (18, 18), (13, 32), (-11, 32), (-17, 16)]
        o = [shape(palm, SKIN, key + "p", w=3.2)]
        for i in range(3):
            o.append(fine([(-10 + i * 8, 28), (-8 + i * 8, 33)], w=1.6, key=f"{key}k{i}"))
        return "".join(o)
    from kit import fingers
    palm = [(-15, 0), (15, 0), (17, 22), (-15, 22)]
    return (shape(palm, SKIN, key + "p", w=3.2)
            + fingers((0, 20), math.pi / 2, [20, 24, 22, 17], 0.12, key + "fg", SKIN, width=8)
            + shape([(13, 4), (26, 14), (22, 22), (11, 16)], SKIN, key + "th", w=2.6))


# ================================================================ Vanara (extras)
def vanara(pose="idle", key="va", flip=1):
    """One drawing per pose, origin at the feet. pose: idle (club on shoulder) or cheer (club up)."""
    o = []
    # long S tail behind
    tail = [(-50, -150), (-120, -200), (-150, -290), (-120, -360), (-80, -380), (-60, -350)]
    o.append(ink(tail, w=16, key=key + "tl", taper=0.12, tip=0.3, col=INK))
    o.append(ink(tail, w=10, key=key + "tl2", taper=0.12, tip=0.3, col=GOLD, wob=0.3))
    o.append(dash_row(tail, key + "tld", dash=4, gap=10, w=1.4, ang=0.9))
    # legs (bent, hunched)
    for s, x in ((-1, -34), (1, 34)):
        lg = [(x - 22, -170), (x + 22, -170), (x + s * 26 + 8, -90), (x + s * 14 + 10, -14), (x + s * 14 - 14, -14),
              (x + s * 10 - 18, -90)]
        o.append(shape(lg, GOLD, f"{key}lg{s}", w=3.4))
        o.append(dash_row([(x - 14, -150), (x + s * 18, -100)], f"{key}lgf{s}", dash=5, gap=6, w=1.5))
        o.append(shape([(x + s * 14 - 18, -18), (x + s * 14 + 14, -18), (x + s * 34, -4), (x + s * 30, 6),
                        (x + s * 14 - 20, 4)], SKIN, f"{key}ft{s}", w=3))
    # body: barrel with a cream belly and loincloth
    bd = [(-70, -330), (-40, -360), (40, -360), (70, -330), (74, -240), (56, -170), (-56, -170), (-74, -240)]
    o.append(shape(bd, GOLD, key + "bd", w=4))
    belly = [(-40, -300), (40, -300), (46, -220), (0, -196), (-46, -220)]
    o.append(shape(belly, CREAM, key + "bl", w=2.6))
    o.append(dash_row([(-60, -320), (-66, -250), (-56, -190)], key + "bf1", dash=6, gap=6, w=1.6))
    o.append(dash_row([(60, -320), (66, -250), (56, -190)], key + "bf2", dash=6, gap=6, w=1.6))
    o.append(shape([(-58, -196), (58, -196), (44, -150), (0, -136), (-44, -150)], RED, key + "lc", w=3))
    # arms
    if pose == "cheer":
        o.append(shape([(50, -340), (80, -350), (120, -440), (96, -452)], GOLD, key + "ar1", w=3.2))
        o.append(shape(ellipse_pts(112, -456, 16, 14, 8), SKIN, key + "hd1", w=3))
        club = [(96, -470), (110, -480), (150, -640), (164, -660), (176, -630), (128, -470)]
    else:
        o.append(shape([(50, -340), (78, -344), (94, -270), (70, -260)], GOLD, key + "ar1", w=3.2))
        o.append(shape(ellipse_pts(84, -256, 16, 14, 8), SKIN, key + "hd1", w=3))
        club = [(70, -270), (86, -276), (40, -440), (34, -470), (16, -456), (54, -268)]
    o.append(shape(club, mix_wood(), key + "cl", w=3.4))
    o.append(ticks(club, 7, key + "clg", length=8, w=1.5, col=INK, spread=0.2,
                   ang=math.atan2(club[2][1] - club[0][1], club[2][0] - club[0][0])))
    o.append(shape([(-50, -340), (-78, -344), (-100, -270) if pose == "idle" else (-120, -440),
                    (-74, -262) if pose == "idle" else (-96, -452)], GOLD, key + "ar2", w=3.2))
    o.append(shape(ellipse_pts(-90, -258, 15, 13, 8) if pose == "idle" else ellipse_pts(-110, -456, 15, 13, 8),
                   SKIN, key + "hd2", w=3))
    # head: fur ruff, salmon face, muzzle, big ears
    hy = -400
    for sx in (-1, 1):
        o.append(shape(ellipse_pts(sx * 62, hy, 18, 22, 10), SKIN, f"{key}ea{sx}", w=3))
        o.append(fill(ellipse_pts(sx * 62, hy, 9, 12, 8), SKIN_SH, f"{key}eai{sx}", jit=0.3))
    ruff = ellipse_pts(0, hy, 66, 62, 18)
    o.append(shape(ruff, GOLD, key + "rf", w=3.6))
    for i in range(16):
        a = i * 2 * math.pi / 16
        o.append(ink([(math.cos(a) * 52, hy + math.sin(a) * 48), (math.cos(a) * 66, hy + math.sin(a) * 62)],
                     w=1.8, key=f"{key}rfd{i}", taper=0.5))
    face = [(-40, hy - 30), (0, hy - 44), (40, hy - 30), (44, hy + 6), (30, hy + 40), (0, hy + 48), (-30, hy + 40),
            (-44, hy + 6)]
    o.append(shape(face, SKIN, key + "fc", w=3.4))
    o.append(fill([(-40, hy - 30), (0, hy - 44), (40, hy - 30), (30, hy - 22), (0, hy - 30), (-30, hy - 22)],
                  SKIN_SH, key + "fsh", jit=0.3))
    muz = ellipse_pts(0, hy + 22, 26, 20, 12)
    o.append(shape(muz, SKIN_LT, key + "mz", w=3))
    o.append(disc(-6, hy + 12, 2.4, INK) + disc(6, hy + 12, 2.4, INK))
    if pose == "cheer":
        o.append(ink([(-26, hy - 10), (-15, hy - 18), (-4, hy - 10)], w=3.2, key=key + "ej1"))
        o.append(ink([(4, hy - 10), (15, hy - 18), (26, hy - 10)], w=3.2, key=key + "ej2"))
        o.append(shape([(-16, hy + 24), (16, hy + 24), (10, hy + 38), (-10, hy + 38)], RED, key + "mo", w=2.6))
        o.append(teeth(-12, 12, hy + 24, 5, 4, key + "tt"))
    else:
        o.append(eye(-15, hy - 10, 10, key + "e1", open_=0.9, white=WHITE))
        o.append(eye(15, hy - 10, 10, key + "e2", open_=0.9, white=WHITE))
        o.append(ink([(-14, hy + 30), (0, hy + 33), (14, hy + 30)], w=2.6, key=key + "mo"))
    o.append(ink([(-26, hy - 26), (-14, hy - 30), (-4, hy - 24)], w=3.4, key=key + "b1"))
    o.append(ink([(4, hy - 24), (14, hy - 30), (26, hy - 26)], w=3.4, key=key + "b2"))
    o.append(dots([(-36, hy), (-24, hy + 30), (-30, hy + 34), (-40, hy + 10)], 3, key + "po", rad=1.0, col=FINE))
    body = "".join(o)
    return g(body, 0, 0, 0, 1, sx=flip) if flip != 1 else body


def mix_wood():
    return WOOD
