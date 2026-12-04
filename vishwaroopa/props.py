"""Props: the chariot (side view, facing right), four horses, the monkey flag, far figures and army pieces."""
import math

from kit import (INK, FINE, ink, fine, fill, shape, outline, ticks, dots, dash_row, ellipse_pts, disc, eye, g,
                 scroll, medallion, poly, catmull, resample)
from palette import (BLUE, SKIN, SKIN_SH, SKIN_LT, PALE, GOLD, CRIMSON, WHITE, HAIR, SHADE, SHADE_DK, DUST, mix)
from cast import glint

WHEEL_C = (-40, -210)
WHEEL_R = 210
FLOOR = -240
WALL_TOP = -540


# ====================================================================== chariot
def wheel(rot=0.0, key="wh"):
    o = []
    cx, cy = WHEEL_C
    R = WHEEL_R
    outer = ellipse_pts(cx, cy, R, R, 40)
    inner = ellipse_pts(cx, cy, R - 30, R - 30, 40)
    o.append(f'<path d="M{" L".join(f"{x:.1f},{y:.1f}" for x, y in outer)}Z M{" L".join(f"{x:.1f},{y:.1f}" for x, y in inner[::-1])}Z" fill="{GOLD}"/>')
    o.append(outline(outer, 4.2, key + "ro", parts=3))
    o.append(outline(inner, 3.0, key + "ri", parts=3))
    for i in range(12):
        a = math.radians(rot + i * 30)
        p0 = (cx + math.cos(a) * 34, cy + math.sin(a) * 34)
        p1 = (cx + math.cos(a) * (R - 28), cy + math.sin(a) * (R - 28))
        nx, ny = -math.sin(a) * 6, math.cos(a) * 6
        sp = [(p0[0] + nx, p0[1] + ny), (p1[0] + nx * 1.3, p1[1] + ny * 1.3), (p1[0] - nx * 1.3, p1[1] - ny * 1.3),
              (p0[0] - nx, p0[1] - ny)]
        o.append(shape(sp, mix(GOLD, CRIMSON, 0.55), f"{key}sp{i}", w=2.4, parts=1, jit=0))
        # rim studs turn with the wheel
        sx, sy = cx + math.cos(a + 0.26) * (R - 15), cy + math.sin(a + 0.26) * (R - 15)
        o.append(disc(sx, sy, 4.5, CRIMSON))
    o.append(shape(ellipse_pts(cx, cy, 40, 40, 14), CRIMSON, key + "hub", w=3.4))
    o.append(shape(ellipse_pts(cx, cy, 16, 16, 10), GOLD, key + "hb2", w=2.4))
    o.append(glint(cx - 60, cy - R + 16, 10, key + "g"))
    return "".join(o)


def chariot_back(key="chb", flag_t=0.0, still=False, emblem="monkey"):
    """Behind the riders: far wall, flag pole and the monkey flag."""
    o = []
    o.append(shape([(-236, FLOOR), (250, FLOOR), (262, WALL_TOP + 40), (-232, WALL_TOP + 30)], SHADE_DK, key + "fw",
                   w=3))
    # pole
    o.append(shape([(-214, FLOOR), (-200, FLOOR), (-198, -1320), (-212, -1320)], mix(GOLD, CRIMSON, 0.4), key + "pole",
                   w=3))
    o.append(shape(ellipse_pts(-205, -1334, 14, 14, 10), GOLD, key + "fin", w=2.6))
    o.append(glint(-209, -1338, 8, key + "fg"))
    # flag: crimson pennant, waving
    t = flag_t
    pts_top, pts_bot = [], []
    for i in range(9):
        u = i / 8
        x = -198 + u * 300
        wave = math.sin(u * 5 - t * 7) * 22 * u
        pts_top.append((x, -1300 + wave - u * 10))
        pts_bot.append((x, -1300 + 170 * (1 - u * 0.6) + wave + u * 6))
    fl = pts_top + pts_bot[::-1]
    o.append(shape(fl, CRIMSON, key + "fl", w=3.4, parts=3, jit=0.6))
    ex = -198 + 0.36 * 300
    ey = -1300 + 78 + math.sin(0.36 * 5 - t * 7) * 22 * 0.36
    if emblem == "pot":    # Drona: the kamandalu, a gold water pot
        o.append(shape(ellipse_pts(ex, ey + 10, 30, 26, 14), GOLD, key + "pot", w=2.8))
        o.append(shape([(ex - 12, ey - 14), (ex + 12, ey - 14), (ex + 10, ey - 30), (ex - 10, ey - 30)], GOLD,
                       key + "pn", w=2.4))
        o.append(ink([(ex + 26, ey + 2), (ex + 44, ey - 14), (ex + 52, ey - 12)], w=3, key=key + "sp", col=GOLD))
        o.append(ink([(ex - 26, ey + 6), (ex - 18, ey + 6)], w=2, key=key + "pl"))
        o.append(dash_row([pts_bot[0], pts_bot[4], pts_bot[8]], key + "fd", dash=6, gap=6, w=1.6, col=GOLD))
        return "".join(o)
    # emblem: gold monkey face in a ring
    o.append(shape(ellipse_pts(ex, ey, 40, 40, 14), GOLD, key + "em", w=2.8))
    o.append(shape(ellipse_pts(ex, ey + 4, 26, 24, 12), mix(GOLD, CRIMSON, 0.45), key + "mf", w=2.2))
    o.append(fill(ellipse_pts(ex, ey + 12, 15, 10, 10), PALE, key + "mz", jit=0.2))
    o.append(disc(ex - 9, ey - 2, 3.4, INK) + disc(ex + 9, ey - 2, 3.4, INK))
    o.append(ink([(ex - 6, ey + 14), (ex, ey + 17), (ex + 6, ey + 14)], w=2, key=key + "mm"))
    for s in (-1, 1):
        o.append(shape(ellipse_pts(ex + s * 30, ey - 2, 8, 10, 8), mix(GOLD, CRIMSON, 0.45), f"{key}me{s}", w=2))
    o.append(dash_row([pts_bot[0], pts_bot[4], pts_bot[8]], key + "fd", dash=6, gap=6, w=1.6, col=GOLD))
    return "".join(o)


def chariot_front(key="chf", wheel_rot=0.0):
    """In front of the riders: the side panel with its prow, and the near wheel."""
    o = []
    panel = [(-240, FLOOR + 10), (262, FLOOR + 10), (300, -330), (330, -470), (360, -560), (340, -600), (300, -560),
             (264, WALL_TOP), (-200, WALL_TOP), (-242, -500)]
    o.append(shape(panel, CRIMSON, key + "pn", w=4.2, parts=3))
    # light plane on the panel (hard diagonal)
    o.append(poly([(-30, WALL_TOP + 4), (262, WALL_TOP + 4), (290, -380), (120, -380)], mix(CRIMSON, PALE, 0.25), 0.8))
    # gold borders
    o.append(shape([(-240, -300), (290, -300), (296, -270), (-240, -270)], GOLD, key + "gb", w=3))
    o.append(shape([(-206, WALL_TOP - 4), (264, WALL_TOP - 4), (266, WALL_TOP + 22), (-208, WALL_TOP + 22)], GOLD,
                   key + "gt", w=3))
    o.append(dash_row([(-200, WALL_TOP + 9), (260, WALL_TOP + 9)], key + "gtd", dash=6, gap=6, w=1.6, col=CRIMSON))
    for i in range(4):
        x = -150 + i * 110
        o.append(medallion(x, -410, 30, f"{key}md{i}", GOLD, petals=8))
        o.append(scroll(x + 48, -440, 10, f"{key}sc{i}", w=1.8, col=GOLD))
        o.append(scroll(x + 48, -380, 10, f"{key}sd{i}", w=1.8, col=GOLD, flip=-1))
    # prow curl
    o.append(ink([(300, -560), (342, -606), (370, -580), (352, -548), (332, -566)], w=4.4, key=key + "pc", col=INK))
    o.append(shape(ellipse_pts(352, -575, 12, 12, 8), GOLD, key + "pcg", w=2.4))
    o.append(glint(360, -590, 8, key + "pgl"))
    # axle beam + shaft to the horses
    o.append(shape([(262, -320), (640, -372), (640, -354), (262, -298)], mix(GOLD, CRIMSON, 0.4), key + "sh", w=3))
    o.append(dash_row([(270, -310), (630, -362)], key + "shd", dash=8, gap=10, w=1.5, col=GOLD))
    o.append(ticks([(-230, -290), (280, -290), (280, -250), (-230, -250)], 10, key + "tk", length=7, w=1.8,
                   col=FINE))
    o.append(wheel(wheel_rot, key + "w"))
    return "".join(o)


# ====================================================================== horses
def _leg(x, y, a1, a2, key, col, L1=112, L2=118):
    r1 = math.radians(a1)
    kx, ky = x + math.sin(r1) * L1, y + math.cos(r1) * L1
    r2 = math.radians(a1 + a2)
    hx, hy = kx + math.sin(r2) * L2, ky + math.cos(r2) * L2
    o = []
    for (p, q, w0, w1, k) in (((x, y), (kx, ky), 18, 11, "u"), ((kx, ky), (hx, hy), 10, 8, "l")):
        dx, dy = q[0] - p[0], q[1] - p[1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        pts = [(p[0] + nx * w0, p[1] + ny * w0), (q[0] + nx * w1, q[1] + ny * w1), (q[0] - nx * w1, q[1] - ny * w1),
               (p[0] - nx * w0, p[1] - ny * w0)]
        o.append(shape(pts, col, key + k, w=3, parts=1))
    hoof = [(hx - 11, hy - 4), (hx + 13, hy - 4), (hx + 15, hy + 12), (hx - 11, hy + 12)]
    o.append(shape(hoof, INK, key + "hf", w=2, parts=1))
    return "".join(o)


def horse(key="hs", phase=0.0, gallop=0.0, tone=0.0, wind=0.0, head_bob=0.0):
    """Profile horse facing +x, origin on the ground under the body. gallop 0..1 blends the run cycle in."""
    col = mix(PALE, SHADE, tone)
    sh = mix(PALE, SHADE, min(1, tone + 0.45))
    o = []
    p = phase * 2 * math.pi
    gl = gallop
    # far legs first
    o.append(_leg(110, -230, 8 + gl * 40 * math.sin(p + 1.2), -6 - gl * 50 * max(0, math.sin(p + 2.2)), key + "lf2", sh))
    o.append(_leg(-130, -230, -4 + gl * 38 * math.sin(p + 3.6), 8 + gl * 40 * max(0, math.sin(p + 4.4)), key + "lb2", sh))
    # tail
    tw = wind * 30 + gl * 25
    tail = [(-170, -330), (-222 - tw, -300), (-254 - tw * 1.3, -230), (-236 - tw, -190), (-210 - tw * 0.6, -236),
            (-176, -296)]
    o.append(shape(tail, mix(PALE, GOLD, 0.25), key + "tl", w=3))
    # body
    bob = gl * 10 * math.sin(p * 2)
    body = [(-176, -320 + bob), (-120, -350 + bob), (40, -344 + bob), (120, -360 + bob), (156, -320 + bob),
            (150, -250 + bob), (100, -214 + bob), (-110, -214 + bob), (-170, -250 + bob)]
    o.append(shape(body, col, key + "bd", w=4, parts=3))
    o.append(poly([(-160, -260 + bob), (140, -260 + bob), (110, -218 + bob), (-110, -218 + bob)], sh, 0.7))
    # saddle cloth and harness
    o.append(shape([(-60, -346 + bob), (40, -344 + bob), (50, -236 + bob), (-70, -240 + bob)], CRIMSON, key + "sc", w=3))
    o.append(dash_row([(-66, -252 + bob), (46, -248 + bob)], key + "scd", dash=5, gap=4, w=1.6, col=GOLD))
    o.append(medallion(-10, -296 + bob, 16, key + "scm", GOLD, petals=6))
    # neck + head
    hb = head_bob + gl * 8 * math.sin(p * 2 + 0.6)
    neck = [(70, -340 + bob), (120, -470 + hb), (176, -540 + hb), (214, -520 + hb), (190, -440 + hb),
            (156, -300 + bob)]
    o.append(shape(neck, col, key + "nk", w=4))
    head = [(170, -548 + hb), (206, -560 + hb), (250, -520 + hb), (292, -460 + hb), (296, -440 + hb),
            (272, -426 + hb), (236, -450 + hb), (196, -486 + hb)]
    o.append(shape(head, col, key + "hd", w=4))
    o.append(fill([(260, -470 + hb), (292, -458 + hb), (288, -440 + hb), (264, -446 + hb)], sh, key + "mz", jit=0.4))
    o.append(disc(282, -452 + hb, 3.2, INK))
    o.append(eye(220, -516 + hb, 8, key + "ey", open_=0.9, look=(0.6, 0)))
    for i, ex in enumerate((190, 204)):
        o.append(shape([(ex - 8, -548 + hb), (ex - 2, -590 + hb), (ex + 8, -550 + hb)], col, f"{key}er{i}", w=2.6))
    # mane
    mw = wind * 16 + gl * 14
    mane = [(176, -548 + hb), (150, -520 + hb), (120, -476 + hb), (84, -396 + bob), (60, -350 + bob),
            (52 - mw, -380 + bob), (86 - mw, -440 + hb), (118 - mw * 0.6, -500 + hb), (150 - mw * 0.3, -556 + hb)]
    o.append(shape(mane, mix(PALE, GOLD, 0.25), key + "mn", w=3))
    for i in range(4):
        o.append(fine([(150 - i * 22, -540 + hb + i * 40), (120 - i * 22 - mw, -520 + hb + i * 44)], w=1.4,
                      key=f"{key}mf{i}", op=0.6))
    # plume + bridle
    o.append(shape([(196, -560 + hb), (184, -640 + hb), (206, -664 + hb), (218, -630 + hb), (210, -566 + hb)],
                   CRIMSON, key + "pl", w=2.6))
    o.append(ink([(200, -540 + hb), (238, -490 + hb), (276, -440 + hb)], w=3, key=key + "br", col=GOLD))
    o.append(ink([(150, -480 + hb), (186, -470 + hb), (230, -470 + hb)], w=3, key=key + "br2", col=GOLD))
    o.append(dash_row([(84, -330 + bob), (150, -320 + bob)], key + "ch", dash=6, gap=5, w=2.2, col=GOLD))
    # near legs
    o.append(_leg(90, -230 + bob, -6 + gl * 44 * math.sin(p), 4 - gl * 54 * max(0, math.sin(p + 1.0)), key + "lf1", col))
    o.append(_leg(-110, -230 + bob, 6 + gl * 40 * math.sin(p + 2.6), 6 + gl * 44 * max(0, math.sin(p + 3.4)), key + "lb1", col))
    return "".join(o)


def team(t, key="tm", gallop=0.0, wind=0.0, frozen=False):
    """Four horses, back ones higher and in shade. Origin = ground under the nearest horse."""
    o = []
    for i in (3, 2, 1, 0):
        ph = (t * 1.6 + i * 0.23) if gallop > 0 else 0.0
        hb = 0 if frozen else 6 * math.sin(t * 2.2 + i * 1.3)
        o.append(g(horse(f"{key}{i}", ph % 1.0, gallop, tone=0.16 * i, wind=wind, head_bob=hb), 30 * i, -26 * i))
    return "".join(o)


# ====================================================================== far figures
def elder(kind="bhishma", key="eld", arm=0.0, blink=False):
    """A distant elder warrior on foot (rig-free, ~720 tall, origin at the feet).
    bhishma: white hair and beard, white robes. drona: grey beard, topknot, saffron robes, bow."""
    o = []
    robe = PALE if kind == "bhishma" else GOLD
    trim = GOLD if kind == "bhishma" else CRIMSON
    hairc = WHITE if kind == "bhishma" else mix(PALE, SHADE, 0.55)
    # body
    rb = [(-70, -640), (70, -640), (96, -300), (110, -20), (-110, -20), (-96, -300)]
    o.append(shape(rb, robe, key + "rb", w=4, parts=3))
    o.append(poly([(10, -630), (70, -630), (100, -30), (30, -30)], mix(robe, SHADE, 0.35), 0.8))
    o.append(dash_row([(-108, -40), (108, -40)], key + "rt", dash=7, gap=5, w=2, col=trim))
    o.append(shape([(-72, -470), (72, -470), (74, -446), (-74, -446)], trim, key + "bl", w=3))
    # arms
    o.append(shape([(-70, -630), (-96, -600), (-110, -420), (-86, -410), (-70, -560)], robe, key + "ab", w=3))
    o.append(shape(ellipse_pts(-98, -404, 16, 18, 10), SKIN, key + "hb", w=2.6))
    ang = -arm * 120
    fa = [(0, 0), (26, 0), (26, 200), (0, 200)]
    o.append(g(shape(fa, robe, key + "af", w=3) + shape(ellipse_pts(13, 214, 16, 18, 10), SKIN, key + "hf", w=2.6),
               70, -620, ang))
    if kind == "drona":
        o.append(ink([(-130, -760), (-150, -400), (-130, -60)], w=7, key=key + "bow", col=BLUE))
        o.append(fine([(-130, -760), (-120, -60)], w=1.6, key=key + "bs"))
    # head
    hx, hy = 0, -640
    o.append(shape([(-16, -10), (16, -10), (16, 10), (-16, 10)], SKIN, key + "nk", w=2.6))
    face = [(-38, -100), (-44, -70), (-38, -40), (-16, -20), (16, -20), (38, -40), (44, -70), (38, -100), (0, -110)]
    o.append(g(shape(face, SKIN, key + "fc", w=3.6), hx, hy))
    beard = [(-40, -50), (-36, -12), (-20, 40), (0, 70), (20, 40), (36, -12), (40, -50), (20, -34), (0, -30),
             (-20, -34)]
    o.append(g(shape(beard, hairc, key + "bd", w=3), hx, hy))
    for i in range(4):
        o.append(g(fine([(-20 + i * 13, -30), (-16 + i * 11, 40)], w=1.4, key=f"{key}bf{i}", op=0.5), hx, hy))
    o.append(g(ink([(-24, -48), (-6, -44), (0, -40), (6, -44), (24, -48)], w=3.2, key=key + "ms", col=hairc), hx, hy))
    if blink:
        o.append(g(ink([(-24, -74), (-10, -70)], w=2.6, key=key + "e1") + ink([(8, -70), (22, -74)], w=2.6, key=key + "e2"), hx, hy))
    else:
        o.append(g(eye(-16, -72, 9, key + "e1", open_=0.7) + eye(16, -72, 8, key + "e2", open_=0.7), hx, hy))
    o.append(g(ink([(-28, -86), (-10, -90)], w=3, key=key + "b1", col=hairc) + ink([(8, -90), (26, -86)], w=3,
                                                                                  key=key + "b2", col=hairc), hx, hy))
    o.append(g(ink([(2, -78), (6, -60), (0, -56)], w=2.4, key=key + "ns"), hx, hy))
    if kind == "bhishma":
        hr = [(-42, -96), (-30, -126), (0, -136), (30, -126), (42, -96), (50, -40), (36, -60), (34, -96), (-34, -96),
              (-36, -60), (-50, -40)]
        o.append(g(shape(hr, hairc, key + "hr", w=3), hx, hy))
        o.append(g(shape([(-40, -112), (40, -112), (38, -98), (-38, -98)], GOLD, key + "cr", w=2.6), hx, hy))
    else:
        o.append(g(shape([(-38, -96), (0, -124), (38, -96), (30, -104), (0, -112), (-30, -104)], hairc, key + "hr", w=3), hx, hy))
        o.append(g(shape(ellipse_pts(0, -146, 20, 24, 10), hairc, key + "tk", w=3), hx, hy))
        o.append(g(shape([(-20, -128), (20, -128), (18, -118), (-18, -118)], GOLD, key + "tb", w=2.4), hx, hy))
    return "".join(o)


def soldier(key, side="k", spear=True, s=1.0):
    """A small army figure (~110 tall), origin at the feet. side k (Kaurava) or p (Pandava)."""
    tun = BLUE if side == "k" else CRIMSON
    o = []
    o.append(shape([(-14, -70), (14, -70), (18, -24), (-18, -24)], tun, key + "t", w=2.4, parts=1))
    o.append(shape([(-10, -24), (-4, -24), (-4, 0), (-10, 0)], SKIN_SH, key + "l1", w=2, parts=1))
    o.append(shape([(4, -24), (10, -24), (10, 0), (4, 0)], SKIN_SH, key + "l2", w=2, parts=1))
    o.append(shape(ellipse_pts(0, -82, 11, 12, 8), SKIN, key + "h", w=2.2, parts=1))
    o.append(shape([(-12, -86), (0, -104), (12, -86)], GOLD, key + "hm", w=2, parts=1))
    if spear:
        o.append(ink([(16, -20), (22, -150)], w=2.4, key=key + "sp", col=mix(GOLD, CRIMSON, 0.5)))
        o.append(fill([(18, -150), (22, -170), (26, -150)], PALE, key + "st", jit=0))
    o.append(shape(ellipse_pts(-14, -50, 12, 16, 8), GOLD if side == "k" else PALE, key + "sh", w=2, parts=1))
    return "".join(o)


def elephant(key="el", side="k"):
    """Distant war elephant, facing -x (toward the field centre) for Kaurava, +x for Pandava; origin at feet."""
    cl = mix(SHADE, PALE, 0.2)
    o = []
    body = [(-160, -260), (-100, -330), (60, -330), (130, -280), (140, -160), (110, -110), (-120, -110),
            (-160, -170)]
    o.append(shape(body, cl, key + "b", w=3.6))
    for i, x in enumerate((-120, -60, 50, 100)):
        o.append(shape([(x - 20, -130), (x + 20, -130), (x + 18, 0), (x - 18, 0)], cl, f"{key}l{i}", w=3, parts=1))
    head = [(-150, -300), (-220, -320), (-260, -260), (-250, -180), (-270, -80), (-246, -60), (-226, -160),
            (-200, -200), (-160, -200)]
    o.append(shape(head, cl, key + "h", w=3.6))
    o.append(shape([(-210, -310), (-170, -330), (-150, -250), (-190, -230)], mix(cl, SHADE_DK, 0.4), key + "ea", w=2.6))
    o.append(ink([(-236, -230), (-280, -200), (-290, -220)], w=4, key=key + "tk", col=PALE))
    o.append(disc(-232, -280, 4, INK))
    o.append(shape([(-90, -330), (70, -330), (80, -230), (-100, -230)], CRIMSON if side == "k" else GOLD, key + "cp",
                   w=3))
    o.append(dash_row([(-96, -246), (76, -246)], key + "cpd", dash=6, gap=5, w=1.8, col=PALE))
    o.append(shape([(-60, -330), (40, -330), (30, -420), (-50, -420)], GOLD, key + "hw", w=3))
    o.append(shape([(-56, -420), (36, -420), (-10, -470)], CRIMSON, key + "hr", w=2.6))
    if side == "p":
        return g("".join(o), 0, 0, 0, 1, 0, 0, sx=-1)
    return "".join(o)


def banner(x, y, h, t, key, col, still=False):
    """Pole with a waving triangular pennant (world coords)."""
    o = [ink([(x, y), (x + 2, y - h)], w=3.2, key=key + "p", col=INK)]
    tt = 0 if still else t
    top, bot = [], []
    for i in range(7):
        u = i / 6
        wv = math.sin(u * 4 - tt * 6 + x * 0.01) * 14 * u
        top.append((x + 2 + u * 120, y - h + wv + u * 8))
        bot.append((x + 2 + u * 120, y - h + 70 * (1 - u) + wv + u * 8))
    o.append(shape(top + bot[::-1], col, key + "f", w=2.6, parts=1, jit=0.4))
    return "".join(o)
