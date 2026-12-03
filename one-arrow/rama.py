"""Rama: tall, slim, long-legged, blue-skinned; topknot bun and long streaming hair; a great bow
taller than he is and a quiver fan. Silhouette across a room: bun + bow arc + arrow fan.

Rig parts (each in its own local frame, pivot at the origin):
  body        root, origin between the feet; neck socket at NECK, shoulders at SH_F / SH_B
  head(expr)  pivot at the base of the neck; expr in neutral / blink / focus / joy
  upper(side) pivot at shoulder, hangs along +y, length UA
  fore(side, hand)  pivot at elbow, along +y, length FA, hand drawn at the end
  bow, arrow  props
"""
import math

from kit import (INK, FINE, ink, fine, fill, shape, outline, ticks, dots, dash_row, ellipse_pts, disc,
                 eye, teeth, g, scroll, medallion)
from palette import COBALT, CREAM, GOLD, RED, WHITE, SKIN as SAFFRON, RAMA as SKIN, RAMA_SH as SKIN_SH, RAMA_LT as SKIN_LT

NECK = (0, -690)
SH_F = (62, -662)    # front (screen-right) shoulder
SH_B = (-62, -662)
UA, FA = 150, 138


def glint(x, y, s, key="gl"):
    pts = [(x, y - s), (x + s * 0.18, y - s * 0.18), (x + s, y), (x + s * 0.18, y + s * 0.18),
           (x, y + s), (x - s * 0.18, y + s * 0.18), (x - s, y), (x - s * 0.18, y - s * 0.18)]
    return fill(pts, WHITE, key, jit=0) + disc(x, y, s * 0.22, "#ffffff")


# ------------------------------------------------------------------ head
def bun(key="rk"):
    """Topknot bun with gold bands (head coords)."""
    o = []
    b = [(-30, -136), (-36, -164), (-26, -196), (0, -210), (26, -196), (36, -164), (30, -136)]
    o.append(shape(b, INK, key, w=3.2))
    for i in range(3):
        o.append(fine([(-26 + i * 3, -150 - i * 18), (0, -158 - i * 18), (26 - i * 3, -150 - i * 18)], w=1.5,
                      key=f"{key}w{i}", op=0.6))
    for i, y in enumerate((-146, -176)):
        band = [(-32, y), (32, y), (30, y + 10), (-30, y + 10)]
        o.append(shape(band, GOLD, f"{key}b{i}", w=2.6))
        o.append(dots([(-26, y + 2), (26, y + 2), (26, y + 8), (-26, y + 8)], 4, f"{key}bd{i}", rad=1.5, col=RED))
    o.append(glint(14, -176, 6, key + "g"))
    # hairline cap over the forehead
    o.append(shape([(-44, -118), (-40, -140), (0, -150), (40, -140), (44, -116), (26, -128), (0, -132),
                    (-26, -126)], INK, key + "cap", w=2.6))
    return "".join(o)


def hair(key="rhh", stream=0.0):
    """Back layer: long wavy hair streaming behind the head (pivot = neck base). stream: wind amount."""
    o = []
    st = stream * 30
    hr = [(-46, -140), (-62, -110), (-74, -60), (-92 - st, -10), (-100 - st * 1.4, 40), (-84 - st, 84),
          (-60 - st * 0.6, 70), (-40, 40), (-28, -10), (30, -20), (46, -80), (46, -136)]
    o.append(shape(hr, INK, key, w=3))
    for i in range(4):
        o.append(fine([(-58 + i * 6, -110 + i * 4), (-64 + i * 5, -40), (-60 + i * 7, 40)], w=1.6,
                      key=f"{key}s{i}", op=0.55))
    return "".join(o)


def head(expr="neutral", key="rh"):
    o = []
    # neck
    neck = [(-17, -44), (-19, 4), (19, 4), (17, -44)]
    o.append(shape(neck, SKIN, key + "neck", w=3.4))
    o.append(fill([(-17, -40), (17, -40), (18, -22), (0, -14), (-18, -24)], SKIN_SH, key + "nsh", jit=0.6))
    # face: long, pointed chin, turned slightly to screen-right
    face = [(-36, -134), (-44, -104), (-42, -72), (-30, -46), (-8, -28), (10, -26), (30, -44), (42, -74),
            (46, -104), (40, -134), (0, -142)]
    o.append(shape(face, SKIN, key + "face", w=4, parts=3))
    # light on cheekbone and brow, shade under the crown band
    o.append(fill([(26, -86), (38, -92), (40, -80), (30, -74)], SKIN_LT, key + "lt1", jit=0.5))
    o.append(fill([(-8, -36), (8, -34), (2, -30)], SKIN_LT, key + "lt2", jit=0.3))
    o.append(fill([(-36, -128), (40, -128), (38, -120), (0, -116), (-34, -120)], SKIN_SH, key + "csh", jit=0.4))
    # ear + kundala earring
    o.append(shape([(-44, -98), (-54, -100), (-56, -82), (-46, -72)], SKIN, key + "ear", w=3))
    o.append(shape(ellipse_pts(-52, -56, 9, 11, 10), GOLD, key + "kun", w=3))
    o.append(disc(-52, -56, 3.2, RED))
    # tilak
    o.append(ink([(-9, -124), (-6, -106), (1, -98), (8, -106), (11, -124)], w=3.4, key=key + "tlu", col=CREAM,
                 taper=0.3))
    o.append(fill([(-1, -120), (3, -120), (3, -104), (1, -100), (-1, -104)], RED, key + "tl", jit=0.2))
    # features by expression
    ey = -92
    if expr == "blink":
        o.append(eye(-14, ey, 12, key + "el", open_=0))
        o.append(eye(22, ey, 10, key + "er", open_=0))
        brows, mouth = "calm", "soft"
    elif expr == "focus":
        o.append(eye(-14, ey, 12, key + "el", open_=0.5, look=(0.8, 0), white=WHITE, slant=0.1))
        o.append(eye(22, ey, 10, key + "er", open_=0.5, look=(0.8, 0), white=WHITE, slant=0.1))
        brows, mouth = "down", "firm"
    elif expr == "joy":
        o.append(ink([(-26, ey + 2), (-14, ey - 8), (-2, ey + 2)], w=3.4, key=key + "jl"))
        o.append(ink([(13, ey + 2), (22, ey - 7), (32, ey + 2)], w=3.0, key=key + "jr"))
        brows, mouth = "up", "open"
    else:
        o.append(eye(-14, ey, 12, key + "el", open_=0.9, look=(0.5, 0), white=WHITE))
        o.append(eye(22, ey, 10, key + "er", open_=0.9, look=(0.5, 0), white=WHITE))
        brows, mouth = "calm", "soft"
    by = {"calm": 0, "down": 5, "up": -6}[brows]
    tilt = {"calm": 0, "down": 6, "up": -3}[brows]
    o.append(ink([(-30, ey - 15 + by - tilt * 0.2), (-18, ey - 21 + by), (-5, ey - 16 + by + tilt)], w=3.6,
                 key=key + "bl"))
    o.append(ink([(10, ey - 15 + by + tilt), (22, ey - 21 + by), (34, ey - 15 + by - tilt * 0.3)], w=3.2,
                 key=key + "br"))
    # nose: long, elegant
    o.append(ink([(4, -96), (9, -78), (14, -66), (8, -62)], w=3.0, key=key + "nose", taper=0.3))
    o.append(fine([(0, -64), (4, -62)], w=1.6, key=key + "nos"))
    # mouth
    if mouth == "open":
        m = [(-10, -50), (0, -48), (20, -50), (16, -38), (4, -34), (-6, -40)]
        o.append(shape(m, RED, key + "mo", w=2.8))
        o.append(teeth(-6, 16, -49, 5, 5, key + "tt"))
    elif mouth == "firm":
        o.append(ink([(-8, -48), (6, -49), (18, -48)], w=3.0, key=key + "mo"))
    else:
        o.append(ink([(-8, -49), (4, -47), (17, -51)], w=2.8, key=key + "mo"))
        o.append(fine([(-2, -42), (8, -42)], w=1.5, key=key + "lip"))
    # pores
    o.append(dots([(-30, -70), (-14, -60), (-20, -54), (-34, -64)], 4, key + "po", rad=1.0, col=FINE, op=0.6))
    o.append(bun(key + "bn"))
    return "".join(o)


# ------------------------------------------------------------------ arms
def upper(side="f", key="rua"):
    k = key + side
    arm = [(-21, -6), (21, -6), (20, 70), (14, UA + 6), (-14, UA + 6), (-19, 70)]
    o = [shape(arm, SKIN, k, w=3.6)]
    o.append(fill([(-14, 30), (-6, 30), (-8, 120), (-12, 120)], SKIN_LT, k + "lt", jit=0.4))
    # armlet (keyura)
    band = [(-21, 24), (21, 24), (20, 40), (-20, 40)]
    o.append(shape(band, GOLD, k + "kb", w=3))
    o.append(fill([(-6, 24), (6, 24), (0, 10)], GOLD, k + "kp", jit=0.2) + outline([(-6, 24), (6, 24), (0, 10)], 2.4, k + "kpo"))
    o.append(disc(0, 32, 3, RED))
    return "".join(o)


def hand(kind, key, flip=1):
    """Hands drawn at the end of the forearm (wrist at origin, fingers toward +y)."""
    o = []
    if kind == "fist":
        palm = [(-14, 0), (14, 0), (17, 18), (12, 32), (-10, 32), (-16, 16)]
        o.append(shape(palm, SKIN, key + "p", w=3.2))
        for i in range(3):
            o.append(fine([(-10 + i * 8, 28), (-8 + i * 8, 33)], w=1.6, key=f"{key}k{i}"))
        o.append(shape([(flip * -14, 10), (flip * -20, 20), (flip * -12, 26), (flip * -4, 18)], SKIN, key + "th", w=2.8))
    elif kind == "pinch":   # drawing the string: two fingers hooked
        palm = [(-13, 0), (13, 0), (15, 20), (6, 30), (-10, 26)]
        o.append(shape(palm, SKIN, key + "p", w=3.2))
        o.append(shape([(4, 24), (16, 30), (18, 40), (8, 38)], SKIN, key + "f1", w=2.6))
        o.append(shape([(-8, 24), (2, 32), (2, 42), (-8, 38)], SKIN, key + "f2", w=2.6))
    else:                   # open, relaxed
        palm = [(-14, 0), (14, 0), (16, 22), (-14, 22)]
        o.append(shape(palm, SKIN, key + "p", w=3.2))
        from kit import fingers
        o.append(fingers((0, 20), math.pi / 2, [20, 24, 22, 17], 0.07, key + "fg", SKIN, width=7.5))
        o.append(shape([(flip * 12, 4), (flip * 24, 16), (flip * 20, 24), (flip * 10, 16)], SKIN, key + "th", w=2.6))
    return "".join(o)


def fore(side="f", hnd="open", key="rfa"):
    k = key + side
    arm = [(-16, -4), (16, -4), (12, FA - 10), (-11, FA - 10)]
    o = [shape(arm, SKIN, k, w=3.4)]
    o.append(fill([(-11, 10), (11, 10), (10, 26), (-10, 28)], SKIN_SH, k + "sh", jit=0.4))
    cuff = [(-12, FA - 30), (12, FA - 30), (12, FA - 16), (-12, FA - 16)]
    o.append(shape(cuff, GOLD, k + "cf", w=2.8))
    o.append(dash_row([(-10, FA - 23), (10, FA - 23)], k + "cd", dash=4, gap=3, w=1.6))
    o.append(g(hand(hnd, k + "h", 1 if side == "f" else -1), 0, FA - 14))
    return "".join(o)


# ------------------------------------------------------------------ body (root)
def sash(key="rs", flutter=0.0):
    """Back layer: end of the yellow waist sash streaming behind (body coords) + the quiver fan."""
    f = flutter
    pts = [(-40, -482), (-90 - 8 * f, -470), (-140 - 20 * f, -430 - 10 * f), (-180 - 34 * f, -420 - 4 * f),
           (-196 - 40 * f, -396), (-170 - 30 * f, -392 + 4 * f), (-130 - 16 * f, -404), (-84, -440), (-40, -458)]
    o = [quiver(key + "q")]
    o.append(shape(pts, GOLD, key, w=3.4))
    o.append(fine([(-50, -470), (-120 - 14 * f, -430), (-176 - 34 * f, -408)], w=1.4, key=key + "d", op=0.6))
    return "".join(o)


def quiver(key="rq"):
    """Quiver slung behind the right shoulder, gold-fletched arrow fan above it (body coords)."""
    o = []
    for i in range(5):
        a = math.radians(-120 + i * 9)
        x0, y0 = -70, -700
        x1, y1 = x0 + math.cos(a) * 70, y0 + math.sin(a) * 70
        o.append(ink([(x0 + 20, y0 + 60), (x1, y1)], w=3, key=f"{key}sh{i}", col=CREAM, taper=0.05, tip=0.8))
        fl = [(x1, y1), (x1 + math.cos(a) * 34 - 9, y1 + math.sin(a) * 34), (x1 + math.cos(a) * 38 + 7,
                                                                              y1 + math.sin(a) * 38 + 3)]
        o.append(shape(fl, GOLD, f"{key}fl{i}", w=2.2))
    q = [(-100, -690), (-50, -720), (-20, -690), (60, -480), (20, -462)]
    o.append(shape(q, GOLD, key + "q", w=3.6))
    o.append(shape([(-100, -690), (-50, -720), (-40, -704), (-90, -676)], RED, key + "qr", w=3))
    for i in range(3):
        t = 0.3 + i * 0.22
        ax, ay = -100 + 120 * t, -690 + 228 * t
        bx, by = -20 + 80 * t, -690 + 210 * t
        o.append(ink([(ax, ay), (bx, by)], w=3, key=f"{key}b{i}", col=RED))
        o.append(scroll((ax + bx) / 2 + 4, (ay + by) / 2 + 10, 5, f"{key}s{i}", w=1.4, col=RED))
    return "".join(o)


def body(key="rb"):
    o = []
    # legs
    for s, x in ((-1, -30), (1, 28)):
        leg = [(x - 20 * 1, -260), (x + 20, -260), (x + 15, -110), (x + 12, -30), (x - 10, -30), (x - 16, -110)]
        o.append(shape(leg, SKIN, f"{key}leg{s}", w=3.6))
        o.append(fill([(x - 18, -258), (x + 18, -258), (x + 16, -222), (x - 16, -220)], SKIN_SH, f"{key}lsh{s}", jit=0.5))
        o.append(fill([(x + 4, -170), (x + 12, -166), (x + 10, -140), (x + 4, -146)], SKIN_LT, f"{key}kn{s}", jit=0.4))
        foot = [(x - 12, -36), (x + 12, -36), (x + 12 + s * 6, -18), (x + s * 34, -8), (x + s * 34, 4),
                (x - s * 4, 6), (x - 14 * 1, -14)]
        o.append(shape(foot, SKIN, f"{key}ft{s}", w=3.2))
        for t in range(3):
            o.append(fine([(x + s * (18 + t * 6), 0), (x + s * (19 + t * 6), 5)], w=1.4, key=f"{key}toe{s}{t}"))
        o.append(shape([(x - 13, -46), (x + 13, -46), (x + 13, -34), (x - 13, -34)], GOLD, f"{key}an{s}", w=2.6))
        o.append(dots([(x - 10, -44), (x + 10, -44), (x + 10, -36), (x - 10, -36)], 4, f"{key}and{s}", rad=1.5))
    # dhoti: cobalt, gathered, knee-length, cream border
    dh = [(-48, -478), (48, -478), (58, -380), (70, -250), (40, -238), (6, -262), (-30, -240), (-70, -250),
          (-58, -380)]
    o.append(shape(dh, SAFFRON, key + "dh", w=4, parts=3))
    o.append(fill([(-70, -262), (-30, -252), (6, -274), (40, -250), (70, -262), (70, -250), (40, -238),
                   (6, -262), (-30, -240), (-70, -250)], GOLD, key + "dhb", jit=0.4))
    o.append(dash_row([(-66, -256), (-30, -246), (6, -268), (40, -244), (66, -256)], key + "dhbd", dash=4, gap=6,
                      w=1.4, col=RED))
    # front pleats: cream fall with folds
    pleat = [(-6, -470), (10, -470), (20, -330), (14, -266), (-4, -262), (-14, -330)]
    o.append(shape(pleat, GOLD, key + "pl", w=3))
    for i in range(3):
        o.append(fine([(-2 + i * 5, -450), (-6 + i * 7, -360), (-4 + i * 8, -280)], w=1.6, key=f"{key}pf{i}"))
    for i in range(4):
        o.append(fine([(-50 + i * 10, -440), (-60 + i * 9, -330)], w=1.5, key=f"{key}df{i}", op=0.5))
        o.append(fine([(24 + i * 9, -440), (34 + i * 9, -320)], w=1.5, key=f"{key}dg{i}", op=0.5))
    # torso, bare, V shape
    tor = [(-76, -664), (-40, -690), (40, -690), (76, -664), (66, -600), (48, -520), (44, -474), (-44, -474),
           (-48, -520), (-66, -600)]
    o.append(shape(tor, SKIN, key + "tor", w=4, parts=3))
    o.append(fill([(-40, -688), (40, -688), (30, -660), (-30, -660)], SKIN_SH, key + "nsh", jit=0.5))
    o.append(fill([(12, -640), (54, -644), (46, -604), (16, -610)], SKIN_LT, key + "pec", jit=0.6))
    o.append(fill([(-44, -500), (44, -500), (44, -478), (-44, -478)], SKIN_SH, key + "wsh", jit=0.4))
    # chest + abdomen marks
    o.append(ink([(-40, -606), (-14, -598), (-2, -610)], w=2.6, key=key + "pc1", taper=0.4))
    o.append(ink([(4, -610), (18, -598), (42, -606)], w=2.6, key=key + "pc2", taper=0.4))
    o.append(fine([(0, -592), (0, -520)], w=1.8, key=key + "lin"))
    o.append(fine([(-3, -502), (3, -500)], w=2, key=key + "nav"))
    o.append(dots([(-30, -580), (30, -580), (30, -530), (-30, -530)], 6, key + "pore", rad=1, col=FINE, op=0.5))
    # uttariya draped across the chest
    dr = [(-70, -680), (-40, -690), (40, -520), (52, -478), (22, -478), (-72, -640)]
    o.append(shape(dr, RED, key + "dr", w=3.4))
    for i in range(3):
        o.append(fine([(-56 + i * 10, -664 + i * 4), (10 + i * 10, -540 + i * 6)], w=1.5, key=f"{key}drf{i}", op=0.6))
    # necklace: gold collar with medallion
    col = [(-44, -686), (-30, -650), (0, -634), (30, -650), (44, -686), (30, -672), (0, -656), (-30, -672)]
    o.append(shape(col, GOLD, key + "col", w=3))
    o.append(medallion(0, -632, 11, key + "med", RED))
    # belt (kamarbandh)
    belt = [(-50, -488), (50, -488), (52, -466), (-52, -466)]
    o.append(shape(belt, GOLD, key + "belt", w=3.2))
    for i in range(5):
        o.append(scroll(-36 + i * 18, -477, 5, f"{key}bs{i}", w=1.4, flip=1 if i % 2 else -1, col=RED))
    o.append(shape([(14, -470), (34, -470), (46, -380), (30, -340), (20, -380)], GOLD, key + "bt", w=2.8))
    return "".join(o)


# ------------------------------------------------------------------ props
def bow(key="bow", draw=0.0, length=880, string_to=None):
    """Great recurve bow, vertical, grip centre at origin (string side toward -x). draw: 0 relaxed .. 1 full (string pulled to -x)."""
    o = []
    h = length / 2
    bend = 70 + draw * 26
    limb_out = [(-8, -h * 0.98), (20, -h * 0.8), (bend, -h * 0.4), (bend + 6, 0), (bend, h * 0.4), (20, h * 0.8),
                (-8, h * 0.98)]
    limb_in = [(-8, h * 0.98), (4, h * 0.8), (bend - 16, h * 0.4), (bend - 12, 0), (bend - 16, -h * 0.4),
               (4, -h * 0.8), (-8, -h * 0.98)]
    pts = limb_out + limb_in
    o.append(fill(pts, GOLD, key + "lb", jit=0.6))
    o.append(outline(pts, 3.6, key + "lbo", parts=3))
    # recurve tips
    for s in (-1, 1):
        o.append(ink([(-8, s * h * 0.98), (-24, s * (h + 10)), (-18, s * (h + 28))], w=4, key=f"{key}tp{s}"))
        o.append(shape(ellipse_pts(-18, s * (h + 32), 7, 7, 8), RED, f"{key}tb{s}", w=2.4))
    # grip
    o.append(shape([(bend - 18, -44), (bend + 10, -44), (bend + 10, 44), (bend - 18, 44)], RED, key + "gr", w=3))
    o.append(dash_row([(bend - 12, -36), (bend - 12, 36)], key + "gd", dash=6, gap=4, w=1.6, ang=1.2))
    # red bands on the limbs
    for s_ in (-1, 1):
        for f_ in (0.55, 0.75):
            y_ = s_ * h * f_
            xo = 20 + (bend - 20) * (1 - (f_ - 0.4) / 0.6) if f_ > 0.4 else bend
            o.append(fill([(xo - 22, y_ - 14 * s_), (xo + 14, y_ - 18 * s_), (xo + 10, y_ + 18 * s_), (xo - 24, y_ + 14 * s_)],
                          RED, f"{key}rb{s_}{f_}", jit=0.3))
    # bands of tick marks along the limbs
    for s in (-1, 1):
        o.append(ticks([(10, s * h * 0.55), (bend - 6, s * h * 0.3), (bend - 2, s * h * 0.42), (16, s * h * 0.66)],
                       5, f"{key}lt{s}", length=6, w=1.6, col=FINE))
    # string (fine), pulled back by `draw`
    if string_to is not None:   # string pulled to a point given in grip coords
        sp = (string_to[0] + bend - 4, string_to[1])
    else:
        sp = (-8 - draw * 150, 0)
    for i, end in enumerate((-1, 1)):
        o.append(fine([(-8, end * h * 0.98), sp], w=1.8, key=f"{key}st{i}", op=0.9, taper=0.05, tip=0.6, wob=0.05))
    o.append(glint(bend - 2, -h * 0.4, 9, key + "g"))
    return g("".join(o), -(bend - 4), 0)


def arrow(key="arr", length=420, lit=False):
    """Horizontal arrow, nock at origin, head toward +x."""
    o = []
    o.append(shape([(0, -3.5), (length, -3), (length, 3), (0, 3.5)], CREAM, key + "sh", w=2.4, jit=0.2))
    o.append(dash_row([(30, 0), (length - 30, 0)], key + "gr", dash=5, gap=16, w=1.2, ang=0.2, col=FINE, op=0.6))
    for s in (-1, 1):
        fl = [(6, 0), (60, 0), (40, s * 16), (0, s * 18)]
        o.append(shape(fl, GOLD, f"{key}fl{s}", w=2.4))
        for i in range(4):
            o.append(fine([(12 + i * 10, s * 3), (6 + i * 10, s * 14)], w=1.2, key=f"{key}fd{s}{i}"))
    head_ = [(length - 6, -10), (length + 44, 0), (length - 6, 10), (length + 4, 0)]
    o.append(shape(head_, GOLD, key + "hd", w=3))
    o.append(fine([(length + 4, 0), (length + 36, 0)], w=1.4, key=key + "hl"))
    if lit:
        o.append(glint(length + 30, -4, 16, key + "g"))
    return "".join(o)
