"""Stage: puts cast rigs and props together on a canvas. Used by the design sheets and the shots."""
import math

import numpy as np
from PIL import Image

from kit.rig import Part, place, chain, T, R, S
from kit.ink import ink, K
from kit import palette as C
from cast import common as CM
from sets import chariot as CH
from cast import krishna as KH, krishna_body as KB, arjuna as AH, arjuna_body as AB, cosmic as CO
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


def new_canvas(w=1080, h=1920, col=(0, 0, 0, 255)):
    return Image.new("RGBA", (w, h), col)


def _arms(prefix, mod, M, by, specs):
    """specs: list of (pose, near, hand kind, shoulder, rot, flip). Returns [(arm part, hand part, Ma, Mh)]"""
    out = []
    for pose, near_, hk, sh, rot, flip in specs:
        a = part(f"{prefix}.arm.{pose}.{near_}", lambda p=pose, n=near_: mod.arm(p, n), mod.ARM_BOX)
        h = part(f"{prefix}.hand.{hk}.{near_}.{flip}", lambda k=hk, n=near_, f=flip: mod.hand_part(k, lit=n, flip=f),
                 (-170, -60, 170, 280))
        Ma = chain(M, T(sh[0], sh[1] + by), R(rot))
        wx, wy, wa = mod.arm_wrist(pose)
        Mh = chain(Ma, T(wx, wy), R(wa))
        out.append((a, h, Ma, Mh))
    return out


# ------------------------------------------------------------------ Krishna
KRISHNA_HEAD = 0.86


def krishna(can, M, expr="serene", near="abhaya", far="reins", hnear="open", hfar="fist", legs=True, head_rot=0.0,
            breathe=0.0, near_rot=0.0, far_rot=0.0, halo=False, garland=True, render=True):
    by = -5 * breathe
    torso = part(f"krishna.torso.{legs}.{garland}", lambda l=legs, g=garland: KB.torso(legs=l, garland_on=g),
                 KB.TORSO_BOX if legs else KB.TORSO_BOX_NOLEGS)
    head = part(f"krishna.head.{expr}", lambda e=expr: KH.head(e), KH.BOX)
    arms = _arms("krishna", KB, M, by, [(far, False, hfar, KB.SH_FAR, far_rot, True),
                                        (near, True, hnear, KB.SH_NEAR, near_rot, False)])
    Mhead = chain(M, T(0, -6 + by), R(head_rot), S(KRISHNA_HEAD), T(-KH.NECK[0], -KH.NECK[1]))
    mats = dict(head=Mhead, near_hand=arms[1][3], far_hand=arms[0][3])
    if not render:
        return mats
    if halo:
        hl = part("krishna.halo", KH.halo, (-300, -360, 300, 200))
        place(can, hl, Mhead)
    place(can, torso, chain(M, T(0, by)))
    place(can, head, Mhead)
    for a, h, Ma, Mh in arms:
        place(can, a, Ma)
        place(can, h, Mh)
    return mats


# ------------------------------------------------------------------ Arjuna
ARJUNA_HEAD = 0.86


def bow_part(string_on=True):
    return part(f"arjuna.bow.{string_on}", lambda s=string_on: AB.bow(s), AB.BOW_BOX)


def arjuna(can, M, expr="resolve", near="rest", far="bow_far", hnear="open", hfar="grip", bow="held", legs=False,
           head_rot=0.0, breathe=0.0, near_rot=0.0, far_rot=0.0, bow_M=None, render=True):
    """bow: 'held' (gripped in the far hand), 'falling' (placed by bow_M, default: tumbling below the far hand), None"""
    by = -5 * breathe
    torso = part(f"arjuna.torso.{legs}", lambda l=legs: AB.torso(legs=l), AB.TORSO_BOX_LEGS if legs else AB.TORSO_BOX)
    head = part(f"arjuna.head.{expr}", lambda e=expr: AH.head(e), AH.BOX)
    guard = part("arjuna.guard", AB.guard, (-120, -80, 120, 90))
    arms = _arms("arjuna", AB, M, by, [(far, False, hfar, AB.SH_FAR, far_rot, False),
                                       (near, True, hnear, AB.SH_NEAR, near_rot, True)])
    Mhead = chain(M, T(12, 22 + by), R(head_rot), S(ARJUNA_HEAD), T(-AH.NECK[0], -AH.NECK[1]))
    fa, fh, Mfa, Mfh = arms[0]
    if bow == "held":
        g = px(Mfh, (0, 84))
        Mbow = chain(T(*g), R(math.degrees(math.atan2(M[1, 0], M[0, 0]))), S(scale_of(M)), T(-14, 0))
    elif bow == "falling":
        Mbow = bow_M if bow_M is not None else chain(M, T(260, 420), R(38))
    mats = dict(head=Mhead, near_hand=arms[1][3], far_hand=Mfh, bow=Mbow if bow else None)
    if not render:
        return mats
    place(can, fa, Mfa)
    if bow == "held":
        place(can, bow_part(), Mbow)
    place(can, fh, Mfh)
    place(can, torso, chain(M, T(0, by)))
    place(can, head, Mhead)
    na, nh, Mna, Mnh = arms[1]
    place(can, na, Mna)
    place(can, nh, Mnh)
    place(can, guard, chain(M, T(AB.SH_NEAR[0] + 6, AB.SH_NEAR[1] - 6 + by), R(-24), S(0.92)))
    if bow == "falling":
        place(can, bow_part(False), Mbow)
    return mats


# ------------------------------------------------------------------ the cosmic form
COSMIC_HEAD = 1.1


def _item_mat(Mh, sgn):
    """grip point and direction for a held item: along the fist's rod, whichever end points up (or outward)"""
    g = px(Mh, (0, 84))
    d1 = px(Mh, (1, 84)) - g
    d1 /= np.linalg.norm(d1)
    d = d1 if (d1[1] < -0.25 or (abs(d1[1]) <= 0.25 and d1[0] * sgn > 0)) else -d1
    return chain(T(*g), R(math.degrees(math.atan2(d[1], d[0])) + 90), S(scale_of(Mh)))


def cosmic(can, M, expr="serene", t=0.0, aura_on=True, faces=True, fan=True, render=True, sway=1.0):
    """the cosmic form. t (seconds) drives a slow sway of the arms; returns mats"""
    mats = dict(head=chain(M, T(0, -6), S(COSMIC_HEAD), T(-KH.NECK[0], -KH.NECK[1])))
    if not render:
        return mats
    if aura_on:
        place(can, part("cosmic.aura", CO.aura, CO.AURA_BOX), M)
    if fan:
        for i, (sgn, a, turn, kind) in enumerate(CO.FAN):
            rot = sway * 3.0 * math.sin(t * 2.2 + i * 0.9) * sgn
            Ma = chain(M, T(sgn * CO.FAN_SHOULDER[0], CO.FAN_SHOULDER[1]), R(rot))
            place(can, part(f"cosmic.arm.{i}", lambda i=i: CO.fan_arm(i), CO.FAN_BOX), Ma)
            wx, wy, wa = CO.fan_wrist(i)
            Mh = chain(Ma, T(wx, wy), R(wa))
            hk = "open" if kind == "open" else CO.ALONG.get(kind, "grip")
            if kind in CO.ALONG:
                g = px(Mh, (0, 230 if kind != "chakra" else 120))
                d = px(Mh, (0, 300)) - px(Mh, (0, 200))
                Mi = chain(T(*g), R(math.degrees(math.atan2(d[1], d[0])) + 90), S(scale_of(Mh)))
                place(can, part(f"cosmic.item.{kind}", lambda k=kind: CO.item(k), CO.ITEM_BOX), Mi)
            elif kind != "open":
                place(can, part(f"cosmic.item.{kind}", lambda k=kind: CO.item(k), CO.ITEM_BOX), _item_mat(Mh, sgn))
            place(can, part(f"cosmic.hand.{hk}.{sgn < 0}", lambda k=hk, f=(sgn < 0): CO.hand_part(k, f),
                            (-170, -60, 170, 280)), Mh)
    if faces:
        for (x, y, s, e) in CO.FACES:
            hp = part(f"cosmic.face.{e}", lambda e=e: KH.head(e, feather=False, simple=True), KH.BOX)
            place(can, hp, chain(M, T(x, y), S(s * COSMIC_HEAD / 0.86 * 0.86), T(-KH.NECK[0], -KH.NECK[1])))
    place(can, part("cosmic.body", CO.body, CO.BODY_BOX), M)
    place(can, part(f"cosmic.head.{expr}", lambda e=expr: KH.head(e, feather=False), KH.BOX), mats["head"])
    place(can, part("cosmic.collar", CO.collar, CO.COLLAR_BOX), chain(M, T(0, 10), S(1.5)))
    # front arms over the body
    for pose, sgn, hk in (("varada", -1, "open"), ("abhaya", 1, "open")):
        Ma = chain(M, T(sgn * 240, 96), R(sway * 2.0 * math.sin(t * 1.7 + sgn)))
        place(can, part(f"cosmic.front.{pose}", lambda p=pose: CO.front_arm(p, True), CO.FAN_BOX), Ma)
        wx, wy, wa = CO.front_wrist(pose)
        place(can, part(f"cosmic.fhand.{pose}", lambda f=(sgn < 0): CO.hand_part("open", f), (-170, -60, 170, 280)),
              chain(Ma, T(wx, wy), R(wa)))
    return mats


# ------------------------------------------------------------------ Arjuna's chariot with its riders
HORSE_S = 1.5


def chariot(can, M, t=0.0, arjuna_kw=None, krishna_kw=None, riders=True, gallop=0.0):
    """the chariot, the four horses, the banner; Arjuna stands at the back, Krishna sits at the front.
    gallop: 0 = horses stamp in place, 1 = full gallop (faster legs)"""
    place(can, part("car.back", CH.back, CH.BACK_BOX), M)
    ph = round((t * 1.4) * 8) / 8 % 1.0
    place(can, part(f"car.banner.{ph:.3f}", lambda p=ph: CH.banner(p), CH.BANNER_BOX), chain(M, T(-310, -1240), S(1.3)))
    rate = 0.6 + 1.6 * gallop
    for k in range(4):
        hp = round(((t * rate + 0.21 * k) % 1.0) * 8) / 8 % 1.0
        sc = HORSE_S * (1.0 - (3 - k) * 0.035)
        place(can, part(f"horse.{k}.{hp:.3f}", lambda p=hp, k=k: CH.horse(p, near=(k == 3), seed=k), CH.HORSE_BOX),
              chain(M, T(1000 + k * 70, 30 - (3 - k) * 30), S(sc)))
    mats = {}
    if riders:
        mats["arjuna"] = arjuna(can, chain(M, T(-120, -580), S(0.92)), **(arjuna_kw or {}))
        mats["krishna"] = krishna(can, chain(M, T(170, -470), S(0.78)), **(krishna_kw or dict(
            near="reins", far="reins", hnear="fist", hfar="fist", legs=False)))
    place(can, part("car.front", CH.front, CH.FRONT_BOX), M)
    place(can, part(f"car.wheel", lambda: CH.wheel(0), CH.WHEEL_BOX), chain(M, T(-20, 40), R(t * 40 * gallop)))
    return mats
