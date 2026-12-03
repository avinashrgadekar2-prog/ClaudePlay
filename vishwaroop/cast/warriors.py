"""The warriors Arjuna sees inside the jaws: Bhishma, Drona, Karna and helmeted soldiers. These are the film's
caricatures: big noses, heavy jaws, terrified lilac eyes. Bloodless: they tumble into the dark, nothing worse.
Whole figure in one part, frontal. Local coords: neck base (0, 0), y down; the face is centred near (0, -150)."""
import math

import numpy as np

from kit.ink import (INK, FINE, P, Pen, blob, clipped, crspline, ellipse_pts, fine, halfplane, ink, outline, path_el,
                     shape, sparkle, ticks, dots)
from kit.parts import eye, brow, open_mouth, barbed
from kit import palette as C
from cast.common import limb, wrist, hand_svg, tube

SK = C.WHEAT

KINDS = {
    # face: half-width, top y, chin y; nose: length; beard; hair; head-gear; cloth colours (main, shade, trim)
    "bhishma": dict(fw=104, top=-300, chin=-30, nose=46, beard="long", hair="white", gear="diadem",
                    cloth=(C.LILAC_L, C.LILAC, C.GOLD), brows=12),
    "drona": dict(fw=96, top=-310, chin=-40, nose=54, beard="short", hair="shikha", gear=None,
                  cloth=(C.SAFFRON_L, C.RED, C.LILAC_L), brows=10),
    "karna": dict(fw=100, top=-290, chin=-40, nose=40, beard=None, hair="black", gear="crown",
                  cloth=(C.GOLD, C.GOLD_D, C.GOLD_L), brows=0, kundala=True),
    "soldier": dict(fw=110, top=-280, chin=-36, nose=60, beard="tache", hair=None, gear="helmet",
                    cloth=(C.TEAL, C.TEAL_D, C.GOLD), brows=4),
}


def face_poly(k):
    fw, top, chin = k["fw"], k["top"], k["chin"]
    half = [(0, top), (fw * 0.6, top + 6), (fw * 0.95, top + 50), (fw, top + 120), (fw * 1.04, top + 180),
            (fw * 0.96, chin - 50), (fw * 0.7, chin - 10), (fw * 0.3, chin + 6), (0, chin + 8)]
    return np.array(half + [(-x, y) for (x, y) in half[-2:0:-1]], float)


def head(kind, mood="fear"):
    k = KINDS[kind]
    pen = Pen(f"warrior.head.{kind}")
    sd, sb, sl = SK
    out = []
    fw, top, chin = k["fw"], k["top"], k["chin"]
    cy = (top + chin) / 2
    face = face_poly(k)
    # hair behind
    if k["hair"] in ("white", "black"):
        col = C.LILAC_L if k["hair"] == "white" else INK
        hb = np.array([(-fw - 30, top + 60), (-fw - 50, cy + 60), (-fw - 20, chin + 10), (fw + 20, chin + 10),
                       (fw + 50, cy + 60), (fw + 30, top + 60), (0, top - 20)], float)
        out.append(barbed(hb, col, seed=pen.s(), barbs=12, length=10, edge=(0.0, 0.5)))
        if col != INK:
            out.append(outline(hb, w=3.4, seed=pen.s(), breaks=3))
    # neck
    nk = np.array([(-40, chin - 20), (40, chin - 20), (46, 20), (-46, 20)], float)
    out.append(blob(nk, sb, seed=pen.s()))
    out.append(clipped(nk, [path_el(halfplane(75, (-20, chin)), sd)]))
    out.append(ink([(-40, chin - 10), (-46, 20)], w=3.6, seed=pen.s()))
    out.append(ink([(40, chin - 10), (46, 20)], w=3.6, seed=pen.s()))
    # ears
    for sgn in (-1, 1):
        ex = sgn * fw
        ear = np.array([(ex, cy - 40), (ex + sgn * 30, cy - 50), (ex + sgn * 36, cy - 10), (ex + sgn * 20, cy + 24),
                        (ex, cy + 16)], float)
        out.append(shape(ear, sb if sgn > 0 else sd, w=3.2, seed=pen.s(), breaks=1))
        if k.get("kundala"):
            ring = ellipse_pts(ex + sgn * 18, cy + 46, 18, 22, n=16)
            out.append(shape(ring, C.GOLD, w=3, seed=pen.s(), breaks=1))
            out.append(shape(ellipse_pts(ex + sgn * 18, cy + 46, 8, 10, n=10), C.RED, w=2, seed=pen.s(), breaks=1))
            out.append(sparkle(ex + sgn * 26, cy + 34, r=10, seed=pen.s()))
    # face
    out.append(blob(face, sb, seed=pen.s()))
    out.append(clipped(face, [path_el(halfplane(75, (-fw * 0.85, top)), sd),
                              blob(ellipse_pts(fw * 0.45, top + 60, 30, 18, n=10), sl, op=0.8, seed=pen.s())]))
    out.append(outline(face, w=4.2, seed=pen.s(), breaks=4))
    # head-gear and hair on top
    if k["hair"] == "shikha":
        # bald dome with a tuft, three ash lines on the brow
        out.append(ink([(0, top + 4), (-10, top - 40), (14, top - 70), (30, top - 50)], w=10, col=C.LILAC_L,
                       seed=pen.s(), taper=(0.2, 0.8)))
        out.append(fine([(0, top + 4), (-8, top - 36), (14, top - 64)], w=1.8, seed=pen.s()))
        for j in range(3):
            out.append(ink([(-50, top + 52 + j * 12), (50, top + 50 + j * 12)], w=4, col=C.LILAC_L, seed=pen.s(),
                           taper=(0.2, 0.2)))
        side = np.array([(-fw - 4, cy - 50), (-fw - 30, cy + 10), (-fw - 10, cy + 60), (-fw + 6, cy + 10)], float)
        for sgn in (-1, 1):
            out.append(barbed(side * [sgn, 1], C.LILAC_L, seed=pen.s(), barbs=5, length=7))
    if k["gear"] == "helmet":
        hm = np.array([(-fw - 14, top + 80), (-fw + 4, top - 10), (-40, top - 60), (0, top - 120), (40, top - 60),
                       (fw - 4, top - 10), (fw + 14, top + 80), (fw * 0.6, top + 70), (0, top + 64),
                       (-fw * 0.6, top + 70)], float)
        out.append(shape(hm, C.GOLD_D, w=4, seed=pen.s(), breaks=2))
        out.append(clipped(hm, [path_el(halfplane(75, (-20, top)), C.VIOLET_D, 0.5),
                                blob(np.array([(20, top - 60), (60, top - 20), (70, top + 40), (40, top + 30)]),
                                     C.GOLD, seed=pen.s())]))
        out.append(ink([(0, top - 120), (0, top - 150)], w=8, seed=pen.s(), taper=(0.1, 0.6)))
        out.append(shape(ellipse_pts(0, top - 160, 12, 14, n=10), C.RED, w=2.4, seed=pen.s(), breaks=1))
        out.append(dots([(x, top + 70) for x in range(-90, 100, 22)], r=3.6, col=C.GOLD_L, op=1.0, seed=pen.s()))
        # nose guard
        out.append(shape(np.array([(-8, top + 64), (8, top + 64), (6, top + 130), (-6, top + 130)], float), C.GOLD_D,
                         w=2.6, seed=pen.s(), smooth=False, breaks=1))
    elif k["gear"] in ("diadem", "crown"):
        tall = 90 if k["gear"] == "crown" else 40
        cr = np.array([(-fw - 6, top + 50), (-fw + 10, top - tall * 0.5), (-40, top - tall * 0.6), (0, top - tall),
                       (40, top - tall * 0.6), (fw - 10, top - tall * 0.5), (fw + 6, top + 50), (0, top + 34)], float)
        out.append(shape(cr, C.GOLD, w=3.6, seed=pen.s(), breaks=2, smooth=False))
        out.append(clipped(cr, [path_el(halfplane(75, (-20, top)), C.GOLD_D)]))
        out.append(shape(ellipse_pts(0, top + 6, 14, 16, n=10), C.RED if kind == "karna" else C.TEAL, w=2.4,
                         seed=pen.s(), breaks=1))
        out.append(sparkle(30, top - tall * 0.4, r=12, seed=pen.s()))
    # brows: bushy and raised (caricature)
    b = k["brows"]
    for sgn in (-1, 1):
        pts = [(sgn * 14, cy - 60 - b * 0.4), (sgn * 46, cy - 84 - b), (sgn * 86, cy - 70 - b * 0.6)]
        out.append(brow(pts, w=9 if k["hair"] in ("white", "shikha") else 7, seed=pen.s(), hairs=True,
                        col=C.LILAC_L if k["hair"] in ("white", "shikha") else INK, bushy=2))
        if k["hair"] in ("white", "shikha"):
            out.append(ink(pts, w=2.0, seed=pen.s(), op=0.8))
    # eyes: terror
    for sgn in (-1, 1):
        out.append(eye(sgn * 44, cy - 34, 20, mood=mood, look=(0.0, -0.4), side=sgn, seed=pen.s(), skin=sb, skin_d=sd,
                       bags=1))
    # nose: big
    nl = k["nose"]
    nose = np.array([(-6, cy - 40), (8, cy - 40), (26, cy - 40 + nl * 0.8), (34, cy - 40 + nl), (10, cy - 34 + nl * 1.1),
                     (-14, cy - 34 + nl * 1.05), (-22, cy - 40 + nl * 0.9)], float)
    out.append(shape(nose, sb, w=3.6, seed=pen.s(), breaks=2))
    out.append(clipped(nose, [path_el(halfplane(75, (0, cy)), sd)]))
    out.append(path_el(ellipse_pts(14, cy - 38 + nl, 5, 3, n=8), INK))
    # mouth: a yell
    my = cy - 20 + nl * 1.25
    up = np.array([(-40, my), (-14, my - 8), (14, my - 8), (40, my)], float)
    lo = np.array([(-36, my + 8), (-14, my + 50), (14, my + 50), (36, my + 8)], float)
    out.append(open_mouth(up, lo, seed=pen.s(), teeth_up=6, teeth_low=5, gums=False, w=3.4, lip_col=sd, skin=sb))
    # beard / moustache
    if k["beard"] == "long":
        bd = np.array([(-fw, cy + 10), (-fw * 0.7, my + 20), (-50, chin + 80), (-20, chin + 220), (0, chin + 260),
                       (24, chin + 210), (54, chin + 80), (fw * 0.7, my + 20), (fw, cy + 10), (60, my + 70),
                       (0, my + 80), (-60, my + 70)], float)
        out.append(barbed(bd, C.LILAC_L, seed=pen.s(), barbs=16, length=10))
        out.append(outline(bd, w=3.6, seed=pen.s(), breaks=3))
        for x0 in (-40, -10, 20):
            out.append(fine([(x0, my + 90), (x0 * 0.6, chin + 100), (x0 * 0.3, chin + 200)], w=1.8, seed=pen.s()))
    elif k["beard"] == "short":
        bd = np.array([(-fw * 0.9, cy + 20), (-60, chin + 30), (0, chin + 80), (60, chin + 30), (fw * 0.9, cy + 20),
                       (50, my + 64), (0, my + 70), (-50, my + 64)], float)
        out.append(barbed(bd, C.LILAC_L, seed=pen.s(), barbs=12, length=8))
        out.append(outline(bd, w=3.4, seed=pen.s(), breaks=3))
    if k["beard"] in ("long", "short", "tache"):
        col = INK if k["beard"] == "tache" else C.LILAC_L
        for sgn in (-1, 1):
            m = [(sgn * 4, my - 14), (sgn * 40, my - 12), (sgn * 74, my + 6), (sgn * 86, my - 14)]
            out.append(ink(m, w=12, col=INK, seed=pen.s(), taper=(0.1, 0.8)))
            if col != INK:
                out.append(ink(m, w=8, col=col, seed=pen.s(), taper=(0.1, 0.8)))
    # sweat drops (terror) and shock ticks
    out.append(shape(np.array([(fw + 10, top + 90), (fw + 20, top + 110), (fw + 10, top + 122), (fw, top + 110)], float),
                     C.LILAC_L, w=2, seed=pen.s(), breaks=1))
    out.append(ticks([(-fw - 30, top + 40), (-fw - 44, top + 80), (fw + 40, top + 40)], length=14, angle=None,
                     seed=pen.s(), w=3, fine_ink=False))
    return "".join(out)


POSES = {
    "flail": dict(l=[(0, 0), (-90, -120), (-60, -260)], r=[(0, 0), (110, -100), (200, -220)],
                  ll=[(-50, 330), (-120, 480), (-100, 640)], lr=[(50, 330), (140, 440), (240, 520)]),
    "reach": dict(l=[(0, 0), (-150, 40), (-290, -20)], r=[(0, 0), (90, -140), (60, -300)],
                  ll=[(-50, 330), (-60, 500), (-150, 620)], lr=[(50, 330), (90, 500), (60, 660)]),
}


def figure(kind, pose="flail", mood="fear"):
    k = KINDS[kind]
    pen = Pen(f"warrior.fig.{kind}.{pose}")
    cm, cd, ct = k["cloth"]
    P_ = POSES[pose]
    out = []
    sh_l, sh_r = (-120, 40), (120, 40)
    # legs: cloth tubes with feet
    for name, j in (("ll", P_["ll"]), ("lr", P_["lr"])):
        jj = np.array(j, float)
        out.append(tube(jj, [110, 90, 66], cm if kind != "karna" else C.LILAC_L,
                        cd if kind != "karna" else C.LILAC, f"warrior.{kind}.{pose}.{name}", folds=3))
        d = jj[-1] - jj[-2]
        d /= np.linalg.norm(d)
        n = np.array([-d[1], d[0]])
        ft = np.array([jj[-1] - n * 30, jj[-1] + n * 30, jj[-1] + d * 40 + n * 50, jj[-1] + d * 60 + n * 30,
                       jj[-1] + d * 54 - n * 30], float)
        out.append(shape(ft, SK[1], w=3.2, seed=pen.s(), breaks=1))
    # torso
    t = np.array([(-60, -10), (60, -10), (130, 30), (140, 120), (110, 240), (96, 340), (-96, 340), (-110, 240),
                  (-140, 120), (-130, 30)], float)
    out.append(blob(t, cm, seed=pen.s()))
    inner = [path_el(halfplane(75, (-40, 0)), cd)]
    if kind == "karna":
        # the golden armour he was born with: scales as ticks, a sun on the chest
        inner.append(ticks([(x, y) for y in range(60, 330, 40) for x in range(-100 + (y // 40 % 2) * 20, 120, 40)],
                           length=10, angle=70, seed=pen.s(), w=2.2, fine_ink=False))
    elif kind == "soldier":
        inner.append(path_el(np.array([(-150, 220), (150, 220), (150, 360), (-150, 360)]), C.VIOLET))
    out.append(clipped(t, inner))
    out.append(outline(t, w=4.2, seed=pen.s(), breaks=3))
    if kind == "karna":
        out.append(shape(ellipse_pts(0, 130, 40, 40, n=14), C.GOLD_L, w=3, seed=pen.s(), breaks=1))
        for a in range(12):
            r = math.radians(a * 30)
            out.append(ink([(math.cos(r) * 46, 130 + math.sin(r) * 46), (math.cos(r) * 62, 130 + math.sin(r) * 62)],
                           w=4, col=C.GOLD_D, seed=pen.s(), taper=(0.1, 0.6)))
        out.append(sparkle(14, 116, r=14, seed=pen.s()))
    else:
        # sash across the chest, gold trim
        out.append(shape(np.array([(-130, 40), (-100, 24), (110, 260), (90, 290)], float), ct, w=3, seed=pen.s(),
                         smooth=False, breaks=1))
    out.append(ink([(-100, 320), (100, 320)], w=14, col=INK, seed=pen.s(), press=0.05))
    out.append(ink([(-100, 320), (100, 320)], w=9, col=C.GOLD, seed=pen.s(), press=0.05))
    # arms with open, flailing hands
    for name, j, sh, flip in (("l", P_["l"], sh_l, True), ("r", P_["r"], sh_r, False)):
        jj = [(x + sh[0], y + sh[1]) for (x, y) in j]
        out.append(limb(jj, 56, 40, SK, f"warrior.{kind}.{pose}.arm.{name}", near=not flip, bulge=8, armlet=0.3))
        wx, wy, wa = wrist(jj, ext=6)
        out.append(f'<g transform="translate({wx:.1f} {wy:.1f}) rotate({wa:.2f}) scale(0.9)">'
                   + hand_svg("splay", SK, C.NAIL, lit=not flip, flip=flip, seed=11) + "</g>")
    out.append(head(kind, mood))
    return "".join(out)


BOX = (-420, -560, 420, 760)
