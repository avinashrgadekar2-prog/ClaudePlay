"""Rigged figures: Arjuna and Krishna assembled from cast parts (body coords, origin between the feet)."""
import math

import cast as C
import rig
from kit import g, disc, ellipse_pts, fill
from palette import GOLD, PALE, mix


def q(v, step):
    return round(v / step) * step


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


def _arm(sh, a, side, hnd, up, fo, dy):
    return rig.arm(C, sh, q(a[0], 0.5), q(a[1], 0.5), side, (0, dy), {"hnd": hnd}, upper_fn=up, fore_fn=fo)


def grip_point(wrist, a):
    r = math.radians(a[0] + a[1])
    return wrist[0] - math.sin(r) * 16, wrist[1] + math.cos(r) * 16


def arjuna(expr="neutral", af=(-20, -60), ab=(10, 8), hf="grip", hb="open", head_rot=0.0, wind=0.0,
           breathe=0.0, bow=True, bow_rot=0.0, string_to=None, head_dy=0.0, back_front=False):
    """Returns (svg, wrist_f, wrist_b). bow=True puts the Gandiva in the front hand."""
    b = []
    nx, ny = C.NECK[0], C.NECK[1] + breathe + head_dy
    b.append(g(C.a_hair(wind=q(wind, 0.1)), nx, ny, head_rot))
    b.append(C.a_quiver())
    ub, fb, wb = _arm(C.SH_B, ab, "b", hb, C.a_upper, C.a_fore, breathe * 0.5)
    if not back_front:
        b += [ub, fb]
    b.append(C.a_body())
    b.append(g(C.a_head(expr), nx, ny, head_rot))
    uf, ff, wf = _arm(C.SH_F, af, "f", hf, C.a_upper, C.a_fore, breathe * 0.5)
    if bow:
        gx, gy = grip_point(wf, af)
        st = None if string_to is None else (q(string_to[0] - gx, 2), q(string_to[1] - gy, 2))
        b.append(g(C.gandiva(string_to=st), gx, gy, q(bow_rot, 0.5)))
    if back_front:
        b += [ub, fb]
    b += [uf, ff]
    return "".join(b), wf, wb


def pray_arms():
    """Anjali: both elbows out, palms together in front of the chest."""
    return ik(C.SH_F, (8, -606), C.UA, C.FA, -1), ik(C.SH_B, (-8, -606), C.UA, C.FA, 1)


def krishna(expr="calm", af=(-60, -30), ab=(-40, -50), hf="rein", hb="rein", head_rot=0.0, wind=0.0,
            breathe=0.0, glow=0.0, head_dy=0.0):
    b = []
    nx, ny = C.NECK[0], C.NECK[1] + breathe + head_dy
    if glow > 0:
        for i, (r, op) in enumerate(((260, 0.22), (190, 0.35), (130, 0.5))):
            b.append(fill(ellipse_pts(nx, ny - 90, r * (0.6 + 0.4 * glow), r * (0.6 + 0.4 * glow), 24),
                          mix(GOLD, PALE, 0.5), f"kglow{i}", jit=0, op=round(op * glow, 2)))
    b.append(C.k_scarf(flutter=q(wind, 0.1)))
    b.append(g(C.k_hair(wind=q(wind, 0.1)), nx, ny, head_rot))
    ub, fb, wb = _arm(C.SH_B, ab, "b", hb, C.k_upper, C.k_fore, breathe * 0.5)
    b += [ub, fb]
    b.append(C.k_body())
    b.append(g(C.k_head(expr), nx, ny, head_rot))
    uf, ff, wf = _arm(C.SH_F, af, "f", hf, C.k_upper, C.k_fore, breathe * 0.5)
    b += [uf, ff]
    return "".join(b), wf, wb
