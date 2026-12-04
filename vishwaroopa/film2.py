"""VISHWAROOPA: ten separate scenes that play as one take.

Each scene has its own set, staging and camera. They never cut. Every handover hides the change in one of two ways:
  * a foreground wipe: something passes right across the lens, covers the frame, and the next scene is behind it;
  * a shape match: the camera pushes into a shape until it fills the frame, then pulls back out of a shape of the
    same colour in the next scene (eye into eye, light into light, mouth into mouth).

 A  Kurukshetra          wide crane from the sun; the chariot rolls out        -> its crimson side races past the lens
 B  The ride             tracking alongside: Krishna at the reins, Arjuna       -> push into Arjuna's eye (black)
 C  The other side       out of Bhishma's eye: grandsire, teacher, his kin      -> a Kaurava war banner sweeps the lens
 D  The bow slips        trembling hands, Gandiva falls in slow motion          -> Krishna's yellow scarf whips across
 E  The teaching         reverse two-shot, sun behind Krishna; the touch        -> push into Arjuna's glowing eye (white)
 F  Time stops           out of the frozen white sun; light rises from Krishna  -> into the pillar of light (white)
 G  The universal form   the light narrows to worlds, arms, faces, suns         -> push into a burning mouth (dark)
 H  Time devours         out of the mouth: armies pour in. "I am Time"          -> push into his divine eye (white)
 I  Arjuna trembles      out of Arjuna's divine eye; he bows; light descends    -> the light floods the frame (white)
 J  Dharma               the light shrinks back into Krishna; Gandiva; charge
"""
import functools
import math
import os
import subprocess
import io

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt

import kit
from kit import g, ink, fine, fill, shape, disc, ellipse_pts, poly, dash_row, medallion, scroll, rng, outline
import cast as C
import figs as F
import props as P
import world as Wd
import cosmic as V
import engine as E
import film as Fm          # reuses the acting (state machines) and the drawing caches
import direction as Dn     # the director's breakdown: shots and light for every scene
from engine import ease, glide, pick, lw_for
from palette import (INK, BLUE, SKIN, PALE, GOLD, CRIMSON, WHITE, DAY_SKY, SHADE, SHADE_DK, SAND, DUST, COSMOS,
                     COSMOS_HI, FIRE, mix)

W, H = E.W, E.H
HALF_DIAG = math.hypot(W / 2, H / 2)
E.DEPTH["far"] = 0.8
T_END = 70.0
A0, K0, CS, CY = Fm.A0, Fm.K0, Fm.CS, Fm.CY
q = F.q


# ====================================================================== small math
def tf(p, tx=0.0, ty=0.0, rot=0.0, sc=1.0, sx=None):
    """Point through kit.g(...)'s transform (pivot 0,0)."""
    sxv = sc if sx is None else sx
    x, y = p[0] * sxv, p[1] * sc
    r = math.radians(rot)
    c, s = math.cos(r), math.sin(r)
    return tx + x * c - y * s, ty + x * s + y * c


def lerp(a, b, u):
    return a + (b - a) * u


def clamp(u):
    return max(0.0, min(1.0, u))


def remap(t, ks):
    """Piecewise-linear map (screen time -> story time)."""
    if t <= ks[0][0]:
        return ks[0][1] + (t - ks[0][0])
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t <= b:
            return x + (t - a) / (b - a) * (y - x)
    return ks[-1][1] + (t - ks[-1][0])


def drift(cam, t, amt=1.0):
    x, y, z, r = cam
    return (x + amt * 9 * math.sin(t * 0.7) / z, y + amt * 6 * math.sin(t * 0.55 + 1) / z, z, r)


def push(c0, m, zf, e, rf=0.0):
    """Camera from c0 toward mark m filling the frame at zoom zf (e: 0..1). The mark slides to the centre on screen
    while the zoom runs exponentially, so it never swings out of frame."""
    x0, y0, z0, r0 = c0
    z = math.exp(lerp(math.log(z0), math.log(zf), e))
    sx_, sy_ = (m[0] - x0) * z0 * (1 - e), (m[1] - y0) * z0 * (1 - e)
    return (m[0] - sx_ / z, m[1] - sy_ / z, z, lerp(r0, rf, e))


def seam_ease(u):
    """Ease used for every push / pull: slow at the filled end, smooth at the open end."""
    u = clamp(u)
    return u * u * (3 - 2 * u)


# ====================================================================== marks: the shapes the camera fills on
def _render_local(svg, x0, y0, win, res):
    n = int(win * res)
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{n}" height="{n}" viewBox="{x0} {y0} {win} {win}">'
           f'<rect x="{x0 - 10}" y="{y0 - 10}" width="{win + 20}" height="{win + 20}" fill="#00ff00"/>{svg}</svg>')
    png = subprocess.run(["rsvg-convert"], input=doc.encode(), capture_output=True, check=True).stdout
    return np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(np.int32)


def _hex(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)])


@functools.lru_cache(maxsize=None)
def mark(name):
    """(centre, radius) in the part's own coords of the biggest clean disc of the mark colour near the guess."""
    old = kit.LINE[0]
    kit.LINE[0] = 0.45
    try:
        if name == "a_look":
            svg, guess, col, win = C.a_head("look"), (26.5, -92.4), INK, 24
        elif name == "a_glow":
            svg, guess, col, win = C.a_head("glow"), (22.0, -92.0), WHITE, 24
        elif name == "bhishma":
            svg, guess, col, win = P.elder("bhishma", "eldC"), (16.0, -712.0), INK, 20
        elif name == "maw":
            svg, guess, col, win = V._head("fierce", "vwhf"), (0.0, -57.0), mix(CRIMSON, INK, 0.62), 40
        elif name == "k_eye":
            svg, guess, col, win = C.k_head("divine", "vwhk"), (22.0, -90.0), WHITE, 24
        elif name == "hub":
            svg, guess, col, win = P.wheel(0.0), (-40.0, -210.0), GOLD, 40
        elif name == "bh_hand":
            svg = shape(ellipse_pts(13, 214, 16, 18, 10), SKIN, "eldChf", w=2.6)
            guess, col, win = (13.0, 214.0), SKIN, 44
        elif name == "a_palm":
            svg, guess, col, win = C.a_fore("f", "grip"), (2.0, 140.0), SKIN, 40
        else:
            raise KeyError(name)
    finally:
        kit.LINE[0] = old
    res = 40
    x0, y0 = guess[0] - win / 2, guess[1] - win / 2
    a = _render_local(svg, x0, y0, win, res)
    m = np.abs(a - _hex(col)[None, None, :]).sum(2) < 24
    d = distance_transform_edt(m)
    yy, xx = np.mgrid[0:d.shape[0], 0:d.shape[1]]
    near = np.hypot(xx - d.shape[1] / 2, yy - d.shape[0] / 2) < d.shape[0] / 3
    d = np.where(near, d, 0)
    iy, ix = np.unravel_index(np.argmax(d), d.shape)
    return (x0 + (ix + 0.5) / res, y0 + (iy + 0.5) / res), d[iy, ix] / res


def zfill(name, scale):
    """Zoom at which the mark fills the frame (the corners included), for a part drawn at `scale` world units."""
    return 1.03 * HALF_DIAG / (mark(name)[1] * scale)


# ====================================================================== the chariot with its two riders
def chariot(tp, *, a_over=None, k_over=None, k_op=None, k_face=None, gallop=0.0, wheel_rot=0.0, w=None,
            frozen=False, bow_rest=True, conch=0.0):
    """Chariot + riders + team in chariot-local coords (origin = Arjuna's floor line x=0). Returns (svg, info).
    tp is story time for the acting state machines; info maps head-local points to chariot coords."""
    w = tp if w is None else w
    a_s, lean = Fm.arjuna_state(tp)
    if a_over:
        a_s.update(a_over)
    dy = Fm.arjuna_dy(tp)
    fig_a, wf, wb = F.arjuna(**a_s)
    k_s, face, kop = Fm.krishna_state(tp)
    if k_over:
        k_s.update(k_over)
    if k_op is not None:
        kop = k_op
    if k_face is not None:
        face = k_face
    if conch > 0:          # Krishna lifts Panchajanya to his lips
        tgt = F.ik(C.SH_F, (58, -732), C.UA, C.FA, 1)
        k_s["af"] = tuple(lerp(a_, b_, conch) for a_, b_ in zip(k_s["af"], tgt))
        k_s["hf"] = "grip"
        if conch > 0.9:
            k_s["expr"] = "blink"
    fig_k, kwf, kwb = F.krishna(**k_s)
    ch = [P.chariot_back(flag_t=q(w, 1 / 30), still=frozen)]
    ch.append(g(fig_a, A0[0], A0[1] + dy, lean, 1))
    fsx = face if abs(face) > 0.06 else 0.06 * (1 if face >= 0 else -1)
    if kop > 0.01:
        kf = g(fig_k, 0, 0, 0, 1, sx=fsx)
        kf = f'<g transform="translate({K0[0]},{K0[1]})"{f" opacity={chr(34)}{kop:.3f}{chr(34)}" if kop < 1 else ""}>{kf}</g>'
        if conch > 0.05:
            kf += f'<g transform="translate({K0[0]},{K0[1]})">{g(P.conch(), kwf[0] - 54, kwf[1] - 4, -8)}</g>'
        ch.append(kf)
    if not a_s["bow"] and bow_rest:
        _, wf0, _ = F.arjuna(**dict(a_s, af=(-8, -44), bow=False))
        gp = F.grip_point(wf0, (-8, -44))
        lb = Fm.loose_bow(tp, (A0[0] + gp[0], A0[1] + gp[1]))
        if lb:
            ch.append(g(C.gandiva(), lb[0], lb[1], lb[2]))
    n_front = len(ch)
    ch.append(g(P.team(w, gallop=gallop, wind=0.6, frozen=frozen), 640, 0))
    ch.append(P.chariot_front(wheel_rot=q(wheel_rot, 2)))
    bits = [(640 + 276 + 30 * i, -440 - 26 * i) for i in range(4)]
    if face > 0.5 and kop > 0.5:
        hands = [(K0[0] + kwf[0], K0[1] + kwf[1]), (K0[0] + kwb[0], K0[1] + kwb[1])]
    else:
        hands = [(350, -580), (350, -580)]
    for i, b in enumerate(bits):
        h = hands[i % 2]
        sag = 30 if face > 0.5 else 70
        ch.append(fine([h, ((h[0] + b[0]) / 2, (h[1] + b[1]) / 2 + sag), b], w=2.2, key=f"rein{i}", op=0.9,
                       col=mix(GOLD, CRIMSON, 0.5)))
    nx, ny = C.NECK[0], C.NECK[1] + a_s["breathe"] + a_s["head_dy"]
    hr = a_s["head_rot"]
    kn = (C.NECK[0], C.NECK[1] + k_s["breathe"] + k_s.get("head_dy", 0.0))

    def a_pt(p):
        return tf(tf(p, nx, ny, hr), A0[0], A0[1] + dy, lean)

    def k_pt(p):
        return tf(tf(p, kn[0], kn[1], k_s["head_rot"]), K0[0], K0[1], 0, 1, sx=fsx)

    a1, a2 = q(a_s["af"][0], 0.5), q(a_s["af"][1], 0.5)
    shx, shy = C.SH_F[0], C.SH_F[1] + a_s["breathe"] * 0.5
    ex, ey = shx - math.sin(math.radians(a1)) * C.UA, shy + math.cos(math.radians(a1)) * C.UA

    def fore_pt(p):
        return tf(tf(p, ex, ey, a1 + a2), A0[0], A0[1] + dy, lean)

    # what is drawn in front of the Gandiva (for looking through the bow): the front arm, Krishna, team, panel
    uf, ff, _ = F._arm(C.SH_F, a_s["af"], "f", a_s["hf"], C.a_upper, C.a_fore, a_s["breathe"] * 0.5)
    over_bow = g(uf + ff, A0[0], A0[1] + dy, lean, 1) + "".join(ch[2:3] if kop > 0.01 else []) + "".join(ch[n_front:])
    grip = F.grip_point(wf, a_s["af"]) if a_s["bow"] else None

    def bow_pt(p):
        """Point in Gandiva-local coords (before its own -(bend-4) shift) -> chariot coords."""
        return tf(tf((p[0] - 60, p[1]), grip[0], grip[1], 0), A0[0], A0[1] + dy, lean)

    bell = (K0[0] + kwf[0] + 50, K0[1] + kwf[1] - 14)
    return "".join(ch), dict(a_pt=a_pt, k_pt=k_pt, fore_pt=fore_pt, dy=dy, a_s=a_s, face=face, over_bow=over_bow, bell=bell,
                             bow_pt=bow_pt, grip=grip, lean=lean)


def place(svg, X, Y, S, sx=1):
    return g(svg, X, Y, 0, S, sx=S * sx)


# ====================================================================== shared set pieces
def raster(mode, name, tx, ty, sc, op=1.0):
    return g(E.layer_img(mode, name, op), tx, ty, 0, sc)


@functools.lru_cache(maxsize=4096)
def _ground_bit(i, kind, line):
    old = kit.LINE[0]
    kit.LINE[0] = line
    try:
        r = rng(f"gb{i}")
        s = 0.6 + r.uniform(0, 0.8)
        if kind == 0:
            return "".join(ink([(k * 7 * s, 0), (k * 7 * s + r.uniform(-6, 6), -r.uniform(14, 28) * s)], w=2.2,
                               key=f"gbt{i}{k}", col=mix(SHADE_DK, INK, 0.3)) for k in range(3))
        if kind == 1:
            rad = 12 + 14 * s
            return shape(ellipse_pts(0, 0, rad, rad * 0.55, 8), SHADE_DK, f"gbs{i}", w=2.4)
        if kind == 2:
            return fine([(-220 * s, 0), (0, 5), (260 * s, 1)], w=2.4, key=f"gbr{i}", op=0.55)
        return ink([(0, 0), (90 * s, -26 * s)], w=2.4, key=f"gba{i}", col=mix(GOLD, INK, 0.3))
    finally:
        kit.LINE[0] = old


def ride_ground(sdist, v, horizon=-150.0, cosmos=False):
    t = sdist
    """The ground rushing past under a galloping chariot (chariot-local coords)."""
    lit = mix(SKIN, PALE, 0.15) if cosmos else SAND
    sh = mix(BLUE, INK, 0.1) if cosmos else SHADE
    o = [poly([(-5000, horizon), (5000, horizon), (5000, 3000), (-5000, 3000)], lit)]
    o.append(poly([(-5000, horizon), (5000, horizon), (5000, horizon + 26), (-5000, horizon + 26)],
                  mix(sh, INK, 0.2), 0.6))
    off = (v * t) % 1500
    for i in range(-5, 6):
        x0 = i * 1500 - off
        o.append(poly([(x0, horizon), (x0 + 200, horizon), (x0 + 1300, 3000), (x0 + 700, 3000)], sh, 0.8))
    r = rng("ride")
    line = round(kit.LINE[0], 2)
    for i in range(90):
        y = r.uniform(horizon + 10, 1000)
        k = 0.15 + 0.85 * (y - horizon) / (1000 - horizon)
        x = (r.uniform(0, 9000) - v * t * k) % 9000 - 4500
        o.append(g(_ground_bit(i, i % 4, line), x, y, 0, 0.6 + 0.6 * k))
    return "".join(o)


def puff(x, y, rad, op, key):
    pts = ellipse_pts(x, y, rad, rad * 0.6, 14)
    return fill(pts, DUST, key, jit=3, op=round(op, 2)) + fine(pts[8:14], w=2, key=key + "l", op=round(op * 0.6, 2))


def ride_dust(t, v, amt=1.0, key="rd"):
    o = []
    if amt <= 0.02:
        return ""
    for i in range(16):
        t0 = math.floor(t / 0.11) * 0.11 - i * 0.11
        dt = t - t0
        rad = (30 + 120 * ease(dt / 1.2)) * (0.8 + 0.4 * ((int(t0 / 0.11) * 37) % 10) / 10)
        op = max(0.0, 0.75 - dt * 0.45) * amt
        x0 = (-120 if int(t0 / 0.11) % 2 else 760) - v * 0.55 * dt
        o.append(puff(x0, -30 - 60 * dt, rad, op, f"{key}{int(t0 / 0.11) % 40}"))
    return "".join(o)


def birds(t, frozen_at=None, n=7, x0=1100, y0=-300, key="bd"):
    tt = t if frozen_at is None else frozen_at
    o = []
    for i in range(n):
        a = tt * 0.45 + i * 0.9
        bx, by = x0 + i * 170 + math.cos(a) * 120, y0 - (i % 3) * 110 + math.sin(a) * 40
        f = math.sin(tt * 6 + i) * 12
        o.append(ink([(bx - 34, by + f), (bx - 14, by - 5), (bx, by), (bx + 14, by - 5), (bx + 34, by + f)], w=3.4,
                     key=f"{key}{i}"))
    return "".join(o)


SUN_COL = mix(GOLD, PALE, 0.55)


def sun_disc(x, y, r, key="sd"):
    """The day sun as a solid disc (mid depth so the camera can travel into it); fill point = sun_mark."""
    return (fill(ellipse_pts(x, y, r * 2.4, r * 2.4, 40), PALE, key + "h2", jit=0, op=0.22) +
            fill(ellipse_pts(x, y, r * 1.6, r * 1.6, 36), PALE, key + "h", jit=0, op=0.4) +
            shape(ellipse_pts(x, y, r, r, 32), SUN_COL, key, w=4) + C.glint(x - r * 0.33, y - r * 0.33, r * 0.18, key + "g"))


def sun_mark(x, y, r, off=(0.3, 0.3)):
    return (x + off[0] * r, y + off[1] * r), r * (1 - math.hypot(*off)) - 6


def white_disc(x, y, r, key="wd"):
    if r <= 0.5:
        return ""
    return (fill(ellipse_pts(x, y, r * 1.25, r * 1.25, 48), mix(WHITE, GOLD, 0.25), key + "h", jit=0, op=0.45) +
            disc(x, y, r, WHITE))


# ====================================================================== wipes (screen space)
WIPE_W = 2.0 * W


def _wipe_edges(n, x_lead, sgn, amp, t, key):
    ys = np.linspace(-120, H + 120, n)
    return [(x_lead + sgn * amp * math.sin(y * 0.006 + t * 5 + k), y) for k, y in enumerate(ys)]


def occluder(kind, u, sgn, t):
    """A big object crossing right in front of the lens. sgn +1 travels left->right. Fully covers the frame
    for u in [1/3, 2/3]; the scenes switch at u = 0.5."""
    if u <= 0 or u >= 1:
        return ""
    travel = (W + WIPE_W) * u
    if sgn > 0:
        xr = travel
        xl = xr - WIPE_W
    else:
        xl = W - travel
        xr = xl + WIPE_W
    old = kit.LINE[0]
    kit.LINE[0] = 1.0
    o = []
    try:
        if kind == "panel":      # the chariot's crimson side, close enough to touch
            body = [(xl, -150), (xr, -150), (xr, H + 150), (xl, H + 150)]
            o.append(poly(body, CRIMSON))
            for k in range(4):
                x = xl + 200 + k * 560
                o.append(poly([(x, -150), (x + 260, -150), (x + 520, H + 150), (x + 260, H + 150)],
                              mix(CRIMSON, PALE, 0.22), 0.8))
            for yb in (300, 1580):
                o.append(shape([(xl - 20, yb), (xr + 20, yb), (xr + 20, yb + 90), (xl - 20, yb + 90)], GOLD,
                               f"wpb{yb}", w=9, parts=1, jit=0.5))
                o.append(dash_row([(xl, yb + 45), (xr, yb + 45)], f"wpd{yb}", dash=26, gap=22, w=6, col=CRIMSON))
            for k in range(4):
                cx = xl + 260 + k * 540
                o.append(medallion(cx, 960, 170, f"wpm{k}", GOLD, petals=8, w=7))
                o.append(scroll(cx + 270, 760, 60, f"wps{k}", w=6, col=GOLD))
                o.append(scroll(cx + 270, 1160, 60, f"wpt{k}", w=6, col=GOLD, flip=-1))
            o.append(ink([(xr, -150), (xr + 14, H * 0.5), (xr, H + 150)], w=22, key="wpe1"))
            o.append(ink([(xl, -150), (xl - 14, H * 0.5), (xl, H + 150)], w=22, key="wpe2"))
            for k in range(14):
                y = 120 + k * 130
                o.append(fine([(xl + 80, y), (xl + 520, y + 6)], w=3, key=f"wpf{k}", op=0.35, col=INK))
        elif kind == "banner":   # a Kaurava war banner swinging across
            lead = _wipe_edges(9, xl if sgn < 0 else xr, -sgn, 60, t, "wbl")
            trail = _wipe_edges(9, xr if sgn < 0 else xl, sgn, 80, t + 1, "wbt")
            o.append(fill(lead + trail[::-1], CRIMSON, "wbn", jit=0))
            for k in range(5):
                x = xl + 160 + k * 430
                o.append(poly([(x, -150), (x + 150, -150), (x + 220 + 40 * math.sin(t * 4 + k), H + 150),
                               (x + 60, H + 150)], mix(CRIMSON, INK, 0.3), 0.7))
            o.append(shape(ellipse_pts((xl + xr) / 2, 900, 360, 360, 36), GOLD, "wbsun", w=10))
            o.append(medallion((xl + xr) / 2, 900, 250, "wbm", mix(GOLD, CRIMSON, 0.3), petals=12, w=8))
            for yb in (140, 1760):
                o.append(shape([(xl - 40, yb), (xr + 40, yb), (xr + 40, yb + 70), (xl - 40, yb + 70)], GOLD,
                               f"wbb{yb}", w=8, parts=1))
            o.append(ink(lead, w=20, key="wble"))
            o.append(ink(trail, w=20, key="wbte"))
        else:                    # Krishna's yellow uttariya whipping across as he turns
            lead = _wipe_edges(10, xl if sgn < 0 else xr, -sgn, 90, t, "wsl")
            trail = _wipe_edges(10, xr if sgn < 0 else xl, sgn, 120, t + 2, "wst")
            o.append(fill(lead + trail[::-1], GOLD, "wsc", jit=0))
            for k in range(6):
                x = xl + 120 + k * 360
                o.append(poly([(x, -150), (x + 110, -150), (x + 330 + 60 * math.sin(t * 5 + k), H + 150),
                               (x + 200, H + 150)], mix(GOLD, CRIMSON, 0.28), 0.75))
            for k in range(5):
                x = xl + 300 + k * 380
                o.append(fine([(x, -100), (x + 120, H * 0.5), (x + 260, H + 100)], w=5, key=f"wsf{k}", op=0.55))
            bx = xr - 130 if sgn < 0 else xl + 130
            o.append(shape([(bx - 50, -150), (bx + 50, -150), (bx + 70, H + 150), (bx - 30, H + 150)], CRIMSON,
                           "wsb", w=8, parts=1))
            o.append(dash_row([(bx + 10, -100), (bx + 30, H + 100)], "wsbd", dash=26, gap=20, w=6, col=GOLD))
            o.append(ink(lead, w=20, key="wsle"))
            o.append(ink(trail, w=20, key="wste"))
    finally:
        kit.LINE[0] = old
    return "".join(o)


WIPES = []


def wipe_layer(t):
    for t0, t1, kind, sgn in WIPES:
        if t0 <= t < t1:
            u = (t - t0) / (t1 - t0)
            u = 0.82 * u + 0.18 * ease(u)
            return occluder(kind, u, sgn, t)
    return ""


# ====================================================================== helpers for the handovers
def blur_for(z, amt, z_on=1.5, z_off=4.0):
    """Background softness for close shots, eased away as the camera dives in (never pops)."""
    return amt * ease((z - z_on) / 0.8) * (1 - ease((z - z_off) / 4.0))


def slide(items, dx):
    """Swing the set sideways behind the subject (world units; far layers move less on screen)."""
    if abs(dx) < 0.5:
        return items
    return [(k, g(v, dx, 0)) for k, v in items]


def dust_cloud(x, y, R, key, t, op=1.0):
    """A billowing wall of dust: an opaque core with lumpy edges."""
    if R <= 1:
        return ""
    o = [disc(x, y, R, DUST, op)]
    for i in range(12):
        a = math.radians(i * 30 + 9 * math.sin(t * 1.3 + i))
        rr = R * (0.42 + 0.08 * math.sin(i * 2.3))
        px, py = x + math.cos(a) * R * 0.9, y + math.sin(a) * R * 0.75
        pts = ellipse_pts(px, py, rr, rr * 0.8, 16)
        o.append(fill(pts, DUST, f"{key}{i}", jit=2, op=op))
        o.append(fine(pts[2:9] if math.sin(a) > 0 else pts[9:16], w=3, key=f"{key}l{i}", op=0.45 * op))
    return "".join(o)


# ====================================================================== scene A: Kurukshetra
DUST_A = (940.0, 930.0)
CAM_A = [
    (0.0, (1700, -1700, 0.62, 0.0)),
    (2.6, (1350, 250, 0.42, 0.0)),
    (4.4, (1120, 560, 0.52, 0.0)),
    (6.0, (1180, 760, 0.9, 0.0)),
    (7.4, (DUST_A[0], DUST_A[1], 1.25, 0.0)),   # into the dust the chariot leaves behind
]


def sA(t):
    cam = drift(glide(t, CAM_A), t, 1 - ease((t - 6.6) / 0.6))
    dt = t - 3.75
    if 0 <= dt < 0.8:
        sh = 10 * math.exp(-6 * dt) * math.sin(60 * dt)
        cam = (cam[0] + sh / cam[2], cam[1] + 0.6 * sh / cam[2], cam[2], cam[3])
    z = cam[2]
    bg = [("sky", Wd.sky("day", t)), ("back", E.layer_img("day", "back"))]
    mid = E.layer_img("day", "field")
    with E.line_weight(0.3 * z):
        mid += Wd.elders(t)
    with E.line_weight(z):
        mid += Wd.field_anim("day", t)
    for i, (x, y) in enumerate(((2300, 470), (2900, 480), (300, 540), (700, 560))):
        mid += Wd.sound_rings(x, y - 120, t - (3.7 + 0.12 * i), f"cn{i}", s=0.8)
    bg.append(("mid", mid))
    cx = Fm.chariot_x(t)
    cn = ease((t - 3.0) / 0.5) * (1 - ease((t - 4.5) / 0.4))
    with E.line_weight(CS * z):
        svg, info = chariot(t, gallop=Fm.gallop(t), wheel_rot=-(cx - 760) / (P.WHEEL_R * CS) * 57.3, conch=cn)
    chars = place(svg, cx, CY, CS) + Fm.dust_trail(t)
    bx, by = cx + CS * info["bell"][0], CY + CS * info["bell"][1]
    with E.line_weight(z):
        chars += Wd.sound_rings(bx, by, (t - 3.55) * 0.7, "pj", s=0.7)
        chars += Wd.sound_rings(bx, by, (t - 3.85) * 0.7, "pj2", s=0.9)
    if t > 6.0:
        with E.line_weight(z):
            chars += dust_cloud(DUST_A[0], DUST_A[1], 1250 * clamp((t - 6.0) / 1.4) ** 1.6, "dca", t)
    fg = [("chars", chars), ("chars", Wd.motes(t)), ("fg", Wd.fg_dust(t))]
    return bg, fg, cam, 0.0, None


# ====================================================================== scene B: the ride
REF_B = (100.0, -700.0)
V_RIDE = 950.0
HALT = (9.9, 1.2)            # the chariot reins in between the two armies


def ride_s(t):
    """Distance travelled (chariot-local units) with the halt eased in."""
    if t <= HALT[0]:
        return V_RIDE * t
    x = clamp((t - HALT[0]) / HALT[1])
    return V_RIDE * (HALT[0] + HALT[1] * (x - x ** 3 + x ** 4 / 2))


def ride_gallop(t):
    return 1 - ease((t - HALT[0]) / HALT[1])


CAM_B = [
    (7.4, (180, -430, 1.25, 0.0)),       # out of the dust: wheel and panel, full gallop
    (8.4, (200, -520, 1.35, 0.0)),
    (8.9, (215, -840, 1.9, 0.0)),        # crane up: Krishna at the reins
    (9.7, (205, -850, 2.0, 0.0)),
    (10.6, (-40, -960, 2.35, 0.0)),      # Arjuna, the archer, heroic and low
    (11.2, (-30, -975, 2.3, 0.0)),
]
PORTAL_B = (11.5, 12.8)


def b_state(t):
    if t >= 11.0:
        return dict(expr="look", head_rot=4.0 * ease((t - 11.0) / 0.3) - 3.0 * (1 - ease((t - 11.0) / 0.3)))
    return {}


def wheel_gap(rot):
    """Centre of the spoke gap nearest straight up, for a stopped wheel at rotation rot (deg)."""
    k = round((-90 - (rot + 15)) / 30)
    a = math.radians(rot + 15 + 30 * k)
    cx, cy = P.WHEEL_C
    return (cx + math.cos(a) * 112, cy + math.sin(a) * 112)


def wheel_mask(rot):
    """White where you can see through the wheel (between hub, rim and spokes)."""
    cx, cy = P.WHEEL_C
    R = P.WHEEL_R
    o = ellipse_pts(cx, cy, R - 34, R - 34, 72)
    i_ = ellipse_pts(cx, cy, 44, 44, 36)
    d = ("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in o) + "Z M" +
         " L".join(f"{x:.1f},{y:.1f}" for x, y in i_[::-1]) + "Z")
    m = [f'<path d="{d}" fill="#ffffff" fill-rule="evenodd"/>']
    for i in range(12):
        a = math.radians(rot + i * 30)
        p0 = (cx + math.cos(a) * 30, cy + math.sin(a) * 30)
        p1 = (cx + math.cos(a) * (R - 20), cy + math.sin(a) * (R - 20))
        nx, ny = -math.sin(a) * 11, math.cos(a) * 11
        m.append(poly([(p0[0] + nx, p0[1] + ny), (p1[0] + nx * 1.3, p1[1] + ny * 1.3),
                       (p1[0] - nx * 1.3, p1[1] - ny * 1.3), (p0[0] - nx, p0[1] - ny)], "#000000"))
    return "".join(m)


def sB(t):
    tp = t
    sdist = ride_s(t)
    gal = ride_gallop(t)
    wr = q(-sdist / P.WHEEL_R * 57.3, 2)
    a_over = b_state(t)
    base = drift(glide(t, CAM_B), t)
    portal = None
    if t >= PORTAL_B[0]:
        e = seam_ease((t - PORTAL_B[0]) / (PORTAL_B[1] - PORTAL_B[0]))
        cam = push(base, wheel_gap(wr), 70.0, e)
        portal = (wheel_mask(wr), sC)
    else:
        cam = base
    z = cam[2]
    bg = [("sky", g(Wd.sky("day", t), -1700, -760))]
    if z < 8:
        bg.append(("back", raster("day", "back", -1900 - 0.063 * sdist, -600, 1.0)))
    with E.line_weight(z):
        bg.append(("mid", ride_ground(sdist, 1.0)))
    with E.line_weight(z):
        svg, _ = chariot(tp, a_over=a_over, gallop=gal, wheel_rot=wr)
    chars = ride_dust(t, V_RIDE, gal) + svg
    if t < 8.4:
        u = clamp((t - 7.4) / 1.0)
        with E.line_weight(z):
            chars += dust_cloud(180 - (sdist - ride_s(7.4)) * 1.1, -430, 1250 * (1 - 0.35 * u), "dcb", t)
    fg = [("chars", chars)]
    if z < 4 and gal > 0.05:
        r = rng("bfd")
        o = []
        for i in range(5):
            x = (r.uniform(0, 6000) - 1.6 * sdist) % 6000 - 3000
            o.append(puff(x, r.uniform(150, 420), r.uniform(120, 220), 0.5 * gal, f"bfd{i}"))
        fg.append(("fg", "".join(o)))
    out = (bg, fg, cam, blur_for(z, 5, 1.6), REF_B)
    return out + (portal,) if portal else out


# ====================================================================== scene C: the other side
REF_C = (500.0, -650.0)
ROWS_C = [(-470, 0.8, 0), (-420, 1.0, 1), (-350, 1.3, 2), (-270, 1.7, 3)]


@functools.lru_cache(maxsize=8)
def _rows_c(line):
    old = kit.LINE[0]
    kit.LINE[0] = line
    try:
        o = []
        r = rng("rowsc")
        for y, s, ri in ROWS_C:
            step = 46 * s
            for i in range(int(3400 / step)):
                x = -1300 + i * step + r.uniform(-6, 6) + (step / 2 if ri % 2 else 0)
                o.append(g(P.soldier(f"c{ri}_{i % 7}", "k", spear=(i % 2 == 0)), x, y, 0, s * 1.15))
            if ri == 1:
                for k, ex in enumerate((-900, 300, 1500)):
                    o.append(g(P.elephant(f"elc{k}", "k"), ex, y - 6, 0, 0.55))
        return "".join(o)
    finally:
        kit.LINE[0] = old


def c_ground():
    o = [poly([(-4000, -520), (5000, -520), (5000, 3000), (-4000, 3000)], SAND)]
    for i in range(8):
        x0 = -3000 + i * 900
        o.append(poly([(x0, -520), (x0 + 300, -520), (x0 + 1500, 3000), (x0 + 900, 3000)], SHADE, 0.8))
    return "".join(o)


DRONA_CH = (1400.0, 0.0)                # Drona's chariot (mirrored: it faces the Pandavas, to the left)
BHISHMA = (-350.0, 0.0)
DURYODHANA = (250.0, 0.0)
CAM_C = [
    (11.5, (1150, -650, 0.6, 0.0)),      # seen through the spokes of Arjuna's wheel
    (12.8, (1330, -780, 0.95, 0.0)),
    (13.8, (1455, -850, 1.45, 0.0)),     # his teacher
    (14.8, (820, -480, 0.6, 0.0)),       # his cousins, rank on rank
    (15.8, (380, -470, 0.62, 0.0)),      # his kin
    (16.9, (-150, -760, 1.35, 0.0)),     # his grandsire, who raises a hand to bless him
    (19.5, (-160, -770, 1.5, 0.0)),
]


def c_arm(t):
    return 1.2 * ease((t - 16.5) / 0.8)


@functools.lru_cache(maxsize=256)
def _drona_chariot(tq, line):
    old = kit.LINE[0]
    kit.LINE[0] = line
    try:
        blink = (tq % 3.0) > 2.88
        o = [P.chariot_back("chD", flag_t=tq, emblem="pot"),
             g(P.elder("drona", "eldD", blink=blink), A0[0], A0[1], 0, 0.95),
             g(P.team(tq, "tmD", wind=0.4), 640, 0),
             P.chariot_front("cfD")]
        return "".join(o)
    finally:
        kit.LINE[0] = old


def sC(t):
    cam = drift(glide(t, CAM_C), t)
    z = cam[2]
    sway = math.sin(t * 1.4) * 0.6
    bg = [("sky", g(Wd.sky("day", t), -1500, -1000)), ("back", raster("day", "back", -1300, -860, 1.0)),
          ("far", c_ground())]
    far = [_rows_c(lw_for(1.3 * z))]
    with E.line_weight(1.3 * z):
        for i, x in enumerate(range(-1200, 2100, 260)):
            far.append(g(P.banner(0, 0, 230, t, f"bnc{i}", CRIMSON if i % 2 else GOLD), x, -470 + (i % 2) * 60, 0, 1.6))
    bg.append(("far", "".join(far)))
    blink_b = (t % 3.3) > 3.18 and 14.0 < t < 16.0
    el = g(_drona_chariot(q(t, 1 / 30), lw_for(z)), DRONA_CH[0], DRONA_CH[1], 0, 1, sx=-1)
    with E.line_weight(z):
        sneer = round(ease((t - 14.5) / 0.4), 2)
        blink_y = ((t + 0.7) % 2.9) > 2.78
        el += g(P.prince("durC", blink=blink_y, sneer=sneer), DURYODHANA[0], DURYODHANA[1],
                math.sin(t * 1.1) * 0.6, 1.0, sx=-1.0)
        el += g(P.elder("bhishma", "eldC", arm=round(c_arm(t), 3), blink=blink_b), BHISHMA[0], BHISHMA[1], sway, 1.0)
    fg = [("chars", el), ("chars", Wd.motes(t, region=(-800, -1400, 1600, 200), n=40, key="mc"))]
    return bg, fg, cam, blur_for(z, 4, 1.3), REF_C


# ====================================================================== scene D: the bow slips
REF_D = (0.0, -650.0)
BG_D = (-3380.0, -1093.0, 1.3)       # field rasters behind the chariot: Kaurava lines across the field
SKY_OFF = (400.0, -800.0)            # the sky's own sun far out of shot: these sets carry a sun of their own
CAM_D = [
    (17.8, (40, -760, 1.6, 0.0)),
    (19.3, (60, -720, 1.9, 0.0)),        # his hands on Gandiva, shaking
    (20.0, (40, -700, 2.35, 0.0)),       # it slips
    (21.2, (-40, -540, 1.75, 0.0)),      # follow it down
    (21.7, (-50, -560, 1.75, 0.0)),
    (22.4, (-90, -720, 2.25, 0.0)),      # his face as he sinks: I will not fight
    (22.9, (-60, -740, 2.2, 0.0)),
]
PULL_D = (17.8, 19.3)
ORBIT_DE = (22.6, 23.6, 24.9)       # revolve behind Krishna's head: start, seam, settle
ORB_DX = 1500.0
STORY_D = [(17.8, 17.1), (22.6, 21.9), (23.6, 22.9)]
BOW_IN = [(-8, 441), (6, 369), (49, 202), (53, 0), (49, -202), (6, -369), (-8, -441)]
BOW_MARK, BOW_Z = (12.0, -205.0), 32.0


def bow_interior():
    from kit import catmull
    pts = [(x - 10 if x > 0 else x + 3, y) for x, y in BOW_IN]
    c = catmull(pts, res=8)
    return [(float(x), float(y)) for x, y in c] + [(-5, -441), (-5, 441)]


@functools.lru_cache(maxsize=None)
def hair_mark():
    old = kit.LINE[0]
    kit.LINE[0] = 0.45
    try:
        svg, _, _ = F.krishna("calm", af=(-74, -16), ab=(-56, -34), hf="rein", hb="rein")
    finally:
        kit.LINE[0] = old
    a = _render_local(svg, -100, -760, 60, 40)
    m = np.abs(a - _hex(mix(INK, BLUE, 0.18))[None, None, :]).sum(2) < 24
    d = distance_transform_edt(m)
    iy, ix = np.unravel_index(np.argmax(d), d.shape)
    return (-100 + (ix + 0.5) / 40, -760 + (iy + 0.5) / 40), d[iy, ix] / 40


def sD(t):
    tp = remap(t, STORY_D)
    base = drift(glide(t, CAM_D), t)
    with E.line_weight(2.0):
        _, info = chariot(tp)
    portal, dx = None, 0.0
    if t < PULL_D[1] and info["grip"]:
        m = info["bow_pt"](BOW_MARK)
        cam = push(base, m, BOW_Z, 1 - seam_ease((t - PULL_D[0]) / (PULL_D[1] - PULL_D[0])))
    elif t >= ORBIT_DE[0]:
        e = seam_ease((t - ORBIT_DE[0]) / (ORBIT_DE[1] - ORBIT_DE[0]))
        hm, hr = hair_mark()
        m = tf(hm, K0[0], K0[1], 0, 1, sx=info["face"])
        cam = push(base, m, 1.03 * HALF_DIAG / hr, e)
        dx = -ORB_DX * e
    else:
        cam = base
    z = cam[2]
    tx, ty, sc = BG_D
    bg = [("sky", g(Wd.sky("day", t), *SKY_OFF))]
    if z < 8:
        bg.append(("back", raster("day", "back", tx, ty, sc) + raster("day", "field", tx, ty, sc)))
    bg = slide(bg, dx)
    with E.line_weight(z):
        svg, info2 = chariot(tp)
    if t < PULL_D[1] and info2["grip"]:
        inner = poly([info2["bow_pt"](p) for p in bow_interior()], "#ffffff")
        cover = f'<g filter="url(#blk)">{info2["over_bow"]}</g>'
        flt = ('<defs><filter id="blk"><feColorMatrix type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  '
               '0 0 0 1 0"/></filter></defs>')
        portal = (flt + inner + cover, sC)
    fg = [("chars", svg)]
    if z < 4:
        fg.append(("chars", Wd.motes(t, region=(-700, -1400, 700, -200), n=30, key="md")))
    out = (bg, fg, cam, blur_for(z, 6, 1.2), REF_D)
    return out + (portal,) if portal else out


# ====================================================================== scene E: the teaching (reverse angle)
REF_E = (-80.0, -820.0)
BG_E = (-520.0, -1033.0, 1.3)
SUN_E = (-200.0, -890.0, 210.0)      # sits right behind Krishna's head: a halo
CAM_E = [
    (23.6, (-60, -880, 1.4, 0.0)),
    (24.9, (-200, -880, 1.9, 0.0)),      # Krishna smiles, haloed by the sun
    (26.0, (-185, -895, 2.3, 0.0)),
    (27.0, (40, -720, 2.2, 0.0)),        # Partha looks up
    (28.2, (-160, -880, 2.3, 0.0)),      # the soul never dies
    (29.7, (-150, -885, 2.45, 0.0)),
    (30.6, (50, -820, 2.3, 0.0)),        # show me your true form
    (31.9, (55, -822, 2.45, 0.0)),
    (32.8, (-60, -820, 1.65, 0.0)),      # then see: the touch
    (33.9, (10, -830, 2.0, 0.0)),
]
PUSH_E = (33.9, 35.4)


def e_story(t):
    return 23.3 + (t - 23.6) * 1.06


def sE(t):
    tp = max(23.5, e_story(t))
    a_over = dict(expr="glow") if tp >= 33.4 else None
    base = drift(glide(t, CAM_E), t)
    with E.line_weight(2.0):
        _, info = chariot(tp, a_over=a_over, k_face=-1.0)
    dx = 0.0
    if t < ORBIT_DE[2]:
        e = seam_ease((t - ORBIT_DE[1]) / (ORBIT_DE[2] - ORBIT_DE[1]))
        hm, hr = hair_mark()
        m = tf(hm, K0[0], K0[1], 0, 1, sx=-1.0)
        m = (-m[0], m[1])                    # the whole chariot is mirrored in this scene
        cam = push(base, m, 1.03 * HALF_DIAG / hr, 1 - e)
        dx = ORB_DX * (1 - e)
    elif t >= PUSH_E[0]:
        p = info["a_pt"](mark("a_glow")[0])
        p = (-p[0], p[1])
        cam = push(base, p, zfill("a_glow", 1.0), seam_ease((t - PUSH_E[0]) / (PUSH_E[1] - PUSH_E[0])))
    else:
        cam = base
    z = cam[2]
    tx, ty, sc = BG_E
    bg = [("sky", g(Wd.sky("day", t), *SKY_OFF))]
    if z < 8:
        bg.append(("back", raster("day", "back", tx, ty, sc) + raster("day", "field", tx, ty, sc)))
    bg = slide(bg, dx)
    with E.line_weight(z):
        bg.append(("mid", sun_disc(*SUN_E, key="sunE")))
        svg, _ = chariot(tp, a_over=a_over, k_face=-1.0)
    chars = place(svg, 0, 0, 1.0, sx=-1)
    if tp >= 33.4 and z < 40:
        e_ = info["a_pt"]((-4, -92))
        op = ease((tp - 33.4) / 0.6)
        chars += Wd.rays(-e_[0], e_[1], 20, 260, 18, t * 20, 0.5 * op, key="ds")
    fg = [("chars", chars)]
    if z < 4:
        fg.append(("chars", Wd.motes(t, region=(-800, -1400, 700, -300), n=30, key="me")))
    return bg, fg, cam, blur_for(z, 6, 1.2), REF_E


# ====================================================================== scene F: time stops
SUN_F = (1560.0, -150.0)
SUN_R = 80.0
CAM_F = [
    (35.4, (1560, -150, 1.0, 0.0)),
    (37.0, (1530, 470, 0.72, 0.0)),      # down out of the stopped sun onto the frozen field
    (37.9, (1545, 700, 1.0, 0.0)),
    (38.7, (1565, 640, 1.08, 0.0)),
    (39.5, (1610, 100, 1.0, 0.0)),       # up the pillar of light
    (40.4, (1610, -300, 1.0, 0.0)),
]
PULL_F = (35.4, 37.0)
F_FREEZE = 36.8


def f_pillar(t):
    """(top y, core half-width) of the pillar rising from Krishna."""
    rise = ease((t - 38.3) / 1.0)
    top = lerp(760, -4000, rise)
    hw = 26 + 30 * rise + 760 * (ease((t - 39.3) / 1.1) ** 1.6)
    return top, hw


def sF(t):
    tp = 36.0 + (t - 35.4) * 0.6
    base = drift(glide(t, CAM_F), t)
    if t < PULL_F[1]:
        cam = push(base, SUN_F, 1.03 * HALF_DIAG / SUN_R, 1 - seam_ease((t - PULL_F[0]) / (PULL_F[1] - PULL_F[0])))
    else:
        cam = base
    z = cam[2]
    bg = [("sky", Wd.sky("cosmos", F_FREEZE))]
    if z < 8:
        bg.append(("back", E.layer_img("cosmos", "back")))
    mid = ""
    if z < 8:
        mid = E.layer_img("cosmos", "field")
        with E.line_weight(0.3 * z):
            mid += Wd.elders(F_FREEZE, still=True)
        with E.line_weight(z):
            mid += Wd.field_anim("cosmos", F_FREEZE, still=True)
    with E.line_weight(z):
        sun = Wd.rays(SUN_F[0], SUN_F[1], SUN_R * 1.3, SUN_R * 3.2, 16, 8, 0.5, key="fsr")
        sun += white_disc(SUN_F[0], SUN_F[1], SUN_R, "fsun")
        mid += sun + birds(t, frozen_at=F_FREEZE, x0=1150, y0=180)
    bg.append(("mid", mid))
    cx = Fm.chariot_x(36.0)
    with E.line_weight(CS * z):
        svg, _ = chariot(tp, w=F_FREEZE, frozen=True, k_face=-1.0, k_op=1.0,
                         k_over=dict(expr="divine", glow=1.0, af=(-20.0, 150.0), hf="abhaya"))
    chars = place(svg, cx, CY, CS)
    kx, ky = cx + CS * K0[0], CY + CS * (K0[1] - 500)
    top, hw = f_pillar(t)
    if t >= 38.2:
        op = ease((t - 38.2) / 0.3)
        chars += fill([(kx - hw * 1.8, ky + 40), (kx + hw * 1.8, ky + 40), (kx + hw * 3.2, top), (kx - hw * 3.2, top)],
                      mix(PALE, GOLD, 0.3), "fpo", jit=0, op=round(0.45 * op, 3))
        chars += fill([(kx - hw, ky + 40), (kx + hw, ky + 40), (kx + hw * 1.6, top), (kx - hw * 1.6, top)], WHITE,
                      "fpc", jit=0, op=round(op, 3))
    fg = [("chars", chars), ("chars", Wd.motes(F_FREEZE, frozen_at=F_FREEZE))]
    return bg, fg, cam, 0.0, None


# ====================================================================== scene G: the universal form
REF_G = (0.0, -1500.0)
CAM_G = [
    (40.4, (0, -1300, 0.95, 0.0)),       # worlds within him (out of the light)
    (41.5, (0, -1320, 0.9, 0.0)),
    (42.8, (0, -1500, 0.5, 0.0)),        # endless arms
    (43.9, (0, -2000, 0.66, 0.0)),       # endless faces
    (45.0, (0, -1900, 0.42, 0.0)),       # a thousand suns
    (46.6, (0, -1500, 0.28, 0.0)),       # the Lord of all
    (47.6, (0, -1520, 0.285, 0.0)),
]
PUSH_G = (47.6, 49.2)
ROLL_GH = 0.0


def g_ctrl(t):
    return dict(body=1.0, fan=ease((t - 41.5) / 1.8), heads=clamp((t - 42.6) / 2.0), halo=ease((t - 44.2) / 1.8),
                flames=ease((t - 44.6) / 1.0))


def maw_world_g(t, ctrl):
    i = 1
    x, y = V.FIERCE[i]
    p = V._pop(ctrl["heads"] * 2.2, 0.2 + i * 0.1)
    return tf(mark("maw")[0], x, y, 8, V.FIERCE_S * p), V.FIERCE_S * p


def earth_arc(key="ea"):
    o = [fill(ellipse_pts(0, 6200, 6400, 6400, 120), mix(BLUE, INK, 0.25), key, jit=0)]
    o.append(fill(ellipse_pts(0, 6200, 6400, 6400, 120)[60:120], mix(SKIN, PALE, 0.15), key + "l", jit=0, op=0.25))
    o.append(outline(ellipse_pts(0, 6200, 6400, 6400, 120)[70:111], 5, key + "o", parts=3))
    return o[0] + o[2]


def sG(t):
    ctrl = g_ctrl(t)
    base = drift(glide(t, CAM_G), t)
    if t >= PUSH_G[0]:
        m, s = maw_world_g(t, ctrl)
        cam = push(base, m, zfill("maw", s), seam_ease((t - PUSH_G[0]) / (PUSH_G[1] - PUSH_G[0])), ROLL_GH)
    else:
        cam = base
    z = cam[2]
    bg = [("sky", g(Wd.sky("cosmos", t), -1600, -2200))]
    with E.line_weight(z):
        bg.append(("mid", earth_arc()))
    f = V.form(t, line=lw_for(z), **ctrl)
    chars = f
    hw = 700 * (1 - ease((t - 40.4) / 1.1))
    if hw > 1:
        chars += fill([(-hw * 1.5, -6000), (hw * 1.5, -6000), (hw * 1.5, 2000), (-hw * 1.5, 2000)],
                      mix(PALE, GOLD, 0.3), "gpo", jit=0, op=0.45)
        chars += poly([(-hw, -6000), (hw, -6000), (hw, 2000), (-hw, 2000)], WHITE)
    fg = [("chars", chars)]
    return bg, fg, cam, 0.0, REF_G


# ====================================================================== scene H: Time devours
FB, FS = Fm.FORM_BASE, Fm.FS
CAM_H = [
    (49.2, (1900, -1500, 0.40, 0.0)),
    (50.8, (1900, -1500, 0.40, 0.0)),    # all warriors rush into his mouths
    (51.7, (1860, -1560, 0.42, 0.0)),
    (52.7, (1600, -2990, 0.95, 0.0)),    # I am Time
    (54.0, (1600, -3000, 1.0, 0.0)),
]
PULL_H = (49.2, 50.8)
PUSH_H = (54.0, 55.8)
ROBE = (-20.0, -820.0)     # a plain stretch of his golden robe, form-local
ROBE_K = 7.0               # screen px per form unit when the robe fills the frame


def maw_world_h():
    x, y = V.FIERCE[1]
    lp = tf(mark("maw")[0], x, y, 8, V.FIERCE_S)
    return (FB[0] + FS * lp[0], FB[1] + FS * lp[1])


def keye_world_h():
    lp = tf(mark("k_eye")[0], V.HEAD_C[0], V.HEAD_C[1], 0, 2.6)
    return (FB[0] + FS * lp[0], FB[1] + FS * lp[1])


def sH(t):
    base = drift(glide(t, CAM_H), t)
    if t < PULL_H[1]:
        cam = push(base, maw_world_h(), zfill("maw", V.FIERCE_S * FS),
                   1 - seam_ease((t - PULL_H[0]) / (PULL_H[1] - PULL_H[0])), ROLL_GH)
    elif t >= PUSH_H[0]:
        m = (FB[0] + FS * ROBE[0], FB[1] + FS * ROBE[1])
        cam = push(base, m, ROBE_K / FS, seam_ease((t - PUSH_H[0]) / (PUSH_H[1] - PUSH_H[0])))
    else:
        cam = base
    z = cam[2]
    bg = [("sky", Wd.sky("cosmos", t))]
    if z < 8:
        bg.append(("back", E.layer_img("cosmos", "back")))
        mid = E.layer_img("cosmos", "field")
        with E.line_weight(0.3 * z):
            mid += Wd.elders(F_FREEZE, still=True)
        with E.line_weight(z):
            mid += Wd.field_anim("cosmos", F_FREEZE, still=True)
        bg.append(("mid", mid))
    f = V.form(t, line=lw_for(FS * z))
    chars = g(f, FB[0], FB[1], 0, FS)
    chars += Fm.stream(t - 0.6, lw_for(0.8 * z))
    if z < 8:
        with E.line_weight(CS * z):
            svg, _ = chariot(55.0, w=F_FREEZE, frozen=True, k_op=0.0)
        chars += place(svg, Fm.chariot_x(36.0), CY, CS)
    fg = [("chars", chars)]
    return bg, fg, cam, 0.0, None


# ====================================================================== scene I: Arjuna trembles
REF_I = (0.0, -900.0)
FORM_I = (350.0, -80.0, 1.0)
CAM_I = [
    (55.8, (100, -1050, 0.72, 0.0)),
    (57.4, (100, -1050, 0.72, 0.0)),     # the robe was his: Arjuna trembles beneath the form
    (58.1, (-40, -780, 2.1, 0.0)),       # forgive me
    (59.2, (-30, -760, 1.95, 0.0)),      # he bows
    (60.3, (150, -1250, 0.85, 0.0)),     # be at peace: light descends
    (61.2, (300, -1650, 0.9, 0.0)),
]
PULL_I = (55.8, 57.4)
FLOOD_C = (350.0, -1954.0)


def i_story(t):
    return 54.8 + max(0.0, t - 56.4)


def sI(t):
    tp = i_story(t)
    a_over = None
    base = drift(glide(t, CAM_I), t)
    with E.line_weight(2.0):
        _, info = chariot(tp, a_over=a_over, k_op=0.0, frozen=True, w=F_FREEZE)
    fx, fy, fs = FORM_I
    if t < PULL_I[1]:
        m = (fx + fs * ROBE[0], fy + fs * ROBE[1])
        cam = push(base, m, ROBE_K / fs, 1 - seam_ease((t - PULL_I[0]) / (PULL_I[1] - PULL_I[0])))
    else:
        cam = base
    z = cam[2]
    tx, ty, sc = BG_D
    bg = [("sky", g(Wd.sky("cosmos", t), -1500, -1500))]
    if z < 8:
        bg.append(("back", raster("cosmos", "back", tx, ty, sc) + raster("cosmos", "field", tx, ty, sc)))
    bg.append(("mid", g(V.form(t, line=lw_for(fs * z)), fx, fy, 0, fs)))
    with E.line_weight(z):
        svg, _ = chariot(tp, a_over=a_over, k_op=0.0, frozen=True, w=F_FREEZE)
    chars = svg
    if t >= 60.2:
        u = ease((t - 60.2) / 1.0)
        chars += Wd.light_pillar(FLOOD_C[0], -700, -4000, 200 + 300 * u, ease((t - 60.2) / 0.3))
        chars += white_disc(FLOOD_C[0], FLOOD_C[1], 1950 * u ** 1.4, "ifl")
    fg = [("chars", chars)]
    if z < 3:
        fg.append(("chars", Wd.motes(F_FREEZE, frozen_at=F_FREEZE, region=(-800, -1600, 800, -200), n=30, key="mi")))
    blur = 0.0
    return bg, fg, cam, blur, REF_I


# ====================================================================== scene J: Dharma
STORY_J = [(61.2, 60.2), (62.4, 61.7), (64.6, 64.0), (66.8, 65.1), (70.0, 68.3)]
CAM_J = [
    (61.2, (1590, 610, 1.9, 0.0)),
    (62.4, (1490, 580, 2.1, 0.0)),       # he rises
    (63.5, (1500, 520, 2.35, -1.5)),     # Gandiva
    (64.6, (1505, 505, 2.45, -2.5)),     # sings
    (65.7, (1640, 520, 1.6, -1.0)),      # Dharma
    (66.8, (1850, 430, 0.95, 0.0)),      # the war
    (70.0, (2350, 330, 0.62, 0.0)),      # begins
]


def sJ(t):
    tp = remap(t, STORY_J)
    cam = drift(glide(t, CAM_J), t)
    dt = tp - 64.0
    if 0 <= dt < 0.8:
        sh = 6 * math.exp(-6 * dt) * math.sin(60 * dt)
        cam = (cam[0] + sh / cam[2], cam[1] + 0.6 * sh / cam[2], cam[2], cam[3])
    z = cam[2]
    bg = [("sky", Wd.sky("day", tp))]
    if z < 8:
        bg.append(("back", E.layer_img("day", "back")))
    mid = E.layer_img("day", "field") if z < 8 else ""
    with E.line_weight(0.3 * z):
        mid += Wd.elders(tp)
    with E.line_weight(z):
        mid += Wd.field_anim("day", tp)
    bg.append(("mid", mid))
    cx = Fm.chariot_x(tp)
    k_over = None
    if tp < 64.6:
        k_over = dict(glow=1 - ease((t - 61.2) / 1.6))
    with E.line_weight(CS * z):
        svg, _ = chariot(tp, gallop=Fm.gallop(tp), wheel_rot=-(cx - 760) / (P.WHEEL_R * CS) * 57.3, k_op=1.0,
                         k_over=k_over)
    chars = place(svg, cx, CY, CS) + Fm.dust_trail(tp)
    gx, gy = cx + CS * (A0[0] + 120), CY + CS * (A0[1] - 640)
    chars += Wd.sound_rings(gx, gy, (tp - 64.0) * 0.8, "tw", s=1.2)
    kc = (cx + CS * K0[0], CY + CS * (K0[1] - 560))
    r = 820 * (1 - ease((t - 61.2) / 1.2))
    chars += white_disc(kc[0], kc[1], r, "jwd")
    fg = [("chars", chars), ("chars", Wd.motes(tp)), ("fg", Wd.fg_dust(tp))]
    blur = 7 * ease((z - 1.5) / 1.0)
    return bg, fg, cam, blur, None


def j_flash(t):
    tp = remap(t, STORY_J)
    if tp < 63.8:
        return 0.0
    return 0.18 * ease((tp - 63.8) / 0.2) * math.exp(-10 * max(0.0, tp - 64.0))


# ====================================================================== the director's cameras
CAM_A, CAM_B, CAM_C, CAM_D, CAM_E = (Dn.cam_keys(k) for k in "ABCDE")
CAM_F, CAM_G, CAM_H, CAM_I, CAM_J = (Dn.cam_keys(k) for k in "FGHIJ")
DUST_A = Dn.SCENES["A"]["shots"][-1][1]


# ====================================================================== the director's light
_LKEYS = "ABCDEFGHIJ"


def _lvec(k):
    L = Dn.light(k)
    hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255.0
    return dict(src=np.array(L["src"], np.float32), key=hx(L["key"]), key_amt=L["key_amt"], shadow=hx(L["shadow"]),
                shadow_amt=L["shadow_amt"], temp=np.array(L["temp"], np.float32), desat=L["desat"], glow=L["glow"],
                shafts=L["shafts"])


def light_at(t, blend=0.6):
    """Scene light, eased across each seam so both sides of a handover share the same light."""
    starts = [t0 for t0, _ in SCENES]
    i = max(j for j, t0 in enumerate(starts) if t >= t0 or j == 0)
    cur = _lvec(_LKEYS[i])
    if i + 1 < len(starts) and t > starts[i + 1] - blend:
        w = 0.5 * ease((t - (starts[i + 1] - blend)) / blend)
        nxt = _lvec(_LKEYS[i + 1])
        return {k: cur[k] * (1 - w) + nxt[k] * w for k in cur}
    if i > 0 and t < starts[i] + blend:
        w = 0.5 + 0.5 * ease((t - starts[i]) / blend)
        prv = _lvec(_LKEYS[i - 1])
        return {k: prv[k] * (1 - w) + cur[k] * w for k in cur}
    return cur


_YY, _XX = np.mgrid[0:H, 0:W].astype(np.float32)
_YY /= H
_XX /= W


def light_pass(img, t):
    from scipy.ndimage import gaussian_filter
    p = light_at(t)
    a = np.asarray(img, np.float32) / 255.0
    sx, sy = p["src"]
    dx, dy = (_XX - sx) * (W / H), _YY - sy
    d = np.sqrt(dx * dx + dy * dy)
    k = np.clip(1 - d / 1.15, 0, 1) ** 1.5
    sh = np.clip((d - 0.45) / 0.9, 0, 1)
    a = 1 - (1 - a) * (1 - (p["key"] * p["key_amt"]) * k[..., None])
    a = a * (1 - p["shadow_amt"] * sh[..., None] * (1 - p["shadow"]))
    if p["shafts"] > 0.005:
        th = np.arctan2(dy, dx)
        b = (0.5 + 0.5 * np.sin(th * 23 + math.sin(t * 0.35) * 1.5)) * (0.5 + 0.5 * np.sin(th * 37 - t * 0.2))
        b = b ** 2 * np.clip(1 - d / 1.3, 0, 1) ** 2
        a = 1 - (1 - a) * (1 - (p["key"] * p["shafts"] * 0.45) * b[..., None])
    a = a * p["temp"]
    if p["desat"] > 0.005:
        lum = (a * np.array([0.3, 0.59, 0.11], np.float32)).sum(2, keepdims=True)
        a = a + (lum - a) * p["desat"]
    if p["glow"] > 0.005:
        small = a[::4, ::4]
        lum = small.mean(2)
        br = np.clip((lum - 0.68) / 0.32, 0, 1)
        br = gaussian_filter(br, 10)
        br = np.asarray(Image.fromarray(br).resize((W, H), Image.BILINEAR), np.float32)
        a = a + p["glow"] * br[..., None] * p["key"]
    return Image.fromarray((a.clip(0, 1) * 255 + 0.5).astype(np.uint8))


# ====================================================================== the reel
SCENES = [(0.0, sA), (7.4, sB), (12.8, sC), (17.8, sD), (23.6, sE), (35.4, sF), (40.4, sG), (49.2, sH),
          (55.8, sI), (61.2, sJ)]

CAPS = [
    (0.0, "Kurukshetra."), (1.2, "Two armies"), (2.4, "face to face."), (3.6, "Conches roar."),
    (4.8, "One chariot"), (6.0, "rides out."),
    (7.4, "Krishna"), (8.5, "at the reins."), (9.6, "Arjuna,"), (10.7, "the archer,"), (11.8, "looks across—"),
    (13.0, "his teacher,"), (14.2, "his cousins,"), (15.4, "his kin,"), (16.6, "his grandsire."),
    (17.8, "His hands"), (18.9, "shake."), (20.0, "Gandiva"), (21.1, "slips."), (22.1, "“I will not"),
    (23.0, "fight.”"),
    (24.0, "Krishna"), (25.1, "smiles."), (26.2, "“Why grieve,"), (27.3, "Partha?"), (28.4, "The soul"),
    (29.5, "never dies.”"), (30.6, "“Show me"), (31.7, "your true form.”"), (32.8, "“Then see.”"),
    (33.9, "Divine sight."),
    (35.4, "Behold."), (36.6, "Time stops."), (37.8, "Light rises."), (39.0, "His true form"),
    (40.4, "Worlds"), (41.5, "within him."), (42.6, "Endless arms."), (43.7, "Endless faces."), (44.8, "A thousand"),
    (45.9, "suns blaze."), (47.0, "The Lord"), (48.1, "of all."),
    (49.2, "All warriors"), (50.3, "rush into"), (51.4, "his mouths."), (52.5, "“I am Time,"), (53.6, "destroyer"),
    (54.7, "of worlds.”"),
    (55.8, "Arjuna"), (56.9, "trembles."), (58.0, "“Forgive me,"), (59.1, "my Lord!”"), (60.2, "“Be at peace."),
    (61.3, "Rise, Arjuna.”"), (62.4, "He rises."), (63.5, "Gandiva"), (64.6, "sings."), (65.7, "Dharma."),
    (66.8, "The war"), (67.9, "begins."),
]


def scene_at(t):
    fn = SCENES[0][1]
    for t0, f in SCENES:
        if t >= t0:
            fn = f
    return fn


def portal_mask(body, cam, ref):
    m = E.rasterise([("chars", body)], cam, ref)
    a = np.asarray(m).astype(np.float32)
    return a[..., 0] / 255.0 * a[..., 3] / 255.0


def frame(t):
    res = scene_at(t)(t)
    bg, fg, cam, blur, ref = res[:5]
    img = E.compose(bg, fg, cam, blur, ref)
    if len(res) > 5 and res[5]:
        body, other = res[5]
        k = portal_mask(body, cam, ref)
        if k.max() > 0.002:
            ob = other(t)
            oimg = E.compose(*ob[:5])
            k = k[..., None]
            img = Image.fromarray((np.asarray(oimg, np.float32) * k + np.asarray(img, np.float32) * (1 - k))
                                  .round().clip(0, 255).astype(np.uint8))
    img = light_pass(img, t)
    fl = j_flash(t) if t >= 61.2 else 0.0
    if fl > 0.005:
        a = np.asarray(img).astype(np.float32)
        img = Image.fromarray((a + (255 - a) * fl).clip(0, 255).astype(np.uint8))
    img = E.finish_frame(img, t)
    return E.caption(img, t, CAPS, T_END)


def cam_at(t):
    return scene_at(t)(t)[2]
