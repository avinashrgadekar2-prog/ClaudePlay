"""VISHWAROOPA, one continuous 67-second take.

Direction (one camera, never cut): a crane down out of the sun onto two armies; ride alongside the chariot to
Krishna at the reins; rise on Arjuna, heroic and low; look across with him at grandsire and teacher; come back
to his trembling hands and follow the bow down in slow motion; hold the two of them as Krishna turns and speaks;
push into Arjuna's eyes as he is given divine sight; pull out as time stops; ride the pillar of light up the
universal form (worlds, arms, faces, suns) to the full reveal with the chariot tiny at its feet; push into the
mouths of Time as the armies stream in; crane all the way down to Arjuna on his knees; watch the form fold back
into a smiling charioteer; rise with Arjuna and the Gandiva; pull out wide as the chariot charges.
"""
import functools
import math

import kit
from kit import g, ink, fine, fill, shape, disc, ellipse_pts, poly
import cast as C
import figs as F
import props as P
import world as Wd
import cosmic as V
import engine as E
from engine import snap, ease, keys, glide, pick, lw_for
from palette import PALE, GOLD, CRIMSON, WHITE, DUST, mix

STORY_END = 67.0
# story time -> screen time: some passages are given more screen time (slow pans, slow motion, time stopping)
SEGS = [(0.0, 11.9, 11.9), (11.9, 20.7, 10.2), (20.7, 35.5, 14.0), (35.5, 40.0, 6.0), (40.0, 53.9, 13.4),
        (53.9, 56.9, 4.8), (56.9, 67.0, 9.5)]
T_END = sum(s[2] for s in SEGS)


def story(tr):
    """Screen time -> story time."""
    acc = 0.0
    for s0, s1, d in SEGS:
        if tr < acc + d:
            return s0 + (tr - acc) / d * (s1 - s0)
        acc += d
    return STORY_END


def screen(ts):
    """Story time -> screen time."""
    acc = 0.0
    for s0, s1, d in SEGS:
        if ts < s1:
            return acc + (ts - s0) / (s1 - s0) * d
        acc += d
    return T_END


# ---------------------------------------------------------------- caching drawn parts
def _cache(mod, names):
    for n in names:
        fn = getattr(mod, n)
        if getattr(fn, "_cached", False):
            continue

        @functools.lru_cache(maxsize=4096)
        def _c(args, kw, line, _fn=fn):
            old = kit.LINE[0]
            kit.LINE[0] = line
            try:
                return _fn(*args, **dict(kw))
            finally:
                kit.LINE[0] = old

        def wrap(*args, _c=_c, **kw):
            return _c(args, tuple(sorted(kw.items())), round(kit.LINE[0], 2))
        wrap._cached = True
        setattr(mod, n, wrap)


_cache(C, ["a_hair", "a_quiver", "a_body", "a_head", "a_upper", "a_fore", "gandiva", "k_hair", "k_head", "k_upper",
           "k_fore", "k_scarf", "k_body"])
_cache(P, ["chariot_front", "chariot_back", "horse", "elder", "soldier"])

q = F.q

# ---------------------------------------------------------------- staging
CS = 0.55
CY = 1000.0
A0 = (-70.0, P.FLOOR)
K0 = (200.0, -110.0)


def chariot_x(t):
    x = 760 + (1500 - 760) * ease((t - 4.9) / 3.7)
    if t > 65.0:
        x += 420 * ((t - 65.0) / 2.0) ** 2
    return x


def gallop(t):
    a = ease((t - 4.7) / 0.6) * (1 - ease((t - 7.9) / 0.8))
    b = ease((t - 64.9) / 0.5)
    return max(a, b)


def to_world(p, t):
    return chariot_x(t) + CS * p[0], CY + CS * p[1]


def wt(t):
    """World-life clock: stops while the universal form stands (time stops)."""
    return min(t, 36.8) + max(0.0, t - 59.6)


# ---------------------------------------------------------------- the universal form
FORM_BASE = (1600.0, 330.0)
FS = 1.8


def form_ctrl(t):
    body = ease((t - 38.6) / 1.6)
    fan = ease((t - 40.4) / 1.8)
    heads = min(1.0, max(0.0, (t - 41.5) / 2.0))
    halo = ease((t - 42.8) / 1.8)
    flames = ease((t - 43.2) / 1.0)
    collapse = ease((t - 59.4) / 1.4)
    return body, fan, heads, halo, flames, collapse


def mouth_world(i):
    mx, my = V.mouth_local(i)
    return FORM_BASE[0] + FS * mx, FORM_BASE[1] + FS * my


# ---------------------------------------------------------------- Arjuna
def arjuna_dy(t):
    d = 0.0
    d = keys(t, [(0, 0.0), (21.3, 330.0)], "ease") if t < 28.6 else d
    if 28.6 <= t < 36.4:
        d = 330 + (200 - 330) * ease((t - 28.6) / 0.6)
    if 36.4 <= t < 54.8:
        d = 200 + (40 - 200) * ease((t - 36.4) / 1.2)
    if 54.8 <= t < 61.8:
        d = 40 + (230 - 40) * ease((t - 54.8) / 0.7)
    if t >= 61.8:
        d = 230 * (1 - ease((t - 61.8) / 0.7))
    return d


def arjuna_state(t):
    """Returns kwargs for figs.arjuna plus extra: lean (deg), bow_in_hand."""
    blink = lambda tt, base: "blink" if (tt % 3.1) < 0.1 else base
    s = dict(af=(-8.0, -44.0), ab=(12.0, 8.0), hf="grip", hb="open", head_rot=0.0, wind=0.4 + 0.3 * math.sin(t * 2),
             breathe=math.sin(t * 2.1) * 2, bow=True, string_to=None, back_front=False, head_dy=0.0)
    lean = 0.0
    if t < 9.5:
        s["expr"] = blink(t, "neutral")
    elif t < 11.8:
        s["expr"] = blink(t, "resolve")
        s["head_rot"] = -3.0
    elif t < 14.2:
        s["expr"] = blink(t + 0.4, "look")
        s["head_rot"] = keys(t, [(11.8, -3.0), (12.0, 4.0)])
    elif t < 15.4:
        s["expr"] = "anguish"
        s["head_rot"] = 4.0
    elif t < 19.3:
        s["expr"] = pick(t, [(15.4, "weep"), (17.0, "anguish"), (17.5, "weep")])
        tr = 2.6 * math.sin(t * 38) * ease((t - 16.4) / 0.4)
        s["af"] = (-8 + tr, -44 - tr * 0.6)
        s["head_rot"] = 6.0
    elif t < 21.0:
        s["expr"] = pick(t, [(19.3, "weep"), (20.4, "anguish")])
        s["bow"] = False
        s["hf"] = "open"
        u = ease((t - 19.3) / 0.6)
        s["af"] = (-8 + 12 * u, -44 + 38 * u)
        s["head_rot"] = 6 + 6 * ease((t - 19.6) / 0.8)
    elif t < 28.6:
        s["bow"] = False
        s["expr"] = pick(t, [(21.0, "cry"), (22.3, "weep"), (26.6, "hope"), (26.7, "anguish"), (27.2, "hope"),
                             (27.9, "anguish")])
        cover = ease((t - 21.2) / 0.5) * (1 - ease((t - 26.4) / 0.4))
        a_cov = F.ik(C.SH_F, (22, -772), C.UA, C.FA, -1)
        s["af"] = (4 + (a_cov[0] - 4) * cover, 6 + (a_cov[1] - 6) * cover)
        s["hf"] = "open"
        s["ab"] = (6.0, 4.0)
        s["head_rot"] = 12 * (1 - ease((t - 26.4) / 0.4)) - 4 * ease((t - 26.4) / 0.4)
        s["head_dy"] = 10 * (1 - ease((t - 26.4) / 0.4))
        lean = 6 * (1 - ease((t - 26.4) / 0.4))
    elif t < 36.4:
        s["bow"] = False
        pf, pb = F.pray_arms()
        s["af"], s["ab"], s["hf"], s["hb"], s["back_front"] = pf, pb, "pray", "pray", True
        s["expr"] = pick(t, [(28.6, "hope"), (31.0, "blink"), (31.08, "hope"), (32.3, "hope"), (32.9, "blink"),
                             (33.4, "glow")])
        s["head_rot"] = -6.0
    elif t < 48.2:
        s["bow"] = False
        u = ease((t - 36.4) / 0.6)
        s["af"] = (-30 * u, -26 * u)
        s["ab"] = (34 * u, 22 * u)
        s["hf"] = s["hb"] = "open"
        s["expr"] = pick(t, [(36.4, "glow"), (37.6, "awe"), (41.0, "blink"), (41.08, "awe"), (44.0, "blink"),
                             (44.08, "awe")])
        s["head_rot"] = -10.0
        lean = -3.0
    elif t < 54.8:
        s["bow"] = False
        s["af"] = keys(t, [(48.2, (-30.0, -26.0)), (48.5, (-128.0, -72.0))])
        s["ab"] = keys(t, [(48.2, (34.0, 22.0)), (48.6, (60.0, 50.0))])
        s["hf"] = s["hb"] = "open"
        s["expr"] = "terror"
        s["head_rot"] = -8 + 2 * math.sin(t * 30)
        lean = -6.0
    elif t < 59.5:
        s["bow"] = False
        pf, pb = F.pray_arms()
        tr = 1.8 * math.sin(t * 34)
        s["af"], s["ab"] = (pf[0] + tr, pf[1]), (pb[0] - tr, pb[1])
        s["hf"], s["hb"], s["back_front"] = "pray", "pray", True
        s["expr"] = pick(t, [(54.8, "terror"), (57.2, "pray")])
        s["head_rot"] = 14 * ease((t - 57.2) / 0.5)
        lean = 9 * ease((t - 57.2) / 0.5)
    elif t < 62.4:
        s["bow"] = False
        pf, pb = F.pray_arms()
        u = ease((t - 61.6) / 0.5)
        s["af"] = (pf[0] + (-8 - pf[0]) * u, pf[1] + (-44 - pf[1]) * u)
        s["ab"] = (pb[0] + (12 - pb[0]) * u, pb[1] + (8 - pb[1]) * u)
        s["hf"], s["hb"], s["back_front"] = ("pray", "pray", True) if u < 0.5 else ("grip", "open", False)
        s["expr"] = pick(t, [(59.5, "hope"), (60.8, "blink"), (60.9, "hope"), (61.8, "resolve")])
        s["head_rot"] = 14 * (1 - ease((t - 59.5) / 0.5)) - 6 * ease((t - 59.6) / 0.6)
        lean = 9 * (1 - ease((t - 59.5) / 0.5))
    else:
        # the Gandiva sings: raise, draw, release
        s["expr"] = pick(t, [(62.4, "resolve"), (63.9, "fierce"), (64.5, "resolve"), (65.2, "fierce")])
        up = ease((t - 62.7) / 0.35)
        s["af"] = (-8 + (-88 + 8) * up, -44 + (-2 + 44) * up)
        s["head_rot"] = -4.0
        if 62.9 <= t < 64.0:
            _, wf0, _ = F.arjuna("resolve", af=(-88, -2), bow=False)
            gp = F.grip_point(wf0, (-88, -2))
            start = (gp[0] - 120, gp[1] - 6)
            u = ease((t - 63.0) / 0.55)
            cheek = (-70, -728)
            tgt = (start[0] + (cheek[0] - start[0]) * u, start[1] + (cheek[1] - start[1]) * u)
            s["ab"] = F.ik(C.SH_B, tgt, C.UA, C.FA, -1)
            s["hb"] = "fist"
            s["string_to"] = tgt if u > 0.05 else None
        elif t >= 64.0:
            k = min(1.25, snap(t - 64.0, amp=0.3))
            s["ab"] = F.ik(C.SH_B, (-70 - 60 * k, -740 - 10 * k), C.UA, C.FA, -1)
            s["hb"] = "open"
    return s, lean


# ---------------------------------------------------------------- Krishna
def krishna_state(t):
    """Returns (kwargs, facing (+1 right / -1 left, can pass through 0 while turning), opacity)."""
    blink = lambda tt, base: "blink" if (tt % 2.7) < 0.1 else base
    s = dict(af=(-74.0, -16.0), ab=(-56.0, -34.0), hf="rein", hb="rein", head_rot=0.0, wind=0.5 + 0.3 * math.sin(t * 2.4),
             breathe=math.sin(t * 1.9) * 2, glow=0.0)
    face, op = 1.0, 1.0
    if t < 23.1:
        s["expr"] = blink(t, "calm" if t < 7.2 else "knowing")
        if 8.0 < t < 9.4:
            s["head_rot"] = -5.0
    elif t < 64.6:
        # turn: a card flip through 0 (anticipation squash), then face Arjuna
        face = 1 - 2 * ease((t - 23.1) / 0.24)
        s["expr"] = pick(t, [(23.1, "calm"), (23.6, "smile"), (24.9, "knowing")])
        s["af"], s["ab"], s["hf"], s["hb"] = (-30.0, -40.0), (10.0, 10.0), "open", "open"
        if 25.5 <= t < 30.0:     # speaking: mouth changes every ~0.3 s, an open hand that teaches
            s["expr"] = ["speak", "calm", "speak", "smile", "speak", "knowing"][int((t - 25.5) / 0.3) % 6]
            s["af"] = keys(t, [(25.5, (-30.0, -40.0)), (25.6, (-50.0, -90.0)), (27.7, (-70.0, -100.0))])
            s["hf"] = "abhaya"
        elif 30.0 <= t < 32.3:
            s["expr"] = blink(t, "knowing")
        elif 32.3 <= t < 36.0:   # reach out and touch Arjuna's brow
            s["expr"] = pick(t, [(32.3, "speak"), (32.6, "smile"), (33.4, "divine")])
            brow_c = (A0[0] + 8, A0[1] - 800 + arjuna_dy(t))
            tgt = (-(brow_c[0] - K0[0]), brow_c[1] - K0[1])
            reach = ease((t - 32.3) / 0.5) * (1 - ease((t - 35.0) / 0.6))
            a_t = F.ik(C.SH_F, tgt, C.UA, C.FA, -1)
            s["af"] = (-30 + (a_t[0] + 30) * reach, -40 + (a_t[1] + 40) * reach)
            s["hf"] = "point"
            s["glow"] = ease((t - 33.4) / 1.2)
        elif 36.0 <= t < 59.5:
            s["expr"] = "divine"
            s["glow"] = 1.0
            s["af"], s["hf"] = (-20.0, 150.0), "abhaya"
            op = 1 - ease((t - 38.0) / 0.9)
        elif 59.5 <= t < 64.6:
            op = ease((t - 60.6) / 0.4)
            s["glow"] = 1 - ease((t - 61.2) / 1.0)
            s["expr"] = pick(t, [(59.5, "divine"), (61.4, "smile"), (62.4, "calm"), (63.0, "blink"), (63.1, "smile")])
            s["af"], s["hf"] = keys(t, [(59.5, (-20.0, 150.0)), (61.3, (-60.0, -20.0))]), "abhaya"
            if t >= 61.3:
                s["hf"] = "open"
    else:
        face = -1 + 2 * ease((t - 64.6) / 0.24)
        s["expr"] = "knowing"
    if t >= 65.0:
        s["head_rot"] = -3.0
    return s, face, op


# ---------------------------------------------------------------- the bow when it is not in a hand
BOW_REST = (-10.0, -430.0, 24.0)


def loose_bow(t, grip_c):
    """(x, y, rot) in chariot coords, or None while Arjuna holds it."""
    if t < 19.3 or t >= 62.4:
        return None
    if t < 20.6:   # slow motion: slides from the hand, tips, drops
        u = (t - 19.3) / 1.3
        u = u * u
        x = grip_c[0] + (BOW_REST[0] - grip_c[0]) * u
        y = grip_c[1] + (BOW_REST[1] - grip_c[1]) * u
        rot = BOW_REST[2] * ease(u * 1.2)
        return x, y, rot
    if t < 61.9:
        b = 3 * math.exp(-8 * (t - 20.6)) * math.sin(30 * (t - 20.6))
        return BOW_REST[0], BOW_REST[1], BOW_REST[2] + b
    u = ease((t - 61.9) / 0.5)
    return (BOW_REST[0] + (grip_c[0] - BOW_REST[0]) * u, BOW_REST[1] + (grip_c[1] - BOW_REST[1]) * u,
            BOW_REST[2] * (1 - u))


# ---------------------------------------------------------------- camera
CAM = [
    (0.0, (1700, -1700, 0.62, 0.0)),    # the sun over Kurukshetra
    (2.6, (1350, 250, 0.42, 0.0)),      # crane down: two armies
    (4.4, (1120, 560, 0.52, 0.0)),      # conches; settle toward the chariot
    (6.4, (1180, 720, 0.82, 0.0)),      # ride alongside as it rolls out
    (8.6, (1590, 590, 1.55, 0.0)),      # Krishna at the reins
    (9.6, (1585, 580, 1.68, 0.0)),
    (10.9, (1468, 520, 3.2, -2.0)),     # Arjuna, heroic and low
    (11.9, (1475, 505, 3.0, -2.0)),
    (12.7, (1580, 520, 1.75, -1.0)),     # ease back as he turns to look
    (13.9, (2130, 470, 1.6, 0.0)),      # across the field: grandsire
    (14.4, (2135, 440, 2.15, 0.0)),
    (15.4, (2480, 440, 2.0, 0.0)),      # teacher
    (16.5, (2260, 540, 1.3, 0.0)),     # his own blood
    (18.3, (1505, 590, 2.0, 0.0)),      # back to his hands
    (19.2, (1512, 625, 2.55, 0.0)),
    (20.7, (1495, 735, 2.0, 1.0)),      # follow the bow down
    (21.6, (1482, 670, 1.9, 0.0)),
    (22.8, (1478, 700, 1.8, 0.0)),
    (24.0, (1555, 650, 1.7, 0.0)),      # two-shot: Krishna turns
    (25.0, (1606, 545, 2.6, 0.0)),      # his smile
    (26.4, (1600, 548, 2.7, 0.0)),
    (27.4, (1540, 610, 1.9, 0.0)),      # Partha looks up
    (29.4, (1600, 548, 2.6, 0.0)),      # the soul never dies
    (30.6, (1470, 600, 2.7, 0.0)),      # Arjuna asks
    (32.0, (1474, 592, 2.8, 0.0)),
    (33.2, (1540, 560, 2.1, 0.0)),      # the touch
    (35.0, (1466, 552, 3.7, 0.0)),      # into his eyes
    (35.7, (1466, 550, 3.85, 0.0)),
    (37.2, (1545, 430, 1.45, 0.0)),      # pull out: time stops
    (39.4, (1600, -1290, 0.7, 0.0)),     # ride the pillar up
    (40.6, (1600, -1890, 0.76, 0.0)),   # worlds within him
    (42.0, (1600, -2440, 0.62, 0.0)),   # arms
    (43.4, (1600, -2990, 0.95, 0.0)),   # faces
    (45.0, (1600, -3150, 0.56, 0.0)),   # suns
    (47.6, (1600, -1480, 0.36, 0.0)),   # the Lord of all, the chariot at his feet
    (48.6, (1600, -1470, 0.37, 0.0)),
    (50.6, (2170, -2690, 0.85, 2.0)),    # the armies pour into his mouths
    (52.4, (1600, -3010, 1.15, 0.0)),   # I am Time
    (53.9, (1600, -3030, 1.25, 0.0)),
    (56.9, (1480, 330, 1.0, 1.0)),      # crane all the way down: Arjuna trembles beneath him
    (58.6, (1470, 585, 2.2, 0.0)),
    (60.0, (1540, 400, 1.3, 0.0)),      # the form folds back
    (61.2, (1560, 560, 1.9, 0.0)),      # Krishna, gentle again
    (62.6, (1485, 560, 2.2, 0.0)),      # Arjuna rises
    (64.0, (1505, 500, 2.45, -2.5)),    # Gandiva sings
    (65.3, (1600, 520, 1.7, -1.0)),
    (67.0, (1760, 300, 0.72, 0.0)),      # the charge, wide
]


def camera(t):
    x, y, z, r = glide(t, CAM)
    x += 6 * math.sin(t * 0.7)
    y += 4 * math.sin(t * 0.55 + 1)
    # conch blast shake, landing of the bow, the reveal
    for t0, amp in ((3.75, 10), (20.6, 5), (47.5, 8), (64.0, 6)):
        dt = t - t0
        if 0 <= dt < 0.8:
            sh = amp * math.exp(-6 * dt) * math.sin(60 * dt)
            x += sh / z
            y += sh * 0.6 / z
    return x, y, z, r


# ---------------------------------------------------------------- captions
CAPS = [
    (0.0, "Kurukshetra."), (1.3, "Two armies"), (2.5, "face to face."), (3.7, "Conches roar."),
    (4.9, "One chariot"), (6.0, "rides out."), (7.2, "Krishna"), (8.3, "at the reins."),
    (9.5, "Arjuna,"), (10.6, "the archer,"), (11.8, "looks across—"), (13.0, "his grandsire,"),
    (14.2, "his teacher,"), (15.4, "his own blood."), (16.5, "his kin."), (17.4, "His hands"), (18.3, "shake."),
    (19.2, "Gandiva"), (20.0, "slips."), (21.0, "“I will not"), (22.1, "fight.”"),
    (23.3, "Krishna"), (24.4, "smiles."), (25.5, "“Why grieve,"), (26.6, "Partha?"),
    (27.7, "The soul"), (28.8, "never dies.”"), (30.0, "“Show me"), (31.1, "your true form.”"),
    (32.3, "“Then see."), (33.4, "I give you"), (34.5, "divine sight.”"), (35.7, "Behold."),
    (36.8, "Time stops."), (37.9, "Light rises."), (39.0, "Worlds"), (40.1, "within him."),
    (41.2, "Endless arms."), (42.4, "Endless faces."), (43.6, "A thousand"), (44.7, "suns blaze."),
    (45.9, "The Lord"), (47.0, "of all."), (48.2, "All warriors"), (49.3, "rush into"),
    (50.4, "his mouths."), (51.6, "“I am Time,"), (52.7, "destroyer"), (53.8, "of worlds.”"),
    (55.0, "Arjuna"), (56.1, "trembles."), (57.2, "“Forgive me,"), (58.3, "my Lord!”"),
    (59.5, "“Be at peace."), (60.6, "Rise, Arjuna.”"), (61.8, "He rises."), (62.9, "Gandiva"),
    (64.0, "sings."), (65.2, "Dharma."),
]


# ---------------------------------------------------------------- effects
def dust_trail(t, key="dt"):
    """Puffs kicked up behind the wheel and hooves while galloping (world coords)."""
    o = []
    for i in range(26):
        t0 = 4.9 + i * 0.13 if i < 22 else 65.0 + (i - 22) * 0.15
        dt = t - t0
        if dt < 0 or dt > 1.6 or gallop(t0) < 0.2:
            continue
        x0, y0 = to_world((P.WHEEL_C[0] - 40, -20), t0)
        if i % 2:
            x0, y0 = to_world((720, -10), t0)
        rad = (30 + 110 * ease(dt / 1.2)) * (0.8 + 0.4 * ((i * 37) % 10) / 10)
        op = max(0.0, 0.75 - dt * 0.5)
        pts = ellipse_pts(x0 - 60 * dt, y0 - 40 * dt, rad, rad * 0.6, 14)
        o.append(fill(pts, DUST, f"{key}{i}", jit=3, op=round(op, 2)))
        o.append(fine(pts[8:14], w=2, key=f"{key}l{i}", op=round(op * 0.6, 2)))
    return "".join(o)


@functools.lru_cache(maxsize=8)
def _soldier_def(line):
    old = kit.LINE[0]
    kit.LINE[0] = line
    try:
        return f'<defs><g id="flysol">{P.soldier("fly", "k", spear=True)}</g></defs>'
    finally:
        kit.LINE[0] = old


def stream(t, line):
    """Warriors lifted from the Kaurava lines, tumbling up into the two burning mouths."""
    if not 48.0 <= t <= 55.5:
        return ""
    o = [_soldier_def(line)]
    r = kit.rng("stream")
    for i in range(90):
        ts = 48.0 + i * 0.06 + r.uniform(0, 0.1)
        u = (t - ts) / 1.7
        if u <= 0 or u >= 1:
            continue
        p0 = (r.uniform(1950, 3150), r.choice([410, 450, 495, 545]))
        m = mouth_world(i % 2)
        cx_, cy_ = (p0[0] + m[0]) / 2 + r.uniform(-300, 300), min(p0[1], m[1]) - r.uniform(300, 900)
        uu = u * u * (3 - 2 * u)
        x = (1 - uu) ** 2 * p0[0] + 2 * (1 - uu) * uu * cx_ + uu * uu * m[0]
        y = (1 - uu) ** 2 * p0[1] + 2 * (1 - uu) * uu * cy_ + uu * uu * m[1]
        sc = 1.3 * (1 - uu) + 0.25
        rot = (1 if i % 2 else -1) * 540 * uu
        o.append(f'<use href="#flysol" transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({sc:.3f})"/>')
    return "".join(o)


def flash_amt(t):
    a = 0.0
    for t0, amp, k in ((35.75, 0.35, 6), (38.0, 0.55, 3), (60.75, 0.6, 5), (64.0, 0.18, 10)):
        if t >= t0 - 0.2:
            rise = ease((t - (t0 - 0.2)) / 0.2)
            a = max(a, amp * rise * math.exp(-k * max(0.0, t - t0)))
    return a


# ---------------------------------------------------------------- the frame
def scene(t):
    cam = camera(t)
    z = cam[2]
    w = wt(t)
    frozen = 36.8 <= t < 59.6
    body_c, fan_c, heads_c, halo_c, flames_c, collapse = form_ctrl(t)
    cos = ease((t - 36.4) / 2.0) * (1 - ease((t - 59.8) / 1.4))

    # ---- set
    bg = [("sky", Wd.sky("day", w))]
    if cos > 0:
        bg.append(("sky", Wd.sky("cosmos", t, op=cos)))
    bg.append(("back", E.layer_img("day", "back") + (E.layer_img("cosmos", "back", cos) if cos > 0 else "")))
    mid = E.layer_img("day", "field") + (E.layer_img("cosmos", "field", cos) if cos > 0 else "")
    with E.line_weight(0.3 * z):
        mid += Wd.elders(w, still=frozen)
    with E.line_weight(z):
        mid += Wd.field_anim("day", w, still=frozen)
    for i, (x, y) in enumerate(((2300, 470), (2900, 480), (300, 540), (700, 560))):
        mid += Wd.sound_rings(x, y - 120, t - (3.7 + 0.12 * i), f"cn{i}", s=0.8)
    bg.append(("mid", mid))

    # ---- the universal form (behind the chariot), the stream of warriors, the pillar
    chars = []
    vis = body_c > 0 or fan_c > 0 or heads_c > 0 or halo_c > 0
    if vis and collapse < 1:
        line = lw_for(FS * z)
        f = V.form(t, body=body_c, fan=fan_c, heads=heads_c, halo=halo_c, flames=flames_c, line=line)
        kx, ky = to_world((K0[0], K0[1] - 500), t)
        k = 1 - collapse * 0.97
        grp = g(f, FORM_BASE[0], FORM_BASE[1], 0, FS)
        if collapse > 0:
            grp = (f'<g transform="translate({kx:.1f},{ky:.1f}) scale({k:.4f}) translate({-kx:.1f},{-ky:.1f})" '
                   f'opacity="{1 - ease((collapse - 0.6) / 0.4):.3f}">{grp}</g>')
        chars.append(grp)
        chars.append(stream(t, lw_for(0.8 * z)))

    # ---- chariot, riders, horses
    cx = chariot_x(t)
    gl = gallop(t)
    wheel_rot = -(cx - 760) / (P.WHEEL_R * CS) * 57.3
    lw = lw_for(CS * z)
    kit_old = kit.LINE[0]
    kit.LINE[0] = lw
    try:
        a_s, lean = arjuna_state(t)
        dy = arjuna_dy(t)
        fig_a, wf, wb = F.arjuna(**a_s)
        k_s, face, k_op = krishna_state(t)
        fig_k, kwf, kwb = F.krishna(**k_s)
        team = P.team(w, gallop=gl, wind=0.6, frozen=frozen)
        back = P.chariot_back(flag_t=q(w, 1 / 30), still=frozen)
        front = P.chariot_front(wheel_rot=q(wheel_rot, 2))
        grip_c = None
        if not a_s["bow"]:
            _, wf0, _ = F.arjuna(**dict(a_s, af=(-8, -44), bow=False))
            gp = F.grip_point(wf0, (-8, -44))
            grip_c = (A0[0] + gp[0], A0[1] + gp[1])
            lb = loose_bow(t, grip_c)
            loose = g(C.gandiva(), A0[0] + 0, 0, 0) if False else ""
            if lb:
                loose = g(C.gandiva(), lb[0], lb[1], lb[2])
        else:
            loose = ""
        ch = []
        ch.append(back)
        ch.append(g(fig_a, A0[0], A0[1] + dy, lean, 1))
        if k_op > 0.01:
            kf = g(fig_k, 0, 0, 0, 1, sx=face if abs(face) > 0.06 else 0.06 * (1 if face >= 0 else -1))
            kf = f'<g transform="translate({K0[0]},{K0[1]})"{f" opacity={chr(34)}{k_op:.3f}{chr(34)}" if k_op < 1 else ""}>{kf}</g>'
            ch.append(kf)
        ch.append(loose)
        ch.append(g(team, 640, 0))
        ch.append(front)
        # reins: from Krishna's fists while he drives; tied to the prow while he has turned
        bits = [(640 + 276 + 30 * i, -440 - 26 * i) for i in range(4)]
        if face > 0.5 and k_op > 0.5:
            hands = [(K0[0] + kwf[0], K0[1] + kwf[1]), (K0[0] + kwb[0], K0[1] + kwb[1])]
        else:
            hands = [(350, -580), (350, -580)]
        for i, b in enumerate(bits):
            h = hands[i % 2]
            sag = 30 if face > 0.5 else 70
            ch.append(fine([h, ((h[0] + b[0]) / 2, (h[1] + b[1]) / 2 + sag), b], w=2.2, key=f"rein{i}", op=0.9,
                           col=mix(GOLD, CRIMSON, 0.5)))
    finally:
        kit.LINE[0] = kit_old
    chariot = g("".join(ch), cx, CY, 0, CS)
    chars.append(chariot)
    chars.append(dust_trail(t))

    # ---- light: divine sight, the pillar, the touch
    if 33.4 <= t < 37.0:
        ex, ey = to_world((A0[0] - 4, A0[1] - 782 + dy), t)
        op = ease((t - 33.4) / 0.6) * (1 - ease((t - 36.0) / 0.8))
        chars.append(Wd.rays(ex, ey, 20, 260, 18, t * 20, 0.55 * op, key="ds"))
    kxw, kyw = to_world((K0[0], K0[1] - 600), t)
    if 37.6 <= t < 61.2:
        rise = ease((t - 37.9) / 1.4)
        top = kyw + (-5200 - kyw) * rise
        op = (ease((t - 37.6) / 0.4) * (1 - 0.7 * ease((t - 40.0) / 1.6)))
        if t >= 59.4:
            top = -5200 + (kyw + 5200) * ease((t - 59.4) / 1.4)
            op = 1.0 * (1 - ease((t - 60.9) / 0.3))
        chars.append(Wd.light_pillar(kxw, kyw + 120, top, 140 + 160 * rise, op))
    if 59.5 <= t < 61.4:
        chars.append(Wd.rays(kxw, kyw, 40, 900, 24, t * 15, 0.4 * (1 - ease((t - 60.9) / 0.5)), key="cr"))
    if 64.0 <= t < 65.4:
        gx, gy = to_world((A0[0] + 120, A0[1] - 640), t)
        chars.append(Wd.sound_rings(gx, gy, (t - 64.0) * 0.8, "tw", s=1.2))

    fg = [("chars", "".join(chars))]
    hang = 36.8 if frozen else None
    fg.append(("chars", Wd.motes(w if not frozen else t, frozen_at=hang)))
    fg.append(("fg", Wd.fg_dust(w, amount=1.0 - cos, still=frozen)))

    blur = 9 * ease((z - 1.5) / 1.4) if t < 37.0 or t > 55.6 else 0.0
    return bg, fg, cam, blur, flash_amt(t)
