"""The 10-second scene: four shots, 300 frames at 30 fps.

S1 CLOSE-UP   on the chariot Krishna lifts his hand; a white-gold light bursts behind him.
S2 WIDE       the cosmic form towers over Kurukshetra; the armies are tiny lines at his feet; the camera tilts up.
S3 REACTION   Arjuna's eyes go wide, his hair stands on end, the bow slips from his hand.
S4 INSERT     inside the jaws: Bhishma, Drona, Karna and soldiers are pulled in toward the starry throat; the jaws bite.

Each shot function takes (t, f) = (seconds since the shot started, global frame) and returns the composed
RGBA frame before the finish pass, plus post settings (whips, flash tint). Captions are burned on by render.py."""
import math

import numpy as np

from kit.rig import place, chain, T, R, S
from kit import palette as C
import stage as ST
import camera as CA
import keyframes as KF
import fx
from cast import cosmic as CO
from sets import chariot as CH, kurukshetra as KU
from camera import FPS, W, H, ease, ease_out, snap, lerp, pick

SHOTS = [("S1", 0, 72), ("S2", 72, 144), ("S3", 144, 216), ("S4", 216, 300)]

CAPTIONS = [(0, "Krishna showed"), (36, "his true form."), (72, "A thousand suns"), (108, "at once."),
            (144, "Arjuna saw"), (180, "both armies"), (216, "already dead,"), (258, "before the war.")]
CAPTION_Y = {"S1": 1660, "S2": 1340, "S3": 1660, "S4": 1560}


def shake(t, t0, amp, dur=0.35, rate=55.0):
    if t < t0 or t > t0 + dur:
        return 0.0, 0.0
    k = 1 - (t - t0) / dur
    return amp * k * math.sin((t - t0) * rate), amp * k * math.cos((t - t0) * rate * 1.3)


# ------------------------------------------------------------------ S1: Krishna lifts his hand
def S1(t, f):
    can = ST.new_canvas()
    z = lerp(1.6, 1.75, ease(t / 2.4))
    cam = CA.Cam(620 + 20 * t, 980, z, ref=(540, 960, 1.0))
    CA.backdrop(can, cam, t, blur=8)
    burst = ease_out((t - 0.75) / 1.2) if t > 0.75 else 0.0
    push = 1.0 + 0.05 * ease(t / 2.4)
    sx, sy = shake(t, 0.75, 10)
    Mk = chain(T(540 + sx, 1010 + sy), S(1.25 * push))
    head_px = ST.px(Mk, (0, -200))
    if burst > 0:
        # the light of the true form opens behind him
        place(can, ST.part("cosmic.aura", CO.aura, CO.AURA_BOX),
              chain(T(*head_px), R(t * 14), S(0.05 + 0.6 * burst), T(0, 300)))
    Mcar = chain(Mk, S(1 / 0.78), T(-170, 470))
    place(can, ST.part("car.back", CH.back, CH.BACK_BOX), Mcar)
    up = snap(t, 0.7, k=9, w=16)
    near = "abhaya" if up < 0.5 else "reveal"
    ST.krishna(can, Mk, expr="serene" if t < 0.75 else ("blink" if 1.6 < t < 1.7 else "smile"), near=near,
               far="reins", hnear="open", hfar="fist", legs=False, breathe=math.sin(t * 3.0),
               near_rot=(1 - min(1, up)) * 18 - 8 * min(1, up) + 3 * math.sin(t * 2), head_rot=2 * math.sin(t * 1.4))
    place(can, ST.part("car.front", CH.front, CH.FRONT_BOX), Mcar)
    if burst > 0:
        fx.flash_burst(can, head_px + np.array([220, -120]), min(0.99, (t - 0.75) / 1.0))
    tint = 0.55 * math.exp(-((t - 0.85) / 0.18) ** 2) if t > 0.6 else 0.0
    return can, dict(whip_out=("blur", (1, 0)), tint=tint)


# ------------------------------------------------------------------ S2: the cosmic form over the battlefield
def S2(t, f):
    can = ST.new_canvas()
    u = ease(t / 2.4)
    cam = CA.Cam(540, lerp(1180, 900, u), lerp(1.22, 1.0, u), ref=(540, 960, 1.0))
    CA.backdrop(can, cam, t, layers=("sky",))
    s = 0.45 * (1.0 + 0.03 * u)
    M = chain(cam.M(0.3), T(540, KU.HORIZON + 40 - KF.COSMIC_FEET * s), S(s))
    ST.cosmic(can, M, expr="serene" if t < 1.5 else "fierce", t=t, sway=1.6)
    CA.backdrop(can, cam, t, layers=("armies", "plain"))
    ST.chariot(can, chain(cam.M(1.0), T(150, 1870), S(0.27)), t=t,
               arjuna_kw=dict(expr="awe", near="rest", far="awe_far", hfar="splay", bow="held"))
    return can, dict(whip_in=("blur", (1, 0)), whip_out=("zoom", None))


# ------------------------------------------------------------------ S3: Arjuna's reaction
def S3(t, f):
    can = ST.new_canvas()
    k = snap(t, 0.4, k=10, w=18)
    cam = CA.Cam(700, 1000, 1.8 + 0.06 * t, ref=(540, 960, 1.0))
    CA.backdrop(can, cam, t, blur=8)
    pulse = 0.9 + 0.06 * math.sin(t * 9)
    place(can, ST.part("cosmic.aura", CO.aura, CO.AURA_BOX), chain(T(980, 260), R(-t * 10), S(pulse)))
    sx, sy = shake(t, 0.4, 14, dur=0.5)
    pi = 1.0 + 0.06 * min(1.0, k)
    Mcar = chain(T(540 + sx, 960 + sy), S(pi), T(-540, -960), T(640, 1800), S(1.3 / 0.92))
    place(can, ST.part("car.back", CH.back, CH.BACK_BOX), Mcar)
    if t < 0.4:
        kw = dict(expr="awe" if t > 0.15 else "resolve", near="rest", hnear="open", far="bow_far", hfar="grip",
                  bow="held")
    else:
        kw = dict(expr="shock" if t < 1.9 or t > 2.0 else "fear", near="drop", hnear="splay", far="awe_far",
                  hfar="splay", bow=None, near_rot=(1 - min(1, k)) * 20 + 3 * math.sin(t * 20) * (t < 1.0),
                  far_rot=(1 - min(1, k)) * -20)
    mats = ST.arjuna(can, chain(Mcar, T(-120, -580), S(0.92)), breathe=math.sin(t * 6), **kw)
    place(can, ST.part("car.front", CH.front, CH.FRONT_BOX), Mcar)
    if t >= 0.4:
        # the bow tumbles out of his hand and falls past the rail
        d = t - 0.4
        bx = 860 + 90 * d
        by = 1180 + 300 * d + 900 * d * d
        place(can, ST.bow_part(False), chain(T(bx, by), R(10 + 160 * d), S(1.15)))
    return can, dict(whip_in=("zoom", None), whip_out=("blur", (0, 1)))


# ------------------------------------------------------------------ S4: inside the jaws
WARRIORS = [  # kind, pose, start time, start (x, y), start scale, start rotation, spin
    ("bhishma", "flail", -0.4, (560, 420), 0.62, -10, 90),
    ("drona", "reach", -0.1, (120, 640), 0.5, -30, -120),
    ("karna", "flail", 0.3, (980, 760), 0.52, 30, 140),
    ("soldier", "reach", 0.7, (200, 1250), 0.42, 20, -160),
    ("soldier", "flail", 1.0, (900, 360), 0.4, -20, 150),
    ("soldier", "reach", 1.4, (940, 1260), 0.42, 10, -140),
    ("drona", "flail", 1.7, (140, 380), 0.38, -40, 120),
]
FALL = 2.0


def S4(t, f):
    can = ST.new_canvas()
    bite = ease((t - 2.2) / 0.5) if t > 2.2 else 0.0
    open_k = round((1.0 - 0.02 * math.sin(t * 5) - 0.5 * bite) * 20) / 20
    zoom = 1.0 + 0.04 * t
    Mz = chain(T(540, 960), S(zoom), T(-540, -960))
    place(can, ST.part(f"cosmic.jaws.{open_k:.2f}", lambda o=open_k: CO.jaws(o), CO.JAWS_BOX), Mz)
    # speed ticks rushing in toward the throat
    for i in range(28):
        a = i / 28 * 2 * math.pi + 0.1
        ph = (t * 1.6 + i * 0.37) % 1.0
        r0 = 760 * (1 - ph) + 300
        r1 = r0 - 160
        ST.line(can, [(540 + math.cos(a) * r0, 960 + math.sin(a) * r0 * 1.1),
                      (540 + math.cos(a) * r1, 960 + math.sin(a) * r1 * 1.1)], w=4, col=C.LILAC_L, op=0.55 * ph,
                seed=i)
    order = sorted(WARRIORS, key=lambda w: -min(1.0, max(0.0, (t - w[2]) / FALL)))
    for kind, pose, t0, (x0, y0), s0, r0, spin in order:
        u = (t - t0) / FALL
        if u <= 0 or u >= 1:
            continue
        e = u ** 1.6
        x = lerp(x0, 540, e) + 40 * math.sin(u * 6)
        y = lerp(y0, 960, e)
        s = 1.3 * s0 * (1 - e) ** 1.1 + 0.01
        place(can, KF.warrior_part(kind, pose), chain(T(x, y), R(r0 + spin * u), S(s)))
    return can, dict(whip_in=("blur", (0, 1)), tint=0.25 * bite * (1 - bite) * 4 if bite < 1 else 0.0)


FUNCS = {"S1": S1, "S2": S2, "S3": S3, "S4": S4}
