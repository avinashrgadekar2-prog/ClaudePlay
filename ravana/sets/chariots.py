"""The two chariots, in side view. Local coords: floor of the car at y = 0, x = 0 at the middle of the floor.
Rama's (Indra's, driven by Matali) faces screen-right; Ravana's faces screen-left. Light from the upper right."""
import math

import numpy as np

from kit.ink import (INK, FINE, P, Pen, blob, clipped, crspline, ellipse_pts, fine, halfplane, ink, outline, path_el,
                     shape, sparkle, ticks, dots, dash_row)
from kit import palette as C


def wheel(spin=0.0, r=170, dark=False, name="wheel"):
    """spoked wheel centred at (0, 0); spin in degrees"""
    pen = Pen(f"chariot.{name}")
    out = []
    rim_c = C.INDIGO if dark else C.GOLD
    rim_d = C.INDIGO_D if dark else C.GOLD_D
    ring = ellipse_pts(0, 0, r, r, n=40)
    out.append(ink(np.vstack([ring, ring[:2]]), w=30, col=INK, seed=pen.s(), taper=(0.01, 0.01), press=0.05, wob=0.4))
    out.append(ink(np.vstack([ring, ring[:2]]), w=22, col=rim_c, seed=pen.s(), taper=(0.01, 0.01), press=0.05, wob=0.4))
    arc = ellipse_pts(0, 0, r, r, n=20, a0=math.radians(100), sweep=math.radians(150))
    out.append(ink(arc, w=12, col=rim_d, seed=pen.s(), taper=(0.2, 0.2)))
    for k in range(8):
        a = math.radians(spin + k * 45)
        out.append(ink([(math.cos(a) * 26, math.sin(a) * 26), (math.cos(a) * (r - 8), math.sin(a) * (r - 8))], w=10,
                       col=INK, seed=pen.s(), taper=(0.05, 0.05), press=0.1))
        out.append(ink([(math.cos(a) * 26, math.sin(a) * 26), (math.cos(a) * (r - 10), math.sin(a) * (r - 10))], w=5,
                       col=rim_c, seed=pen.s(), taper=(0.05, 0.05), press=0.1))
    out.append(shape(ellipse_pts(0, 0, 34, 34, n=14), rim_c, w=3.6, seed=pen.s(), breaks=1))
    out.append(shape(ellipse_pts(0, 0, 12, 12, n=10), C.RED, w=2.6, seed=pen.s(), breaks=1))
    for k in range(10):
        a = math.radians(spin * 1.0 + k * 36 + 18)
        out.append(path_el(ellipse_pts(math.cos(a) * r, math.sin(a) * r, 5, 5, n=6), C.GOLD_L if not dark else C.GOLD))
    if not dark:
        out.append(sparkle(r * 0.6, -r * 0.75, r=16, seed=pen.s()))
    return "".join(out)


WHEEL_BOX = (-200, -200, 200, 200)


def rama_back():
    """rear of Indra's chariot: the banner pole and the back panel (drawn behind Rama)"""
    pen = Pen("chariot.rama.back")
    out = []
    out.append(ink([(-250, 20), (-266, -1500)], w=12, col=C.GOLD_D, seed=pen.s(), taper=(0.02, 0.02), press=0.1))
    out.append(ink([(-250, 20), (-266, -1500)], w=4, seed=pen.s(), taper=(0.02, 0.02)))
    out.append(shape(ellipse_pts(-266, -1510, 18, 18, n=10), C.GOLD, w=3, seed=pen.s(), breaks=1))
    back = np.array([(-280, 0), (-240, -300), (-180, -340), (-180, 0)], float)
    out.append(shape(back, C.GOLD_D, w=4, seed=pen.s(), smooth=False))
    return "".join(out)


RAMA_BACK_BOX = (-320, -1550, -120, 60)


def rama_banner(phase=0.0):
    """Indra's banner streaming from the pole top: gold-edged crimson with a teal vajra mark"""
    pen = Pen("chariot.rama.banner")
    top, bot = [], []
    L = 300
    for i in range(11):
        u = i / 10
        wy = math.sin(u * 4.2 - phase * 6.28) * 24 * u
        w = 120 * (1 - u * 0.55)
        top.append((u * L, wy - w * 0.1))
        bot.append((u * L, wy + w * 0.9))
    poly = np.array(top + bot[::-1], float)
    out = [blob(poly, C.RED, seed=pen.s())]
    edge = np.array(bot, float)
    out.append(clipped(poly, [ink(edge - [0, 10], w=14, col=C.GOLD, seed=pen.s(), taper=(0.05, 0.3))]))
    out.append(outline(poly, w=3.4, seed=pen.s(), breaks=2))
    vx, vy = 90, top[3][1] + 52
    v = np.array([(vx - 26, vy), (vx, vy - 14), (vx + 26, vy), (vx, vy + 14)], float)
    out.append(shape(v, C.TEAL_L, w=2.4, seed=pen.s(), breaks=1, smooth=False))
    out.append(ink([(vx - 36, vy), (vx + 36, vy)], w=4, col=C.TEAL_L, seed=pen.s()))
    return "".join(out)


BANNER_BOX = (-20, -60, 330, 180)


def rama_front():
    """the car's gold body and rail (drawn in front of Rama's legs) and the driver's board at the front"""
    pen = Pen("chariot.rama.front")
    out = []
    body = np.array([(-300, 40), (-290, -300), (-240, -330), (-140, -300), (60, -300), (220, -330), (330, -380),
                     (370, -350), (330, -260), (300, 40)], float)
    out.append(blob(body, C.GOLD, seed=pen.s()))
    inner = [path_el(halfplane(80, (-40, -400)), C.GOLD_D)]
    inner.append(blob(np.array([(120, -280), (290, -330), (310, -280), (260, 0), (160, 0)]), C.GOLD_L, seed=pen.s()))
    # carved panels: lotus medallions and bead rows
    for (mx, my) in ((-170, -150), (0, -150), (170, -150)):
        out_m = ellipse_pts(mx, my, 56, 56, n=20)
        inner.append(blob(out_m, C.RED, seed=pen.s()))
        for k in range(8):
            a = k * math.pi / 4
            pet = np.array([(mx, my), (mx + math.cos(a - 0.3) * 44, my + math.sin(a - 0.3) * 44),
                            (mx + math.cos(a) * 54, my + math.sin(a) * 54), (mx + math.cos(a + 0.3) * 44, my + math.sin(a + 0.3) * 44)])
            inner.append(blob(pet, C.GOLD_L if k % 2 else C.GOLD, seed=pen.s()))
        inner.append(path_el(ellipse_pts(mx, my, 14, 14, n=10), C.RED_D))
    inner.append(dash_row(crspline(np.array([(-290, -260), (0, -262), (320, -300)], float), step=P(2)), spacing=14,
                          length=7, ang=90, col=FINE))
    inner.append(dash_row(crspline(np.array([(-290, -30), (300, -30)], float), step=P(2)), spacing=14, length=7, ang=90,
                          col=FINE))
    out.append(clipped(body, inner))
    out.append(outline(body, w=4.6, seed=pen.s(), breaks=4))
    for (mx, my) in ((-170, -150), (0, -150), (170, -150)):
        out.append(outline(ellipse_pts(mx, my, 56, 56, n=20), w=3.0, seed=pen.s(), breaks=2))
    # rail top: a gold bar with round finials
    out.append(ink([(-290, -306), (-140, -300), (60, -300), (220, -330), (340, -376)], w=14, col=C.GOLD_L, seed=pen.s(),
                   press=0.1))
    out.append(ink([(-290, -298), (-140, -292), (60, -292), (220, -322), (340, -368)], w=3, seed=pen.s()))
    for fx_, fy_ in ((-290, -320), (340, -392)):
        out.append(shape(ellipse_pts(fx_, fy_, 20, 22, n=12), C.GOLD, w=3, seed=pen.s(), breaks=1))
        out.append(sparkle(fx_ + 6, fy_ - 8, r=10, seed=pen.s()))
    # floor beam and the pole to the horses (off frame right)
    out.append(shape(np.array([(-320, 20), (420, 20), (420, 60), (-320, 60)], float), C.GOLD_D, w=4, seed=pen.s(), smooth=False))
    out.append(ink([(300, 30), (900, -40)], w=20, col=C.GOLD_D, seed=pen.s(), taper=(0.02, 0.1), press=0.1))
    out.append(ink([(300, 30), (900, -40)], w=4, seed=pen.s(), taper=(0.02, 0.1)))
    return "".join(out)


RAMA_FRONT_BOX = (-340, -420, 920, 80)
RAMA_WHEEL = (-40, 150)
RAMA_POLE = (-266, -1500)


def ravana_car():
    """Ravana's dark chariot: indigo body with gold spikes; Ravana stands behind its rail"""
    pen = Pen("chariot.ravana")
    out = []
    body = np.array([(300, 40), (296, -280), (250, -330), (140, -290), (-60, -290), (-220, -330), (-330, -390),
                     (-370, -350), (-320, -250), (-300, 40)], float)
    out.append(blob(body, C.INDIGO, seed=pen.s()))
    inner = [path_el(halfplane(80, (-120, -400)), C.INDIGO_D),
             blob(np.array([(180, -280), (280, -300), (290, 0), (220, 0)]), C.INDIGO_L, op=0.6, seed=pen.s())]
    inner.append(dash_row(crspline(np.array([(-300, -220), (0, -228), (290, -240)], float), step=P(2)), spacing=20,
                          length=9, ang=100, col=C.INDIGO_L, op=0.7))
    for (mx, my) in ((-160, -140), (60, -140)):
        sk = ellipse_pts(mx, my, 50, 46, n=16)
        inner.append(blob(sk, C.RED, seed=pen.s()))
        inner.append(path_el(ellipse_pts(mx, my, 20, 20, n=10), C.GOLD))
    out.append(clipped(body, inner))
    out.append(outline(body, w=4.6, seed=pen.s(), breaks=4))
    for k in range(7):
        x = -300 + k * 96
        y = -300 - (abs(x) * 0.08)
        sp = np.array([(x - 14, y + 10), (x, y - 50), (x + 14, y + 10)], float)
        out.append(shape(sp, C.GOLD, w=2.6, seed=pen.s(), breaks=1, smooth=False))
    out.append(ink([(-330, -390), (-120, -300), (140, -300), (300, -290)], w=12, col=C.GOLD, seed=pen.s(), press=0.1))
    out.append(shape(np.array([(-420, 20), (320, 20), (320, 60), (-420, 60)], float), C.INDIGO_D, w=4, seed=pen.s(), smooth=False))
    return "".join(out)


RAVANA_CAR_BOX = (-440, -460, 340, 80)
RAVANA_WHEEL = (60, 150)
