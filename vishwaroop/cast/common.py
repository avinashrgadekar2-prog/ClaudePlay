"""Shared limb and hand builders for the cast: bare tapered arms with gold armlets, hand shapes."""
import math

import numpy as np

from kit.ink import (INK, FINE, P, Pen, blob, clipped, crspline, ellipse_pts, fine, ink, normals, arclen, outline,
                     path_el, shape, sparkle, ticks, halfplane)
from kit.parts import hand
from kit import palette as C


def limb(joints, w0, w1, skin3, name, near=True, armlet=0.28, bracelet=True, light_ang=None, elbow=True,
         bulge=0.0, sleeve=None):
    """Bare tapered arm along shoulder-elbow-wrist (local coords). skin3 = (shade, base, light).
    The side facing away from the light gets the shade tone as a hard band. armlet: position 0..1 of a gold band
    (None for none). bulge: extra muscle swell on the upper arm. sleeve: (colour, shade colour, end 0..1)."""
    pen = Pen(name)
    sd, sb, sl = skin3
    j = np.array(joints, float)
    c = crspline(j, step=P(2))
    s, L = arclen(c)
    n = normals(c)
    wid = w0 + (w1 - w0) * s
    wid += bulge * np.exp(-((s - 0.25) / 0.14) ** 2)
    wid += 0.12 * w0 * np.exp(-((s - 0.5) / 0.08) ** 2)
    wid -= 0.1 * w1 * np.exp(-((s - 0.93) / 0.05) ** 2)
    left = c + n * (wid / 2)[:, None]
    right = c - n * (wid / 2)[:, None]
    d0 = c[1] - c[0]
    d0 /= np.linalg.norm(d0)
    cap = [c[0] + np.array([-d0[1], d0[0]]) * (wid[0] / 2) * math.cos(t) - d0 * (wid[0] / 2) * math.sin(t)
           for t in np.linspace(0, math.pi, 8)]
    poly = np.vstack([right[::-1][-1:], np.array(cap), left, right[::-1]])
    base = sb if near else sd
    out = [blob(poly, base, seed=pen.s(), jit=0.5)]
    inner = []
    # shade band along the side of the limb away from the light (light from upper right)
    side = -1 if light_ang is None else light_ang
    sh = np.vstack([c + n * side * (wid / 2 + 2)[:, None], (c + n * side * (wid * 0.08)[:, None])[::-1]])
    inner.append(path_el(sh, sd))
    if near:
        hl = np.vstack([c - n * side * (wid * 0.36)[:, None], (c - n * side * (wid * 0.2)[:, None])[::-1]])
        k0, k1 = int(len(c) * 0.08), int(len(c) * 0.4)
        inner.append(path_el(np.vstack([(c - n * side * (wid * 0.4)[:, None])[k0:k1],
                                        (c - n * side * (wid * 0.2)[:, None])[k0:k1][::-1]]), sl, 0.9))
    if sleeve:
        col, col_d, end = sleeve
        ke = int(len(c) * end)
        sl_poly = np.vstack([np.array(cap), left[:ke], right[:ke][::-1]])
        inner.append(path_el(sl_poly, col))
        inner.append(path_el(np.vstack([(c + n * side * (wid / 2 + 2)[:, None])[:ke],
                                        (c + n * side * (wid * 0.0)[:, None])[:ke][::-1]]), col_d))
        inner.append(ink([left[ke], c[ke], right[ke]], w=3.0, seed=pen.s()))
    out.append(clipped(poly, inner))
    k = max(1, len(left) // 12)
    out.append(ink(left[::k], w=4.0, seed=pen.s(), taper=(0.1, 0.1)))
    out.append(ink(right[::k], w=3.8, seed=pen.s(), taper=(0.1, 0.1)))
    if elbow:
        ie = int(len(c) * 0.5)
        p, nn = c[ie], n[ie]
        t_ = np.array([nn[1], -nn[0]])
        out.append(fine([p + nn * wid[ie] * 0.2 - t_ * 5, p + nn * wid[ie] * 0.05 + t_ * 6], w=1.8, seed=pen.s()))
        out.append(ticks([p - nn * wid[ie] * 0.25], length=6, angle=None, seed=pen.s()))

    def band(u, h, col, gem=False):
        i = min(len(c) - 2, int(len(c) * u))
        p, nn = c[i], n[i]
        t_ = c[i + 1] - c[i]
        t_ /= np.linalg.norm(t_) + 1e-9
        hw = wid[i] / 2 * 1.06
        b = np.array([p + nn * hw - t_ * h / 2, p + nn * hw + t_ * h / 2, p - nn * hw + t_ * h / 2, p - nn * hw - t_ * h / 2])
        r = [shape(b, col, w=2.8, seed=pen.s(), smooth=False, breaks=2)]
        r.append(fine([b[0] * 0.5 + b[1] * 0.5, b[3] * 0.5 + b[2] * 0.5], w=1.6, seed=pen.s()))
        if gem:
            g = p + nn * hw * 0.1
            r.append(shape(ellipse_pts(g[0], g[1], h * 0.42, h * 0.48, n=10), C.RED, w=2.2, seed=pen.s(), breaks=1))
            r.append(sparkle(g[0] + 2, g[1] - 3, r=7, seed=pen.s()))
        return "".join(r)

    if armlet is not None:
        out.append(band(armlet, 22, C.GOLD, gem=True))
    if bracelet:
        out.append(band(0.9, 14, C.GOLD))
        out.append(band(0.95, 9, C.GOLD_D))
    return "".join(out)


def tube(joints, widths, fill, fill_d, name, folds=4):
    """a cloth or limb tube along joints; widths sampled along its length (list). Shade on the left side."""
    pen = Pen(name)
    j = np.array(joints, float)
    c = crspline(j, step=P(2))
    s_, L = arclen(c)
    n = normals(c)
    wid = np.interp(s_, np.linspace(0, 1, len(widths)), widths)
    left = c + n * (wid / 2)[:, None]
    right = c - n * (wid / 2)[:, None]
    poly = np.vstack([left, right[::-1]])
    out = [blob(poly, fill, seed=pen.s(), jit=0.6)]
    shade_side = 1 if n[len(n) // 2][0] < 0 else -1
    sh = np.vstack([c + n * shade_side * (wid / 2 + 2)[:, None], (c + n * shade_side * (wid * 0.1)[:, None])[::-1]])
    out.append(clipped(poly, [path_el(sh, fill_d)]))
    out.append(outline(poly, w=4.0, seed=pen.s(), breaks=3))
    for k in range(folds):
        i = int(len(c) * (0.15 + 0.7 * k / max(1, folds - 1)))
        p, nn = c[i], n[i]
        t_ = c[min(len(c) - 1, i + 1)] - c[i]
        t_ /= np.linalg.norm(t_) + 1e-9
        hw = wid[i] / 2
        out.append(fine([p + nn * hw * 0.8, p + nn * hw * 0.1 + t_ * hw * 0.35, p - nn * hw * 0.6 + t_ * hw * 0.1], w=2.0,
                        seed=pen.s()))
    return "".join(out)


def wrist(joints, ext=8):
    """(x, y, angle) of the wrist in limb-local coords; angle so that hand +y follows the forearm."""
    j = np.array(joints, float)
    d = j[-1] - j[-2]
    ang = math.degrees(math.atan2(d[1], d[0])) - 90
    u = d / np.linalg.norm(d)
    return j[-1][0] + u[0] * ext, j[-1][1] + u[1] * ext, ang


# ------------------------------------------------------------------ hand shapes (wrist at 0,0; fingers toward +y)
OPEN = dict(
    palm=[(-30, -6), (30, -6), (44, 28), (42, 62), (28, 80), (-30, 82), (-44, 58), (-46, 24)],
    fingers=[((-27, 76), 108, [21, 14, 11], [0, 4, 6], 20),
             ((-8, 80), 98, [23, 15, 12], [0, 3, 4], 21),
             ((11, 79), 86, [22, 14, 11], [0, -3, -5], 20, {"ring": True}),
             ((28, 72), 70, [16, 11, 9], [0, -5, -7], 17)],
    thumb=((38, 22), 20, [22, 16, 12], [0, 16, 14], 22),
    back=False, crease=[[(-32, 48), (0, 38), (32, 46)], [(-14, 64), (14, 58), (36, 62)], [(22, 8), (10, 34), (-6, 62)]],
    palm_shade=[(14, -10), (70, -10), (70, 100), (36, 100)],
)
GRIP = dict(  # back of the hand, fingers wrapped toward the viewer around a rod crossing at y~84
    palm=[(-32, -6), (32, -6), (44, 34), (40, 70), (-38, 72), (-44, 34)],
    fingers=[((-28, 66), 150, [17, 14, 11], [0, -80, -70], 20, {"over": True}),
             ((-10, 70), 130, [19, 15, 11], [0, -80, -66], 21, {"over": True}),
             ((9, 70), 115, [18, 14, 11], [0, -80, -64], 20, {"over": True, "ring": True}),
             ((26, 64), 100, [15, 11, 9], [0, -78, -60], 17, {"over": True})],
    thumb=((-38, 30), 120, [20, 17, 13], [0, -30, -40], 22),
    back=True, knuckles=[(-26, 64), (-8, 68), (10, 68), (26, 62)], thumb_over=False,
    palm_shade=[(16, -10), (70, -10), (70, 100), (40, 100)],
)
HOOK = dict(  # drawing the string: three fingers hooked, thumb and little finger tucked
    palm=[(-32, -6), (32, -6), (44, 34), (40, 70), (-38, 72), (-44, 34)],
    fingers=[((-28, 66), 100, [18, 14, 11], [0, 60, 70], 20),
             ((-10, 70), 96, [20, 15, 11], [0, 64, 70], 21),
             ((9, 70), 90, [19, 14, 11], [0, 66, 70], 20, {"ring": True}),
             ((26, 64), 120, [14, 10, 8], [0, 80, 70], 17)],
    thumb=((-38, 30), 120, [20, 17, 13], [0, 40, 40], 22),
    back=True, knuckles=[(-26, 64), (-8, 68), (10, 68), (26, 62)], thumb_over=True,
    palm_shade=[(16, -10), (70, -10), (70, 100), (40, 100)],
)
POINT = dict(  # index straight out, the rest curled
    palm=[(-32, -6), (32, -6), (44, 34), (40, 70), (-38, 72), (-44, 34)],
    fingers=[((-28, 66), 92, [22, 16, 13], [0, 2, 2], 20, {"over": True}),
             ((-10, 70), 130, [19, 15, 11], [0, -80, -66], 21, {"over": True}),
             ((9, 70), 115, [18, 14, 11], [0, -80, -64], 20, {"over": True, "ring": True}),
             ((26, 64), 100, [15, 11, 9], [0, -78, -60], 17, {"over": True})],
    thumb=((-38, 30), 120, [20, 17, 13], [0, -30, -40], 22),
    back=True, knuckles=[(-8, 68), (10, 68), (26, 62)], thumb_over=False,
    palm_shade=[(16, -10), (70, -10), (70, 100), (40, 100)],
)
SPLAY = dict(  # release: fingers flung open, back of the hand to us
    palm=[(-30, -6), (30, -6), (44, 30), (40, 64), (-34, 68), (-44, 30)],
    fingers=[((-28, 62), 130, [21, 14, 11], [0, 8, 10], 19),
             ((-10, 68), 104, [23, 15, 12], [0, 6, 8], 20),
             ((10, 68), 80, [22, 14, 11], [0, -4, -6], 20, {"ring": True}),
             ((28, 60), 54, [16, 11, 9], [0, -8, -10], 17)],
    thumb=((-38, 24), 160, [20, 16, 12], [0, 10, 12], 21),
    back=True, knuckles=[(-24, 58), (-8, 64), (10, 64), (26, 58)], thumb_over=False,
)
FIST = dict(
    palm=[(-32, -6), (32, -6), (44, 34), (40, 70), (-38, 72), (-44, 34)],
    fingers=[((-28, 66), 150, [17, 14, 11], [0, -95, -80], 20, {"over": True}),
             ((-10, 70), 130, [19, 15, 11], [0, -95, -80], 21, {"over": True}),
             ((9, 70), 115, [18, 14, 11], [0, -95, -80], 20, {"over": True, "ring": True}),
             ((26, 64), 100, [15, 11, 9], [0, -95, -76], 17, {"over": True})],
    thumb=((-38, 30), 100, [20, 17, 13], [0, -50, -40], 22),
    back=True, knuckles=[(-26, 64), (-8, 68), (10, 68), (26, 62)], thumb_over=True,
)
HANDS = {"open": OPEN, "grip": GRIP, "hook": HOOK, "point": POINT, "splay": SPLAY, "fist": FIST}
HAND_BOX = (-120, -40, 120, 200)


def hand_svg(kind, skin3, nail_col, lit=True, flip=False, seed=0, scale=1.0, fat=1.0):
    spec = HANDS[kind]
    if scale != 1.0 or fat != 1.0:
        spec = dict(spec)
        spec["palm"] = [(x * scale * fat, y * scale) for x, y in spec["palm"]]
        spec["fingers"] = [((f[0][0] * scale * fat, f[0][1] * scale), f[1], [l * scale for l in f[2]], f[3], f[4] * scale * fat)
                           + tuple(f[5:]) for f in spec["fingers"]]
        t = spec["thumb"]
        spec["thumb"] = ((t[0][0] * scale * fat, t[0][1] * scale), t[1], [l * scale for l in t[2]], t[3], t[4] * scale * fat) + tuple(t[5:])
        spec["knuckles"] = [(x * scale * fat, y * scale) for x, y in spec.get("knuckles", [])]
        spec["crease"] = [[(x * scale * fat, y * scale) for x, y in cr] for cr in spec.get("crease", [])]
        spec["palm_shade"] = [(x * scale, y * scale) for x, y in spec["palm_shade"]] if spec.get("palm_shade") else None
    return hand(spec, seed=seed + (7 if lit else 8), lit=lit, flip=flip, skin3=skin3, nail_col=nail_col)
