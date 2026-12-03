"""Stage: puts cast rigs and props together on a canvas. Used by the design sheets and the shots."""
import math

import numpy as np
from PIL import Image

from kit.rig import Part, place, chain, T, R, S
from kit.ink import ink, K
from kit import palette as C
from cast import rama as RH, rama_body as RB, ravana as VH, ravana_body as VB, matali as MH, matali_body as MB
from cast import common as CM
import fx

_P = {}


def part(name, fn, box, pivot=(0, 0)):
    if name not in _P:
        _P[name] = Part(name, fn, box, pivot)
    return _P[name]


def set_layers(mod, prefix):
    return [(n, part(f"{prefix}.{n}", fn, mod.BOX), d) for (n, fn, d) in mod.LAYERS]


def px(M, p):
    return (M @ np.array([p[0], p[1], 1.0]))[:2]


def scale_of(M):
    return math.sqrt(abs(np.linalg.det(M[:2, :2])))


def line(can, pts, w=3.0, col=None, op=1.0, seed=1):
    pts = np.asarray(pts, float)
    x0, y0 = pts.min(0) - 20
    x1, y1 = pts.max(0) + 20
    K.scale = 1.0
    fx.overlay(can, ink(pts, w=w, col=col or C.INK, op=op, seed=seed, taper=(0.02, 0.02), press=0.1, wob=0.3),
               (x0, y0, x1, y1))


# ------------------------------------------------------------------ Rama
RAMA_HEAD = 0.92


def rama(can, M, expr="calm", near="draw", far="bow_out", hnear="hook", hfar="grip", draw=1.0, arrow_on=True,
         legs=True, head_rot=0.0, near_rot=0.0, far_rot=0.0, brahma=False, breathe=0.0, render=True, bow_on=True):
    by = -5 * breathe
    torso = part(f"rama.torso.{legs}", lambda l=legs: RB.torso(legs=l), RB.TORSO_BOX if legs else RB.TORSO_BOX_NOLEGS)
    head = part(f"rama.head.{expr}", lambda e=expr: RH.head(e), RH.BOX)

    def arm_parts(pose, near_, hk, sh, rot):
        a = part(f"rama.arm.{pose}.{near_}", lambda p=pose, n=near_: RB.arm(p, n), RB.ARM_BOX)
        h = part(f"rama.hand.{hk}.{near_}", lambda k=hk, n=near_: RB.hand_part(k, lit=n), CM.HAND_BOX)
        Ma = chain(M, T(sh[0], sh[1] + by), R(rot))
        wx, wy, wa = RB.arm_wrist(pose)
        Mh = chain(Ma, T(wx, wy), R(wa), S(1.05))
        return a, h, Ma, Mh

    fa = arm_parts(far, False, hfar, RB.SH_FAR, far_rot)
    na = arm_parts(near, True, hnear, RB.SH_NEAR, near_rot)
    Mhead = chain(M, T(0, -4 + by), R(head_rot), S(RAMA_HEAD), T(-RH.NECK[0], -RH.NECK[1]))
    Mbow = chain(fa[3], T(0, 84), R(90))
    top, bot = RB.bow_tips(draw)
    anchor = px(na[3], (0, 104)) if near == "draw" else None
    mats = dict(head=Mhead, bow=Mbow, near_hand=na[3], far_hand=fa[3], anchor=anchor,
                bow_top=px(Mbow, top), bow_bot=px(Mbow, bot), grip=px(Mbow, (0, 0)))
    if not render:
        return mats
    place(can, fa[0], fa[2])
    place(can, torso, chain(M, T(0, by)))
    place(can, head, Mhead)
    if bow_on:
        bw = part(f"prop.bow.{draw:.2f}", lambda d=draw: RB.bow(d), RB.BOW_BOX)
        place(can, bw, Mbow)
        s = scale_of(M)
        if anchor is not None:
            line(can, [mats["bow_top"], anchor, mats["bow_bot"]], w=max(2.0, 3.2 * s), col=C.INK)
            if arrow_on:
                d = mats["grip"] - anchor
                ang = math.degrees(math.atan2(d[1], d[0]))
                ar = part(f"prop.arrow.{brahma}", lambda b=brahma: RB.arrow(brahma=b), RB.arrow_box())
                place(can, ar, chain(T(*anchor), R(ang), S(s * 0.98)))
        else:
            line(can, [mats["bow_top"], mats["bow_bot"]], w=max(2.0, 3.2 * s), col=C.INK)
    place(can, fa[1], fa[3])
    place(can, na[0], na[2])
    place(can, na[1], na[3])
    return mats


# ------------------------------------------------------------------ Ravana
RAVANA_HEAD = 1.0


def ravana(can, M, expr="sneer", back_exprs=None, far="sword_up", near="fist_hip", hfar="grip", hnear="fist", legs=True,
           main=True, main_off=None, grow=1.0, stump=False, head_rot=0.0, breathe=0.0, far_rot=0.0, near_rot=0.0,
           render=True, sword_on=True, back_on=True, back_rot=None):
    """main_off: extra matrix for the main head in neck space (for the head flying off). grow: 0..1+ scale of a
    head growing out of the stump. back_rot: per-head extra tilt list (for the bob)."""
    by = -6 * breathe
    torso = part(f"ravana.torso.{legs}", lambda l=legs: VB.torso(legs=l), VB.TORSO_BOX if legs else VB.TORSO_BOX_NOLEGS)

    def arm_parts(pose, near_, hk, sh, rot):
        a = part(f"ravana.arm.{pose}.{near_}", lambda p=pose, n=near_: VB.arm(p, n), VB.ARM_BOX)
        h = part(f"ravana.hand.{hk}.{near_}", lambda k=hk, n=near_: VB.hand_part(k, lit=n), (-160, -50, 160, 260))
        Ma = chain(M, T(sh[0], sh[1] + by), R(rot))
        wx, wy, wa = VB.arm_wrist(pose)
        Mh = chain(Ma, T(wx, wy), R(wa))
        return a, h, Ma, Mh

    fa = arm_parts(far, False, hfar, VB.SH_FAR, far_rot)
    na = arm_parts(near, True, hnear, VB.SH_NEAR, near_rot)
    Mneck = chain(M, T(0, -4 + by), R(head_rot), S(RAVANA_HEAD))
    Mhead = chain(Mneck, main_off if main_off is not None else np.eye(3), S(grow), T(-VH.NECK[0], -VH.NECK[1]))
    Msword = chain(fa[3], T(0, 84 * 1.32), R(VB.SWORD_ROT.get(far, 90)))
    mats = dict(head=Mhead, neck=Mneck, far_hand=fa[3], near_hand=na[3], heart=px(M, VB.HEART), sword=Msword)
    if not render:
        return mats
    back_exprs = back_exprs or ["sneer", "grin", "sneer", "roar", "grin", "sneer", "laugh", "sneer", "grin"]
    if back_on:
        for i, (nx, ny, tilt, sc) in enumerate(VB.BACK_HEADS):
            e = back_exprs[i % len(back_exprs)]
            bh = part(f"ravana.back.{e}", lambda e=e: VH.head(e, back=True), VH.BOX)
            extra = back_rot[i] if back_rot is not None else 0.0
            place(can, bh, chain(M, T(nx, ny + by), R(tilt + extra), S(sc), T(-VH.NECK[0], -VH.NECK[1])))
        place(can, part("ravana.cape", VB.cape, VB.CAPE_BOX), chain(M, T(0, by * 0.5)))
    place(can, fa[0], fa[2])
    if sword_on and hfar == "grip":
        sw = part("prop.sword", VB.sword, VB.SWORD_BOX)
        place(can, sw, Msword)
    place(can, fa[1], fa[3])
    place(can, torso, chain(M, T(0, by)))
    if stump or not main or grow < 0.999:
        st = part("ravana.stump", VH.stump, VH.BOX)
        place(can, st, chain(Mneck, T(-VH.NECK[0], -VH.NECK[1])))
    if main and grow > 0.02:
        hd = part(f"ravana.head.{expr}", lambda e=expr: VH.head(e), VH.BOX)
        place(can, hd, Mhead)
    place(can, na[0], na[2])
    place(can, na[1], na[3])
    return mats


def ravana_head_only(can, M, expr="sneer", back=False):
    hd = part(f"ravana.{'back' if back else 'head'}.{expr}", lambda e=expr, b=back: VH.head(e, back=b), VH.BOX)
    place(can, hd, chain(M, T(-VH.NECK[0], -VH.NECK[1])))


# ------------------------------------------------------------------ Matali
MATALI_HEAD = 0.78


def matali(can, M, expr="neutral", near="reins_near", far="reins", hnear="fist", hfar="fist", legs=True, head_rot=0.0,
           breathe=0.0, near_rot=0.0, far_rot=0.0, render=True):
    by = -4 * breathe
    torso = part(f"matali.torso.{legs}", lambda l=legs: MB.torso(legs=l), MB.TORSO_BOX)
    head = part(f"matali.head.{expr}", lambda e=expr: MH.head(e), MH.BOX)

    def arm_parts(pose, near_, hk, sh, rot):
        a = part(f"matali.arm.{pose}.{near_}", lambda p=pose, n=near_: MB.arm(p, n), MB.ARM_BOX)
        h = part(f"matali.hand.{hk}.{near_}", lambda k=hk, n=near_: MB.hand_part(k, lit=n), CM.HAND_BOX)
        Ma = chain(M, T(sh[0], sh[1] + by), R(rot))
        wx, wy, wa = MB.arm_wrist(pose)
        Mh = chain(Ma, T(wx, wy), R(wa))
        return a, h, Ma, Mh

    fa = arm_parts(far, False, hfar, MB.SH_FAR, far_rot)
    na = arm_parts(near, True, hnear, MB.SH_NEAR, near_rot)
    Mhead = chain(M, T(0, -4 + by), R(head_rot), S(MATALI_HEAD), T(-MH.NECK[0], -MH.NECK[1]))
    mats = dict(head=Mhead, near_hand=na[3], far_hand=fa[3])
    if not render:
        return mats
    place(can, fa[0], fa[2])
    place(can, fa[1], fa[3])
    place(can, torso, chain(M, T(0, by)))
    place(can, head, Mhead)
    place(can, na[0], na[2])
    place(can, na[1], na[3])
    return mats


def new_canvas(w=1080, h=1920, col=(0, 0, 0, 255)):
    return Image.new("RGBA", (w, h), col)
