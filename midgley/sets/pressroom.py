"""SET 1: press room, Dayton-style lab office, 30 October 1924, day.
Cool cobalt/lilac room, one tall window at screen-left throwing a warm gold shaft
across the floor and the demonstration table. Frame = 1080 x 1920 units at scale 1.

Layers back to front: wall (depth .55), shaft (.55), table (.85), crowd (1.15)."""
import math

import numpy as np

from kit.ink import (INK, FINE, K, P, Pen, blob, clipped, crspline, cracks, dash_row, dots, ellipse_pts, fine,
                     halfplane, ink, outline, path_el, shape, sparkle, ticks, scatter_in, RNG)
from kit import palette as C

BOX = (-260, -260, 1340, 2180)
FLOOR_Y = 1250


def _grain(x0, y0, x1, y1, n, seed, col=FINE):
    rng = RNG(seed)
    pts = [(rng.uniform(x0, x1), rng.uniform(y0, y1)) for _ in range(n)]
    return ticks(pts, length=9, angle=0, seed=seed + 1, w=1.6, jitter_ang=6)


def _medallion(cx, cy, r, col, seed):
    out = [ink(ellipse_pts(cx, cy, r, r, n=10), w=2.0, col=col, closed=True, seed=seed)]
    for k in range(8):
        a = k * math.pi / 4
        out.append(ink([(cx + math.cos(a) * r * 0.35, cy + math.sin(a) * r * 0.35),
                        (cx + math.cos(a + 0.3) * r * 0.75, cy + math.sin(a + 0.3) * r * 0.75),
                        (cx + math.cos(a) * r * 0.95, cy + math.sin(a) * r * 0.95)], w=1.8, col=col, seed=seed + k + 1,
                       taper=(0.2, 0.6)))
    out.append(path_el(ellipse_pts(cx, cy, r * 0.16, r * 0.16, n=6), col))
    return "".join(out)


def wall():
    pen = Pen("press.wall")
    x0, y0, x1, y1 = BOX
    out = []
    upper = np.array([(x0, y0), (x1, y0), (x1, 820), (x0, 820)], float)
    out.append(path_el(upper, C.LILAC_D))
    # wallpaper medallions (patterned, low contrast)
    meds = []
    for j, y in enumerate(range(-200, 800, 150)):
        for i, x in enumerate(range(-240, 1340, 150)):
            meds.append(_medallion(x + (75 if j % 2 else 0), y, 34, C.LILAC, pen.s()))
    out.append(clipped(upper, meds))
    # picture rail
    out.append(path_el(np.array([(x0, 286), (x1, 286), (x1, 306), (x0, 306)]), C.GOLD_D))
    out.append(ink([(x0, 286), (x1, 288)], w=3.4, seed=pen.s(), taper=(0.01, 0.01)))
    out.append(ink([(x0, 306), (x1, 304)], w=3.0, seed=pen.s(), taper=(0.01, 0.01)))
    # wainscot panelling (cobalt wood: plank seams + grain ticks)
    wains = np.array([(x0, 820), (x1, 820), (x1, FLOOR_Y), (x0, FLOOR_Y)], float)
    out.append(path_el(wains, C.COBALT))
    out.append(path_el(np.array([(x0, 806), (x1, 806), (x1, 836), (x0, 836)]), C.COBALT_D))
    out.append(ink([(x0, 806), (x1, 808)], w=3.6, seed=pen.s(), taper=(0.01, 0.01)))
    for x in range(-220, 1340, 200):
        panel = np.array([(x + 24, 870), (x + 176, 870), (x + 176, 1200), (x + 24, 1200)], float)
        out.append(path_el(panel, C.COBALT_D, 0.55))
        out.append(outline(panel, w=3.0, seed=pen.s(), breaks=2, spline=False))
        out.append(_grain(x + 30, 880, x + 170, 1190, 14, pen.s()))
    # window (screen-left): mullions, sky, distant chimney with smoke
    win = np.array([(-150, 20), (330, 20), (330, 900), (-150, 900)], float)
    out.append(path_el(win, C.SKY))
    out.append(clipped(win, [
        blob(np.array([(-140, 200), (-60, 150), (40, 170), (90, 210), (10, 240), (-120, 240)]), C.LILAC_L, seed=pen.s()),
        blob(np.array([(140, 120), (220, 90), (330, 110), (330, 160), (180, 170)]), C.LILAC_L, seed=pen.s()),
        shape(np.array([(-160, 900), (-160, 640), (-60, 620), (-40, 560), (20, 560), (30, 640), (180, 660), (330, 700),
                        (330, 900)]), C.COBALT_L, w=3.0, seed=pen.s()),
        shape(np.array([(120, 720), (120, 330), (160, 330), (160, 720)]), C.COBALT_L, w=3.0, seed=pen.s(), smooth=False),
        ticks([(140, 360 + k * 40) for k in range(9)], length=18, angle=0, seed=pen.s(), w=2),
    ]))
    for x in (-150, 90, 330):
        out.append(path_el(np.array([(x - 14, 10), (x + 14, 10), (x + 14, 910), (x - 14, 910)]), C.GOLD_D))
        out.append(outline(np.array([(x - 14, 10), (x + 14, 10), (x + 14, 910), (x - 14, 910)]), w=3.2, seed=pen.s(),
                           breaks=2, spline=False))
    for y in (20, 320, 620, 900):
        bar = np.array([(-164, y - 12), (344, y - 12), (344, y + 12), (-164, y + 12)], float)
        out.append(path_el(bar, C.GOLD_D))
        out.append(outline(bar, w=3.0, seed=pen.s(), breaks=2, spline=False))
    out.append(path_el(np.array([(-190, 900), (370, 900), (380, 940), (-200, 940)]), C.GOLD))
    out.append(outline(np.array([(-190, 900), (370, 900), (380, 940), (-200, 940)]), w=3.4, seed=pen.s(), spline=False))
    # blackboard with the chemical formula in chalk
    bb = np.array([(600, 380), (1080, 370), (1084, 760), (604, 770)], float)
    out.append(path_el(bb, C.COBALT_D))
    out.append(outline(bb, w=3.8, seed=pen.s(), breaks=3, spline=False))
    frame = [np.array([(590, 366), (1094, 356), (1094, 380), (590, 390)]),
             np.array([(590, 758), (1094, 750), (1098, 790), (592, 798)])]
    for f in frame:
        out.append(shape(f, C.GOLD_D, w=3.0, seed=pen.s(), smooth=False))
    out.append(f'<text x="640" y="470" font-family="DejaVu Serif" font-style="italic" font-size="62" fill="{C.LILAC_L}" '
               f'fill-opacity="0.85">(C<tspan font-size="38" dy="14">2</tspan><tspan dy="-14">H</tspan>'
               f'<tspan font-size="38" dy="14">5</tspan><tspan dy="-14">)</tspan><tspan font-size="38" dy="14">4</tspan>'
               f'<tspan dy="-14">Pb</tspan></text>')
    # molecule sketch: Pb in the middle, four ethyl arms
    cx, cy = 840, 640
    out.append(ink(ellipse_pts(cx, cy, 34, 34, n=10), w=3, col=C.LILAC_L, closed=True, seed=pen.s(), op=0.85))
    out.append(f'<text x="{cx - 24}" y="{cy + 14}" font-family="DejaVu Serif" font-size="36" fill="{C.LILAC_L}">Pb</text>')
    for k, a in enumerate((200, 250, 330, 20)):
        r = math.radians(a)
        p0 = (cx + math.cos(r) * 38, cy + math.sin(r) * 38)
        p1 = (cx + math.cos(r) * 110, cy + math.sin(r) * 80)
        out.append(ink([p0, p1], w=3, col=C.LILAC_L, op=0.85, seed=pen.s()))
        out.append(ink(ellipse_pts(p1[0], p1[1], 16, 16, n=8), w=2.6, col=C.LILAC_L, op=0.85, closed=True, seed=pen.s()))
    out.append(dash_row([(640, 520), (900, 512), (1040, 520)], spacing=12, length=8, w=2.2, ang=0, col=C.LILAC_L, op=0.5,
                        seed=pen.s()))
    out.append(path_el(np.array([(610, 760), (1080, 752), (1080, 770), (610, 778)]), C.GOLD))
    out.append(path_el(np.array([(700, 752), (740, 750), (742, 760), (702, 762)]), C.LILAC_L))
    # wall clock: gold rim, lilac face, glint (hands are a separate part)
    out.append(shape(ellipse_pts(880, 150, 86, 86, n=16), C.GOLD, w=4.0, seed=pen.s()))
    out.append(clipped(ellipse_pts(880, 150, 86, 86, n=16), [path_el(halfplane(-60, (900, 0)), C.GOLD_D)]))
    out.append(shape(ellipse_pts(880, 150, 68, 68, n=16), C.LILAC_L, w=3.0, seed=pen.s()))
    for k in range(12):
        a = math.radians(k * 30)
        r0, r1 = (50, 62) if k % 3 else (44, 62)
        out.append(ink([(880 + math.cos(a) * r0, 150 + math.sin(a) * r0), (880 + math.cos(a) * r1, 150 + math.sin(a) * r1)],
                       w=3.2 if k % 3 == 0 else 2.2, seed=pen.s(), taper=(0.1, 0.1)))
    out.append(sparkle(842, 112, r=14, seed=pen.s()))
    # cool shadow in the corner, hard diagonal
    out.append(path_el(np.array([(1100, -260), (1340, -260), (1340, FLOOR_Y), (1180, FLOOR_Y)]), C.COBALT_D, 0.55))
    # floor: cobalt boards in perspective, seams, grain
    fl = np.array([(x0, FLOOR_Y), (x1, FLOOR_Y), (x1, y1), (x0, y1)], float)
    out.append(path_el(fl, C.COBALT_D))
    # the warm patch where the window light lands (hard edges, opaque)
    out.append(blob(np.array([(260, FLOOR_Y + 40), (860, FLOOR_Y + 40), (1340, 2060), (1340, 2180), (560, 2180)]),
                    C.GOLD_D, seed=pen.s(), smooth=False))
    seams = []
    for k in range(-12, 18):
        xa = 540 + k * 70
        xb = 540 + k * 210
        seams.append(ink([(xa, FLOOR_Y), (xb, y1)], w=2.6, seed=pen.s(), taper=(0.05, 0.05), press=0.1))
    out.append(clipped(fl, seams + [_grain(x0, FLOOR_Y, x1, y1, 60, pen.s(), col=FINE)]))
    out.append(ink([(x0, FLOOR_Y), (x1, FLOOR_Y + 2)], w=4.0, seed=pen.s(), taper=(0.01, 0.01)))
    out.append(cracks((1150, 300), length=110, seed=pen.s(), ang=100))
    out.append(cracks((-60, 1000), length=70, seed=pen.s(), ang=70))
    return "".join(out)


def shaft():
    """warm light from the window: hard-edged, falls on the floor and table, cool room around it"""
    pen = Pen("press.shaft")
    out = []
    beam = np.array([(330, 30), (330, 900), (980, 2180), (1340, 2180), (1340, 1500)], float)
    out.append(path_el(beam, C.GOLD_L, 0.13))
    return "".join(out)


def table():
    """demonstration table with a medallion tablecloth, brass basin, beakers"""
    pen = Pen("press.table")
    out = []
    top = np.array([(60, 1180), (1060, 1180), (1110, 1250), (20, 1250)], float)
    out.append(shape(top, C.GOLD_D, w=3.8, seed=pen.s(), smooth=False))
    cloth = np.array([(30, 1240), (1100, 1240), (1080, 1560), (980, 1580), (860, 1560), (700, 1584), (540, 1560),
                      (380, 1586), (220, 1562), (60, 1580)], float)
    out.append(blob(cloth, C.LILAC_L, seed=pen.s()))
    meds = [_medallion(x, y, 40, C.LILAC_D, pen.s()) for x in range(110, 1100, 160) for y in (1330, 1480)]
    folds = [ink([(x, 1260), (x + 10, 1560)], w=2.6, col=C.LILAC_D, op=0.9, seed=pen.s()) for x in range(140, 1100, 160)]
    out.append(clipped(cloth, meds + folds + [path_el(halfplane(-70, (760, 1240)), C.LILAC_D, 0.7)]))
    out.append(outline(cloth, w=4.2, seed=pen.s(), breaks=3))
    out.append(dash_row([(60, 1586), (380, 1592), (700, 1590), (1060, 1584)], spacing=10, length=14, w=2.4, ang=90,
                        col=C.RED, op=1, seed=pen.s()))
    # brass basin
    basin = np.array([(560, 1150), (800, 1150), (770, 1214), (590, 1214)], float)
    out.append(shape(basin, C.GOLD, w=3.8, seed=pen.s()))
    out.append(clipped(basin, [path_el(halfplane(-70, (720, 1140)), C.GOLD_D)]))
    out.append(shape(ellipse_pts(680, 1150, 122, 16, n=14), C.GOLD_D, w=3.2, seed=pen.s()))
    out.append(sparkle(600, 1170, r=16, seed=pen.s()))
    # beakers + a squat tin
    for (bx, h) in ((180, 140), (260, 100)):
        bk = np.array([(bx - 34, 1214 - h), (bx + 34, 1214 - h), (bx + 38, 1214), (bx - 38, 1214)], float)
        out.append(blob(bk, C.LILAC_L, op=0.75, seed=pen.s(), smooth=False))
        out.append(path_el(np.array([(bx - 36, 1214 - h * 0.45), (bx + 36, 1214 - h * 0.45), (bx + 38, 1214), (bx - 38, 1214)]),
                           C.SKY, 0.8))
        out.append(outline(bk, w=3.2, seed=pen.s(), breaks=2, spline=False))
        out.append(ticks([(bx + 20, 1214 - h * 0.8), (bx + 20, 1214 - h * 0.6), (bx + 20, 1214 - h * 0.4)], length=10,
                         angle=0, seed=pen.s(), fine_ink=False, w=2))
        out.append(sparkle(bx - 18, 1214 - h * 0.8, r=8, seed=pen.s()))
    tin = np.array([(900, 1110), (1010, 1110), (1010, 1214), (900, 1214)], float)
    out.append(shape(tin, C.RED, w=3.6, seed=pen.s(), smooth=False))
    out.append(clipped(tin, [path_el(halfplane(-90, (980, 1100)), C.RED_D)]))
    out.append(shape(np.array([(912, 1140), (998, 1140), (998, 1184), (912, 1184)]), C.GOLD_L, w=2.6, seed=pen.s(), smooth=False))
    out.append(ink([(925, 1162), (985, 1162)], w=5, col=C.RED_D, seed=pen.s()))
    out.append(shape(ellipse_pts(955, 1110, 55, 10, n=12), C.LILAC_D, w=3, seed=pen.s()))
    return "".join(out)


def crowd():
    """extras: backs of reporters' heads and hats along the bottom edge (same line, fewer marks)."""
    pen = Pen("press.crowd")
    out = []
    specs = [(-120, 1880, 1.1, C.COBALT_D), (130, 1960, 1.2, C.LILAC_D), (420, 1910, 1.0, C.GOLD_D), (980, 1930, 1.15, C.COBALT),
             (1240, 1880, 1.0, C.RED_D)]
    for (x, y, s, hat) in specs:
        sh = np.array([(x - 190 * s, y + 300), (x - 160 * s, y + 90), (x - 60 * s, y + 40), (x + 60 * s, y + 40),
                       (x + 160 * s, y + 90), (x + 190 * s, y + 300)], float)
        out.append(shape(sh, C.COBALT_D, w=4.0, seed=pen.s()))
        hd = ellipse_pts(x, y - 30 * s, 90 * s, 100 * s, n=14)
        out.append(shape(hd, C.SKIN_D, w=4.0, seed=pen.s()))
        out.append(shape(np.array([(x - 104 * s, y - 70 * s), (x + 104 * s, y - 74 * s)] + [(x + 60 * s, y - 150 * s),
                                                                                            (x - 60 * s, y - 150 * s)]),
                         hat, w=3.6, seed=pen.s()))
        brim = ellipse_pts(x, y - 66 * s, 150 * s, 26 * s, n=14)
        out.append(shape(brim, hat, w=3.8, seed=pen.s()))
        out.append(ink([(x - 100 * s, y - 84 * s), (x + 100 * s, y - 88 * s)], w=4.0, col=INK, seed=pen.s()))
        out.append(ticks([(x - 50 * s, y + 30 * s), (x, y + 40 * s), (x + 40 * s, y + 30 * s)], length=6, angle=90,
                         seed=pen.s()))
        ear = ellipse_pts(x + 88 * s, y - 20 * s, 16 * s, 26 * s, n=8)
        out.append(shape(ear, C.SKIN_D, w=3, seed=pen.s()))
    return "".join(out)


def clock_hand(kind="second"):
    """pivot at (0, 0); points up."""
    pen = Pen("press.clockhand." + kind)
    if kind == "second":
        return ink([(0, 12), (0, -58)], w=2.4, col=C.RED, seed=pen.s(), taper=(0.05, 0.7)) + \
            path_el(ellipse_pts(0, 0, 5, 5, n=8), C.RED)
    L = 50 if kind == "minute" else 34
    return ink([(0, 8), (0, -L)], w=5, seed=pen.s(), taper=(0.05, 0.8))


CLOCK_C = (880.0, 150.0)
CLOCK_BOX = (-20, -70, 20, 20)

LAYERS = [("wall", wall, 0.55), ("shaft", shaft, 0.55), ("table", table, 0.85), ("crowd", crowd, 1.15)]
