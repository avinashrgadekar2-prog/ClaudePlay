"""Vishwaroopa: the universal form. Local coords: origin between the feet, up is -y, crown tops near -2400.

One body whose torso is a window onto the cosmos (stars, worlds, galaxies, a sun), a fan of 32 arms each holding
a weapon or a blessing, a pyramid of heads (serene and fierce, the fierce ones with fanged, burning mouths),
and behind it all a halo: rays, a ring of flame, and the thousand suns.

Repeated parts are drawn once into <defs> and placed with <use>, so a frame stays small.
"""
import functools
import math

import kit
from kit import (INK, FINE, ink, fine, fill, shape, outline, ticks, dots, dash_row, ellipse_pts, disc, eye, g,
                 poly, scroll, medallion, catmull, resample, rng, teeth, fingers)
from palette import (BLUE, SKIN, PALE, GOLD, CRIMSON, WHITE, KR, KR_SH, KR_LT, HAIR, COSMOS, COSMOS_HI, FIRE, mix)
from cast import glint

HALO_C = (0, -1900)
SHOULDER = (300, -1540)
HEAD_C = (0, -1640)
FIERCE = [(-400, -1690), (400, -1690)]      # neck bases of the two fierce heads
MOUTH_OFF = (0, -62)                         # mouth centre in head units
FIERCE_S = 2.0


# ====================================================================== items held in the hands (hand at origin)
def _item(kind, k):
    o = []
    if kind == "chakra":
        o.append(shape(ellipse_pts(0, -120, 70, 70, 24), GOLD, k + "r", w=3.6))
        o.append(fill(ellipse_pts(0, -120, 46, 46, 20), mix(GOLD, PALE, 0.5), k + "i", jit=0.2))
        for i in range(12):
            a = math.radians(i * 30)
            o.append(fill([(math.cos(a) * 66, -120 + math.sin(a) * 66), (math.cos(a + 0.13) * 92, -120 + math.sin(a + 0.13) * 92),
                           (math.cos(a + 0.26) * 66, -120 + math.sin(a + 0.26) * 66)], FIRE, f"{k}t{i}", jit=0))
            o.append(ink([(math.cos(a) * 14, -120 + math.sin(a) * 14), (math.cos(a) * 44, -120 + math.sin(a) * 44)], w=2.4,
                         key=f"{k}s{i}"))
        o.append(shape(ellipse_pts(0, -120, 14, 14, 10), CRIMSON, k + "h", w=2.6))
        o.append(glint(-30, -160, 14, k + "g"))
    elif kind == "conch":
        c = [(-30, -20), (-46, -80), (-30, -150), (0, -190), (30, -160), (40, -90), (20, -30)]
        o.append(shape(c, PALE, k + "c", w=3.6))
        for i in range(4):
            o.append(fine([(-34 + i * 6, -60 - i * 26), (20 - i * 4, -80 - i * 24)], w=1.8, key=f"{k}w{i}"))
        o.append(shape([(0, -190), (14, -220), (24, -180)], PALE, k + "tp", w=2.6))
    elif kind == "mace":
        o.append(shape([(-8, 20), (8, 20), (8, -160), (-8, -160)], CRIMSON, k + "h", w=3))
        o.append(shape(ellipse_pts(0, -200, 48, 54, 16), GOLD, k + "hd", w=3.6))
        for i in range(3):
            o.append(ink([(-46, -222 + i * 22), (46, -222 + i * 22)], w=2.2, key=f"{k}b{i}", col=CRIMSON))
        o.append(glint(-18, -224, 12, k + "g"))
    elif kind == "lotus":
        o.append(ink([(0, 10), (0, -120)], w=4, key=k + "st", col=mix(BLUE, GOLD, 0.4)))
        for i in range(5):
            a = math.radians(-90 + (i - 2) * 26)
            tip = (math.cos(a) * 90, -120 + math.sin(a) * 90)
            pet = [(0, -120), (tip[0] * 0.5 - 18, -120 + (tip[1] + 120) * 0.5), tip, (tip[0] * 0.5 + 18, -120 + (tip[1] + 120) * 0.5)]
            o.append(shape(pet, CRIMSON if i % 2 else mix(CRIMSON, PALE, 0.55), f"{k}p{i}", w=2.6))
    elif kind == "sword":
        o.append(shape([(-10, 0), (10, 0), (8, -40), (-8, -40)], CRIMSON, k + "hl", w=2.6))
        o.append(shape([(-34, -40), (34, -40), (30, -54), (-30, -54)], GOLD, k + "gd", w=2.6))
        o.append(shape([(-12, -54), (12, -54), (10, -260), (0, -300), (-10, -260)], PALE, k + "bl", w=3.4))
        o.append(fine([(0, -60), (0, -270)], w=1.6, key=k + "fu"))
        o.append(glint(4, -230, 14, k + "g"))
    elif kind == "bow":
        o.append(ink([(-20, 160), (30, 60), (40, -60), (30, -160), (-20, -230)], w=8, key=k + "b", col=BLUE))
        o.append(fine([(-20, 160), (-20, -230)], w=1.6, key=k + "s"))
    elif kind == "trident":
        o.append(shape([(-6, 40), (6, 40), (6, -200), (-6, -200)], GOLD, k + "h", w=2.6))
        for s in (-1, 0, 1):
            o.append(shape([(s * 36 - 8, -200), (s * 36 + 8, -200), (s * 36 + 2 * s, -290 + abs(s) * 30), (s * 36, -300 + abs(s) * 30)],
                           GOLD, f"{k}p{s}", w=2.4))
        o.append(ink([(-40, -200), (0, -186), (40, -200)], w=3, key=k + "x"))
    return "".join(o)


ITEMS = ["chakra", "conch", "mace", "lotus", "sword", "bow", "trident", "abhaya"]


def _arm(kind, k):
    """Arm along +x from the shoulder, hand at x=820 holding `kind` (upright in arm coords: up = -y)."""
    o = []
    up = [(0, -38), (430, -30), (430, 30), (0, 38)]
    fo = [(410, -30), (820, -22), (820, 22), (410, 30)]
    o.append(shape(up, KR, k + "u", w=4, parts=2))
    o.append(fill([(40, -30), (420, -24), (420, -10), (40, -14)], KR_LT, k + "ul", jit=0.5))
    o.append(shape(fo, KR, k + "f", w=4, parts=2))
    o.append(fill([(420, 14), (810, 10), (810, 22), (420, 28)], KR_SH, k + "fs", jit=0.5))
    for x, w_ in ((120, 22), (700, 18)):
        o.append(shape([(x - w_, -40), (x + w_, -40), (x + w_, 40), (x - w_, 40)], GOLD, f"{k}b{x}", w=3))
        o.append(dash_row([(x, -34), (x, 34)], f"{k}bd{x}", dash=6, gap=5, w=1.6, col=CRIMSON))
    # hand: palm toward us, fingers up (-y)
    palm = [(796, -30), (850, -30), (856, 26), (800, 30)]
    o.append(shape(palm, KR, k + "p", w=3.4))
    if kind == "abhaya":
        o.append(fingers((826, -28), -math.pi / 2, [44, 52, 48, 38], 0.07, k + "fg", KR, width=13))
        o.append(fill(ellipse_pts(826, 0, 14, 14, 10), CRIMSON, k + "pc", jit=0.2, op=0.7))
    else:
        o.append(g(_item(kind, k + "it"), 826, -20))
        for i in range(4):
            o.append(shape([(800 + i * 13, -36), (812 + i * 13, -36), (812 + i * 13, -10), (800 + i * 13, -10)], KR,
                           f"{k}k{i}", w=2.2, parts=1))
    return "".join(o)


# ====================================================================== heads (neck base at origin, ~ -240 tall)
def _head(kind, k):
    o = []
    fierce = kind == "fierce"
    skin = mix(KR, CRIMSON, 0.28) if fierce else KR
    sh = mix(KR_SH, CRIMSON, 0.3) if fierce else KR_SH
    o.append(shape([(-20, -46), (-22, 6), (22, 6), (20, -46)], skin, k + "nk", w=3.4))
    if fierce:   # flame hair
        for i in range(11):
            a = math.radians(-180 + i * 18)
            bx, by = math.cos(a) * 54, -96 + math.sin(a) * 60
            tx, ty = math.cos(a) * 110, -100 + math.sin(a) * 120
            nx, ny = -math.sin(a) * 18, math.cos(a) * 18
            o.append(shape([(bx + nx, by + ny), (tx, ty), (bx - nx, by - ny)], FIRE if i % 2 else GOLD, f"{k}fl{i}", w=2.4))
    face = [(-40, -132), (-50, -100), (-48, -66), (-34, -38), (-10, -24), (10, -24), (34, -38), (48, -66), (50, -100),
            (42, -132), (0, -142)]
    o.append(shape(face, skin, k + "fc", w=4, parts=3))
    o.append(fill([(26, -88), (40, -94), (42, -78), (30, -72)], KR_LT, k + "lt", jit=0.5))
    if fierce:
        # brows like thunderheads, round blazing eyes, the maw
        o.append(ink([(-38, -112), (-20, -104), (-4, -94)], w=6, key=k + "bl"))
        o.append(ink([(4, -94), (22, -104), (40, -112)], w=6, key=k + "br"))
        for x in (-20, 20):
            o.append(shape(ellipse_pts(x, -88, 13, 11, 12), GOLD, f"{k}e{x}", w=3))
            o.append(disc(x, -88, 4, WHITE))
        o.append(fine([(-6, -112), (0, -122), (6, -112)], w=2, key=k + "th"))
        maw = [(-36, -66), (-14, -72), (14, -72), (36, -66), (32, -36), (14, -16), (-14, -16), (-32, -36)]
        o.append(shape(maw, mix(CRIMSON, INK, 0.62), k + "mw", w=3.6))
        for i in range(5):
            fx = -26 + i * 13
            o.append(fill([(fx - 5, -50), (fx + 5, -50), (fx, -36)], FIRE, f"{k}fi{i}", jit=0, op=0.9))
        o.append(fill(ellipse_pts(0, -40, 16, 9, 10), GOLD, k + "core", jit=0.4, op=0.8))
        for s in (-1, 1):
            o.append(shape([(s * 30, -68), (s * 20, -68), (s * 25, -44)], PALE, f"{k}fu{s}", w=2))
            o.append(shape([(s * 28, -20), (s * 18, -20), (s * 23, -40)], PALE, f"{k}fl{s}", w=2))
        o.append(teeth(-16, 16, -71, 7, 4, k + "tt"))
    else:
        o.append(ink([(-34, -106), (-20, -112), (-6, -106)], w=3.4, key=k + "bl"))
        o.append(ink([(8, -106), (22, -112), (36, -106)], w=3.2, key=k + "br"))
        o.append(eye(-18, -92, 13, k + "el", open_=0.55, look=(0, 0.2), white=GOLD, iris=WHITE))
        o.append(eye(20, -92, 12, k + "er", open_=0.55, look=(0, 0.2), white=GOLD, iris=WHITE))
        o.append(ink([(2, -90), (6, -72), (0, -66)], w=2.8, key=k + "ns", taper=0.3))
        o.append(ink([(-12, -50), (0, -44), (14, -50)], w=3, key=k + "mo"))
        o.append(fill([(-2, -128), (2, -128), (2, -112), (-2, -112)], CRIMSON, k + "tl", jit=0.1))
        # crowns: tall tiered gold, a few with a peacock eye
        cr = [(-46, -126), (-40, -170), (-26, -200), (0, -236), (26, -200), (40, -170), (46, -126)]
        o.append(shape(cr, GOLD, k + "cr", w=3.6))
        for i, y in enumerate((-160, -194)):
            hw = 38 - i * 12
            o.append(ink([(-hw, y), (0, y - 8), (hw, y)], w=2.4, key=f"{k}ct{i}"))
        o.append(shape(ellipse_pts(0, -176, 9, 11, 8), CRIMSON, k + "gm", w=2.4))
        o.append(shape([(-50, -136), (50, -136), (50, -118), (-50, -118)], GOLD, k + "cb", w=3))
        o.append(dots([(-44, -132), (44, -132), (44, -122), (-44, -122)], 8, k + "cd", rad=2.2, col=PALE))
        o.append(glint(16, -208, 8, k + "g"))
    # ears + earrings
    for s in (-1, 1):
        o.append(shape([(s * 48, -100), (s * 60, -102), (s * 60, -80), (s * 50, -72)], skin, f"{k}ea{s}", w=3))
        o.append(shape(ellipse_pts(s * 58, -56, 9, 13, 10), GOLD, f"{k}ku{s}", w=2.6))
    return "".join(o)


# ====================================================================== the body
def _torso_window(k, t):
    """The cosmos inside the torso (clipped)."""
    o = [poly([(-400, -1700), (400, -1700), (400, -950), (-400, -950)], COSMOS)]
    o.append(poly([(-400, -1700), (-100, -1700), (300, -950), (0, -950)], COSMOS_HI, 0.6))
    r = rng(k + "st")
    for i in range(140):
        x, y = r.uniform(-320, 320), r.uniform(-1650, -980)
        o.append(disc(x, y, r.uniform(1.6, 4), PALE if i % 5 else GOLD, round(0.6 + 0.4 * math.sin(t * 3 + i), 2)))
    for i in range(5):
        x, y = r.uniform(-220, 220), r.uniform(-1550, -1080)
        o.append(scroll(x, y, r.uniform(30, 60), f"{k}gx{i}", col=PALE, w=2.4, op=0.55, flip=1 if i % 2 else -1))
    # worlds
    o.append(shape(ellipse_pts(-120, -1420, 64, 64, 20), BLUE, k + "w1", w=3))
    o.append(fill([(-160, -1440), (-120, -1470), (-90, -1430), (-110, -1390), (-150, -1400)], mix(GOLD, PALE, 0.4), k + "w1l", jit=1))
    o.append(fill([(-100, -1380), (-70, -1400), (-66, -1370)], mix(GOLD, PALE, 0.4), k + "w1m", jit=0.5))
    o.append(shape(ellipse_pts(150, -1240, 46, 46, 16), GOLD, k + "w2", w=3))
    o.append(ink([(80, -1220), (150, -1250), (226, -1262)], w=3, key=k + "w2r", col=PALE))
    o.append(shape(ellipse_pts(-60, -1150, 26, 26, 12), PALE, k + "w3", w=2.6))
    # the sun at the navel
    o.append(fill(ellipse_pts(30, -1080, 80, 80, 20), mix(GOLD, PALE, 0.5), k + "sh", jit=0, op=0.5))
    o.append(shape(ellipse_pts(30, -1080, 46, 46, 18), GOLD, k + "sn", w=3))
    o.append(glint(14, -1096, 12, k + "sng"))
    # tiny mountains and an ocean line: the earth inside him
    o.append(fill([(-250, -1260), (-200, -1320), (-160, -1270), (-120, -1330), (-60, -1260)], mix(SKIN, PALE, 0.2), k + "mt", jit=1))
    o.append(dash_row([(-260, -1250), (-40, -1250)], k + "oc", dash=10, gap=8, w=2, col=PALE, op=0.7))
    return "".join(o)


TORSO = [(-330, -1560), (-180, -1620), (180, -1620), (330, -1560), (300, -1350), (232, -1150), (222, -1000),
         (-222, -1000), (-232, -1150), (-300, -1350)]


def _body(k, t):
    o = []
    # legs and pitambara
    for s in (-1, 1):
        o.append(shape([(s * 60, -60), (s * 190, -60), (s * 220, 0), (s * 40, 4)], KR, f"{k}ft{s}", w=3.6))
        o.append(shape([(s * 60, -70), (s * 190, -70), (s * 190, -50), (s * 60, -50)], GOLD, f"{k}an{s}", w=3))
    dh = [(-250, -1010), (250, -1010), (320, -520), (370, -90), (150, -60), (0, -110), (-150, -60), (-370, -90),
          (-320, -520)]
    o.append(shape(dh, GOLD, k + "dh", w=5, parts=3))
    o.append(poly([(40, -1000), (250, -1000), (370, -100), (180, -80)], mix(GOLD, CRIMSON, 0.25), 0.7))
    o.append(fill([(-370, -110), (-150, -80), (0, -130), (150, -80), (370, -110), (370, -90), (150, -60), (0, -110),
                   (-150, -60), (-370, -90)], CRIMSON, k + "hem", jit=0.6))
    for i in range(7):
        o.append(fine([(-180 + i * 60, -980), (-220 + i * 74, -140)], w=2.2, key=f"{k}pl{i}", op=0.5))
    o.append(ticks([(-300, -900), (300, -900), (330, -200), (-330, -200)], 40, k + "dt", length=10, w=2, col=FINE))
    # torso: blue skin rim around a window onto the cosmos
    o.append(shape(TORSO, KR, k + "tor", w=5, parts=3))
    win = [(x * 0.84, -1300 + (y + 1300) * 0.86) for x, y in TORSO]
    d = kit.pathd(catmull(win, True))
    o.append(f'<clipPath id="{k}cw"><path d="{d}"/></clipPath>')
    o.append(f'<g clip-path="url(#{k}cw)">{_torso_window(k, t)}</g>')
    o.append(outline(win, 3, k + "wo", parts=3))
    # garland, belt, gem
    loop = [(-250, -1580), (-300, -1300), (-260, -900), (-120, -620), (120, -620), (260, -900), (300, -1300), (250, -1580)]
    P, L = resample(catmull(loop), 40.0)
    for i, (x, y) in enumerate(P):
        o.append(shape(ellipse_pts(x, y, 15, 15, 10), CRIMSON if i % 3 else PALE, f"{k}gl{i}", w=2.4, parts=1))
        o.append(disc(x, y, 4, GOLD))
    o.append(shape([(-236, -1030), (236, -1030), (240, -990), (-240, -990)], GOLD, k + "bt", w=3.6))
    o.append(dots([(-226, -1024), (226, -1024), (226, -996), (-226, -996)], 18, k + "btd", rad=3.4, col=CRIMSON))
    o.append(shape([(-24, -1600), (0, -1636), (24, -1600), (0, -1566)], CRIMSON, k + "kau", w=3))
    o.append(glint(-4, -1606, 12, k + "kg"))
    # collar
    col = [(-200, -1620), (-120, -1570), (0, -1550), (120, -1570), (200, -1620), (120, -1596), (0, -1580), (-120, -1596)]
    o.append(shape(col, GOLD, k + "col", w=3.4))
    return "".join(o)


# ====================================================================== halo
def _sun(k):
    o = [fill(ellipse_pts(0, 0, 46, 46, 16), mix(GOLD, PALE, 0.5), k + "h", jit=0, op=0.5)]
    for i in range(8):
        a = math.radians(i * 45)
        o.append(fill([(math.cos(a - 0.2) * 26, math.sin(a - 0.2) * 26), (math.cos(a) * 52, math.sin(a) * 52),
                       (math.cos(a + 0.2) * 26, math.sin(a + 0.2) * 26)], GOLD, f"{k}r{i}", jit=0))
    o.append(shape(ellipse_pts(0, 0, 26, 26, 14), GOLD, k + "d", w=3))
    o.append(fill(ellipse_pts(-6, -6, 12, 12, 10), PALE, k + "c", jit=0))
    return "".join(o)


def _flame(k):
    o = [shape([(-30, 0), (-34, -40), (-18, -70), (-22, -104), (0, -84), (6, -128), (22, -86), (34, -50), (28, 0)],
               FIRE, k + "o", w=3)]
    o.append(fill([(-14, 0), (-16, -34), (-4, -56), (4, -88), (14, -50), (16, 0)], GOLD, k + "i", jit=0.5))
    o.append(fill([(-5, 0), (-4, -22), (2, -38), (6, -18), (6, 0)], PALE, k + "c", jit=0.3, op=0.8))
    return "".join(o)


@functools.lru_cache(maxsize=16)
def defs(line):
    old = kit.LINE[0]
    kit.LINE[0] = line
    try:
        o = ["<defs>"]
        for it in ITEMS:
            o.append(f'<g id="vw_arm_{it}">{_arm(it, "vwa" + it)}</g>')
        o.append(f'<g id="vw_head_s">{_head("serene", "vwhs")}</g>')
        o.append(f'<g id="vw_head_f">{_head("fierce", "vwhf")}</g>')
        import cast
        o.append(f'<g id="vw_head_k">{cast.k_head("divine", "vwhk")}</g>')
        o.append(f'<g id="vw_sun">{_sun("vwsun")}</g>')
        o.append(f'<g id="vw_flame">{_flame("vwfl")}</g>')
        o.append("</defs>")
        return "".join(o)
    finally:
        kit.LINE[0] = old


def use(name, x=0.0, y=0.0, rot=0.0, sc=1.0, sx=None, op=1.0):
    sxv = sc if sx is None else sx
    o = f' opacity="{op:.3f}"' if op < 1 else ""
    return f'<use href="#{name}" transform="translate({x:.1f},{y:.1f}) rotate({rot:.2f}) scale({sxv:.3f},{sc:.3f})"{o}/>'


@functools.lru_cache(maxsize=64)
def _body_cached(line, tq):
    old = kit.LINE[0]
    kit.LINE[0] = line
    try:
        return _body("vwb", tq)
    finally:
        kit.LINE[0] = old


def _pop(t, t0, dur=0.35):
    if t < t0:
        return 0.0
    u = (t - t0) / dur
    if u >= 1:
        return 1.0 + 0.12 * math.exp(-6 * (u - 1)) * math.sin(10 * (u - 1))
    return u * u * (3 - 2 * u) * 1.08


def form(t, body=1.0, fan=1.0, heads=1.0, halo=1.0, flames=1.0, line=1.0):
    """The whole form (local coords). Each control is 0..1; heads staggers the tiers, halo grows the rings."""
    line = round(line, 2)
    o = [defs(line)]
    cx, cy = HALO_C
    # --- halo: rays, glow disc, flame ring, sun rings
    if halo > 0:
        hs = halo
        rot = t * 4
        for i in range(28):
            a = math.radians(rot + i * 360 / 28)
            da = math.radians(360 / 28 * 0.3)
            r0, r1 = 300 * hs, 1350 * hs
            o.append(poly([(cx + math.cos(a - da * 0.3) * r0, cy + math.sin(a - da * 0.3) * r0),
                           (cx + math.cos(a - da) * r1, cy + math.sin(a - da) * r1),
                           (cx + math.cos(a + da) * r1, cy + math.sin(a + da) * r1),
                           (cx + math.cos(a + da * 0.3) * r0, cy + math.sin(a + da * 0.3) * r0)],
                          mix(GOLD, PALE, 0.45), round(0.2 * halo, 3)))
        o.append(fill(ellipse_pts(cx, cy, 760 * hs, 760 * hs, 48), mix(GOLD, PALE, 0.55), "vwgd", jit=0, op=round(0.4 * halo, 3)))
        o.append(fill(ellipse_pts(cx, cy, 560 * hs, 560 * hs, 48), mix(GOLD, PALE, 0.75), "vwgd2", jit=0, op=round(0.35 * halo, 3)))
        if flames > 0:
            n = 44
            for i in range(n):
                a = math.radians(-t * 9 + i * 360 / n)
                r = 900 * hs
                fl = 0.75 + 0.25 * math.sin(t * 7 + i * 1.7)
                o.append(use("vw_flame", cx + math.cos(a) * r, cy + math.sin(a) * r, math.degrees(a) + 90,
                             1.6 * fl * flames))
        ring = ellipse_pts(cx, cy, 840 * hs, 840 * hs, 64)
        ring2 = ellipse_pts(cx, cy, 800 * hs, 800 * hs, 64)
        o.append(f'<path d="M{" L".join(f"{x:.1f},{y:.1f}" for x, y in ring)}Z M{" L".join(f"{x:.1f},{y:.1f}" for x, y in ring2[::-1])}Z" fill="{GOLD}" fill-opacity="{halo:.3f}"/>')
        for i, (rr, n, s) in enumerate(((1060, 22, 1.5), (700, 30, 1.0))):
            for j in range(n):
                a = math.radians(t * (6 if i else -5) + j * 360 / n + i * 7)
                tw = 0.85 + 0.15 * math.sin(t * 5 + j * 2.1 + i)
                o.append(use("vw_sun", cx + math.cos(a) * rr * hs, cy + math.sin(a) * rr * hs, 0, s * tw * min(1, halo * 1.3)))
    # --- arms: fan from folded (all up) to open
    if fan > 0:
        n = 16
        for side in (-1, 1):
            for i in range(n):
                tgt = -84 + i * (150 / (n - 1))                    # -84 (up) .. 66 (down-out)
                ang = -90 + (tgt + 90) * fan + 3 * math.sin(t * 1.3 + i * 0.7 + side)
                sx0 = SHOULDER[0] - i * 6
                sy0 = SHOULDER[1] + i * 16
                it = ITEMS[(i * 3 + (0 if side > 0 else 4)) % len(ITEMS)]
                sc = (0.86 + 0.14 * (i % 3) / 2) * min(1.0, fan * 1.5)
                if side > 0:
                    o.append(use(f"vw_arm_{it}", sx0, sy0, ang, sc))
                else:
                    o.append(f'<use href="#vw_arm_{it}" transform="translate({-sx0:.1f},{sy0:.1f}) scale(-1,1) '
                             f'rotate({ang:.2f}) scale({sc:.3f})"/>')
    # --- back ring of small heads, then tiers, then fierce, then the centre
    if heads > 0:
        ring = [(math.cos(math.radians(a)) * 600, -1880 + math.sin(math.radians(a)) * 520) for a in range(-160, -19, 20)]
        for i, (x, y) in enumerate(ring):
            p = _pop(heads * 2.2, 0.9 + i * 0.05)
            if p > 0:
                o.append(use("vw_head_s", x, y, (x / 600) * 14, 1.05 * p))
        tiers = [((0, -2250), 1.5), ((-230, -2160), 1.4), ((230, -2160), 1.4), ((-450, -1960), 1.55), ((450, -1960), 1.55)]
        for i, ((x, y), s) in enumerate(tiers):
            p = _pop(heads * 2.2, 0.45 + i * 0.08)
            if p > 0:
                o.append(use("vw_head_s", x, y, x / 40, s * p))
    if body > 0:
        o.append(f'<g opacity="{body:.3f}">' if body < 1 else "<g>")
        o.append(_body_cached(line, round(t * 2) / 2))
        o.append("</g>")
    if heads > 0:
        for i, (x, y) in enumerate(FIERCE):
            p = _pop(heads * 2.2, 0.2 + i * 0.1)
            if p > 0:
                o.append(use("vw_head_f", x, y, (-8 if x < 0 else 8), FIERCE_S * p))
        o.append(use("vw_head_k", HEAD_C[0], HEAD_C[1], 0, 2.6 * min(1.0, 0.4 + heads * 1.5) if heads < 1 else 2.6))
    return "".join(o)


def mouth_local(i):
    """Centre of fierce head i's maw in form-local coords."""
    x, y = FIERCE[i]
    rot = math.radians(-8 if x < 0 else 8)
    mx, my = MOUTH_OFF
    return (x + FIERCE_S * (mx * math.cos(rot) - my * math.sin(rot)), y + FIERCE_S * (mx * math.sin(rot) + my * math.cos(rot)))
