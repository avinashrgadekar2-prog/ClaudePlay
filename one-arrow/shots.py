"""The five shots of One Arrow. Each shot maps local time t -> (bg items, fg items, camera, ref, blur, post)."""
import math

import numpy as np
from PIL import Image

import kit
from kit import g, ink, fine, fill, shape, ellipse_pts, disc
import rama as R
import ravana as V
import allies as A
import rig
import engine as E
from engine import snap, ease, keys, pick, line_weight
from palette import CREAM, GOLD, RED, SMOKE, WHITE, mix, INK

E.cache_module(R, ["hair", "head", "upper", "fore", "sash", "body", "bow", "arrow", "quiver", "bun"])
E.cache_module(V, ["head", "side_head", "upper", "fore", "body", "sword", "chariot", "long_hair", "crown"])
E.cache_module(A, ["l_head", "l_quiver", "l_body", "l_upper", "l_fore", "vanara"])


def _hashable(v):
    if isinstance(v, list):
        return tuple(_hashable(x) for x in v)
    return v


_heads_back = V.heads_back


def heads_back(expr_side, key="vH", wobble=None):
    return _heads_back_c(_hashable(expr_side), key, _hashable(wobble), round(kit.LINE[0], 2))


import functools


@functools.lru_cache(maxsize=512)
def _heads_back_c(expr_side, key, wobble, line):
    old = kit.LINE[0]
    kit.LINE[0] = line
    try:
        return _heads_back(list(expr_side) if not isinstance(expr_side, str) else expr_side, key,
                           [tuple(w) for w in wobble] if wobble else None)
    finally:
        kit.LINE[0] = old


def q(v, step):
    """Quantise a continuous pose value so cached parts are reused (and nothing shimmers)."""
    return round(v / step) * step


# ================================================================ rigs
def ik(sh, target, L1, L2, sign=1):
    """Two-bone IK in the rig's angle convention (0 = down, +90 = toward -x). Returns (a1, a2) degrees."""
    vx, vy = target[0] - sh[0], target[1] - sh[1]
    d = max(1e-3, min(L1 + L2 - 1e-3, math.hypot(vx, vy)))
    phi = math.atan2(-vx, vy)
    alpha = math.acos(max(-1, min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))))
    a1 = phi + sign * alpha
    ex, ey = sh[0] - math.sin(a1) * L1, sh[1] + math.cos(a1) * L1
    a12 = math.atan2(-(target[0] - ex), target[1] - ey)
    return math.degrees(a1), math.degrees(a12 - a1)


def rama_fig(expr="neutral", af=(-14, -18), ab=(8, 6), hb="open", head_rot=0.0, stream=0.0, flutter=0.0,
             breathe=0.0, nock=False, back_in_front=False, glint=1.0):
    """Rama in body coords (origin between the feet). af/ab = (upper, fore) angles."""
    b = []
    nx, ny = R.NECK[0], R.NECK[1] + breathe
    b.append(g(R.hair(stream=q(stream, 0.1)), nx, ny, head_rot))
    b.append(R.sash(flutter=q(flutter, 0.1)))
    ub, fb, wb = rig.arm(R, R.SH_B, q(ab[0], 0.5), q(ab[1], 0.5), "b", (0, breathe * 0.5), {"hnd": hb})
    if not back_in_front:
        b += [ub, fb]
    b.append(R.body())
    b.append(g(R.head(expr), nx, ny, head_rot))
    uf, ff, wf = rig.arm(R, R.SH_F, q(af[0], 0.5), q(af[1], 0.5), "f", (0, breathe * 0.5), {"hnd": "fist"})
    a = math.radians(af[0] + af[1])
    gx, gy = wf[0] - math.sin(a) * 16, wf[1] + math.cos(a) * 16
    if nock:
        b.append(g(R.bow(string_to=(q(wb[0] - gx, 2), q(wb[1] - gy, 2))), gx, gy))
        ang = math.degrees(math.atan2(gy - wb[1], gx - wb[0]))
        b.append(g(R.arrow(length=440, lit=glint > 0.5), wb[0], wb[1], ang))
    else:
        b.append(g(R.bow(), gx, gy))
    b += [uf, ff]
    if back_in_front:
        b += [ub, fb]
    return "".join(b), (gx, gy), wb


def ravana_fig(main="smug", side="smug", af=(-35, 92), ab=(35, -92), head_dy=0.0, head_rot=0.0,
               wobble=None, crack=0.0, heave=0.0, heads=True):
    b = []
    nx, ny = V.NECK[0], V.NECK[1] + q(head_dy, 1)
    if heads:
        b.append(g(heads_back(side, "vH", wobble), nx, ny, head_rot * 0.6))
    ub, fb, _ = rig.arm(V, V.SH_B, q(ab[0], 0.5), q(ab[1], 0.5), "b")
    uf, ff, _ = rig.arm(V, V.SH_F, q(af[0], 0.5), q(af[1], 0.5), "f")
    b += [ub, fb]
    body = V.body(crack_amt=q(crack, 0.1))
    b.append(g(body, 0, -400, 0, 1 + heave, 0, -400))
    if heads:
        b.append(g(V.head(main, "vm"), nx, ny, head_rot))
    b += [uf, ff]
    return "".join(b)


def lak_fig(expr="neutral", cheer=0.0):
    kw = dict(upper_fn=A.l_upper, fore_fn=A.l_fore)
    b = [A.l_quiver()]
    a_b = (8 + (150 - 8) * cheer, 4 + (12 - 4) * cheer)
    a_f = (-8 + (-150 + 8) * cheer, -4 + (-12 + 4) * cheer)
    hnd = "fist" if cheer > 0.5 else "open"
    u, f, _ = rig.arm(A, A.SH_B, q(a_b[0], 1), q(a_b[1], 1), "b", (0, 0), {"hnd": hnd}, **kw)
    b += [u, f, A.l_body(), g(A.l_head(expr), A.NECK[0], A.NECK[1])]
    u, f, _ = rig.arm(A, A.SH_F, q(a_f[0], 1), q(a_f[1], 1), "f", (0, 0), {"hnd": hnd}, **kw)
    b += [u, f]
    return "".join(b)


def at(svg, x, y, s, rot=0.0):
    return g(svg, x, y, rot, s)


def drawn(scale, fn, *a, **kw):
    with line_weight(scale):
        return fn(*a, **kw)


# ================================================================ effects
def arrow_fly(tip_x, y, length=440, s=1.0, trail=1.0, key="af"):
    """Arrow in flight toward +x with a streak and speed lines (world coords)."""
    o = []
    tail = tip_x - (length + 44) * s
    if trail > 0:
        L = 520 * s * trail
        o.append(fill([(tail - L, y - 3 * s), (tip_x - 30 * s, y - 14 * s), (tip_x - 30 * s, y + 14 * s),
                       (tail - L, y + 3 * s)], CREAM, key + "st", jit=0, op=0.55))
        for i, dy in enumerate((-34, -18, 20, 38)):
            x0 = tail - L * (0.4 + 0.15 * i)
            o.append(fine([(x0, y + dy * s), (x0 + L * 0.5, y + dy * s)], w=2.0, key=f"{key}sp{i}", op=0.7))
    with line_weight(s):
        o.append(g(R.arrow(length=length, lit=True), tail, y, 0, s))
    return "".join(o)


def sparks(x, y, dt, n=16, s=1.0, key="spk"):
    if dt < 0 or dt > 0.5:
        return ""
    r = kit.rng(key)
    o = []
    for i in range(n):
        a = r.uniform(0, 2 * math.pi)
        v = r.uniform(300, 900) * s
        px, py = x + math.cos(a) * v * dt, y + math.sin(a) * v * dt + 400 * s * dt * dt
        rad = (7 - 10 * dt) * s
        if rad > 0.5:
            o.append(disc(px, py, rad, GOLD if i % 3 else WHITE, 1 - dt * 1.6))
    return "".join(o)


def dust(x, y, dt, s=1.0, key="dust"):
    if dt < 0:
        return ""
    r = kit.rng(key)
    o = []
    for i in range(9):
        a = math.pi + i * math.pi / 8
        rr = (40 + 260 * ease(dt / 0.8)) * s
        px, py = x + math.cos(a) * rr, y + math.sin(a) * rr * 0.35
        rad = (40 + 70 * dt) * s * r.uniform(0.8, 1.2)
        op = max(0, 0.9 - dt * 0.6)
        pts = ellipse_pts(px, py, rad, rad * 0.7, 12)
        o.append(fill(pts, mix(CREAM, SMOKE, 0.35), f"{key}{i}", jit=3, op=op))
        o.append(fine(pts[7:12], w=2, key=f"{key}l{i}", op=op * 0.6))
    return "".join(o)


def flash(img, amt):
    if amt <= 0:
        return img
    a = np.asarray(img).astype(np.float32)
    a = a + (255 - a) * amt
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


# ================================================================ match marks
MARKS = {}   # per shot call: name -> (world x, world y, world size); used to line up the match cuts


def rot_pt(p, deg):
    a = math.radians(deg)
    return (p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a))


def world(root, sc, local, rot=0.0):
    p = rot_pt(local, rot)
    return (root[0] + sc * p[0], root[1] + sc * p[1])


def mark(name, root, sc, local, size, rot=0.0):
    x, y = world(root, sc, local, rot)
    MARKS[name] = (x, y, size * sc)


# ================================================================ shots
class Shot:
    def __init__(self, name, dur, fn, enter="push"):
        self.name, self.dur, self.fn, self.enter = name, dur, fn, enter


def shot1(t):
    """WIDE. Lanka burns; Ravana in his chariot, ten heads laugh. Vanaras cower in the foreground."""
    ref = (1200, 1150)
    laugh = t >= 1.1
    main = pick(t, [(0, "neutral"), (0.4, "smug"), (0.75, "fall"), (0.82, "smug"), (1.1, "smug")])
    order = [0, 5, 1, 6, 2, 7, 3, 8, 4]
    side = []
    wob = []
    for i in range(9):
        on = laugh and t >= 1.1 + 0.06 * order.index(i)
        side.append("smug" if on else ("neutral" if t < 0.5 else "smug"))
        b = math.sin(t * 3 + i) * 3
        if on:
            b = -abs(math.sin((t - 1.1) * 16 + i)) * 10
        wob.append((0, q(b, 2), 0))
    head_rot = keys(t, [(0, 0.0), (1.1, -6.0)])
    head_dy = -abs(math.sin((t - 1.1) * 16)) * 8 if laugh else math.sin(t * 2.5) * 2
    heave = 0.012 * abs(math.sin((t - 1.1) * 16)) if laugh else 0.006 * math.sin(t * 2.5)
    sc = 0.86
    rv = drawn(sc, ravana_fig, main, side, head_dy=head_dy, head_rot=head_rot, wobble=wob, heave=q(heave, 0.002))
    ch = drawn(sc, V.chariot)
    flinch = keys(t, [(0, 0.0), (1.2, 1.0)])
    v1 = drawn(0.85, A.vanara, "idle", "va1", -1)
    v2 = drawn(0.85, A.vanara, "idle", "va2", 1)
    bob = lambda ph: math.sin(t * 4 + ph) * 4
    chars = at(rv, 1200, 1470, sc) + at(ch, 1105, 1575, sc)
    nk = (0, -650 + q(head_dy, 1))
    f = rot_pt((0, -85), head_rot)
    mark("face", (1200, 1470), sc, (nk[0] + f[0], nk[1] + f[1]), 120)
    front = (at(v1, 700, 1790 + bob(0) + 12 * flinch, 0.85, 8 * flinch)
             + at(v2, 1700, 1810 + bob(1.5) + 12 * flinch, 0.85, -8 * flinch))
    u = ease(t / 2.1)
    cam = (1200 + math.sin(t * 0.8) * 24, 1230 - 110 * u, 0.64 + 0.2 * u, 0.4 * math.sin(t))
    return (E.set_items("night", t), [("chars", chars), ("fg", E.layer_img("night", "fg") + front)], cam, ref,
            0, None)


RB_SH = (R.SH_B[0], R.SH_B[1])
CHEEK = (-70.0, -728.0)


def shot2(t):
    """CLOSE-UP. Rama draws: calm, blink, focus; nocks and pulls to the cheek; punch-in on the glint."""
    ref = (1330, 1560)
    sc = 1.3
    expr = pick(t, [(0, "neutral"), (0.3, "blink"), (0.4, "focus"), (1.0, "blink"), (1.08, "focus"),
                    (1.75, "blink"), (1.83, "focus")])
    af = keys(t, [(0, (-14.0, -18.0)), (0.12, (-88.0, -2.0))])
    # grip position for the IK target (front arm settled)
    nock = t >= 0.35
    if nock:
        uf, ff, wf = rig.arm(R, R.SH_F, -88, -2, "f")
        grip = (wf[0] + 16 * math.sin(math.radians(90)), wf[1])
        start = (grip[0] - 120, grip[1] - 6)
        u = ease((t - 0.45) / 0.7)
        still = 1 - ease((t - 1.75) / 0.12)
        tgt = (start[0] + (CHEEK[0] - start[0]) * u, start[1] + (CHEEK[1] - start[1]) * u + math.sin(t * 40) * 1.2 * u * still)
        ab = ik(RB_SH, tgt, R.UA, R.FA, sign=-1)
        hb = "pinch"
    else:
        ab, hb = (8.0, 6.0), "open"
    head_rot = keys(t, [(0, 0.0), (0.4, -4.0)])
    stream = 0.6 + 0.4 * math.sin(t * 3)
    breathe = math.sin(t * 2.2) * 3 * (1 - ease((t - 1.75) / 0.12))
    glint = 1.0 if (t * 8) % 2 < 1.4 else 0.0
    root = (1150, 2350)
    face = (1156, 1342)
    tip = (1704, 1496)
    # camera: close on the face -> pull back to show the draw and both hands -> punch in on the arrowhead
    pb = ease((t - 0.35) / 0.6)
    p = snap(t - 1.1) if t >= 1.1 else 0.0
    z = 2.0 + (1.05 - 2.0) * pb + 0.04 * max(0, t - 0.95) + 0.45 * p
    cx = face[0] + (1330 - face[0]) * pb + (1520 - 1330) * min(1, p)
    cy = face[1] + (1560 - face[1]) * pb + (1500 - 1560) * min(1, p)
    lw = q(sc * z, 0.1)
    fig, grip_w, wb = drawn(lw, rama_fig, expr, af, ab, hb, head_rot, stream, 0.5 + 0.5 * math.sin(t * 2.6),
                            q(breathe, 1), nock, nock, glint)
    lx = drawn(1.0, lak_fig, pick(t, [(0, "neutral"), (0.9, "shock"), (1.6, "neutral")]))
    chars = at(fig, root[0], root[1], sc)
    f = rot_pt((4, -88), head_rot)
    mark("face", root, sc, (f[0], -690 + q(breathe, 1) + f[1]), 92)
    mark("fist", root, sc, grip_w, 34)
    bg = E.set_items("night", t + 2.2) + [("mid", at(lx, 1800, 2150, 0.85))]
    cam = (cx, cy, z, -0.6 + 0.3 * math.sin(t * 1.3))
    return bg, [("chars", chars)], cam, ref, 9, None


def shot3(t):
    """MEDIUM. Ravana roars, fist up; the arrow streaks in; shock, recoil, hands fly up."""
    ref = (1200, 1780)
    sc = 1.0
    shock = t >= 1.45
    af = keys(t, [(0, (-150.0, -30.0)), (1.45, (-118.0, -48.0))])
    ab = keys(t, [(0, (30.0, -70.0)), (1.45, (122.0, 46.0))])
    main = pick(t, [(0, "anger"), (1.45, "shock")])
    order = [0, 5, 1, 6, 2, 7, 3, 8, 4]
    side = [("shock" if t >= 1.5 + 0.03 * order.index(i) else "anger") for i in range(9)]
    wob = [(0, q(math.sin(t * 9 + i) * 4, 2), 0) for i in range(9)]
    head_rot = keys(t, [(0, 0.0), (0.3, -5.0), (0.7, 5.0), (1.05, -3.0), (1.45, -8.0)])
    head_dy = keys(t, [(0, 0.0), (0.05, 10.0), (1.45, -16.0)])
    heave = 0.018 * abs(math.sin((t - 0.3) * 7)) if (0.3 < t and not shock) else 0.0
    rv = drawn(sc, ravana_fig, main, side, af, ab, head_dy, head_rot, wob, 0.0, q(heave, 0.002))
    recoil = keys(t, [(0, 0.0), (1.45, 1.0)])
    chars = at(rv, 1200 + 26 * recoil, 2300, sc, 3.5 * recoil)
    _, _, w = rig.arm(V, V.SH_F, q(af[0], 0.5), q(af[1], 0.5), "f")
    a = math.radians(q(af[0], 0.5) + q(af[1], 0.5))
    fist_c = (w[0] - math.sin(a) * 22, w[1] + math.cos(a) * 22)
    mark("fist", (1200 + 26 * recoil, 2300), sc, fist_c, 46, 3.5 * recoil)
    mark("plate", (1200 + 26 * recoil, 2300), sc, (0, -400 - 160 * (1 + q(heave, 0.002))), 88, 3.5 * recoil)
    if t >= 1.1:
        u = (t - 1.1) / 1.1
        chars += arrow_fly(560 + 520 * u, 1745, s=1.0, trail=1.0)
    u = ease(t / 2.2)
    shake = 10 * math.exp(-8 * (t - 1.45)) * math.sin(70 * t) if shock else 0
    cam = (1200 + 20 * math.sin(t) + shake, 1780 - 20 * u, 1.0 + 0.12 * u, 0.0)
    return E.set_items("night", t + 4.4), [("chars", chars)], cam, ref, 4, None


IMPACT = 0.22


def shot4(t):
    """INSERT. The arrow hits the gold pectoral plate; cracks branch out; sparks; snap zoom and shake."""
    ref = (1200, 1204)
    sc = 2.1
    hit = t >= IMPACT
    crack = ease((t - IMPACT) / 0.25) if hit else 0.0
    jolt = 22 * snap(t - IMPACT) * math.exp(-5 * (t - IMPACT)) * (1 - ease((t - 0.6) / 0.2)) if hit else 0
    body = drawn(sc, ravana_fig, "shock", "shock", (-118, -48), (122, 46), -16, -8, None, crack)
    bx = 1200 + jolt
    chars = at(body, bx, 2380, sc)
    plate = (bx, 2380 - 560 * sc)
    mark("plate", (bx, 2380), sc, (0, -560), 88)
    if hit:
        vib = 3 * math.exp(-6 * (t - IMPACT)) * math.sin(60 * t)
        chars += g(drawn(sc, R.arrow, length=440, lit=True), plate[0], plate[1], vib, sc, 440 + 30, 0)
        chars += sparks(plate[0], plate[1], t - IMPACT, s=sc * 0.6)
    else:
        tip = 150 + (plate[0] + 30 - 150) * (t / IMPACT)
        chars += arrow_fly(tip, plate[1], s=sc, trail=0.6)
    dt = t - IMPACT
    shake = (24 * math.exp(-7 * dt) * math.sin(80 * t)) if hit else 0
    z = 1.0 + 0.04 * t + (0.25 * snap(dt) if hit else 0)
    cam = (1200 + shake, 1204 + shake * 0.6, z, shake * 0.05)
    post = (lambda im: flash(im, 0.65 * math.exp(-22 * dt))) if hit and dt < 0.2 else None
    return E.set_items("night", t + 6.6), [("chars", chars)], cam, ref, 10, post


def shot5(t):
    """WIDE. Ravana topples, heads drooping one by one; Lakshmana and the vanaras cheer; dawn breaks."""
    ref = (1150, 1500)
    sc = 0.6
    fall_u = min(1.0, max(0.0, (t - 0.3) / 0.8))
    rot = 84 * fall_u ** 2.2
    if t > 1.1:
        rot = 84 + 5 * math.exp(-6 * (t - 1.1)) * math.sin(22 * (t - 1.1))
    main = pick(t, [(0, "shock"), (0.45, "fall")])
    order = [0, 5, 1, 6, 2, 7, 3, 8, 4]
    side, wob = [], []
    for i in range(9):
        t0 = 0.2 + 0.07 * order.index(i)
        side.append("fall" if t >= t0 else "shock")
        k = min(1.2, snap(t - t0)) if t >= t0 else 0
        wob.append((0, q(14 * k, 2), q(22 * k * (-1 if V.SIDE[i][0] < 0 else 1), 2)))
    rv = drawn(sc, ravana_fig, main, side, (-118, -48), (122, 46), 0, 0, wob, 1.0)
    rv += g(drawn(sc, R.arrow, length=440, lit=False), 0, -560, 0, 1, 440 + 30, 0)   # the arrow stays in the plate
    rama_expr = pick(t, [(0, "focus"), (0.5, "blink"), (0.6, "neutral"), (1.15, "joy"), (1.9, "blink"),
                         (1.98, "joy")])
    rfig, _, _ = drawn(0.62, rama_fig, rama_expr, (-14, -18), (8, 6), "open", 0.0,
                       0.3 + 0.2 * math.sin(t * 3), 0.3, q(math.sin(t * 2) * 3, 1))
    cheer = keys(t, [(0, 0.0), (0.35, 1.0)])
    lf = drawn(0.8, lak_fig, pick(t, [(0, "shock"), (0.35, "joy")]), q(min(cheer, 1.0), 0.05))
    jump = lambda ph, t0: -abs(math.sin((t - t0) * 9 + ph)) * 16 if t >= t0 else 0
    v1 = drawn(0.8, A.vanara, "cheer" if t >= 0.3 else "idle", "vb1", 1)
    v2 = drawn(0.85, A.vanara, "cheer" if t >= 0.42 else "idle", "vb2", -1)
    mark("plate", (1300, 1480), sc, (0, -560), 88, rot)
    chars = (at(rv, 1300, 1480, sc, rot) + dust(1300 + 820 * sc, 1480, t - 1.1, s=1.0)
             + at(rfig, 640, 1600, 0.66))
    front = (at(lf, 1230, 1880 + jump(0, 0.35), 0.78)
             + at(v1, 470, 1900 + jump(1, 0.3), 0.76) + at(v2, 880, 1940 + jump(2, 0.42), 0.8))
    dawn = ease((t - 1.1) / 0.7)
    bg = E.set_items("night", t + 7.7)
    if dawn > 0:
        bg = bg + [(k, f'<g opacity="{dawn:.3f}">{s}</g>') for k, s in E.set_items("dawn", t + 7.7)]
    fgl = E.layer_img("night", "fg") + (f'<g opacity="{dawn:.3f}">{E.layer_img("dawn", "fg")}</g>' if dawn > 0 else "")
    u = ease(t / 2.3)
    cam = (1150 + 40 * math.sin(t * 0.7), 1560 - 220 * u, 0.92 - 0.22 * u, 0.3 * math.sin(t * 0.9))
    return bg, [("chars", chars), ("fg", fgl + front)], cam, ref, 0, None


SHOTS = [Shot("s1", 2.2, shot1), Shot("s2", 2.2, shot2, "push"), Shot("s3", 2.2, shot3, "push"),
         Shot("s4", 1.1, shot4, "push"), Shot("s5", 2.3, shot5, "pull")]
STARTS = [0.0, 2.2, 4.4, 6.6, 7.7]
