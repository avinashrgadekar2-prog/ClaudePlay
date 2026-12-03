"""Arjuna's chariot, side view, facing screen-right: a high car with a domed canopy, twelve-spoked teal-and-gold
wheels, the monkey banner (Kapidhvaja) on a tall pole, and four white horses. Krishna drives from the front seat.
Local coords: floor of the car at y = 0, x = 0 at the middle of the floor. Light from the upper right."""
import math

import numpy as np

from kit.ink import (INK, FINE, P, Pen, blob, clipped, crspline, ellipse_pts, fine, halfplane, ink, outline, path_el,
                     shape, sparkle, ticks, dots)
from kit.parts import barbed
from kit import palette as C


def wheel(spin=0.0, r=190):
    pen = Pen("arjuna.wheel")
    out = []
    ring = ellipse_pts(0, 0, r, r, n=44)
    out.append(ink(np.vstack([ring, ring[:2]]), w=34, col=INK, seed=pen.s(), taper=(0.01, 0.01), press=0.05, wob=0.4))
    out.append(ink(np.vstack([ring, ring[:2]]), w=26, col=C.TEAL, seed=pen.s(), taper=(0.01, 0.01), press=0.05, wob=0.4))
    out.append(ink(ellipse_pts(0, 0, r, r, n=20, a0=math.radians(100), sweep=math.radians(150)), w=14, col=C.TEAL_D,
                   seed=pen.s(), taper=(0.2, 0.2)))
    inner = ellipse_pts(0, 0, r - 20, r - 20, n=44)
    out.append(ink(np.vstack([inner, inner[:2]]), w=7, col=C.GOLD, seed=pen.s(), taper=(0.01, 0.01), press=0.05))
    for k in range(12):
        a = math.radians(spin + k * 30)
        out.append(ink([(math.cos(a) * 30, math.sin(a) * 30), (math.cos(a) * (r - 18), math.sin(a) * (r - 18))], w=9,
                       col=INK, seed=pen.s(), taper=(0.05, 0.05), press=0.1))
        out.append(ink([(math.cos(a) * 30, math.sin(a) * 30), (math.cos(a) * (r - 20), math.sin(a) * (r - 20))], w=4.5,
                       col=C.GOLD, seed=pen.s(), taper=(0.05, 0.05), press=0.1))
    out.append(shape(ellipse_pts(0, 0, 40, 40, n=14), C.GOLD, w=3.6, seed=pen.s(), breaks=1))
    out.append(shape(ellipse_pts(0, 0, 14, 14, n=10), C.TEAL, w=2.6, seed=pen.s(), breaks=1))
    for k in range(12):
        a = math.radians(spin + k * 30 + 15)
        out.append(path_el(ellipse_pts(math.cos(a) * r, math.sin(a) * r, 5.5, 5.5, n=6), C.GOLD_L))
    out.append(sparkle(r * 0.55, -r * 0.8, r=16, seed=pen.s()))
    return "".join(out)


WHEEL_BOX = (-230, -230, 230, 230)


def back():
    """behind the riders: the banner pole, the canopy posts and the domed canopy, the high back panel"""
    pen = Pen("arjuna.car.back")
    out = []
    out.append(ink([(-300, 20), (-310, -1250)], w=14, col=C.GOLD_D, seed=pen.s(), taper=(0.02, 0.02), press=0.1))
    out.append(ink([(-300, 20), (-310, -1250)], w=4, seed=pen.s(), taper=(0.02, 0.02)))
    out.append(shape(ellipse_pts(-310, -1262, 20, 20, n=10), C.GOLD, w=3, seed=pen.s(), breaks=1))
    for x in (-250, 250):
        out.append(ink([(x, 0), (x * 0.96, -760)], w=16, col=INK, seed=pen.s(), press=0.05, taper=(0.02, 0.02)))
        out.append(ink([(x, 0), (x * 0.96, -760)], w=10, col=C.GOLD, seed=pen.s(), press=0.05, taper=(0.02, 0.02)))
    dome = np.array([(-300, -740), (-280, -820), (-200, -900), (-80, -950), (0, -960), (80, -950), (200, -900),
                     (280, -820), (300, -740), (200, -720), (0, -716), (-200, -720)], float)
    out.append(shape(dome, C.RED, w=4, seed=pen.s(), breaks=2))
    out.append(clipped(dome, [path_el(halfplane(100, (-40, -900)), C.RED_D),
                              blob(np.array([(120, -930), (240, -880), (270, -800), (180, -840)]), C.SAFFRON_L,
                                   seed=pen.s())]))
    # scalloped gold valance with tassels
    for k in range(10):
        x = -280 + k * 62
        sc = np.array([(x, -730), (x + 62, -730), (x + 31, -690)], float)
        out.append(shape(sc, C.GOLD, w=2.6, seed=pen.s(), breaks=1))
        out.append(ink([(x + 31, -690), (x + 31, -660)], w=4, col=C.GOLD_D, seed=pen.s()))
        out.append(path_el(ellipse_pts(x + 31, -654, 6, 8, n=8), C.RED))
    out.append(shape(np.array([(-14, -960), (14, -960), (0, -1030)], float), C.GOLD, w=3, seed=pen.s(), breaks=1,
                     smooth=False))
    out.append(sparkle(6, -1010, r=12, seed=pen.s()))
    bp = np.array([(-320, 0), (-300, -340), (-240, -380), (-240, 0)], float)
    out.append(shape(bp, C.GOLD_D, w=4, seed=pen.s(), smooth=False))
    return "".join(out)


BACK_BOX = (-380, -1300, 340, 60)


def banner(phase=0.0):
    """the Kapidhvaja: a coral banner streaming from the pole top, a gold monkey emblem leaping on it"""
    pen = Pen("arjuna.banner")
    top, bot = [], []
    for k in range(10):
        u = k / 9
        x = u * 340
        wv = math.sin(phase * 2 * math.pi + u * 4.4) * 26 * u
        top.append((x, wv - 6 * u))
        bot.append((x, 190 - 60 * u + wv * 1.2))
    tail = [(360, top[-1][1] + 30), (330, (top[-1][1] + bot[-1][1]) / 2 + 10), (360, bot[-1][1] - 10)]
    poly = np.array(top + tail + bot[::-1], float)
    out = [shape(poly, C.RED, w=3.6, seed=pen.s(), breaks=2)]
    out.append(clipped(poly, [path_el(np.vstack([np.array(bot) + [0, -34], np.array(bot[::-1]) + [0, 40]]), C.RED_D)]))
    out.append(ink(np.array(top) + [0, 10], w=8, col=C.GOLD, seed=pen.s(), press=0.1))
    # the emblem: a leaping monkey in gold, drawn simply
    wv = math.sin(phase * 2 * math.pi + 0.45 * 4.4) * 26 * 0.45
    ex, ey = 150, 92 + wv
    em = []
    em.append(shape(ellipse_pts(ex, ey, 40, 30, n=14, rot=-0.3), C.GOLD, w=2.8, seed=pen.s(), breaks=1))   # body
    em.append(shape(ellipse_pts(ex + 44, ey - 30, 22, 22, n=12), C.GOLD, w=2.8, seed=pen.s(), breaks=1))   # head
    em.append(shape(ellipse_pts(ex + 50, ey - 26, 12, 10, n=10), C.GOLD_L, w=2.0, seed=pen.s(), breaks=1))  # muzzle
    em.append(path_el(ellipse_pts(ex + 48, ey - 36, 3, 3, n=6), INK))
    em.append(ink([(ex + 20, ey - 20), (ex + 64, ey - 70), (ex + 78, ey - 64)], w=8, col=C.GOLD, seed=pen.s()))  # arm up
    em.append(ink([(ex - 10, ey + 20), (ex - 30, ey + 56)], w=8, col=C.GOLD, seed=pen.s()))
    em.append(ink([(ex + 20, ey + 18), (ex + 40, ey + 54)], w=8, col=C.GOLD, seed=pen.s()))
    em.append(ink([(ex - 36, ey - 4), (ex - 70, ey - 30), (ex - 74, ey - 70), (ex - 56, ey - 82), (ex - 46, ey - 66)],
                  w=6, col=C.GOLD, seed=pen.s(), taper=(0.05, 0.6)))                                        # tail curl
    out.append(clipped(poly, em))
    return "".join(out)


BANNER_BOX = (-20, -80, 400, 260)


def front():
    """in front of the riders' legs: the car's side panel, rail, axle housing, the pole and yoke"""
    pen = Pen("arjuna.car.front")
    out = []
    # pole to the horses
    out.append(ink([(260, -60), (720, -140), (900, -150)], w=22, col=INK, seed=pen.s(), press=0.05, taper=(0.02, 0.02)))
    out.append(ink([(260, -60), (720, -140), (900, -150)], w=14, col=C.GOLD_D, seed=pen.s(), press=0.05,
                   taper=(0.02, 0.02)))
    body = np.array([(-330, 0), (330, 0), (370, -120), (300, -360), (240, -380), (230, -260), (-240, -260),
                     (-300, -340), (-340, -320)], float)
    out.append(shape(body, C.GOLD, w=4.4, seed=pen.s(), breaks=3))
    out.append(clipped(body, [path_el(halfplane(100, (-120, -200)), C.GOLD_D),
                              path_el(np.array([(-340, -110), (380, -110), (380, -70), (-340, -70)]), C.TEAL),
                              path_el(np.array([(-340, -70), (380, -70), (380, -58), (-340, -58)]), C.TEAL_D)]))
    # carved lotus medallions along the panel
    for x in (-220, -60, 100, 250):
        out.append(shape(ellipse_pts(x, -180, 34, 34, n=14), C.GOLD_L, w=2.6, seed=pen.s(), breaks=1))
        for k in range(8):
            a = k * math.pi / 4
            out.append(fine([(x, -180), (x + math.cos(a) * 26, -180 + math.sin(a) * 26)], w=1.6, seed=pen.s()))
        out.append(path_el(ellipse_pts(x, -180, 8, 8, n=8), C.RED))
    out.append(dots([(x, -90) for x in range(-300, 360, 30)], r=4, col=C.GOLD_L, op=1.0, seed=pen.s()))
    out.append(ink([(-300, -340), (-240, -260), (230, -260), (300, -360)], w=10, col=INK, seed=pen.s(), press=0.05))
    out.append(ink([(-300, -340), (-240, -260), (230, -260), (300, -360)], w=6, col=C.GOLD_L, seed=pen.s(), press=0.05))
    out.append(sparkle(280, -300, r=16, seed=pen.s()))
    return "".join(out)


FRONT_BOX = (-380, -420, 940, 60)


def horse(phase=0.0, near=True, seed=0):
    """a white horse in side view facing right, prancing. Hooves at y = 0, x = 0 under the girth.
    phase in [0, 1) cycles the legs and the head toss."""
    pen = Pen(f"horse.{seed}")
    body_c = C.LILAC_L if near else C.LILAC
    shade_c = C.LILAC if near else C.VIOLET_L
    out = []
    a = 2 * math.pi * phase
    bob = math.sin(a * 2) * 8
    # legs: far pair first, darker
    legs = [(-120, 0.0, False), (110, 0.5, False), (-100, 0.25, True), (130, 0.75, True)]
    leg_svg = []
    for (hx, ph, front_) in legs:
        b = 2 * math.pi * (phase + ph)
        hip = np.array([hx, -150 + bob])
        lift = max(0.0, math.sin(b)) * 60
        knee = hip + [math.cos(b) * 24 + (16 if hx > 0 else -10), 80 - lift * 0.4]
        hoof = np.array([hx + math.cos(b) * 40 + (30 if hx > 0 and lift > 10 else 0), -lift * 0.7])
        col = body_c if front_ else shade_c
        pts = crspline(np.array([hip, knee, hoof], float), step=P(4))
        leg_svg.append((front_, ink(pts, w=34, col=INK, seed=pen.s(), taper=(0.0, 0.3), press=0.05)
                        + ink(pts, w=26, col=col, seed=pen.s(), taper=(0.0, 0.35), press=0.05)
                        + path_el(np.array([hoof + [-14, -4], hoof + [16, -4], hoof + [18, 10], hoof + [-14, 10]]),
                                  C.VIOLET_D)))
    out.extend(s for f, s in leg_svg if not f)
    # tail
    tl = np.array([(-180, -210 + bob), (-250, -190 + bob), (-290, -100 + bob + math.sin(a) * 10),
                   (-260, -60 + bob), (-230, -120 + bob), (-196, -170 + bob)], float)
    out.append(barbed(tl, C.LILAC if near else C.VIOLET_L, seed=pen.s(), barbs=8, length=8))
    out.append(outline(tl, w=3, seed=pen.s(), breaks=2))
    # body
    toss = math.sin(a) * 6
    body = np.array([(-190, -210 + bob), (-120, -250 + bob), (40, -240 + bob), (140, -250 + bob), (190, -220 + bob),
                     (200, -160 + bob), (150, -120 + bob), (60, -116 + bob), (-80, -118 + bob), (-170, -140 + bob)],
                    float)
    neck = np.array([(120, -240 + bob), (190, -330 + bob + toss), (250, -400 + bob + toss), (290, -390 + bob + toss),
                     (250, -310 + bob), (200, -200 + bob)], float)
    hd = np.array([(240, -410 + bob + toss), (276, -420 + bob + toss), (360, -330 + bob + toss),
                   (356, -300 + bob + toss), (320, -300 + bob + toss), (262, -350 + bob + toss)], float)
    for poly in (body, neck, hd):
        out.append(blob(poly, body_c, seed=pen.s()))
    for poly in (body, neck, hd):
        out.append(clipped(poly, [path_el(halfplane(-10, (0, -150 + bob)), shade_c)]))
    for poly in (body, neck, hd):
        out.append(outline(poly, w=4, seed=pen.s(), breaks=3))
    # ear, eye, nostril, mane
    out.append(shape(np.array([(258, -410 + bob + toss), (262, -450 + bob + toss), (276, -416 + bob + toss)]),
                     body_c, w=3, seed=pen.s(), breaks=1, smooth=False))
    out.append(path_el(ellipse_pts(300, -380 + bob + toss, 6, 5, n=8), INK))
    out.append(path_el(ellipse_pts(346, -318 + bob + toss, 4, 3, n=6), INK))
    mane = np.array([(120, -250 + bob), (170, -330 + bob + toss), (240, -410 + bob + toss), (226, -380 + bob + toss),
                     (160, -300 + bob), (112, -236 + bob)], float)
    out.append(barbed(mane, C.GOLD_L if near else C.GOLD, seed=pen.s(), barbs=8, length=10))
    # harness: breast strap, saddle cloth, plume
    out.append(ink([(190, -220 + bob), (240, -330 + bob + toss), (300, -360 + bob + toss)], w=9, col=C.GOLD_D,
                   seed=pen.s(), press=0.1))
    cloth = np.array([(-60, -250 + bob), (60, -246 + bob), (70, -150 + bob), (-70, -150 + bob)], float)
    out.append(shape(cloth, C.RED if near else C.RED_D, w=3, seed=pen.s(), smooth=False, breaks=1))
    out.append(ink([(-70, -154 + bob), (70, -154 + bob)], w=8, col=C.GOLD, seed=pen.s(), press=0.1))
    out.append(dots([(x, -164 + bob) for x in range(-56, 70, 18)], r=3.2, col=C.GOLD_L, op=1.0, seed=pen.s()))
    out.append(ink([(262, -420 + bob + toss), (250, -470 + bob + toss), (230, -500 + bob + toss)], w=12, col=C.RED,
                   seed=pen.s(), taper=(0.1, 0.9)))
    out.extend(s for f, s in leg_svg if f)
    return "".join(out)


HORSE_BOX = (-320, -540, 400, 40)
