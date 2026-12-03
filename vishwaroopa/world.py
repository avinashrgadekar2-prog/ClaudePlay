"""Kurukshetra: sky, distant hills and armies, the field with both front lines, foreground dust.
Two modes: day (pale blue sky, warm lit sand, blue-violet shadow) and cosmos (deep blue void with stars,
lit salmon / shadow cobalt ground). Static parts are rasterised once per mode; living parts are drawn per frame.
"""
import math

from kit import (INK, FINE, ink, fine, fill, shape, outline, ticks, dots, dash_row, ellipse_pts, disc, g, poly,
                 scroll, rng, densify)
from palette import (BLUE, SKIN, PALE, GOLD, CRIMSON, WHITE, DAY_SKY, DAY_SKY_HI, SHADE, SHADE_DK, SAND, SAND_HI,
                     DUST, COSMOS, COSMOS_HI, FIRE, mix)
import props as P

SW = 3200
TOP, BOT = -5600, 1800
GROUND = 300          # where the field meets the hills (mid plane)


def tones(mode):
    if mode == "day":
        return dict(sky=DAY_SKY, sky_hi=DAY_SKY_HI, lit=SAND, lit_hi=SAND_HI, sh=SHADE, sh_dk=SHADE_DK,
                    hill=mix(SHADE, DAY_SKY, 0.45), hill2=mix(SHADE, DAY_SKY, 0.2))
    return dict(sky=COSMOS, sky_hi=COSMOS_HI, lit=mix(SKIN, PALE, 0.15), lit_hi=mix(SKIN, PALE, 0.45),
                sh=mix(BLUE, INK, 0.1), sh_dk=mix(BLUE, INK, 0.35), hill=mix(BLUE, INK, 0.2),
                hill2=mix(BLUE, INK, 0.4))


# ====================================================================== sky (depth 0.2)
def sky(mode, t, op=1.0):
    T = tones(mode)
    o = [poly([(-4000, -6000), (7000, -6000), (7000, 4000), (-4000, 4000)], T["sky"])]
    # hard diagonal bands of the second tone
    for i in range(6):
        x0 = -2600 + i * 1500
        o.append(poly([(x0, -6000), (x0 + 650, -6000), (x0 + 2700, 4000), (x0 + 2050, 4000)], T["sky_hi"], 0.55))
    if mode == "day":
        # the sun with a pale halo and a glint
        sx, sy = 2050, -520
        o.append(fill(ellipse_pts(sx, sy, 300, 300, 40), PALE, "sunh2", jit=0, op=0.25))
        o.append(fill(ellipse_pts(sx, sy, 200, 200, 32), PALE, "sunh", jit=0, op=0.45))
        o.append(shape(ellipse_pts(sx, sy, 120, 120, 28), mix(GOLD, PALE, 0.55), "sun", w=4))
        o.append(P.glint(sx - 40, sy - 40, 22, "sung") if hasattr(P, "glint") else "")
        # clouds: flat pale shapes with an ink lip, drifting
        CL = [(1500, -700, 420), (2500, -300, 360), (900, -150, 300), (1900, 80, 480), (1200, 260, 380),
              (2700, 330, 300), (600, -900, 340), (2300, -1100, 400)]
        for i, (cx0, cy, w) in enumerate(CL):
            cx = cx0 + t * (8 + i % 3 * 3)
            c = [(cx - w, cy), (cx - w * 0.7, cy - 50), (cx - w * 0.3, cy - 90), (cx + w * 0.1, cy - 70),
                 (cx + w * 0.5, cy - 100), (cx + w * 0.9, cy - 40), (cx + w, cy)]
            o.append(fill(c, WHITE, f"cl{i}", jit=2, op=0.92))
            o.append(poly([(cx - w * 0.9, cy), (cx + w, cy), (cx + w * 0.8, cy - 30), (cx - w * 0.6, cy - 24)],
                          mix(WHITE, SHADE, 0.35), 0.8))
            o.append(fine(c, w=2.2, key=f"cll{i}", op=0.4))
        # vultures circling high
        for i in range(5):
            a = t * 0.5 + i * 1.3
            bx, by = 1300 + i * 260 + math.cos(a) * 140, -900 - i * 120 + math.sin(a) * 50
            f = math.sin(t * 6 + i) * 10
            o.append(ink([(bx - 30, by + f), (bx - 12, by - 4), (bx, by), (bx + 12, by - 4), (bx + 30, by + f)], w=3,
                         key=f"vu{i}"))
    else:
        r = rng("stars")
        for i in range(420):
            x, y = r.uniform(-2500, 5500), r.uniform(-5500, 2500)
            tw = 0.55 + 0.45 * math.sin(t * r.uniform(1, 4) + i)
            o.append(disc(x, y, r.uniform(1.6, 4.2), PALE if i % 4 else GOLD, round(tw, 2)))
        for i in range(12):
            x, y = r.uniform(-1500, 4500), r.uniform(-5000, 1500)
            o.append(scroll(x, y, r.uniform(60, 160), f"neb{i}", col=PALE if i % 2 else CRIMSON, w=3, op=0.35,
                            flip=1 if i % 3 else -1))
        for i in range(6):
            x, y = r.uniform(-1500, 4500), r.uniform(-5000, 1500)
            rad = r.uniform(140, 320)
            o.append(fill(ellipse_pts(x, y, rad, rad * 0.4, 20, r.uniform(-0.6, 0.6)), mix(COSMOS_HI, CRIMSON, 0.3),
                          f"nb{i}", jit=4, op=0.35))
    s = "".join(o)
    return s if op >= 1 else f'<g opacity="{op:.3f}">{s}</g>'


# ====================================================================== back (depth 0.55): hills + far armies
def back(mode):
    T = tones(mode)
    o = []
    # far hills: two flat tones split by hard diagonals
    hill = [(-400, 260), (200, 60), (600, 140), (1100, -20), (1600, 120), (2100, 10), (2700, 150), (3300, 40),
            (3800, 200), (3800, 700), (-400, 700)]
    o.append(fill(hill, T["hill"], "hill", jit=3, sharp=True))
    o.append(outline(hill[:9], 2.6, "hillo", parts=3, sharp=True))
    for i in range(5):
        x0 = -200 + i * 800
        o.append(poly([(x0, 60), (x0 + 260, 60), (x0 + 520, 700), (x0 + 260, 700)], T["hill2"], 0.6))
    # dust haze band
    o.append(poly([(-400, 250), (3800, 250), (3800, 420), (-400, 420)], mix(T["hill"], PALE, 0.5), 0.7))
    # far army silhouettes: tiny tick figures and banners
    r = rng("fararmy")
    for row in range(3):
        y = 300 + row * 40
        for i in range(160):
            x = -300 + i * 27 + r.uniform(-6, 6)
            if 1300 < x < 1800:
                continue
            col = BLUE if x > 1550 else CRIMSON
            h = 22 + row * 6
            o.append(poly([(x - 4, y), (x + 4, y), (x + 3, y - h), (x - 3, y - h)], mix(col, T["hill"], 0.35)))
            o.append(disc(x, y - h - 4, 4 + row, mix(SKIN, T["hill"], 0.3)))
            if i % 3 == 0:
                o.append(ink([(x + 6, y), (x + 8, y - h - 26)], w=1.6, key=f"fs{row}{i}", col=mix(INK, T["hill"], 0.3)))
    return "".join(o)


# ====================================================================== mid (depth 1): the field + front lines
KAURAVA_ROWS = [(410, 0.34), (450, 0.38), (495, 0.42), (545, 0.47)]
PANDAVA_ROWS = [(470, 0.36), (520, 0.41), (575, 0.46), (635, 0.5)]


def field(mode):
    T = tones(mode)
    o = []
    o.append(poly([(-400, GROUND), (SW + 400, GROUND), (SW + 400, 2900), (-400, 2900)], T["lit"]))
    # long blue-violet shadow planes, hard diagonals
    for i in range(7):
        x0 = -900 + i * 640
        o.append(poly([(x0, GROUND), (x0 + 260, GROUND), (x0 + 1500, 2900), (x0 + 980, 2900)], T["sh"], 0.85))
    o.append(poly([(-200, GROUND), (SW + 200, GROUND), (SW + 200, GROUND + 30), (-200, GROUND + 30)], T["sh_dk"], 0.5))
    # ruts, dust ticks, tufts, stones, spent arrows
    r = rng("field")
    for i in range(14):
        y = 700 + i * 70
        x = r.uniform(0, SW)
        o.append(fine([(x - 400, y), (x - 100, y + 6), (x + 300, y + 2)], w=2.2, key=f"rut{i}", op=0.5))
    o.append(ticks([(0, 650), (SW, 650), (SW, BOT), (0, BOT)], 520, "ftk", length=9, w=1.8, col=FINE, spread=0.5))
    o.append(dots([(0, 600), (SW, 600), (SW, BOT), (0, BOT)], 300, "fdt", rad=2.2, col=mix(T["lit"], INK, 0.3)))
    for i in range(60):
        x, y = r.uniform(0, SW), r.uniform(700, BOT)
        for k in range(3):
            o.append(ink([(x + k * 6, y), (x + k * 6 + r.uniform(-6, 6), y - r.uniform(14, 26))], w=2,
                         key=f"tuft{i}{k}", col=mix(T["sh_dk"], INK, 0.3)))
    for i in range(24):
        x, y = r.uniform(0, SW), r.uniform(720, BOT)
        a = r.uniform(-0.4, 0.4)
        L = r.uniform(60, 110)
        o.append(ink([(x, y), (x + math.cos(a) * L, y - abs(math.sin(a)) * L * 0.4 - 20)], w=2.4, key=f"arw{i}",
                     col=mix(GOLD, INK, 0.3)))
    for i in range(18):
        x, y = r.uniform(0, SW), r.uniform(700, BOT)
        rad = r.uniform(10, 22)
        o.append(shape(ellipse_pts(x, y, rad, rad * 0.6, 8), T["sh_dk"], f"stn{i}", w=2.4))
    # the two front lines (rows recede upward)
    for side, rows, x0, x1 in (("k", KAURAVA_ROWS, 1950, 3300), ("p", PANDAVA_ROWS, -100, 1000)):
        for ri, (y, s) in enumerate(rows):
            step = 30 * s / 0.34
            n = int((x1 - x0) / step)
            for i in range(n):
                x = x0 + i * step + r.uniform(-4, 4) + (step / 2 if ri % 2 else 0)
                o.append(g(P.soldier(f"{side}{ri}_{i % 7}", side, spear=(i % 2 == 0)), x, y, 0, s))
            if ri == 1:
                for k, ex in enumerate(range(int(x0) + 200, int(x1), 520)):
                    o.append(g(P.elephant(f"el{side}{k}", side), ex, y - 6, 0, 0.32 * s / 0.38))
    return "".join(o)


BANNERS = ([(2000 + i * 140, 410, 210, CRIMSON if i % 2 else GOLD) for i in range(9)] +
           [(40 + i * 130, 470, 210, GOLD if i % 2 else CRIMSON) for i in range(7)])


def field_anim(mode, t, still=False):
    """Banners over both lines, the two elders, glints on spear tips."""
    o = []
    for i, (x, y, h, c) in enumerate(BANNERS):
        o.append(P.banner(x, y, h, t, f"bn{i}", c, still))
    tt = 0 if still else t
    r = rng("spglint")
    for i in range(10):
        x = r.uniform(2000, 3150)
        y = r.choice([410, 450, 495, 545]) - 160 * 0.4
        k = (tt * 1.3 + i * 0.37) % 3.0
        if k < 0.25:
            o.append(P.glint(x, y, 9 * math.sin(k / 0.25 * math.pi), f"spg{i}"))
    return "".join(o)


ELDERS = {"bhishma": (2130, 610, 0.3), "drona": (2480, 600, 0.3)}


def elders(t, still=False):
    o = []
    for k, (x, y, s) in ELDERS.items():
        tt = 0 if still else t
        blink = (tt * 0.6 + (0.5 if k == "drona" else 0)) % 3.2 < 0.12
        arm = 0.0
        if k == "bhishma" and not still:
            arm = 0.5 * max(0.0, min(1.0, (t - 12.6) / 0.6)) * (1 - max(0.0, min(1.0, (t - 15.5) / 0.8)))
        sway = 0 if still else math.sin(t * 1.4 + x) * 1.2
        o.append(g(P.elder(k, f"eld{k}", arm=round(arm, 2), blink=blink), x, y, sway, s))
    return "".join(o)


# ====================================================================== foreground (depth 1.2)
def fg_dust(t, amount=1.0, still=False):
    if amount <= 0:
        return ""
    r = rng("fgd")
    o = []
    tt = 0 if still else t
    for i in range(10):
        x = (r.uniform(-400, 3600) + tt * r.uniform(30, 80)) % 4000 - 400
        y = r.uniform(1150, 1800)
        rad = r.uniform(80, 180)
        pts = ellipse_pts(x, y, rad, rad * 0.55, 14)
        o.append(fill(pts, DUST, f"fgd{i}", jit=4, op=round(0.55 * amount, 2)))
        o.append(fine(pts[8:14], w=2.2, key=f"fgdl{i}", op=round(0.4 * amount, 2)))
    return "".join(o)


def motes(t, frozen_at=None, region=(1000, -400, 2400, 1300), n=60, key="mt"):
    """Floating dust motes: drift with the wind, hang in the air when time stops."""
    tt = t if frozen_at is None else frozen_at
    r = rng(key)
    o = []
    x0, y0, x1, y1 = region
    for i in range(n):
        x = x0 + (r.uniform(0, 1) * (x1 - x0) + tt * r.uniform(20, 60)) % (x1 - x0)
        y = y0 + r.uniform(0, 1) * (y1 - y0) + math.sin(tt * r.uniform(0.5, 1.5) + i) * 20
        o.append(disc(x, y, r.uniform(2.5, 5.5), PALE, 0.8))
    return "".join(o)


def sound_rings(x, y, dt, key, s=1.0):
    """Conch blast drawn as expanding ink arcs."""
    if dt < 0 or dt > 1.2:
        return ""
    o = []
    for k in range(3):
        u = dt - k * 0.18
        if u <= 0:
            continue
        rad = (60 + 520 * u) * s
        op = max(0, 0.8 - u * 0.7)
        pts = [(x + math.cos(a) * rad, y + math.sin(a) * rad * 0.6) for a in [math.radians(d) for d in range(-150, -29, 10)]]
        o.append(ink(pts, w=4, key=f"{key}{k}", op=round(op, 2), col=PALE))
    return "".join(o)


def light_pillar(x, y_base, top, width, op, key="lp"):
    if op <= 0:
        return ""
    o = []
    o.append(fill([(x - width * 0.5, y_base), (x + width * 0.5, y_base), (x + width * 1.3, top), (x - width * 1.3, top)],
                  mix(PALE, GOLD, 0.3), key + "a", jit=0, op=round(0.45 * op, 3)))
    o.append(fill([(x - width * 0.22, y_base), (x + width * 0.22, y_base), (x + width * 0.5, top), (x - width * 0.5, top)],
                  WHITE, key + "b", jit=0, op=round(0.85 * op, 3)))
    return "".join(o)


def rays(x, y, r0, r1, n, rot, op, key="ry", col=None):
    if op <= 0:
        return ""
    col = col or mix(PALE, GOLD, 0.25)
    o = []
    for i in range(n):
        a = math.radians(rot + i * 360 / n)
        da = math.radians(360 / n * 0.28)
        o.append(poly([(x + math.cos(a - da * 0.3) * r0, y + math.sin(a - da * 0.3) * r0),
                       (x + math.cos(a - da) * r1, y + math.sin(a - da) * r1),
                       (x + math.cos(a + da) * r1, y + math.sin(a + da) * r1),
                       (x + math.cos(a + da * 0.3) * r0, y + math.sin(a + da * 0.3) * r0)], col, round(op, 3)))
    return "".join(o)
