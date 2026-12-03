"""Reusable body-part kit: eyes with a hooded lid, brows, mouths with real teeth,
padded fingers and hands, barbed hair edges."""
import math

import numpy as np

from .ink import (INK, FINE, FINE_OP, K, P, blob, clipped, ellipse_pts, fine, ink, outline, path_el,
                  shape, ticks, dots, crspline, normals, arclen, Noise1, lerp, RNG)
from . import palette as C


# ------------------------------------------------------------------ eyes
def eye(cx, cy, r, mood="neutral", look=(0.0, 0.0), side=1, seed=0, skin=C.SKIN, skin_d=C.SKIN_D,
        bags=2, squash=0.78, lash=5.0, lid=None):
    """Small eye with lilac white, hooded lid and a thick lash line.
    side=+1: outer corner to the right; -1: outer corner to the left.
    mood: neutral | blink | smug | shock | anger | sick | bliss | fear | squint"""
    out = []
    rs = RNG(seed)
    if mood in ("blink", "bliss", "squint"):
        # closed lid: a heavy curve, lashes at outer corner
        bend = -0.35 if mood == "bliss" else 0.32
        if mood == "squint":
            bend = 0.05
        pts = [(cx - r * 1.05 * side, cy), (cx, cy + r * bend), (cx + r * 1.1 * side, cy - r * 0.05)]
        out.append(ink(pts, w=lash, seed=seed + 1, taper=(0.25, 0.2), press=0.5))
        out.append(ink([(cx + r * 0.95 * side, cy - r * 0.02), (cx + r * 1.4 * side, cy - r * 0.3)], w=lash * 0.6,
                       seed=seed + 2, taper=(0.1, 0.8)))
        # crease above
        out.append(fine([(cx - r * 0.9 * side, cy - r * 0.55), (cx, cy - r * 0.85), (cx + r * 0.9 * side, cy - r * 0.5)],
                        w=2.0, seed=seed + 3))
        for k in range(bags):
            yy = cy + r * (0.55 + 0.38 * k)
            out.append(fine([(cx - r * 0.75 * side, yy - r * 0.1), (cx + r * 0.05 * side, yy + r * 0.18),
                             (cx + r * 0.85 * side, yy - r * 0.05)], w=1.8, seed=seed + 10 + k))
        return "".join(out)

    if mood in ("shock", "fear"):
        R = r * (1.55 if mood == "shock" else 1.3)
        white = ellipse_pts(cx, cy - r * 0.15, R, R * 0.98, n=14)
        out.append(blob(white, C.LILAC, jit=0.5, seed=seed))
        pr = r * (0.13 if mood == "shock" else 0.2)
        px_, py_ = cx + look[0] * R * 0.3, cy - r * 0.15 + look[1] * R * 0.3
        out.append(path_el(ellipse_pts(px_, py_, pr, pr, n=8), INK))
        out.append(outline(white, w=3.2, seed=seed + 4, breaks=2))
        # lid crease pushed up
        out.append(fine([(cx - R * 0.9 * side, cy - R * 0.95), (cx, cy - R * 1.35), (cx + R * 0.9 * side, cy - R * 1.0)],
                        w=2.0, seed=seed + 5))
        for k in range(bags):
            yy = cy + R * (0.9 + 0.25 * k)
            out.append(fine([(cx - R * 0.6 * side, yy - r * 0.1), (cx, yy + r * 0.12), (cx + R * 0.7 * side, yy - r * 0.08)],
                            w=1.6, seed=seed + 10 + k))
        return "".join(out)

    # open almond
    rx, ry = r * 1.08, r * squash
    al = np.array([
        (cx - rx * side, cy + ry * 0.05),
        (cx - rx * 0.45 * side, cy - ry * 0.95),
        (cx + rx * 0.35 * side, cy - ry * 0.98),
        (cx + rx * side, cy - ry * 0.15),
        (cx + rx * 0.45 * side, cy + ry * 0.8),
        (cx - rx * 0.35 * side, cy + ry * 0.82),
    ])
    if lid is None:
        lid = {"neutral": 0.36, "smug": 0.62, "anger": 0.5, "sick": 0.66, "joy": 0.5, "sly": 0.55}.get(mood, 0.42)
    pupil_r = r * {"anger": 0.32, "sick": 0.42}.get(mood, 0.46)
    inner = []
    inner.append(blob(al, C.LILAC, jit=0.3, seed=seed))
    px_ = cx + look[0] * rx * 0.45
    py_ = cy + look[1] * ry * 0.35 + ry * 0.05
    inner.append(path_el(ellipse_pts(px_, py_, pupil_r, pupil_r * 1.05, n=10), INK))
    inner.append(path_el(ellipse_pts(px_ - pupil_r * 0.35, py_ - pupil_r * 0.35, pupil_r * 0.22, pupil_r * 0.22, n=6),
                         C.LILAC_L, 0.9))
    # upper lid (skin) coming down over the eye; anger slants toward the nose
    top = cy - ry * 1.05
    edge_y = top + (2 * ry) * lid
    inner_dy = {"anger": ry * 0.55, "sick": -ry * 0.1, "smug": -ry * 0.05}.get(mood, 0.0)
    outer_dy = {"anger": -ry * 0.25, "sick": ry * 0.15}.get(mood, 0.0)
    lidpoly = np.array([
        (cx - rx * 1.4 * side, top - ry), (cx + rx * 1.4 * side, top - ry),
        (cx + rx * 1.4 * side, edge_y + outer_dy), (cx + rx * 0.2 * side, edge_y + ry * 0.12),
        (cx - rx * 0.6 * side, edge_y + inner_dy * 0.8), (cx - rx * 1.4 * side, edge_y + inner_dy),
    ])
    inner.append(path_el(lidpoly, skin))
    # lower lid push-up for smug/joy
    if mood in ("smug", "joy", "sly"):
        low = np.array([(cx - rx * 1.4, cy + ry * 1.5), (cx + rx * 1.4, cy + ry * 1.5),
                        (cx + rx * 1.4, cy + ry * 0.45), (cx, cy + ry * 0.25), (cx - rx * 1.4, cy + ry * 0.45)])
        inner.append(path_el(low, skin))
    out.append(clipped(crspline(al, closed=True, step=P(2)), inner))
    # lash line along the lid edge (thick, heavier to the outer corner)
    def lid_y(x):
        u = (x - cx) / (rx * side)
        base = edge_y + ry * 0.12 * (1 - u * u)
        tilt = inner_dy if u < 0 else outer_dy
        return base + tilt * abs(u)
    xs = np.linspace(-rx * 1.0, rx * 1.08, 7) * side + cx
    lashpts = [(x, min(lid_y(x), cy + ry * 0.6)) for x in xs]
    out.append(ink(lashpts, w=lash, seed=seed + 7, taper=(0.15, 0.05), peak=0.75, press=0.5))
    ox, oy = lashpts[-1]
    out.append(ink([(ox, oy), (ox + r * 0.45 * side, oy - r * 0.35)], w=lash * 0.7, seed=seed + 8, taper=(0.05, 0.9)))
    # eye outline lower (fine)
    low_pts = [(cx - rx * side, cy + ry * 0.05), (cx - rx * 0.2 * side, cy + ry * 0.85), (cx + rx * 0.9 * side, cy + ry * 0.1)]
    out.append(fine(low_pts, w=1.9, seed=seed + 9))
    # crease above lid (hooded)
    cy2 = min(top, edge_y - ry * 0.4) - ry * 0.25
    out.append(fine([(cx - rx * 1.0 * side, cy2 + ry * 0.4 + inner_dy * 0.6), (cx, cy2), (cx + rx * 1.15 * side, cy2 + ry * 0.35 + outer_dy * 0.5)],
                    w=2.0, seed=seed + 11))
    # stacked bags
    for k in range(bags):
        yy = cy + ry * (1.25 + 0.55 * k)
        out.append(fine([(cx - rx * 0.85 * side, yy - ry * 0.25), (cx + rx * 0.05 * side, yy + ry * 0.2),
                         (cx + rx * 1.0 * side, yy - ry * 0.15)], w=1.8 - 0.2 * k, seed=seed + 20 + k))
    return "".join(out)


def brow(pts, w=6.0, seed=0, hairs=True, col=INK, bushy=0):
    """Brow as a tapered heavy stroke plus hair ticks."""
    out = [ink(pts, w=w, seed=seed, taper=(0.15, 0.55), peak=0.3, press=0.4, col=col)]
    if hairs:
        c = crspline(pts, step=P(3))
        rng = RNG(seed + 3)
        n = len(c)
        k = max(1, n // (8 + bushy * 6))
        for i in range(0, n - 1, k):
            x, y = c[i]
            d = c[min(n - 1, i + 1)] - c[max(0, i - 1)]
            a = math.atan2(d[1], d[0]) - 0.5 + rng.uniform(-0.3, 0.3)
            L = P(w * (1.1 + bushy * 0.8)) * rng.uniform(0.7, 1.2)
            out.append(ink([(x, y + P(1)), (x + math.cos(a) * L, y + math.sin(a) * L - P(1))], w=w * 0.4,
                           seed=int(rng.integers(1e9)), taper=(0.2, 0.7), col=col))
    return "".join(out)


# ------------------------------------------------------------------ mouths
def teeth_row(edge, n, h, down=True, seed=0, fill=C.LILAC_L, gap_front=False):
    """Individual teeth hanging from (down=True) or standing on an edge polyline."""
    c = crspline(edge, step=P(1.5))
    s, L = arclen(c)
    rng = RNG(seed)
    out = []
    bounds = np.linspace(0, 1, n + 1)
    for i in range(n):
        a, b = bounds[i], bounds[i + 1]
        mid = (a + b) / 2
        size = 0.55 + 0.45 * math.sin(math.pi * mid)  # front teeth biggest
        ia = int(a * (len(c) - 1))
        ib = int(b * (len(c) - 1))
        p0, p1 = c[ia], c[ib]
        tw = np.linalg.norm(p1 - p0)
        th = h * size * rng.uniform(0.88, 1.05)
        sg = 1 if down else -1
        inset = tw * 0.06
        q0 = p0 + (p1 - p0) * 0.04
        q1 = p1 - (p1 - p0) * 0.04
        tooth = np.array([
            q0 + [0, -sg * th * 0.25], q1 + [0, -sg * th * 0.25],
            q1 + [-inset, sg * th * 0.8], (q0 + q1) / 2 + [0, sg * th * 1.0], q0 + [inset, sg * th * 0.8],
        ])
        out.append(blob(tooth, fill, jit=0.3, seed=seed + i))
        out.append(fine([tooth[4], tooth[3], tooth[2], tooth[1]], w=1.5, seed=seed + 40 + i, op=0.8))
    return "".join(out)


def open_mouth(upper, lower, seed=0, teeth_up=7, teeth_low=6, tooth_h=None, gums=False, tongue=True,
               lip_col=C.SKIN_D, skin=C.SKIN, w=4.0, lower_teeth=True):
    """upper/lower: polylines (left->right) of the mouth opening's top and bottom edge.
    Draws lip rim, dark interior, both rows of teeth one by one, gums, tongue."""
    upper = np.asarray(upper, float)
    lower = np.asarray(lower, float)
    cu = crspline(upper, step=P(2))
    cl = crspline(lower, step=P(2))
    hole = np.vstack([cu, cl[::-1]])
    height = max(np.linalg.norm(lower[len(lower) // 2] - upper[len(upper) // 2]), P(4))
    if tooth_h is None:
        tooth_h = min(height * 0.32, (cu[-1][0] - cu[0][0]) * 0.13)
    inner = [path_el(hole, C.MOUTH)]
    if gums:
        g = np.vstack([cu, (cu + [0, tooth_h * 0.55])[::-1]])
        inner.append(path_el(g, C.RED))
    up_edge = cu + ([0, tooth_h * 0.45] if gums else [0, 0])
    if tongue:
        mid = cl[len(cl) // 2]
        tw = (cl[-1][0] - cl[0][0]) * 0.36
        tg = ellipse_pts(mid[0], mid[1] - height * 0.12, tw, height * 0.28, n=12)
        inner.append(blob(tg, C.RED, jit=0.3, seed=seed + 3))
        inner.append(fine([(mid[0], mid[1] - height * 0.32), (mid[0] + P(1), mid[1] - height * 0.05)], w=1.6, seed=seed + 4))
    k = max(2, len(up_edge) // 10)
    inner.append(teeth_row(up_edge[k:-k], teeth_up, tooth_h, down=True, seed=seed + 10))
    if lower_teeth and height > tooth_h * 1.6:
        inner.append(teeth_row(cl[k:-k], teeth_low, tooth_h * 0.8, down=False, seed=seed + 30))
    out = [clipped(hole, inner)]
    # lip rim: band outside the hole
    nu = normals(cu)
    nl = normals(cl)
    lipu = np.vstack([cu, (cu - nu * P(7) * np.sin(np.linspace(0, math.pi, len(cu)))[:, None] ** 0.6)[::-1]])
    lipl = np.vstack([cl, (cl + nl * P(9) * np.sin(np.linspace(0, math.pi, len(cl)))[:, None] ** 0.6)[::-1]])
    out.insert(0, path_el(lipu, lip_col))
    out.insert(0, path_el(lipl, lip_col))
    out.append(ink(upper, w=w, seed=seed + 50, taper=(0.15, 0.15), press=0.4))
    out.append(ink(lower, w=w * 0.85, seed=seed + 51, taper=(0.2, 0.2), press=0.4))
    # corner ticks
    out.append(ticks([upper[0], upper[-1]], length=7, angle=None, seed=seed + 52, w=2.2, fine_ink=False))
    return "".join(out)


# ------------------------------------------------------------------ hands
def finger(base, ang, lens, curls, w, seed=0, skin=C.SKIN, nail=True, back=True, ring=False, tip_only_nail=True,
           line_w=3.6, nail_col=None):
    """Padded finger. base: knuckle point. ang: direction (deg, 0=right, 90=down).
    lens: 3 phalanx lengths; curls: 3 bend angles (deg). Returns (svg, tip_point)."""
    pts = [np.array(base, float)]
    a = ang
    for L, cdeg in zip(lens, curls):
        a += cdeg
        r = math.radians(a)
        pts.append(pts[-1] + np.array([math.cos(r), math.sin(r)]) * L)
    chain = np.array(pts)
    c = crspline(chain, step=P(1.2))
    s, L = arclen(c)
    nrm = normals(c)
    # cumulative joint positions
    seg = np.concatenate([[0], np.cumsum(lens)]) / sum(lens)
    # width: pads bulge mid-phalanx, slight pinch at joints, tip narrows
    wid = np.full_like(s, w)
    for j in range(3):
        a0, a1 = seg[j], seg[j + 1]
        mid = (a0 + a1) / 2
        span = (a1 - a0) / 2
        wid += w * 0.13 * np.clip(1 - ((s - mid) / span) ** 2, 0, 1)
    wid *= (1 - 0.18 * s)
    left = c + nrm * (wid / 2)[:, None]
    right = c - nrm * (wid / 2)[:, None]
    tipdir = c[-1] - c[-2]
    tipdir /= np.linalg.norm(tipdir) + 1e-9
    tn = np.array([-tipdir[1], tipdir[0]])
    capr = wid[-1] / 2
    cap = [c[-1] + tn * capr * math.cos(t) + tipdir * capr * math.sin(t) for t in np.linspace(0, math.pi, 9)]
    poly = np.vstack([left, np.array(cap), right[::-1]])
    out = [path_el(poly, skin)]
    # outline as two long pen strokes, open at the base
    k = max(1, len(left) // 10)
    out.append(ink(np.vstack([left[::k], cap[:5]]), w=line_w, seed=seed + 1, taper=(0.05, 0.3), press=0.3))
    out.append(ink(np.vstack([right[::k], cap[::-1][:5]]), w=line_w * 0.9, seed=seed + 2, taper=(0.05, 0.3), press=0.3))
    # crease ticks at the joints (palm side) or knuckle bumps (back side)
    for j in (1, 2):
        idx = min(len(c) - 1, int(seg[j] * (len(c) - 1)))
        p = c[idx]
        n_ = nrm[idx]
        t_ = np.array([n_[1], -n_[0]])
        hw = wid[idx] / 2
        if back:
            out.append(fine([p + n_ * hw * 0.6 - t_ * P(2.5), p + n_ * hw * 0.05 + t_ * P(2.5), p - n_ * hw * 0.5 - t_ * P(2)],
                            w=1.7, seed=seed + 10 + j))
            out.append(fine([p + n_ * hw * 0.35 + t_ * P(3.5), p - n_ * hw * 0.3 + t_ * P(4)], w=1.4, seed=seed + 14 + j))
        else:
            for q in (-0.4, 0.4):
                out.append(fine([p + n_ * hw * (q + 0.4) - t_ * P(1), p + n_ * hw * (q - 0.25) + t_ * P(1)],
                                w=1.5, seed=seed + 20 + j + int(q * 10)))
    if nail and back:
        # short dark nail stopping before the fingertip
        i0 = int(len(c) * 0.80)
        i1 = int(len(c) * 0.955)
        u = np.linspace(0, 1, i1 - i0)
        nw_ = (wid[i0:i1] * 0.3 * (np.sin(np.pi * (0.15 + 0.85 * u)) ** 0.5))[:, None]
        nl = np.vstack([c[i0:i1] + nrm[i0:i1] * nw_, (c[i0:i1] - nrm[i0:i1] * nw_)[::-1]])
        out.append(blob(nl, nail_col or C.NAIL, jit=0.2, seed=seed + 30))
    if ring:
        idx = int(len(c) * 0.2)
        p = c[idx]
        n_ = nrm[idx]
        t_ = np.array([n_[1], -n_[0]])
        hw = wid[idx] / 2 * 1.08
        band = np.array([p + n_ * hw - t_ * P(3), p + n_ * hw + t_ * P(3), p - n_ * hw + t_ * P(3), p - n_ * hw - t_ * P(3)])
        out.append(path_el(band, C.GOLD))
        out.append(fine([band[0], band[3]], w=1.4, seed=seed + 31))
        out.append(fine([band[1], band[2]], w=1.4, seed=seed + 32))
    return "".join(out), chain[-1]


def hand(spec, seed=0, lit=True, flip=False, skin3=None, nail_col=None):
    """Hand from a spec dict, local coords: wrist at (0,0).
    spec keys: palm (polygon), fingers: list of (base, ang, lens, curls, w[, opts]),
               thumb: same tuple, order: 'fingers_over' or 'fingers_under', back: bool, knuckles: [pts]"""
    sd, sb, sl = skin3 or (C.SKIN_D, C.SKIN, C.SKIN_L)
    skin = sl if lit == "hi" else (sb if lit else sd)
    out_under, out_over = [], []
    back = spec.get("back", True)
    for i, f in enumerate(spec["fingers"]):
        base, ang, lens, curls, w = f[:5]
        opts = f[5] if len(f) > 5 else {}
        svg, _ = finger(base, ang, lens, curls, w, seed=seed + 100 * i, skin=skin, back=opts.get("back", back),
                        ring=opts.get("ring", False), nail=opts.get("nail", True), nail_col=nail_col)
        (out_over if spec.get("order", "fingers_over") == "fingers_over" or opts.get("over") else out_under).append(svg)
    palm = np.asarray(spec["palm"], float)
    palm_svg = [blob(palm, skin, jit=0.6, seed=seed + 1)]
    palm_svg.append(outline(palm, w=3.8, seed=seed + 2, breaks=2))
    for kp in spec.get("knuckles", []):
        (x, y) = kp
        palm_svg.append(fine([(x - P(5), y + P(2)), (x, y - P(2)), (x + P(5), y + P(2))], w=1.8, seed=seed + int(x * 7)))
    if spec.get("crease"):
        for cr in spec["crease"]:
            palm_svg.append(fine(cr, w=1.8, seed=seed + 7))
    # shade tone inside the palm where the fingers throw shadow
    if spec.get("palm_shade"):
        if lit:
            palm_svg.insert(1, clipped(palm, [blob(np.asarray(spec["palm_shade"]), sd, jit=0.3,
                                                   seed=seed + 4, smooth=False)]))
        else:
            palm_svg.insert(1, clipped(palm, [blob(np.array([(-30, 10), (-10, 4), (-14, 40), (-34, 44)]), sb, jit=0.3,
                                                   seed=seed + 4)]))
    th = spec.get("thumb")
    th_svg = ""
    if th:
        base, ang, lens, curls, w = th[:5]
        th_svg, _ = finger(base, ang, lens, curls, w, seed=seed + 999, skin=skin, back=th[5].get("back", back) if len(th) > 5 else back,
                           nail_col=nail_col)
    parts = out_under + palm_svg + ([th_svg] if spec.get("thumb_over", True) else []) + out_over
    if not spec.get("thumb_over", True):
        parts = [th_svg] + parts
    body = "".join(parts)
    if flip:
        return f'<g transform="scale(-1,1)">{body}</g>'
    return body


# ------------------------------------------------------------------ hair
def barbed(poly, fill=INK, seed=0, barbs=18, length=9, side_out=True, edge=None):
    """Solid hair / beard mass with barbed edge spikes along `edge` (index range or None=all)."""
    c = crspline(poly, closed=True, step=P(2))
    s, L = arclen(c, True)
    nrm = normals(c, True)
    rng = RNG(seed)
    out = [blob(poly, fill, jit=0.6, seed=seed)]
    n = len(c)
    rng_idx = range(n) if edge is None else range(int(edge[0] * n), int(edge[1] * n))
    idxs = list(rng_idx)
    if not idxs:
        return out[0]
    step = max(1, len(idxs) // barbs)
    for i in idxs[::step]:
        p = c[i % n]
        nv = nrm[i % n] * (1 if side_out else -1)
        tv = np.array([nv[1], -nv[0]])
        Lb = P(length) * rng.uniform(0.6, 1.3)
        wb = P(length) * 0.45
        spike = np.array([p - tv * wb, p + nv * Lb + tv * rng.uniform(-1, 1) * wb * 0.6, p + tv * wb, p - nv * P(1)])
        out.append(path_el(spike, fill))
    return "".join(out)
