"""The cast: Arjuna (warm skin, crimson and gold armour, tall kirita crown, curled moustache, the dark Gandiva)
and Krishna (blue skin, peacock feather, yellow pitambara, long garland, gentle smile).

Rig coords: origin between the feet, y up is negative. Heads pivot at the base of the neck.
upper(side) hangs along +y from the shoulder (length UA); fore(side, hnd) from the elbow (length FA).
"""
import math

from kit import (INK, FINE, ink, fine, fill, shape, outline, ticks, dots, dash_row, ellipse_pts, disc, eye, teeth,
                 g, scroll, medallion, fingers)
from palette import (BLUE, SKIN, SKIN_SH, SKIN_LT, PALE, GOLD, CRIMSON, KR, KR_SH, KR_LT, WHITE, HAIR, mix)

NECK = (0, -690)
SH_F = (64, -662)
SH_B = (-64, -662)
UA, FA = 150, 138


def glint(x, y, s, key="gl"):
    pts = [(x, y - s), (x + s * 0.18, y - s * 0.18), (x + s, y), (x + s * 0.18, y + s * 0.18),
           (x, y + s), (x - s * 0.18, y + s * 0.18), (x - s, y), (x - s * 0.18, y - s * 0.18)]
    return fill(pts, WHITE, key, jit=0) + disc(x, y, s * 0.22, "#ffffff")


def _brows(o, key, ey, kind, w=3.6):
    if kind == "sad":        # inner ends raised
        o.append(ink([(-32, ey - 13), (-18, ey - 18), (-4, ey - 27)], w=w, key=key + "bl"))
        o.append(ink([(8, ey - 27), (22, ey - 18), (35, ey - 13)], w=w * 0.9, key=key + "br"))
        o.append(fine([(-4, ey - 30), (0, ey - 36), (6, ey - 30)], w=1.4, key=key + "bf"))
        return
    by = {"calm": 0, "down": 5, "up": -9, "high": -14}[kind]
    tilt = {"calm": 0, "down": 7, "up": -3, "high": -4}[kind]
    o.append(ink([(-32, ey - 15 + by - tilt * 0.2), (-18, ey - 21 + by), (-4, ey - 16 + by + tilt)], w=w,
                 key=key + "bl"))
    o.append(ink([(9, ey - 15 + by + tilt), (22, ey - 21 + by), (35, ey - 15 + by - tilt * 0.3)], w=w * 0.9,
                 key=key + "br"))


def _mouth(o, key, kind, skin, y=-50):
    if kind == "open":       # O of awe
        o.append(shape(ellipse_pts(4, y + 4, 9, 11, 12), CRIMSON, key + "mo", w=2.8))
        o.append(fill(ellipse_pts(4, y + 9, 5, 4, 8), mix(CRIMSON, INK, 0.4), key + "mi", jit=0.2))
    elif kind == "scream":
        m = [(-12, y - 2), (4, y - 4), (22, y - 2), (18, y + 16), (4, y + 22), (-8, y + 14)]
        o.append(shape(m, mix(CRIMSON, INK, 0.3), key + "mo", w=2.8))
        o.append(teeth(-8, 18, y - 2, 5, 6, key + "tt"))
    elif kind == "smile":
        o.append(ink([(-12, y - 2), (-2, y + 4), (10, y + 4), (20, y - 4)], w=3.0, key=key + "mo"))
        o.append(fine([(-14, y - 4), (-11, y)], w=1.6, key=key + "d1"))
        o.append(fine([(20, y - 6), (23, y - 2)], w=1.6, key=key + "d2"))
    elif kind == "talk":
        m = [(-10, y - 2), (4, y - 1), (18, y - 3), (14, y + 8), (2, y + 10), (-6, y + 6)]
        o.append(shape(m, CRIMSON, key + "mo", w=2.6))
        o.append(teeth(-4, 14, y - 1, 3, 4, key + "tt"))
    elif kind == "down":
        o.append(ink([(-10, y + 2), (2, y - 3), (18, y + 3)], w=3.0, key=key + "mo"))
    elif kind == "firm":
        o.append(ink([(-9, y), (5, y - 1), (18, y)], w=3.0, key=key + "mo"))
    elif kind == "shout":
        m = [(-12, y - 4), (4, y - 2), (20, y - 4), (16, y + 12), (2, y + 16), (-8, y + 10)]
        o.append(shape(m, mix(CRIMSON, INK, 0.3), key + "mo", w=2.8))
        o.append(teeth(-6, 16, y - 3, 4, 5, key + "tt"))
    else:                    # soft
        o.append(ink([(-8, y + 1), (4, y + 3), (17, y - 1)], w=2.8, key=key + "mo"))
        o.append(fine([(-2, y + 8), (8, y + 8)], w=1.5, key=key + "lip"))


def _eyes(o, key, ey, kind, look=(0.5, 0.0), white=WHITE):
    if kind == "closed":
        o.append(eye(-14, ey, 12, key + "el", open_=0))
        o.append(eye(22, ey, 10, key + "er", open_=0))
    elif kind == "wide":
        o.append(eye(-14, ey, 13, key + "el", open_=1.25, look=look, white=white))
        o.append(eye(22, ey, 11, key + "er", open_=1.25, look=look, white=white))
    elif kind == "tiny":     # terror: small irises
        for (x, s, k) in ((-14, 13, "el"), (22, 11, "er")):
            o.append(eye(x, ey, s, key + k, open_=1.3, look=(0, 0), white=white, iris=WHITE))
            o.append(disc(x, ey, 2.8, INK))
    elif kind == "glow":
        for (x, s, k) in ((-14, 12, "el"), (22, 10, "er")):
            o.append(eye(x, ey, s, key + k, open_=1.1, look=(0, 0), white=GOLD, iris=WHITE))
            for i in range(7):
                a = math.radians(-90 + (i - 3) * 22)
                o.append(fine([(x + math.cos(a) * s * 1.2, ey + math.sin(a) * s * 0.9),
                               (x + math.cos(a) * s * 2.1, ey + math.sin(a) * s * 1.6)], w=1.6, key=f"{key}{k}r{i}",
                              col=GOLD, op=0.9))
    elif kind == "smile":    # curved happy lids
        o.append(ink([(-26, ey + 1), (-14, ey - 7), (-2, ey + 1)], w=3.4, key=key + "jl"))
        o.append(ink([(12, ey + 1), (22, ey - 6), (32, ey + 1)], w=3.0, key=key + "jr"))
    elif kind == "half":
        o.append(eye(-14, ey, 12, key + "el", open_=0.5, look=look, white=white, slant=0.08))
        o.append(eye(22, ey, 10, key + "er", open_=0.5, look=look, white=white, slant=0.08))
    elif kind == "soft":
        o.append(eye(-14, ey, 12, key + "el", open_=0.68, look=look, white=white))
        o.append(eye(22, ey, 10, key + "er", open_=0.68, look=look, white=white))
    else:
        o.append(eye(-14, ey, 12, key + "el", open_=0.9, look=look, white=white))
        o.append(eye(22, ey, 10, key + "er", open_=0.9, look=look, white=white))


# ====================================================================== ARJUNA
A_EXPR = {   # expr -> (eyes, look, brows, mouth, extras)
    "neutral": ("open", (0.5, 0), "calm", "soft", ()),
    "resolve": ("half", (0.9, 0), "down", "firm", ()),
    "look": ("open", (1.0, -0.2), "up", "soft", ()),
    "anguish": ("soft", (0.4, 0.5), "sad", "down", ()),
    "weep": ("soft", (0.2, 0.6), "sad", "down", ("tear",)),
    "cry": ("closed", (0, 0), "sad", "shout", ("tear",)),
    "awe": ("wide", (0.2, -0.6), "high", "open", ()),
    "terror": ("tiny", (0, 0), "sad", "scream", ("sweat",)),
    "pray": ("closed", (0, 0), "sad", "soft", ()),
    "glow": ("glow", (0, 0), "high", "open", ()),
    "blink": ("closed", (0, 0), "calm", "soft", ()),
    "hope": ("soft", (0.9, -0.5), "up", "soft", ()),
    "fierce": ("half", (1.0, 0), "down", "shout", ()),
}


def a_hair(key="ahr", wind=0.0):
    """Back layer: long wavy hair to the shoulders (pivot = neck base)."""
    w = wind * 24
    hr = [(-48, -138), (-64, -100), (-70, -50), (-84 - w, 0), (-86 - w * 1.3, 40), (-64 - w, 58), (-40, 30),
          (-30, -10), (40, -10), (52, 30), (70, 40), (64, 0), (56, -60), (50, -136)]
    o = [shape(hr, HAIR, key, w=3)]
    for i in range(4):
        o.append(fine([(-58 + i * 7, -100), (-66 + i * 6 - w * 0.5, -20), (-62 + i * 8 - w, 40)], w=1.6,
                      key=f"{key}s{i}", op=0.5, col=BLUE))
    return "".join(o)


def a_crown(key="akr"):
    o = []
    body = [(-44, -122), (-38, -160), (-26, -200), (-10, -236), (0, -262), (10, -236), (26, -200), (38, -160),
            (44, -122)]
    o.append(shape(body, GOLD, key, w=3.6, parts=3))
    for i, y in enumerate((-160, -200)):
        hw = 38 - i * 13
        o.append(ink([(-hw, y), (0, y - 6), (hw, y)], w=2.4, key=f"{key}t{i}"))
        o.append(dots([(-hw + 6, y + 4), (hw - 6, y + 4), (hw - 8, y + 12), (-hw + 8, y + 12)], 5, f"{key}p{i}",
                      rad=2.2, col=PALE))
    o.append(shape([(-10, -188), (0, -206), (10, -188), (0, -170)], CRIMSON, key + "gem", w=2.4))
    o.append(glint(-4, -196, 5, key + "gg"))
    o.append(shape(ellipse_pts(0, -268, 7, 9, 8), CRIMSON, key + "top", w=2.2))
    # side fans
    for s in (-1, 1):
        fan = [(s * 40, -126), (s * 64, -150), (s * 70, -132), (s * 60, -116)]
        o.append(shape(fan, GOLD, f"{key}fan{s}", w=2.6))
    band = [(-48, -132), (48, -132), (48, -112), (-48, -112)]
    o.append(shape(band, GOLD, key + "band", w=3.2))
    o.append(dash_row([(-42, -122), (42, -122)], key + "bd", dash=5, gap=4, w=1.6, col=CRIMSON))
    o.append(glint(30, -220, 7, key + "g"))
    return "".join(o)


def a_head(expr="neutral", key="ah"):
    eyes, look, brows, mouth, extra = A_EXPR[expr]
    o = []
    o.append(shape([(-18, -44), (-20, 4), (20, 4), (18, -44)], SKIN, key + "neck", w=3.4))
    o.append(fill([(-18, -40), (18, -40), (19, -22), (0, -14), (-19, -24)], SKIN_SH, key + "nsh", jit=0.6))
    face = [(-38, -132), (-46, -104), (-45, -72), (-38, -48), (-16, -26), (12, -24), (34, -42), (44, -72),
            (48, -104), (42, -132), (0, -140)]
    o.append(shape(face, SKIN, key + "face", w=4, parts=3))
    o.append(fill([(28, -88), (40, -94), (42, -80), (32, -74)], SKIN_LT, key + "lt", jit=0.5))
    o.append(fill([(-38, -128), (42, -128), (40, -118), (0, -114), (-36, -118)], SKIN_SH, key + "csh", jit=0.4))
    o.append(fill([(-44, -78), (-36, -50), (-24, -36), (-34, -60)], SKIN_SH, key + "jaw", jit=0.4))
    o.append(shape([(-45, -98), (-56, -100), (-57, -80), (-46, -72)], SKIN, key + "ear", w=3))
    o.append(shape(ellipse_pts(-53, -58, 8, 12, 10), GOLD, key + "kun", w=3))
    o.append(disc(-53, -56, 3.4, CRIMSON))
    # tilak: a single crimson line
    o.append(fill([(0, -124), (4, -124), (4, -106), (2, -102), (0, -106)], CRIMSON, key + "tl", jit=0.2))
    _eyes(o, key, -92, eyes, look)
    _brows(o, key, -92, brows)
    o.append(ink([(4, -96), (10, -78), (14, -68), (6, -64)], w=3.0, key=key + "nose", taper=0.3))
    # curled moustache
    o.append(ink([(4, -60), (-8, -60), (-20, -56), (-26, -62), (-22, -66)], w=3.6, key=key + "m1", col=HAIR))
    o.append(ink([(8, -60), (20, -61), (30, -55), (36, -61), (32, -66)], w=3.4, key=key + "m2", col=HAIR))
    _mouth(o, key, mouth, SKIN, -48)
    if "tear" in extra:
        o.append(shape([(-20, -78), (-16, -70), (-18, -60), (-23, -62), (-24, -70)], PALE, key + "tear", w=2))
        o.append(fine([(-21, -76), (-21, -66)], w=1.2, key=key + "tl2", col=BLUE))
    if "sweat" in extra:
        for i, (x, y) in enumerate(((44, -124), (-48, -118), (50, -100))):
            o.append(shape([(x, y - 8), (x + 4, y), (x, y + 5), (x - 4, y)], PALE, f"{key}sw{i}", w=1.8))
    o.append(dots([(-32, -70), (-14, -66), (-20, -56), (-34, -62)], 4, key + "po", rad=1.0, col=FINE, op=0.6))
    o.append(a_crown(key + "cr"))
    return "".join(o)


def a_upper(side="f", key="aua"):
    k = key + side
    arm = [(-22, -6), (22, -6), (20, 70), (14, UA + 6), (-14, UA + 6), (-20, 70)]
    o = [shape(arm, SKIN, k, w=3.6)]
    o.append(fill([(-14, 30), (-6, 30), (-8, 120), (-12, 120)], SKIN_LT, k + "lt", jit=0.4))
    # shoulder guard
    o.append(shape([(-26, -10), (26, -10), (28, 26), (0, 36), (-28, 26)], GOLD, k + "sg", w=3))
    o.append(dash_row([(-22, 18), (0, 27), (22, 18)], k + "sgd", dash=4, gap=4, w=1.5, col=CRIMSON))
    o.append(shape([(-21, 62), (21, 62), (20, 76), (-20, 76)], GOLD, k + "kb", w=2.8))
    return "".join(o)


def _hand(kind, key, skin, sh, flip=1):
    o = []
    if kind == "fist" or kind == "grip" or kind == "rein":
        palm = [(-14, 0), (14, 0), (17, 18), (12, 32), (-10, 32), (-16, 16)]
        o.append(shape(palm, skin, key + "p", w=3.2))
        for i in range(3):
            o.append(fine([(-10 + i * 8, 28), (-8 + i * 8, 33)], w=1.6, key=f"{key}k{i}"))
        o.append(shape([(flip * -14, 10), (flip * -20, 20), (flip * -12, 26), (flip * -4, 18)], skin, key + "th", w=2.8))
    elif kind == "pray":     # flat palm, fingers continuing along the forearm
        palm = [(-12, 0), (12, 0), (13, 26), (-12, 26)]
        o.append(shape(palm, skin, key + "p", w=3.0))
        o.append(fingers((0, 24), math.pi / 2, [22, 26, 24, 18], 0.02, key + "fg", skin, width=6.5))
    elif kind == "abhaya":   # palm toward us, fingers along the forearm
        palm = [(-16, 0), (16, 0), (18, 30), (-16, 30)]
        o.append(shape(palm, skin, key + "p", w=3.2))
        o.append(fill(ellipse_pts(0, 18, 8, 9, 8), sh, key + "pc", jit=0.3))
        o.append(fingers((0, 28), math.pi / 2, [22, 27, 25, 19], 0.06, key + "fg", skin, width=8))
        o.append(shape([(flip * 14, 6), (flip * 28, 14), (flip * 26, 22), (flip * 12, 18)], skin, key + "th", w=2.6))
    elif kind == "point":
        palm = [(-14, 0), (14, 0), (16, 22), (-12, 24)]
        o.append(shape(palm, skin, key + "p", w=3.2))
        o.append(fingers((4, 20), math.pi / 2, [30], 0.0, key + "ix", skin, width=8))
        for i in range(3):
            o.append(fine([(-10 + i * 6, 24), (-9 + i * 6, 28)], w=1.4, key=f"{key}k{i}"))
    else:                    # open
        palm = [(-14, 0), (14, 0), (16, 22), (-14, 22)]
        o.append(shape(palm, skin, key + "p", w=3.2))
        o.append(fingers((0, 20), math.pi / 2, [20, 24, 22, 17], 0.08, key + "fg", skin, width=7.5))
        o.append(shape([(flip * 12, 4), (flip * 24, 16), (flip * 20, 24), (flip * 10, 16)], skin, key + "th", w=2.6))
    return "".join(o)


def a_fore(side="f", hnd="open", key="afa"):
    k = key + side
    arm = [(-16, -4), (16, -4), (12, FA - 10), (-11, FA - 10)]
    o = [shape(arm, SKIN, k, w=3.4)]
    o.append(fill([(-11, 10), (11, 10), (10, 26), (-10, 28)], SKIN_SH, k + "sh", jit=0.4))
    # leather bracer
    o.append(shape([(-14, FA - 62), (14, FA - 62), (13, FA - 16), (-13, FA - 16)], CRIMSON, k + "br", w=3))
    o.append(dash_row([(-10, FA - 50), (10, FA - 50)], k + "bd", dash=4, gap=3, w=1.5, col=GOLD))
    o.append(dash_row([(-10, FA - 28), (10, FA - 28)], k + "bd2", dash=4, gap=3, w=1.5, col=GOLD))
    o.append(g(_hand(hnd, k + "h", SKIN, SKIN_SH, 1 if side == "f" else -1), 0, FA - 14))
    return "".join(o)


def a_quiver(key="aq"):
    o = []
    for i in range(6):
        a = math.radians(-116 + i * 8)
        x0, y0 = -60, -700
        x1, y1 = x0 + math.cos(a) * 80, y0 + math.sin(a) * 80
        o.append(ink([(x0 + 20, y0 + 60), (x1, y1)], w=3, key=f"{key}sh{i}", col=PALE, taper=0.05, tip=0.8))
        fl = [(x1, y1), (x1 + math.cos(a) * 30 - 8, y1 + math.sin(a) * 30), (x1 + math.cos(a) * 34 + 7,
                                                                             y1 + math.sin(a) * 34 + 3)]
        o.append(shape(fl, CRIMSON, f"{key}fl{i}", w=2.2))
    q = [(-92, -690), (-44, -716), (-14, -690), (62, -470), (22, -452)]
    o.append(shape(q, CRIMSON, key + "q", w=3.6))
    for i in range(3):
        t = 0.3 + i * 0.22
        o.append(ink([(-92 + 120 * t, -690 + 232 * t), (-14 + 76 * t, -690 + 220 * t)], w=3, key=f"{key}b{i}",
                     col=GOLD))
    return "".join(o)


def a_body(key="ab"):
    o = []
    for s, x in ((-1, -30), (1, 28)):
        leg = [(x - 20, -270), (x + 20, -270), (x + 15, -110), (x + 12, -30), (x - 10, -30), (x - 16, -110)]
        o.append(shape(leg, SKIN, f"{key}leg{s}", w=3.6))
        o.append(shape([(x - 17, -190), (x + 17, -190), (x + 14, -50), (x - 12, -50)], GOLD, f"{key}gr{s}", w=3))
        o.append(dash_row([(x - 12, -170), (x - 10, -70)], f"{key}grd{s}", dash=5, gap=6, w=1.5, col=CRIMSON))
        foot = [(x - 12, -36), (x + 12, -36), (x + 12 + s * 6, -18), (x + s * 34, -8), (x + s * 34, 4),
                (x - s * 4, 6), (x - 14, -14)]
        o.append(shape(foot, SKIN, f"{key}ft{s}", w=3.2))
    dh = [(-50, -480), (50, -480), (60, -380), (72, -262), (40, -250), (4, -272), (-32, -252), (-72, -262),
          (-60, -380)]
    o.append(shape(dh, CRIMSON, key + "dh", w=4, parts=3))
    o.append(fill([(-72, -274), (-32, -264), (4, -284), (40, -262), (72, -274), (72, -262), (40, -250),
                   (4, -272), (-32, -252), (-72, -262)], GOLD, key + "dhb", jit=0.4))
    for i in range(4):
        o.append(fine([(-50 + i * 10, -450), (-60 + i * 9, -320)], w=1.5, key=f"{key}df{i}", op=0.5))
        o.append(fine([(24 + i * 9, -450), (34 + i * 9, -320)], w=1.5, key=f"{key}dg{i}", op=0.5))
    tor = [(-78, -664), (-40, -690), (40, -690), (78, -664), (68, -600), (50, -520), (46, -476), (-46, -476),
           (-50, -520), (-68, -600)]
    o.append(shape(tor, SKIN, key + "tor", w=4, parts=3))
    # kavacha: gold breastplate with crimson trim and a sun boss
    kv = [(-62, -650), (62, -650), (56, -560), (40, -500), (-40, -500), (-56, -560)]
    o.append(shape(kv, GOLD, key + "kv", w=3.6))
    o.append(fill([(14, -640), (54, -640), (50, -580), (20, -590)], mix(GOLD, PALE, 0.45), key + "kvl", jit=0.4))
    o.append(fill([(-60, -560), (-40, -500), (-14, -500), (-36, -570)], mix(GOLD, CRIMSON, 0.35), key + "kvs", jit=0.4))
    o.append(ink([(-62, -650), (-56, -560), (-40, -500), (40, -500), (56, -560), (62, -650)], w=2.4,
                 key=key + "kvt", col=CRIMSON))
    o.append(medallion(0, -588, 22, key + "sun", CRIMSON, petals=10))
    o.append(glint(10, -598, 7, key + "kg"))
    o.append(ticks([(-50, -640), (-10, -640), (-14, -520), (-44, -540)], 5, key + "kt", length=6, w=1.6, col=FINE))
    # belt
    o.append(shape([(-52, -494), (52, -494), (54, -470), (-54, -470)], GOLD, key + "belt", w=3.2))
    for i in range(5):
        o.append(scroll(-36 + i * 18, -482, 5, f"{key}bs{i}", w=1.4, flip=1 if i % 2 else -1, col=CRIMSON))
    o.append(shape([(-16, -472), (6, -472), (12, -360), (-6, -330), (-14, -370)], CRIMSON, key + "sash", w=2.8))
    # collar
    col = [(-46, -686), (-30, -662), (0, -652), (30, -662), (46, -686), (30, -676), (0, -668), (-30, -676)]
    o.append(shape(col, GOLD, key + "col", w=3))
    return "".join(o)


def gandiva(key="gdv", draw=0.0, length=900, string_to=None):
    """Arjuna's great bow: dark blue limbs, gold caps and crimson grip; vertical, grip at origin, string to -x."""
    o = []
    h = length / 2
    bend = 64 + draw * 26
    limb_out = [(-8, -h * 0.98), (24, -h * 0.82), (bend, -h * 0.45), (bend + 8, 0), (bend, h * 0.45), (24, h * 0.82),
                (-8, h * 0.98)]
    limb_in = [(-8, h * 0.98), (6, h * 0.82), (bend - 15, h * 0.45), (bend - 11, 0), (bend - 15, -h * 0.45),
               (6, -h * 0.82), (-8, -h * 0.98)]
    pts = limb_out + limb_in
    o.append(fill(pts, BLUE, key + "lb", jit=0.6))
    o.append(fill([(bend - 6, -h * 0.42), (bend + 2, -h * 0.4), (bend + 4, -40), (bend - 4, -40)],
                  mix(BLUE, PALE, 0.35), key + "lbl", jit=0.3))
    o.append(outline(pts, 3.6, key + "lbo", parts=3))
    for s in (-1, 1):
        o.append(ink([(-8, s * h * 0.98), (-26, s * (h + 12)), (-20, s * (h + 30))], w=4.2, key=f"{key}tp{s}"))
        o.append(shape([(-28, s * (h + 26)), (-12, s * (h + 26)), (-20, s * (h + 46))], GOLD, f"{key}tc{s}", w=2.4))
        for f_ in (0.62, 0.8):
            y_ = s * h * f_
            xo = 24 + (bend - 24) * max(0.0, 1 - (f_ - 0.45) / 0.37)
            o.append(shape([(xo - 22, y_ - 9 * s), (xo + 14, y_ - 12 * s), (xo + 12, y_ + 12 * s), (xo - 22, y_ + 9 * s)],
                           GOLD, f"{key}gb{s}{f_}", w=2.2))
    o.append(shape([(bend - 18, -46), (bend + 12, -46), (bend + 12, 46), (bend - 18, 46)], CRIMSON, key + "gr", w=3))
    o.append(dash_row([(bend - 12, -38), (bend - 12, 38)], key + "gd", dash=6, gap=4, w=1.6, ang=1.2, col=GOLD))
    o.append(shape(ellipse_pts(bend - 3, 0, 9, 9, 8), GOLD, key + "boss", w=2.2))
    if string_to is not None:
        sp = (string_to[0] + bend - 4, string_to[1])
    else:
        sp = (-8 - draw * 150, 0)
    for i, end in enumerate((-1, 1)):
        o.append(fine([(-8, end * h * 0.98), sp], w=1.8, key=f"{key}st{i}", op=0.9, taper=0.05, tip=0.6, wob=0.05))
    o.append(glint(bend, -h * 0.45, 9, key + "g"))
    return g("".join(o), -(bend - 4), 0)


# ====================================================================== KRISHNA
K_EXPR = {
    "calm": ("soft", (0.6, 0.0), "calm", "smile"),
    "smile": ("smile", (0, 0), "up", "smile"),
    "speak": ("soft", (0.7, 0.0), "calm", "talk"),
    "knowing": ("half", (0.8, 0.1), "calm", "smile"),
    "divine": ("glow", (0, 0), "calm", "smile"),
    "blink": ("closed", (0, 0), "calm", "smile"),
    "look": ("open", (1.0, 0.1), "calm", "soft"),
}


def feather(key="kf"):
    """Peacock feather rising behind the crown, tilted (head coords)."""
    o = []
    o.append(ink([(14, -150), (24, -220), (36, -290)], w=2.6, key=key + "q", col=FINE))
    vane = [(22, -206), (10, -250), (16, -300), (40, -330), (60, -300), (58, -252), (38, -214)]
    o.append(shape(vane, BLUE, key + "v", w=2.6))
    for i in range(9):
        a = math.radians(-160 + i * 17)
        o.append(fine([(38, -268), (38 + math.cos(a) * 26, -268 + math.sin(a) * 52)], w=1.3, key=f"{key}b{i}",
                      col=PALE, op=0.55))
    o.append(shape(ellipse_pts(38, -282, 16, 20, 12), GOLD, key + "e1", w=2.2))
    o.append(fill(ellipse_pts(38, -282, 11, 14, 10), mix(BLUE, PALE, 0.5), key + "e2", jit=0.3))
    o.append(fill(ellipse_pts(38, -280, 6, 8, 10), BLUE, key + "e3", jit=0.2))
    o.append(disc(36, -284, 2.2, WHITE))
    return "".join(o)


def k_hair(key="khr", wind=0.0):
    w = wind * 20
    hr = [(-46, -136), (-62, -104), (-70, -60), (-78 - w, -20), (-84 - w, 26), (-66 - w * 0.6, 50),
          (-46, 30), (-34, -10), (36, -10), (48, 34), (72, 44), (74, -4), (62, -64), (50, -134)]
    o = [shape(hr, HAIR, key, w=3)]
    for i, (x, y) in enumerate(((-70, 20), (-60, 40), (64, 26), (70, 10))):
        o.append(scroll(x, y, 7, f"{key}c{i}", w=1.6, col=mix(HAIR, BLUE, 0.6)))
    return "".join(o)


def k_head(expr="calm", key="kh"):
    eyes, look, brows, mouth = K_EXPR[expr]
    o = []
    o.append(shape([(-17, -44), (-19, 4), (19, 4), (17, -44)], KR, key + "neck", w=3.4))
    o.append(fill([(-17, -40), (17, -40), (18, -22), (0, -14), (-18, -24)], KR_SH, key + "nsh", jit=0.6))
    face = [(-38, -130), (-46, -100), (-44, -68), (-32, -42), (-10, -26), (10, -26), (32, -42), (44, -70),
            (46, -102), (40, -130), (0, -138)]
    o.append(shape(face, KR, key + "face", w=4, parts=3))
    o.append(fill([(26, -86), (38, -92), (40, -78), (30, -72)], KR_LT, key + "lt", jit=0.5))
    o.append(fill([(-36, -126), (40, -126), (38, -116), (0, -112), (-34, -116)], KR_SH, key + "csh", jit=0.4))
    o.append(shape([(-44, -96), (-55, -98), (-56, -80), (-45, -72)], KR, key + "ear", w=3))
    # makara kundala: fish-shaped gold earring
    o.append(shape([(-60, -70), (-46, -64), (-42, -48), (-52, -36), (-64, -44), (-58, -54)], GOLD, key + "kun", w=2.6))
    o.append(disc(-52, -52, 3.2, CRIMSON))
    # tilak: white U with a gold line
    o.append(ink([(-8, -124), (-5, -106), (1, -100), (7, -106), (10, -124)], w=3.2, key=key + "tlu", col=PALE,
                 taper=0.3))
    o.append(fill([(-1, -120), (3, -120), (3, -106), (1, -102), (-1, -106)], GOLD, key + "tl", jit=0.2))
    _eyes(o, key, -90, eyes, look)
    _brows(o, key, -90, brows, w=3.2)
    # long elegant lids
    if eyes in ("soft", "half", "open"):
        o.append(fine([(-28, -90), (-32, -94)], w=1.6, key=key + "ll"))
        o.append(fine([(32, -90), (36, -94)], w=1.6, key=key + "lr"))
    o.append(ink([(4, -94), (8, -76), (12, -66), (6, -62)], w=2.8, key=key + "nose", taper=0.3))
    _mouth(o, key, mouth, KR, -48)
    o.append(dots([(-30, -68), (-14, -62), (-20, -54), (-32, -60)], 3, key + "po", rad=1.0, col=FINE, op=0.5))
    # crown: low gold mukuta with a central gem, and the feather
    o.append(feather(key + "f"))
    cr = [(-44, -120), (-42, -150), (-24, -168), (0, -178), (24, -168), (42, -150), (44, -120)]
    o.append(shape(cr, GOLD, key + "cr", w=3.4))
    for i in range(5):
        x = -32 + i * 16
        o.append(shape([(x - 6, -150), (x, -170 + abs(i - 2) * 6), (x + 6, -150)], GOLD, f"{key}cp{i}", w=2))
    o.append(shape([(-46, -130), (46, -130), (46, -114), (-46, -114)], GOLD, key + "cb", w=3))
    o.append(dots([(-40, -126), (40, -126), (40, -118), (-40, -118)], 8, key + "cbd", rad=2, col=PALE))
    o.append(shape(ellipse_pts(0, -146, 9, 11, 8), CRIMSON, key + "gem", w=2.4))
    o.append(glint(-3, -150, 5, key + "gg"))
    return "".join(o)


def k_upper(side="f", key="kua"):
    k = key + side
    arm = [(-21, -6), (21, -6), (20, 70), (14, UA + 6), (-14, UA + 6), (-19, 70)]
    o = [shape(arm, KR, k, w=3.6)]
    o.append(fill([(-14, 30), (-6, 30), (-8, 120), (-12, 120)], KR_LT, k + "lt", jit=0.4))
    o.append(shape([(-21, 26), (21, 26), (20, 42), (-20, 42)], GOLD, k + "kb", w=3))
    o.append(fill([(-6, 26), (6, 26), (0, 12)], GOLD, k + "kp", jit=0.2) + outline([(-6, 26), (6, 26), (0, 12)], 2.2, k + "kpo"))
    return "".join(o)


def k_fore(side="f", hnd="open", key="kfa"):
    k = key + side
    arm = [(-16, -4), (16, -4), (12, FA - 10), (-11, FA - 10)]
    o = [shape(arm, KR, k, w=3.4)]
    o.append(fill([(-11, 10), (11, 10), (10, 26), (-10, 28)], KR_SH, k + "sh", jit=0.4))
    o.append(shape([(-12, FA - 30), (12, FA - 30), (12, FA - 16), (-12, FA - 16)], GOLD, k + "cf", w=2.8))
    o.append(g(_hand(hnd, k + "h", KR, KR_SH, 1 if side == "f" else -1), 0, FA - 14))
    return "".join(o)


def k_scarf(key="ksc", flutter=0.0):
    """Back layer: the yellow uttariya streaming behind."""
    f = flutter
    pts = [(-50, -660), (-96 - 10 * f, -630), (-150 - 24 * f, -600 - 12 * f), (-196 - 40 * f, -592 - 6 * f),
           (-214 - 46 * f, -566), (-184 - 36 * f, -560 + 6 * f), (-140 - 18 * f, -572), (-90, -600), (-50, -620)]
    o = [shape(pts, GOLD, key, w=3.4)]
    o.append(fine([(-60, -640), (-130 - 16 * f, -600), (-190 - 38 * f, -578)], w=1.4, key=key + "d", op=0.6))
    return "".join(o)


def k_body(key="kb"):
    o = []
    for s, x in ((-1, -28), (1, 28)):
        leg = [(x - 19, -270), (x + 19, -270), (x + 14, -110), (x + 12, -30), (x - 10, -30), (x - 15, -110)]
        o.append(shape(leg, KR, f"{key}leg{s}", w=3.6))
        foot = [(x - 12, -36), (x + 12, -36), (x + 12 + s * 6, -18), (x + s * 32, -8), (x + s * 32, 4),
                (x - s * 4, 6), (x - 14, -14)]
        o.append(shape(foot, KR, f"{key}ft{s}", w=3.2))
        o.append(shape([(x - 13, -46), (x + 13, -46), (x + 13, -34), (x - 13, -34)], GOLD, f"{key}an{s}", w=2.6))
    # pitambara: yellow dhoti with crimson border
    dh = [(-52, -480), (52, -480), (62, -380), (74, -250), (42, -238), (4, -262), (-32, -240), (-74, -250),
          (-62, -380)]
    o.append(shape(dh, GOLD, key + "dh", w=4, parts=3))
    o.append(fill([(-74, -262), (-32, -252), (4, -274), (42, -250), (74, -262), (74, -250), (42, -238),
                   (4, -262), (-32, -240), (-74, -250)], CRIMSON, key + "dhb", jit=0.4))
    o.append(fill([(16, -470), (50, -470), (60, -380), (30, -380)], mix(GOLD, PALE, 0.4), key + "dhl", jit=0.4))
    for i in range(4):
        o.append(fine([(-48 + i * 10, -450), (-58 + i * 9, -320)], w=1.5, key=f"{key}df{i}", op=0.5))
    tor = [(-74, -664), (-38, -688), (38, -688), (74, -664), (64, -600), (48, -522), (44, -476), (-44, -476),
           (-48, -522), (-64, -600)]
    o.append(shape(tor, KR, key + "tor", w=4, parts=3))
    o.append(fill([(-38, -686), (38, -686), (28, -660), (-28, -660)], KR_SH, key + "nsh", jit=0.5))
    o.append(fill([(12, -640), (52, -644), (44, -604), (16, -610)], KR_LT, key + "pec", jit=0.6))
    o.append(ink([(-38, -606), (-12, -598), (-2, -610)], w=2.4, key=key + "pc1", taper=0.4))
    o.append(ink([(4, -610), (18, -598), (40, -606)], w=2.4, key=key + "pc2", taper=0.4))
    o.append(fine([(-3, -504), (3, -502)], w=2, key=key + "nav"))
    # yellow uttariya across the shoulder
    dr = [(-68, -680), (-40, -690), (40, -540), (54, -490), (24, -486), (-70, -640)]
    o.append(shape(dr, GOLD, key + "dr", w=3.2))
    # vaijayanti garland: long loop of crimson and pale flowers
    loop = [(-44, -682), (-52, -600), (-40, -480), (-8, -404), (8, -404), (40, -480), (52, -600), (44, -682)]
    from kit import catmull, resample
    P, L = resample(catmull(loop), 22.0)
    for i, (x, y) in enumerate(P):
        o.append(shape(ellipse_pts(x, y, 8, 8, 8), CRIMSON if i % 3 else PALE, f"{key}gl{i}", w=1.8, parts=1))
        o.append(disc(x, y, 2.2, GOLD))
    # kaustubha gem
    o.append(shape([(-12, -626), (0, -644), (12, -626), (0, -608)], CRIMSON, key + "kau", w=2.6))
    o.append(glint(-2, -632, 6, key + "kg"))
    o.append(shape([(-50, -490), (50, -490), (52, -468), (-52, -468)], GOLD, key + "belt", w=3.2))
    o.append(dots([(-44, -486), (44, -486), (44, -472), (-44, -472)], 8, key + "bd", rad=2, col=CRIMSON))
    return "".join(o)
