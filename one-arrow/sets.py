"""The battlefield before burning Lanka, in depth layers (sky, back, mid, fg).
Layer coords: x 0..SW, y 0..SH (frame-height space; frame is 1080x1920). mode: night | dawn.
Light is always two flat tones split by hard diagonals:
  night: lit = salmon, shadow = cobalt, pale moon with a soft halo
  dawn:  sky pale blue, lit = warm cream, shadow = blue-violet
t (seconds) drives fire, smoke, embers, banners, birds.
"""
import math

import numpy as np

from kit import (INK, FINE, ink, fine, fill, shape, outline, poly, ticks, dots, dash_row, ellipse_pts, disc,
                 masonry, crack, g, rng)
from palette import (COBALT, SKIN, SKIN_SH, CREAM, GOLD, RED, NIGHT_SKY, NIGHT_SKY_HI, DAY_SKY, SHADE_DAY, SMOKE,
                     WHITE, mix)

SW, SH = 2400, 1920
HORIZON = 1180
TOP, BOT = -1300, 2800     # world extends above and below the frame-height band so wide shots never run out
FLAMES = []                # tower flame sockets, registered while drawing the static back layer


def tones(mode):
    if mode == "night":
        return dict(lit=SKIN, shade=COBALT, sky=NIGHT_SKY, sky2=NIGHT_SKY_HI, ground_lit=SKIN,
                    ground_sh=mix(COBALT, INK, 0.15), far=mix(COBALT, NIGHT_SKY, 0.5), smoke=SMOKE)
    return dict(lit=mix(CREAM, SKIN, 0.35), shade=SHADE_DAY, sky=DAY_SKY, sky2=mix(DAY_SKY, CREAM, 0.5),
                ground_lit=mix(CREAM, GOLD, 0.35), ground_sh=SHADE_DAY, far=mix(DAY_SKY, SHADE_DAY, 0.45),
                smoke=mix(SHADE_DAY, CREAM, 0.35))


# ---------------------------------------------------------------- sky
def sky(mode="night", t=0.0):
    T = tones(mode)
    o = [poly([(0, TOP), (SW, TOP), (SW, SH), (0, SH)], T["sky"])]
    # a hard diagonal band of lighter sky (two flat tones)
    o.append(poly([(0, 520), (SW, 180), (SW, 900), (0, 1240)], T["sky2"]))
    if mode == "night":
        mx, my = 1640, 330
        o.append('<filter id="halo" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="46"/></filter>')
        o.append(f'<g filter="url(#halo)">{disc(mx, my, 190, CREAM, 0.38)}</g>')
        o.append(shape(ellipse_pts(mx, my, 84, 84, 18), CREAM, "moon", w=3.4))
        o.append(fill(ellipse_pts(mx + 22, my - 8, 24, 18, 10), mix(CREAM, COBALT, 0.12), "moonm1", jit=0.6))
        o.append(fill(ellipse_pts(mx - 26, my + 28, 14, 10, 8), mix(CREAM, COBALT, 0.12), "moonm2", jit=0.5))
        r = rng("stars")
        for i in range(40):
            x, y = r.uniform(0, SW), r.uniform(TOP, 900)
            tw = 0.5 + 0.5 * math.sin(t * 3 + i)
            o.append(disc(x, y, 1.6 + tw * 1.4, CREAM, 0.5 + 0.4 * tw))
    else:
        sx, sy = 700, 1080
        o.append('<filter id="halo" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="60"/></filter>')
        o.append(f'<g filter="url(#halo)">{disc(sx, sy, 260, CREAM, 0.7)}</g>')
        o.append(shape(ellipse_pts(sx, sy, 96, 96, 18), mix(CREAM, GOLD, 0.35), "sun", w=3.2))
    # birds crossing (life in the background)
    for i in range(5):
        bx = (300 + i * 170 + t * 60) % (SW + 200) - 100
        by = 600 + (i % 3) * 70 + math.sin(t * 2 + i) * 14
        fl = math.sin(t * 9 + i * 1.7) * 9
        o.append(ink([(bx - 16, by - fl), (bx - 6, by - 4), (bx, by + 2), (bx + 6, by - 4), (bx + 16, by - fl)],
                     w=2.6, key=f"bird{i}", taper=0.35))
    return "".join(o)


# ---------------------------------------------------------------- Lanka skyline (back layer)
def flame(cx, base, h, w, t, key):
    """Flickering tongue of fire: gold body, red core, ink edge."""
    r = rng(key)
    ph = r.uniform(0, 6.28)
    n = 7
    pts = [(cx - w / 2, base)]
    for i in range(n):
        u = (i + 0.5) / n
        x = cx - w / 2 + u * w
        hh = h * (0.45 + 0.55 * math.sin(u * math.pi)) * (0.8 + 0.25 * math.sin(t * 7 + ph + i * 2.1))
        if i % 2 == 0:
            pts.append((x + math.sin(t * 5 + i + ph) * w * 0.05, base - hh))
        else:
            pts.append((x, base - hh * 0.55))
    pts.append((cx + w / 2, base))
    core = [(cx - w * 0.28, base)] + [(cx - w * 0.28 + p * w * 0.56, base - h * 0.42 * math.sin(p * math.pi) *
                                       (0.8 + 0.2 * math.sin(t * 9 + ph + p * 5))) for p in (0.2, 0.5, 0.8)] + [
        (cx + w * 0.28, base)]
    return (fill(pts, GOLD, key + "f", jit=0.6) + fill(core, RED, key + "c", jit=0.5)
            + ink(pts[1:-1], w=2.6, key=key + "o", taper=0.2, wob=0.4))


def smoke(cx, base, t, key, col, s=1.0):
    r = rng(key)
    o = []
    for i in range(6):
        u = ((t * 0.12 + i / 6) % 1.0)
        y = base - u * 620 * s
        x = cx + math.sin(u * 4 + r.uniform(0, 6)) * 60 * s + u * 140 * s
        rad = (50 + u * 110) * s
        o.append(fill(ellipse_pts(x, y, rad, rad * 0.75, 12), col, f"{key}{i}", jit=3, op=0.85 * (1 - u * 0.6)))
        o.append(fine(ellipse_pts(x, y, rad, rad * 0.75, 12)[6:12], w=1.6, key=f"{key}l{i}", op=0.4 * (1 - u)))
    return "".join(o)


def tower(x, w, h, base, T, key, dome="stupa", burning=False, t=0.0):
    """A fortress tower: lit front face, shadow side face split by a hard diagonal, stepped top."""
    o = []
    top = base - h
    side = w * 0.32
    front = [(x, base), (x + w, base), (x + w, top), (x, top)]
    sidef = [(x + w, base), (x + w + side, base - side * 0.4), (x + w + side, top - side * 0.4), (x + w, top)]
    o.append(poly(front, T["lit"]))
    o.append(poly(sidef, T["shade"]))
    # hard diagonal cast shadow across the lower front face
    o.append(poly([(x, top + h * 0.55), (x + w, top + h * 0.3), (x + w, base), (x, base)], T["shade"]))
    o.append(masonry(x + 4, top + 10, x + w - 4, base, key + "m", course=24, block=(30, 54), w=1.8, op=0.7))
    o.append(outline(front, 3.2, key + "fo", parts=3, sharp=True))
    o.append(ink(sidef[1:3], w=3, key=key + "so"))
    # arched windows
    for j in range(int(h / 80)):
        wy = top + 34 + j * 80
        for k in range(max(1, int(w / 60))):
            wx = x + (k + 0.5) * w / max(1, int(w / 60))
            win = [(wx - 8, wy + 28), (wx - 8, wy + 8), (wx, wy - 3), (wx + 8, wy + 8), (wx + 8, wy + 28)]
            glow = burning and (j + k) % 2 == 0
            o.append(shape(win, GOLD if glow else INK, f"{key}w{j}{k}", w=2.0))
    # stepped tiers and dome
    tiers = 3
    tx, tw, ty = x, w, top
    for i in range(tiers):
        tx += tw * 0.12
        tw *= 0.76
        th = 22
        o.append(poly([(tx, ty), (tx + tw, ty), (tx + tw, ty - th), (tx, ty - th)], T["lit"]))
        o.append(poly([(tx + tw * 0.62, ty), (tx + tw, ty), (tx + tw, ty - th), (tx + tw * 0.8, ty - th)], T["shade"]))
        o.append(outline([(tx, ty), (tx + tw, ty), (tx + tw, ty - th), (tx, ty - th)], 2.6, f"{key}t{i}", sharp=True))
        ty -= th
    cx = tx + tw / 2
    if dome == "stupa":
        dm = [(tx, ty), (tx + tw * 0.1, ty - tw * 0.45), (cx, ty - tw * 0.62), (tx + tw * 0.9, ty - tw * 0.45),
              (tx + tw, ty)]
    else:
        dm = [(tx, ty), (cx - tw * 0.1, ty - tw * 0.9), (cx, ty - tw * 1.15), (cx + tw * 0.1, ty - tw * 0.9),
              (tx + tw, ty)]
    o.append(fill(dm, GOLD, key + "dm", jit=0.6))
    o.append(fill([(cx + tw * 0.05, ty), (tx + tw, ty)] + [dm[3]] + [dm[2]], mix(GOLD, T["shade"], 0.5), key + "dms",
                  jit=0.4))
    o.append(outline(dm, 3.0, key + "dmo"))
    o.append(ink([(cx, dm[2][1] + 4), (cx, dm[2][1] - 34)], w=3, key=key + "fin", taper=0.4))
    o.append(disc(cx, dm[2][1] - 36, 5, GOLD))
    if burning:
        FLAMES.append((cx, ty + 4, tw * 1.4, tw * 1.3, key + "fl"))
        if t is not None:
            o.append(flame(cx, ty + 4, tw * 1.4, tw * 1.3, t, key + "fl"))
    return "".join(o)


def back(mode="night", t=0.0):
    T = tones(mode)
    o = []
    # far hills
    hill = [(0, HORIZON - 80), (300, HORIZON - 170), (700, HORIZON - 110), (1100, HORIZON - 200),
            (1600, HORIZON - 120), (2000, HORIZON - 190), (SW, HORIZON - 130), (SW, HORIZON + 40), (0, HORIZON + 40)]
    o.append(fill(hill, T["far"], "hill", jit=2))
    o.append(ink(hill[:7], w=2.4, key="hillo", col=FINE, op=0.6))
    # smoke behind the towers
    if mode == "night" and t is not None:
        for i, cx in enumerate((520, 1180, 1880)):
            o.append(smoke(cx, HORIZON - 400, t, f"sm{i}", T["smoke"], 1.1))
    # the wall
    wall = [(0, HORIZON - 130), (SW, HORIZON - 130), (SW, HORIZON + 30), (0, HORIZON + 30)]
    o.append(poly(wall, T["lit"]))
    for x0, x1 in ((300, 700), (1300, 1800)):
        o.append(poly([(x0, HORIZON - 130), (x1, HORIZON - 130), (x1 - 160, HORIZON + 30), (x0 - 160, HORIZON + 30)],
                      T["shade"]))
    o.append(masonry(0, HORIZON - 124, SW, HORIZON + 26, "wallm", course=26, block=(44, 80), w=2.0, op=0.7))
    for i in range(int(SW / 60)):
        cr = [(i * 60, HORIZON - 130), (i * 60 + 34, HORIZON - 130), (i * 60 + 34, HORIZON - 158), (i * 60, HORIZON - 158)]
        o.append(poly(cr, T["lit"]) + outline(cr, 2.4, f"cren{i}", sharp=True))
    o.append(ink([(0, HORIZON - 130), (SW, HORIZON - 130)], w=3, key="wallt", taper=0.02))
    o.append(crack(820, HORIZON - 120, 1.4, 110, "wallck", w=2.4))
    # towers
    spec = [(60, 90, 220, "stupa", False), (230, 110, 300, "spire", True), (420, 80, 190, "stupa", False),
            (580, 130, 380, "spire", True), (800, 90, 240, "stupa", False), (960, 150, 420, "stupa", True),
            (1200, 90, 260, "spire", False), (1380, 120, 340, "spire", True), (1580, 80, 200, "stupa", False),
            (1740, 140, 400, "stupa", True), (1960, 100, 270, "spire", False), (2160, 120, 320, "stupa", True)]
    for i, (x, w, h, dm, burn) in enumerate(spec):
        o.append(tower(x, w, h, HORIZON - 100, T, f"tw{i}", dm, burn and mode == "night", t))
    # fire along the wall top
    if t is None:
        pass
    elif mode == "night":
        for i, x in enumerate((360, 980, 1640, 2240)):
            o.append(flame(x, HORIZON - 156, 90, 110, t, f"wf{i}"))
    else:
        for i, cx in enumerate((520, 1180, 1880)):
            o.append(smoke(cx, HORIZON - 300, t * 0.4, f"sm{i}", T["smoke"], 0.6))
    return "".join(o)


# ---------------------------------------------------------------- battlefield (mid) and foreground
def banner(x, base, h, t, key, col, T):
    o = [ink([(x, base), (x + 6, base - h)], w=5, key=key + "p", taper=0.05, tip=0.7)]
    pts = []
    for i in range(7):
        u = i / 6
        pts.append((x + 6 + u * 130, base - h + 10 + math.sin(t * 5 + u * 5) * 12 * u + u * 20))
    for i in range(6, -1, -1):
        u = i / 6
        pts.append((x + 6 + u * 130, base - h + 70 + math.sin(t * 5 + u * 5 + 0.4) * 12 * u + u * 10))
    o.append(shape(pts, col, key + "b", w=2.8))
    o.append(dash_row(pts[1:6], key + "bd", dash=5, gap=8, w=1.4, col=GOLD))
    return "".join(o)


def mid(mode="night", t=0.0):
    T = tones(mode)
    o = []
    ground = [(0, HORIZON + 20), (SW, HORIZON + 20), (SW, BOT), (0, BOT)]
    o.append(poly(ground, T["ground_lit"]))
    # hard diagonal shadow bands across the field
    o.append(poly([(-100, HORIZON + 20), (900, HORIZON + 20), (300, SH), (-100, SH)], T["ground_sh"]))
    o.append(poly([(1500, HORIZON + 20), (1900, HORIZON + 20), (1500, SH), (900, SH)], T["ground_sh"]))
    o.append(ink([(0, HORIZON + 22), (SW, HORIZON + 22)], w=2.6, key="hz", taper=0.02))
    # ground texture: dots and ticks only
    o.append(ticks([(0, HORIZON + 60), (SW, HORIZON + 60), (SW, SH), (0, SH)], 160, "gtk", length=9, w=2.0,
                   ang=0.1, spread=0.6, col=INK, op=0.75))
    o.append(dots([(0, HORIZON + 40), (SW, HORIZON + 40), (SW, SH), (0, SH)], 120, "gdt", rad=1.8, col=FINE, op=0.7))
    # broken chariot wheel, spears, banners of both armies
    wx, wy = 380, HORIZON + 160
    o.append(shape(ellipse_pts(wx, wy, 90, 34, 16, 0.1), mix(GOLD, RED, 0.45), "bw", w=3.4))
    o.append(fill(ellipse_pts(wx, wy, 62, 22, 14, 0.1), T["ground_sh"], "bwi", jit=0.5))
    for i in range(6):
        a = i * math.pi / 3
        o.append(ink([(wx, wy), (wx + math.cos(a) * 62, wy + math.sin(a) * 22)], w=3, key=f"bws{i}"))
    for i, (x, a) in enumerate(((900, -0.3), (960, 0.25), (1760, -0.15), (2080, 0.3))):
        o.append(ink([(x, HORIZON + 120), (x + math.sin(a) * 260, HORIZON + 120 - math.cos(a) * 260)], w=4,
                     key=f"spr{i}", taper=0.05, tip=0.6))
        tipx, tipy = x + math.sin(a) * 260, HORIZON + 120 - math.cos(a) * 260
        o.append(shape([(tipx - 8, tipy), (tipx + math.sin(a) * 40, tipy - math.cos(a) * 40), (tipx + 8, tipy)],
                       CREAM, f"sprt{i}", w=2.4))
    if t is not None:
        o.append(banner(1500, HORIZON + 140, 300, t, "ban1", RED, T))
        o.append(banner(150, HORIZON + 260, 320, t + 1, "ban2", COBALT if mode == "dawn" else GOLD, T))
    # rocks with broken lines and cracks
    for i, (x, y, s) in enumerate(((1200, HORIZON + 240, 1.0), (2150, HORIZON + 300, 1.3), (640, HORIZON + 420, 0.8))):
        rk = [(x - 90 * s, y), (x - 60 * s, y - 70 * s), (x + 10 * s, y - 96 * s), (x + 90 * s, y - 50 * s),
              (x + 110 * s, y)]
        o.append(fill(rk, T["lit"], f"rk{i}", jit=1))
        o.append(poly([(x + 10 * s, y - 96 * s), (x + 90 * s, y - 50 * s), (x + 110 * s, y), (x - 20 * s, y)],
                      T["shade"]))
        o.append(outline(rk, 3.2, f"rko{i}"))
        o.append(crack(x - 20 * s, y - 70 * s, 1.2, 60 * s, f"rkc{i}", w=2.2, depth=1))
    # embers rising
    if mode == "night" and t is not None:
        r = rng("emb")
        for i in range(36):
            ph = r.uniform(0, 1)
            u = (t * 0.25 + ph) % 1
            x = r.uniform(0, SW) + math.sin(t * 2 + i) * 30
            y = HORIZON + 300 - u * 900
            o.append(disc(x, y, 3.4 + 3 * (1 - u), GOLD if i % 3 else WHITE, 0.95 * (1 - u * 0.7)))
    return "".join(o)


def fg(mode="night", t=0.0):
    T = tones(mode)
    o = []
    # dark foreground mound with grass tufts, framing the bottom of the frame
    md = [(0, SH - 260), (500, SH - 330), (900, SH - 250), (1500, SH - 300), (2000, SH - 230), (SW, SH - 290),
          (SW, SH), (0, SH)]
    o.append(poly([(0, SH - 40), (SW, SH - 40), (SW, BOT), (0, BOT)], T["shade"]))
    o.append(fill(md, T["shade"], "fgm", jit=2))
    o.append(poly([(0, SH - 200), (600, SH - 290), (420, SH), (0, SH)], mix(T["shade"], INK, 0.25)))
    o.append(outline(md[:6] + [(SW, SH + 40), (0, SH + 40)], 3.4, "fgmo"))
    r = rng("tuft")
    for i in range(26):
        x = r.uniform(0, SW)
        y = SH - 250 + r.uniform(0, 200)
        sway = math.sin(t * 2.2 + i) * 6
        for j in range(4):
            a = -math.pi / 2 + (j - 1.5) * 0.3
            o.append(ink([(x + j * 4, y), (x + j * 4 + math.cos(a) * 30 + sway, y + math.sin(a) * 36)], w=2.6,
                         key=f"tf{i}{j}", taper=0.6))
    return "".join(o)


# ================================================================ layered API used by the shot engine
# Static parts are rasterised once per mode; animated parts are redrawn per frame as vectors.
def sky_static(mode):
    T = tones(mode)
    o = [poly([(0, TOP), (SW, TOP), (SW, SH), (0, SH)], T["sky"])]
    o.append(poly([(0, 520), (SW, 180), (SW, 900), (0, 1240)], T["sky2"]))
    if mode == "night":
        mx, my = 1640, 330
        o.append('<filter id="halo" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="46"/></filter>')
        o.append(f'<g filter="url(#halo)">{disc(mx, my, 190, CREAM, 0.38)}</g>')
        o.append(shape(ellipse_pts(mx, my, 84, 84, 18), CREAM, "moon", w=3.4))
        o.append(fill(ellipse_pts(mx + 22, my - 8, 24, 18, 10), mix(CREAM, COBALT, 0.12), "moonm1", jit=0.6))
        o.append(fill(ellipse_pts(mx - 26, my + 28, 14, 10, 8), mix(CREAM, COBALT, 0.12), "moonm2", jit=0.5))
    else:
        sx, sy = 700, 1080
        o.append('<filter id="halo" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="60"/></filter>')
        o.append(f'<g filter="url(#halo)">{disc(sx, sy, 260, CREAM, 0.7)}</g>')
        o.append(shape(ellipse_pts(sx, sy, 96, 96, 18), mix(CREAM, GOLD, 0.35), "sun", w=3.2))
    return "".join(o)


def sky_anim(mode, t):
    o = []
    if mode == "night":
        r = rng("stars")
        for i in range(40):
            x, y = r.uniform(0, SW), r.uniform(TOP, 900)
            tw = 0.5 + 0.5 * math.sin(t * 3 + i)
            o.append(disc(x, y, 1.6 + tw * 1.4, CREAM, 0.5 + 0.4 * tw))
    for i in range(5):
        bx = (300 + i * 170 + t * 60) % (SW + 200) - 100
        by = 600 + (i % 3) * 70 + math.sin(t * 2 + i) * 14
        fl = math.sin(t * 9 + i * 1.7) * 9
        o.append(ink([(bx - 16, by - fl), (bx - 6, by - 4), (bx, by + 2), (bx + 6, by - 4), (bx + 16, by - fl)],
                     w=2.6, key=f"bird{i}", taper=0.35))
    return "".join(o)


def back_smoke(mode, t):
    T = tones(mode)
    if mode == "night":
        return "".join(smoke(cx, HORIZON - 400, t, f"sm{i}", T["smoke"], 1.1) for i, cx in enumerate((520, 1180, 1880)))
    return "".join(smoke(cx, HORIZON - 300, t * 0.4, f"sm{i}", T["smoke"], 0.6) for i, cx in enumerate((520, 1180, 1880)))


def back_static(mode):
    """Back layer without smoke or flames (t=None keeps the towers' flames out)."""
    FLAMES.clear()
    s = back(mode, None)
    return s


def back_flames(mode, t):
    if mode != "night":
        return ""
    o = [flame(cx, b, h, w, t, k) for (cx, b, h, w, k) in FLAMES]
    for i, x in enumerate((360, 980, 1640, 2240)):
        o.append(flame(x, HORIZON - 156, 90, 110, t, f"wf{i}"))
    return "".join(o)


def mid_static(mode):
    return mid(mode, None)


def mid_anim(mode, t):
    T = tones(mode)
    o = [banner(1500, HORIZON + 140, 300, t, "ban1", RED, T),
         banner(150, HORIZON + 260, 320, t + 1, "ban2", COBALT if mode == "dawn" else GOLD, T)]
    if mode == "night":
        r = rng("emb")
        for i in range(36):
            ph = r.uniform(0, 1)
            u = (t * 0.25 + ph) % 1
            x = r.uniform(0, SW) + math.sin(t * 2 + i) * 30
            y = HORIZON + 300 - u * 900
            o.append(disc(x, y, 3.4 + 3 * (1 - u), GOLD if i % 3 else WHITE, 0.95 * (1 - u * 0.7)))
    return "".join(o)


def fg_static(mode):
    return fg(mode, 0.0)
