"""The 10-second test scene: four shots, 300 frames at 30 fps.

S1 WIDE        Rama looses an arrow; Ravana's middle head pops off and sails away.
S2 CLOSE-UP    the stump bubbles, a new head springs out grinning; another arrow, another head, it grows again.
S3 REACTION    Matali gapes as severed heads stream past, then jabs his own chest: aim for the heart.
S4 INSERT      Brahma's arrow streaks into the heart medallion; all ten faces go into shock; the arrow flies home.

Each shot function takes (t, f) = (seconds since the shot started, global frame) and returns the composed
RGBA frame before the finish pass, plus post settings (whips, flash tint). Captions are burned on by render.py."""
import math

import numpy as np

from kit.rig import place, chain, T, R, S
from kit.ink import K, ink, fine, path_el, ellipse_pts, outline, blob, sparkle, INK
from kit import palette as C
import stage as ST
import camera as CA
import keyframes as KF
import fx
from cast import rama_body as RB, ravana as VH, ravana_body as VB
from sets import chariots as CH, lanka as LK
from camera import FPS, W, H, ease, ease_out, snap, lerp, pick

SHOTS = [("S1", 0, 72), ("S2", 72, 144), ("S3", 144, 216), ("S4", 216, 300)]

# captions: (start frame, text); 1-3 words each
CAPTIONS = [(0, "Rama beheads"), (36, "Ravana."), (72, "It grows back."), (108, "Again."), (144, "A hundred times."),
            (180, "Aim for"), (198, "the heart!"), (216, "Brahma's arrow"), (258, "through the heart.")]
CAPTION_Y = {"S1": 300, "S2": 1640, "S3": 1720, "S4": 1690}

SIDE_N = len(VB.SIDE_HEADS)


# ------------------------------------------------------------------ helpers
def svg_overlay(can, body, pad=0):
    fx.overlay(can, body, (0, 0, W, H))


def pop(can, c, k, r):
    """bloodless pop at a severed neck: radial ink strokes and a pale star. k: 0..1 life"""
    if not 0 <= k < 1:
        return
    K.scale = 1.0
    cx, cy = c
    out = []
    a = (1 - k) ** 1.2
    star = []
    for i in range(16):
        ang = i * math.pi / 8 + 0.3
        rr = r * (0.5 + 0.9 * ease_out(k * 2)) * (1.0 if i % 2 == 0 else 0.45)
        star.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
    out.append(path_el(np.array(star), C.LILAC_L, 0.9 * a))
    out.append(path_el(ellipse_pts(cx, cy, r * 0.3 * a, r * 0.3 * a, n=10), C.GLINT, a))
    for i in range(10):
        ang = i * math.pi / 5 + 0.15
        r0 = r * (0.7 + 1.1 * k)
        r1 = r0 + r * 0.5 * a
        out.append(ink([(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0), (cx + math.cos(ang) * r1, cy + math.sin(ang) * r1)],
                       w=max(2.0, r * 0.06 * a + 1), seed=40 + i, taper=(0.1, 0.6)))
    svg_overlay(can, "".join(out))


def arrow_at(can, tip, ang, s, brahma=False, trail=0.0):
    """arrow with its tip at `tip` (canvas px), pointing at `ang` degrees, scale s; optional speed trail (px)"""
    L = 520 * s
    d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
    nock = np.array(tip, float) - d * L
    if trail != 0:
        K.scale = 1.0
        nrm = np.array([-d[1], d[0]])
        body = []
        for k, (off, op, w) in enumerate(((0, 0.8, 6), (14, 0.5, 3), (-14, 0.5, 3), (28, 0.3, 2), (-28, 0.3, 2))):
            if trail > 0:   # flying forward: streak behind the nock
                p0 = nock + nrm * off * s - d * trail * (1 - abs(off) / 60)
                p1 = nock + nrm * off * s + d * L * 0.3
            else:           # flying backward: streak ahead of the tip
                p0 = np.array(tip, float) + nrm * off * s - d * trail * (1 - abs(off) / 60)
                p1 = np.array(tip, float) + nrm * off * s - d * L * 0.3
            body.append(ink([p0, p1], w=w * (1.6 if brahma else 1), col=C.GOLD_L if brahma else C.LILAC_L, op=op,
                            seed=70 + k, taper=(0.9, 0.05), press=0.1))
        svg_overlay(can, "".join(body))
    ar = ST.part(f"prop.arrow.{brahma}", lambda b=brahma: RB.arrow(brahma=b), RB.arrow_box())
    place(can, ar, chain(T(*nock), R(ang), S(s)))


def bubbles(can, Mneck, t, scale):
    """the stump bubbles before a head springs out: skin-coloured blisters swelling and popping on the cap"""
    K.scale = 1.0
    out = []
    for i, (x, ph, r) in enumerate(((-44, 0.0, 16), (-14, 0.37, 22), (18, 0.71, 18), (46, 0.18, 14), (0, 0.55, 12))):
        u = (t * 3.2 + ph) % 1.0
        rr = r * math.sin(u * math.pi) * scale
        if rr < 2:
            continue
        c = ST.px(Mneck, (x, -112 - rr / scale * 0.6))
        e = ellipse_pts(c[0], c[1], rr, rr * 0.9, n=12)
        out.append(blob(e, C.SKIN, seed=80 + i))
        out.append(outline(e, w=max(2.0, 3.2 * scale * 2), seed=90 + i, breaks=1))
        out.append(path_el(ellipse_pts(c[0] + rr * 0.3, c[1] - rr * 0.35, rr * 0.25, rr * 0.2, n=6), C.SKIN_L))
    svg_overlay(can, "".join(out))


def fly_off(tau, vx=520, vy=-1500, g=1900, spin=620):
    """main_off matrix (neck space) for a head knocked off at tau seconds ago; spins about its own centre"""
    cy = -VH.NECK[1]
    return chain(T(vx * tau, vy * tau + g * tau * tau), T(0, cy), R(spin * tau), T(0, -cy))


def side_bob(t, amp=4.0, rate=6.0):
    return [math.sin(t * rate + i * 1.3) * amp for i in range(SIDE_N)]


def shake(t, t0, amp, dur=0.35, rate=55.0):
    if t < t0 or t > t0 + dur:
        return 0.0, 0.0
    k = 1 - (t - t0) / dur
    return math.sin((t - t0) * rate) * amp * k, math.cos((t - t0) * rate * 1.3) * amp * 0.6 * k


# ------------------------------------------------------------------ S1  WIDE: the first beheading
S1_RELEASE = 0.72
S1_HIT = 1.12


def S1(t, f):
    can = ST.new_canvas()
    sx, sy = shake(t, S1_HIT, 14)
    cam = CA.Cam(540 + 50 * ease(t / 2.4) + sx, 960 - 20 * ease(t / 2.4) + sy, 1.0 + 0.07 * ease(t / 2.4),
                 ref=(540, 960, 1.0))
    CA.backdrop(can, cam, t, blur=3)
    M = cam.M(1.0)
    hit = t >= S1_HIT
    tau = t - S1_HIT
    side = ["shock"] * SIDE_N if hit else ["roar", "sneer", "grin", "roar", "sneer", "roar", "grin", "sneer", "roar"]
    rk = dict(far="sword_up", breathe=math.sin(t * 5), back_exprs=side, back_rot=side_bob(t, 5 if not hit else 9, 7),
              stump=hit, main_off=fly_off(tau) if hit else None)
    Mr = chain(M, T(770, 1090 + math.sin(t * 3.1) * 4), S(0.34))
    rm = KF.ravana_chariot(can, Mr, expr="shock" if hit else "roar", spin=t * 70, **rk)
    if hit:
        pop(can, ST.px(rm["neck"], (0, -10)), tau / 0.35, 70)
    # Rama: draw, hold, loose
    loosed = t >= S1_RELEASE
    draw = 0.55 + 0.45 * ease(t / 0.5) if not loosed else 0.0
    rkw = dict(far_rot=-22, near_rot=-12, head_rot=-6, breathe=math.sin(t * 4) * 0.5)
    if loosed:
        rkw.update(near_rot=-12 + 10 * (1 - snap(t, S1_RELEASE)))
    bob = math.sin(t * 9) * 3
    mats = KF.rama_chariot(can, chain(M, T(300, 1930 + bob), S(0.9)), t=t, expr="aim" if not loosed else "resolve",
                           near="draw" if not loosed else "release", hnear="hook" if not loosed else "splay", draw=draw,
                           arrow_on=not loosed, spin=t * 120, rama_kw=rkw,
                           matali_expr="neutral" if t < S1_HIT + 0.15 else "squint")
    if loosed and t < S1_HIT:
        p0 = mats["grip"] + np.array([60.0, -6.0])
        p1 = np.array(ST.px(rm["neck"], (0, -40)))
        u = (t - S1_RELEASE) / (S1_HIT - S1_RELEASE)
        tip = p0 + (p1 - p0) * u
        ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        arrow_at(can, tip, ang, lerp(0.86, 0.4, u), trail=160)
    if loosed and t < S1_RELEASE + 0.25:
        # the string still humming after the shot
        k = (t - S1_RELEASE) / 0.25
        mid = (mats["bow_top"] + mats["bow_bot"]) / 2 + np.array([math.sin(k * 40) * 14 * (1 - k), 0])
        ST.line(can, [mats["bow_top"], mid, mats["bow_bot"]], w=2.6, col=C.INK)
    CA.layer(can, LK, "lanka", "fg", cam)
    post = dict(whip_in=None, whip_out=("blur", (1, 0)) if t > 2.4 - 3 / FPS else None)
    return can, post


# ------------------------------------------------------------------ S2  CLOSE-UP: it grows back, again
S2_GROW1 = 0.42
S2_HIT2 = 1.22
S2_GROW2 = 1.62


def S2(t, f):
    can = ST.new_canvas()
    sx, sy = shake(t, S2_HIT2, 16)
    cam = CA.Cam(700 + sx * 0.3, 900, 2.2 + 0.12 * ease(t / 2.4), ref=(540, 960, 1.0))
    CA.backdrop(can, cam, t + 2.4, blur=7)
    s = 0.8 + 0.05 * ease(t / 2.4)
    base = np.array([560 + sx, 1060 + sy])
    Mcar = chain(T(base[0] + 20 * s, base[1] + KF.RAVANA_RISE * s), S(s))
    if t < S2_GROW1:
        grow, expr, main_off = 0.0, "grin", None
    elif t < S2_HIT2:
        grow, expr, main_off = max(0.0, snap(t, S2_GROW1, k=9, w=18)), "grin", None
    elif t < S2_GROW2:
        grow, expr, main_off = 1.0, "shock", fly_off(t - S2_HIT2, vx=-420, vy=-1700, spin=-700)
    else:
        grow, expr, main_off = max(0.0, snap(t, S2_GROW2, k=9, w=18)), "laugh", None
    jolt = S2_HIT2 <= t < S2_GROW2
    side = ["shock"] * SIDE_N if jolt else ["laugh", "grin", "laugh", "grin", "laugh", "grin", "laugh", "grin", "laugh"]
    rk = dict(far="sword_up", near="hip_near", breathe=math.sin(t * 5), back_exprs=side,
              back_rot=side_bob(t, 6, 9 if not jolt else 14), grow=grow, stump=True, main_off=main_off,
              head_rot=math.sin(t * 7) * 3 * grow)
    rm = KF.ravana_chariot(can, Mcar, expr=expr, spin=t * 40, **rk)
    if grow < 0.05 and t < S2_GROW1:
        bubbles(can, rm["neck"], t, s)
    if S2_GROW2 - 0.36 <= t < S2_GROW2:
        bubbles(can, rm["neck"], t * 1.6, s)
    # the second arrow streaks in from the left and takes the head
    if S2_HIT2 - 0.16 <= t < S2_HIT2:
        p1 = np.array(ST.px(rm["neck"], (0, -60)))
        u = (t - (S2_HIT2 - 0.16)) / 0.16
        tip = p1 + np.array([-900 * (1 - u), 90 * (1 - u)])
        arrow_at(can, tip, -6, 1.3, trail=260)
    if t >= S2_HIT2:
        pop(can, ST.px(rm["neck"], (0, -20)), (t - S2_HIT2) / 0.4, 150)
    for t0 in (S2_GROW1, S2_GROW2):
        if t0 <= t < t0 + 0.3:
            pop(can, ST.px(rm["neck"], (0, -40)), (t - t0) / 0.3, 110)
    post = dict(whip_in=("blur", (1, 0)) if t < 2 / FPS else None,
                whip_out=("zoom", None) if t > 2.4 - 3 / FPS else None)
    return can, post


# ------------------------------------------------------------------ S3  REACTION: Matali
S3_TURN = 1.12
HEAD_EXPRS = ["shock", "pain", "laugh", "roar", "grin", "pain", "shock", "sneer"]


def flying_heads(can, t, front):
    """a stream of severed heads tumbling past: back stream goes up-right behind Matali, front stream lower"""
    n = 8
    for i in range(n):
        if (i % 3 == 0) != front:
            continue
        u = (t * 0.75 + i / n) % 1.0
        if front:
            x, y = lerp(-340, 700, u), lerp(640, -360, u) - math.sin(u * math.pi) * 60
            sc = 0.5
        else:
            x, y = lerp(-200, 1300, u), lerp(1100, 160, u) - math.sin(u * math.pi) * 180 + (i % 2) * 140
            sc = 0.3 + 0.06 * (i % 3)
        rot = u * 540 + i * 47
        ST.ravana_head_only(can, chain(T(x, y), R(rot), S(sc), T(0, VH.NECK[1])), expr=HEAD_EXPRS[i % len(HEAD_EXPRS)])


def S3(t, f):
    can = ST.new_canvas()
    turned = t >= S3_TURN
    punch = snap(t, S3_TURN, k=12, w=20) if turned else 0.0
    cam = CA.Cam(860 - 30 * ease(t / 2.4), 760, 1.9 + 0.08 * ease(t / 2.4) + 0.12 * punch, roll=4 - 5 * punch,
                 ref=(540, 960, 1.0))
    CA.backdrop(can, cam, t + 4.8, blur=8)
    flying_heads(can, t, front=False)
    front = ST.part("chariot.rama.front", CH.rama_front, CH.RAMA_FRONT_BOX)
    jit = math.sin(t * 38) * 6 if not turned else 0.0
    place(can, front, chain(T(-208, 1720 + math.sin(t * 9) * 4), S(1.72)))
    if not turned:
        ST.matali(can, chain(T(600 + jit, 980), S(1.55)), expr="shock" if (t * 4) % 1 < 0.85 else "grimace",
                  near="throw_up_near", far="throw_up_far", hnear="splay", hfar="splay", head_rot=math.sin(t * 22) * 4,
                  near_rot=math.sin(t * 17) * 6, far_rot=math.cos(t * 15) * 6)
    else:
        lean = 8 * (1 - punch)
        ST.matali(can, chain(T(600, 980), R(-lean * 0.3), S(1.55)), expr="shout", near="point_chest", far="reins",
                  hnear="point", hfar="fist", head_rot=-6 + math.sin(t * 6) * 2, near_rot=math.sin(t * 14) * 4 * (1 - punch * 0.5))
    flying_heads(can, t, front=True)
    post = dict(whip_in=("zoom", None) if t < 2 / FPS else None,
                whip_out=("blur", (1, 0)) if t > 2.4 - 3 / FPS else None)
    return can, post


# ------------------------------------------------------------------ S4  INSERT: Brahma's arrow
S4_HIT = 0.36
S4_OUT = 1.4
S4_TOPPLE = 1.9
S4_LEN = 2.8


def S4(t, f):
    can = ST.new_canvas()
    sx, sy = shake(t, S4_HIT, 22, dur=0.5)
    pull = ease((t - S4_TOPPLE) / (S4_LEN - S4_TOPPLE)) if t > S4_TOPPLE else 0.0
    cam = CA.Cam(760 + sx * 0.2, 860, 2.0 + 0.1 * ease(t / 1.0) - 0.18 * pull, ref=(540, 960, 1.0))
    CA.backdrop(can, cam, t + 7.2, blur=6)
    s = 0.72 + 0.03 * ease(t / 1.0) - 0.07 * pull
    hit = t >= S4_HIT
    base = np.array([540 + sx, 1130 + sy + 40 * pull])
    Mcar = chain(T(base[0] + 20 * s, base[1] + KF.RAVANA_RISE * s), S(s))
    # Ravana rocks back on the hit, then topples sideways, pivoting at the waist
    rock = (-5 * math.exp(-6 * (t - S4_HIT)) * math.cos(14 * (t - S4_HIT)) if hit else 0.0) + 11 * ease(pull * 1.2)
    waist = 420
    if not hit:
        exprs, main_e, far, near, hf, hn = (["laugh", "grin", "sneer", "laugh", "grin", "sneer", "laugh", "grin", "laugh"],
                                            "laugh", "sword_up", "hip_near", "grip", "fist")
    else:
        e = "shock" if t < S4_OUT else "pain"
        exprs, main_e = [e] * SIDE_N, e
        far, near, hf, hn = "flail_far", "flail_near", "splay", "splay"
    rk = dict(far=far, near=near, hfar=hf, hnear=hn, back_exprs=exprs, breathe=math.sin(t * 5),
              back_rot=[b + (6 * pull if i >= 4 else -6 * pull) for i, b in enumerate(side_bob(t, 4 if not hit else 10, 12 if hit else 6))],
              head_rot=(math.sin(t * 30) * 4 if hit and t < S4_OUT else 0) + 10 * pull,
              far_rot=math.sin(t * 20) * 8 if hit else 0, near_rot=math.cos(t * 18) * 8 if hit else 0)
    car = ST.part("chariot.ravana", CH.ravana_car, CH.RAVANA_CAR_BOX)
    Mtorso = chain(Mcar, T(-20, -KF.RAVANA_RISE), T(0, waist), R(rock), T(0, -waist))
    rm = ST.ravana(can, Mtorso, expr=main_e, legs=False, render=False, **rk)
    heart = np.array(rm["heart"])
    if hit and t < S4_HIT + 0.7:
        # the sword tumbles away
        tau = t - S4_HIT
        pre = ST.ravana(can, Mtorso, far="sword_up", render=False)
        p = ST.px(pre["sword"], (0, 0))
        sw = ST.part("prop.sword", VB.sword, VB.SWORD_BOX)
        place(can, sw, chain(T(p[0] - 200 * tau, p[1] + 1400 * tau * tau), R(-157 - 400 * tau), S(s * 1.1)))
    ST.ravana(can, Mtorso, expr=main_e, legs=False, sword_on=not hit, **rk)
    place(can, car, Mcar)
    wh = ST.part(f"chariot.wheel.ravana.{(t * 40) % 45:.0f}", lambda sp=(t * 40) % 45: CH.wheel(sp, dark=True, name="ravana"),
                 CH.WHEEL_BOX)
    place(can, wh, chain(Mcar, T(*CH.RAVANA_WHEEL)))
    # Brahma's arrow: in, stuck, then back out the way it came
    ang = -4.0
    d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
    if t < S4_HIT:
        u = t / S4_HIT
        tip = heart - d * 1500 * (1 - u) ** 1.3
        arrow_at(can, tip, ang, s * 2.2, brahma=True, trail=420)
    elif t < S4_OUT:
        q = math.sin((t - S4_HIT) * 50) * 6 * math.exp(-5 * (t - S4_HIT))
        arrow_at(can, heart + d * 30 + np.array([0, q]), ang + q * 0.4, s * 2.2, brahma=True)
    elif t < S4_OUT + 0.5:
        u = (t - S4_OUT) / 0.5
        tip = heart + d * 30 - d * 1900 * u * u
        arrow_at(can, tip, ang, s * 2.2, brahma=True, trail=-380)
    if hit and t < S4_HIT + 0.5:
        fx.flash_burst(can, heart, (t - S4_HIT) / 0.5)
    if t >= S4_OUT:
        K.scale = 1.0
        k = min(1.0, (t - S4_OUT) / 0.6)
        body = "".join(sparkle(heart[0] + math.cos(i * 1.3 + t * 3) * 60 * k, heart[1] + math.sin(i * 1.7 + t * 2) * 50 * k,
                               r=14 * (1 - k) + 6, col=C.GOLD_L, seed=i) for i in range(6))
        svg_overlay(can, body)
    tint = 0.55 * max(0.0, 1 - (t - S4_HIT) / 0.18) if hit else 0.0
    post = dict(whip_in=("blur", (1, 0)) if t < 2 / FPS else None, whip_out=None, tint=tint)
    return can, post


FUNCS = {"S1": S1, "S2": S2, "S3": S3, "S4": S4}
