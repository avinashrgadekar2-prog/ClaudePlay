"""The 10-second test scene: six shots, 300 frames at 30 fps.

Each shot function takes (t, f) = (seconds since the shot started, global frame) and
returns the composed RGBA frame before the finish pass, plus post settings (whips,
flash tint). Captions are burned on afterwards by render.py."""
import math

import numpy as np

from kit.rig import place, chain, T, R, S
import stage as ST
import fx
from sets import pressroom as PR, miami as MI, night as NI
from cast import midgley_body as MB

FPS = 30
W, H = 1080, 1920

# shot table: name, first frame, last frame (exclusive)
SHOTS = [("S1", 0, 66), ("S2", 66, 99), ("S3", 99, 132), ("S4", 132, 165), ("S5", 165, 231), ("S6", 231, 300)]

# captions: (start frame, text); 1.1 s per chunk, last chunk held to the end
CAPTIONS = [(0, "He pours poison"), (33, "on his hands,"), (66, "sniffs it"), (99, "for a minute."),
            (132, "Safe, he swears."), (165, "A year earlier,"), (198, "it poisoned him."), (231, "He sold it"),
            (264, "to the world.")]
CAPTION_Y = {"S1": 1600, "S2": 1640, "S3": 1720, "S4": 1680, "S5": 1640, "S6": 1640}


# ------------------------------------------------------------------ motion helpers
def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def snap(t, t0, k=16.0, w=22.0):
    """pose snap: jumps in one frame and overshoots on a spring. 0 before t0, ->1 after."""
    if t < t0:
        return 0.0
    d = t - t0
    return 1 - math.exp(-k * d) * math.cos(w * d)


def lerp(a, b, u):
    return a + (b - a) * u


def pick(t, sched):
    """sched: [(t0, value), ...] sorted; value active from t0."""
    v = sched[0][1]
    for t0, val in sched:
        if t >= t0:
            v = val
    return v


class Cam:
    """camera in world units: centre (cx, cy), zoom z (px per unit), roll in degrees.
    Layers with depth d get parallax relative to the shot's reference camera."""

    def __init__(self, cx, cy, z, roll=0.0, ref=None, box=None):
        self.cx, self.cy, self.z, self.roll = cx, cy, z, roll
        self.ref = ref or (cx, cy, z)
        if box is not None:
            self.clamp(box)

    def clamp(self, box):
        x0, y0, x1, y1 = box
        hw, hh = W / 2 / self.z, H / 2 / self.z
        self.cx = min(max(self.cx, x0 + hw), x1 - hw) if x1 - x0 > 2 * hw else (x0 + x1) / 2
        self.cy = min(max(self.cy, y0 + hh), y1 - hh) if y1 - y0 > 2 * hh else (y0 + y1) / 2

    def M(self, depth=1.0):
        rx, ry, rz = self.ref
        cx = rx + (self.cx - rx) * depth
        cy = ry + (self.cy - ry) * depth
        z = rz * (self.z / rz) ** depth
        return chain(T(W / 2, H / 2), R(self.roll), S(z), T(-cx, -cy))

    def zoom(self, depth=1.0):
        rz = self.ref[2]
        return rz * (self.z / rz) ** depth


def layer(can, mod, prefix, name, cam, depth=None, dy=0.0, dx=0.0):
    for n, p, d in ST.set_layers(mod, prefix):
        if n == name:
            dd = d if depth is None else depth
            place(can, p, chain(cam.M(dd), T(dx, dy)), scale_hint=min(1.0, cam.zoom(dd)))
            return


def pt(M, x, y):
    v = M @ np.array([x, y, 1.0])
    return v[0], v[1]


# ------------------------------------------------------------------ press room pieces
MID_AT = (700.0, 770.0, 0.95)          # Midgley's neck in the press room (world) and scale
BOTTLE_MOUTH = (0.0, -32.0)             # in bottle local coords


def press_back(can, cam, t, blur=0.0, clock_rate=6.0):
    """wall + clock + shaft (+ dust). clock_rate: degrees per frame for the second hand."""
    layer(can, PR, "press", "wall", cam)
    Mw = cam.M(0.55)
    hs = ST.part("press.clock.second", lambda: PR.clock_hand("second"), PR.CLOCK_BOX)
    hm = ST.part("press.clock.minute", lambda: PR.clock_hand("minute"), PR.CLOCK_BOX)
    place(can, hm, chain(Mw, T(*PR.CLOCK_C), R(118 + t * clock_rate * FPS / 60.0)))
    place(can, hs, chain(Mw, T(*PR.CLOCK_C), R(200 + t * clock_rate * FPS)))
    # chimney smoke through the window
    sx, sy = pt(Mw, 140, 330)
    fx.smoke(can, (sx, sy), t + 3, seed=11, n=5, rise=230 * cam.zoom(0.55), size=16 * cam.zoom(0.55),
             drift=30 * cam.zoom(0.55), rate=0.25, op=0.6)
    layer(can, PR, "press", "shaft", cam)
    if blur:
        can = fx.defocus(can, blur)
    fx.dust(can, cam.M(0.7), (330, 200, 1100, 1700), t, n=22, scale=cam.zoom(0.7))
    return can


def midgley_press(can, cam, t, **kw):
    x, y, s = MID_AT
    return ST.midgley(can, chain(cam.M(1.0), T(x, y), S(s)), legs=False, **kw)


def pour_rig(t):
    """S1 arm/hand settings: far (shade) hand grips the tipped bottle, near hand cupped below."""
    tilt = 6 * math.sin(t * 5.0)
    return dict(far="cup_far", near="pour_near", hfar=("cup", False, False), hnear=("grip", True, False),
                far_rot=2 * math.sin(t * 7), near_rot=tilt * 0.3, wrist_far=POUR["cup_wrist"],
                wrist_near=POUR["grip_wrist"] + tilt, near_first=False)


POUR = dict(cup_wrist=-30, grip_wrist=0, bottle_ang=200, bottle_dy=80)


def wrot(M):
    return math.degrees(math.atan2(M[1, 0], M[0, 0]))


def bottle_in_grip(angle):
    """matrix bottle-local -> hand-local for a fist around the neck."""
    return chain(T(0, 92), R(angle), T(0, 0))


# ------------------------------------------------------------------ S1  "He pours poison / on his hands,"
def S1(t, f):
    """MEDIUM CLOSE-UP. Midgley mid-pour over the brass basin, smug -> grin. Push-in."""
    u = t / 2.2
    cam = Cam(lerp(640, 630, u), lerp(920, 950, ease(u)), lerp(1.75, 1.98, ease(u)), roll=lerp(-1.2, 0.6, u))
    can = ST.new_canvas()
    can = press_back(can, cam, t + 0.0, blur=7.0)
    expr = pick(t, [(0, "smug"), (0.55, "blink"), (0.62, "smug"), (1.05, "joy"), (1.75, "smug"), (2.05, "joy")])
    rig = pour_rig(t)
    kw = dict(expr=expr, head_rot=-3 + 2 * math.sin(t * 2.2), breathe=0.5 + 0.5 * math.sin(t * 2.5), far_over=True, **rig)
    x, y, s_ = MID_AT
    Mw = chain(cam.M(1.0), T(x, y), S(s_))
    m0 = ST.midgley(None, Mw, legs=False, draw=False, **kw)
    bang = POUR["bottle_ang"] + 7 * math.sin(t * 5.0) - wrot(m0["near_hand"])
    Mbl = chain(T(0, POUR["bottle_dy"]), R(bang))
    prop = dict(draw=ST.bottle_prop(open_=True), M=Mbl, under=True)
    mats = ST.midgley(can, Mw, legs=False, near_prop=prop, **kw)
    # stream from the bottle mouth onto the cupped palm
    Mb = chain(mats["near_hand"], Mbl)
    p0 = pt(Mb, *BOTTLE_MOUTH)
    p1 = pt(mats["far_hand"], 0, 50)
    fx.stream(can, p0, p1, t, width=12 * cam.z / 1.8)
    fx.wet_glints(can, p1, t, r=34 * cam.z / 1.8)
    layer(can, PR, "press", "table", cam)
    post = dict(whip_in=None, whip_out=("blur", (1, 0)) if t > 2.2 - 3 / FPS else None)
    return can, post


# ------------------------------------------------------------------ S2  "sniffs it"
SNIFF = dict(bottle_ang=-30, arm_rot=10, wrist=0)
def S2(t, f):
    """EXTREME CLOSE-UP. Bottle under the nose, eyes shut, head tips back on a long sniff."""
    u = t / 1.1
    inhale = ease(u * 1.4)
    x, y, s = MID_AT
    head_rot = 2 + 9 * inhale
    can = ST.new_canvas()
    # aim the camera at the face
    tmp = Cam(560, 560, 2.6)
    mats0 = ST.midgley(None, chain(tmp.M(), T(x, y), S(s)), legs=False, draw=False, far="hang", near="nose_near",
                       head_rot=head_rot)
    fc = np.linalg.inv(tmp.M()) @ mats0["head"] @ np.array([-60, 20, 1])
    cam = Cam(fc[0] + 10, fc[1] + 40 - 10 * u, lerp(2.55, 2.75, ease(u)), roll=lerp(1.5, 3.5, u))
    can = press_back(can, cam, t + 2.2, blur=11.0)
    expr = pick(t, [(0, "sniff"), (0.62, "joy"), (0.92, "sniff")])
    kw = dict(legs=False, expr=expr, far="hang", near="nose_near", hfar=("limp", False, False), hnear=("grip", True, False),
              near_rot=SNIFF["arm_rot"] - 6 * inhale, wrist_near=SNIFF["wrist"], head_rot=head_rot, breathe=inhale)
    Mw = chain(cam.M(1.0), T(x, y), S(s))
    m0 = ST.midgley(None, Mw, draw=False, **kw)
    bang = SNIFF["bottle_ang"] + 3 * math.sin(t * 4) - wrot(m0["near_hand"])
    prop = dict(draw=ST.bottle_prop(open_=True), M=chain(T(0, 80), R(bang), T(0, -95)), under=True)
    ST.midgley(can, Mw, near_prop=prop, **kw)
    post = dict(whip_in=("blur", (1, 0)) if t < 2 / FPS else None,
                whip_out=("blur", (-1, 0)) if t > 1.1 - 3 / FPS else None)
    return can, post


# ------------------------------------------------------------------ S3  "for a minute."
def S3(t, f):
    """MEDIUM TWO-SHOT REACTION + PROP. Clock races a full minute; Gus's cigar drops in shock,
    Pip squints; Midgley keeps sniffing in the light behind them. Lateral drift."""
    u = t / 1.1
    cam = Cam(lerp(560, 640, ease(u)), lerp(760, 800, u), lerp(1.22, 1.3, u), roll=lerp(-1, 1, u))
    can = ST.new_canvas()
    can = press_back(can, cam, t + 3.3, blur=2.5, clock_rate=360 / 33.0 / 1.0)
    x, y, s = MID_AT
    ST.midgley(can, chain(cam.M(1.0), T(x, y), S(s)), legs=False, expr=pick(t, [(0, "sniff"), (0.7, "joy")]),
               far="nose", near="hang", hfar=("grip", False, False), hnear=("limp", True, False), far_rot=12,
               wrist_far=-150, head_rot=10, far_prop=dict(draw=ST.bottle_prop(open_=True), M=chain(T(0, 92), R(-10))))
    layer(can, PR, "press", "table", cam)
    Mf = cam.M(1.2)
    g = snap(t, 0.18)
    gexpr = pick(t, [(0, "neutral"), (0.18, "shock"), (0.75, "blink"), (0.82, "shock")])
    gm = ST.gus(can, chain(Mf, T(250, 1290 - 30 * g), R(-4 * g), S(1.05)), expr=gexpr, head_rot=-6 * g, breathe=0.5)
    pexpr = pick(t, [(0, "neutral"), (0.3, "squint"), (0.7, "shock")])
    ST.pip(can, chain(Mf, T(960, 1350), S(-1.0, 1.0)), expr=pexpr, arm_rot=-28 + 10 * snap(t, 0.7), head_rot=4 * snap(t, 0.7))
    if gexpr == "neutral" or t < 0.25:
        fx.smoke(can, gm["cigar"], t, seed=3, n=4, rise=180, size=14, drift=24, rate=0.6)
    else:
        # the cigar falls out of his mouth
        k = min(1.0, (t - 0.25) * 2.2)
        cx, cy = gm["cigar"]
        fx.overlay(can, _cigar_svg(cx - 40 * k, cy + 380 * k * k, 200 * k), (cx - 200, cy - 80, cx + 120, cy + 520))
    post = dict(whip_in=("blur", (-1, 0)) if t < 2 / FPS else None,
                whip_out=("blur", (1, 0)) if t > 1.1 - 3 / FPS else None)
    return can, post


def _cigar_svg(x, y, rot):
    from kit.ink import shape, path_el, ellipse_pts
    from kit import palette as C
    import numpy as np_
    c, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    pts = np_.array([(-40, -7), (40, -7), (40, 7), (-40, 7)], float)
    pts = pts @ np_.array([[c, s_], [-s_, c]]) + [x, y]
    tip = np_.array([40, 0]) @ np_.array([[c, s_], [-s_, c]]) + [x, y]
    return shape(pts, C.GOLD_D, w=3.0, seed=3, smooth=False) + path_el(ellipse_pts(tip[0], tip[1], 5, 5, n=6), C.RED)


# ------------------------------------------------------------------ S4  "Safe, he swears."
def S4(t, f):
    """WIDE. Palms snap open, chin up, smug. Pip's flash pops; Gus scribbles. Push-in, shake on the flash."""
    u = t / 1.1
    shake = 0.0
    fl = (t - 0.42) / 0.3
    if 0 < fl < 1:
        shake = (1 - fl) * 8 * math.sin(t * 90)
    cam = Cam(lerp(560, 575, u) + shake, lerp(1000, 980, u), lerp(0.98, 1.07, ease(u)), roll=lerp(0.8, -0.6, u))
    cam.clamp(PR.BOX)
    can = ST.new_canvas()
    can = press_back(can, cam, t + 4.4, blur=0.0)
    sp = snap(t, 0.04)
    expr = pick(t, [(0, "smug"), (0.45, "joy"), (0.8, "smug")])
    x, y, s = MID_AT
    ST.midgley(can, chain(cam.M(1.0), T(x, y), S(s)), legs=False, expr=expr, far="spread_far", near="spread_near",
               hfar=("open", False, True), hnear=("open", True, False), wrist_far=-70, wrist_near=60,
               far_rot=lerp(40, 0, sp), near_rot=lerp(-40, 0, sp), head_rot=lerp(0, -9, sp), head_dy=-6 * sp,
               breathe=0.5 + 0.5 * math.sin(t * 3))
    layer(can, PR, "press", "table", cam)
    layer(can, PR, "press", "crowd", cam, dy=40)
    Mf = cam.M(1.15)
    pexpr = pick(t, [(0, "neutral"), (0.38, "squint"), (0.85, "blink"), (0.92, "squint")])
    pm = ST.pip(can, chain(Mf, T(900, 1600), S(-0.95, 0.95)), expr=pexpr, arm_rot=-28 - 6 * snap(t, 0.4),
                breathe=0.5 + 0.5 * math.sin(t * 4))
    gexpr = pick(t, [(0, "grimace"), (0.5, "neutral"), (0.8, "blink"), (0.86, "neutral")])
    gm = ST.gus(can, chain(Mf, T(240, 1610), S(0.95)), expr=gexpr, pencil=t * 3, breathe=0.5 + 0.5 * math.sin(t * 3.4))
    if gexpr != "grimace":
        fx.smoke(can, gm["cigar"], t, seed=5, n=4, rise=180, size=13, drift=20, rate=0.6)
    fx.flash_burst(can, pm["flash"], (t - 0.42) / 0.45)
    fx.smoke(can, (pm["flash"][0], pm["flash"][1] - 20), max(0.0, t - 0.5), seed=9, n=4, rise=260, size=40, drift=50,
             rate=0.5, op=0.7 if t > 0.5 else 0.0)
    tint = max(0.0, 0.55 * (1 - abs(t - 0.45) / 0.12)) if 0.33 < t < 0.57 else 0.0
    post = dict(whip_in=("blur", (1, 0)) if t < 2 / FPS else None,
                whip_out=("blur", (1, 0)) if t > 1.1 - 3 / FPS else None, tint=tint)
    return can, post


# ------------------------------------------------------------------ S5  "A year earlier, / it poisoned him."
MIAMI_AT = (560.0, 1170.0, 0.82)


def S5(t, f):
    """WIDE -> CLOSE-UP. Miami 1923: Midgley slumped in a deckchair under a blanket, sweating, shivering.
    Slow push, then a punch-in on 'it poisoned him'."""
    x, y, s = MIAMI_AT
    pin = snap(t, 1.1, k=10, w=14)
    tmp = Cam(540, 1000, 1.0)
    mats0 = ST.midgley(None, chain(tmp.M(), T(x, y), R(-8), S(s)), legs=False, draw=False, far="limp", near="limp",
                       seated=True)
    face = np.linalg.inv(tmp.M()) @ mats0["head"] @ np.array([-50, 30, 1])
    cz = lerp(lerp(1.0, 1.1, ease(t / 1.1)), 2.3, pin)
    cx = lerp(540, face[0] + 20, pin)
    cy = lerp(lerp(1060, 1030, t / 1.1), face[1] + 120, pin)
    cam = Cam(cx, cy, cz, roll=lerp(-1.0, 1.5, t / 2.2), ref=(540, 1060, 1.0))
    cam.clamp(MI.BOX)
    can = ST.new_canvas()
    for n in ("sky", "sea"):
        layer(can, MI, "miami", n, cam)
    Ms = cam.M(0.45)
    rng = np.random.RandomState(4)
    from kit.ink import sparkle
    body = []
    for k in range(7):
        wx, wy = 700 + rng.uniform(-120, 160), 940 + k * 34
        tw = 0.5 + 0.5 * math.sin(t * 9 + k * 1.9)
        px_, py_ = pt(Ms, wx, wy)
        body.append(sparkle(px_, py_, r=(5 + 12 * tw) * cam.zoom(0.45)))
    fx.overlay(can, "".join(body), (0, 0, W, H))
    # sailboat drifting
    layer(can, MI, "miami", "palms", cam)
    Mp = cam.M(0.7)
    for i, (px_, py_) in enumerate(MI.PALM_TOPS):
        for k, a in enumerate((-160, -120, -60, -20, 30, 200)):
            fr = ST.part(f"miami.frond.{i}.{k}", lambda s_=i * 10 + k: MI.frond(seed=s_), MI.FROND_BOX)
            sway = 5 * math.sin(t * 2.2 + k * 0.7 + i)
            place(can, fr, chain(Mp, T(px_, py_), R(a + sway)), scale_hint=min(1, cam.zoom(0.7)))
    Mg = cam.M(0.5)
    for k, (gx, gy, sp_) in enumerate(((150, 520, 70), (-40, 600, 90), (260, 700, 60))):
        flap = math.sin(t * 9 + k * 2)
        fstate = round(flap * 2) / 2
        g = ST.part(f"miami.gull.{k}.{fstate}", lambda s_=k, ff=fstate: MI.gull(s_, ff), MI.GULL_BOX)
        place(can, g, chain(Mg, T(gx + t * sp_ * 3, gy - 20 * math.sin(t * 2 + k)), S(0.8)))
    layer(can, MI, "miami", "terrace", cam)
    layer(can, MI, "miami", "chair", cam)
    if pin > 0.05:
        can = fx.defocus(can, 8 * min(1, pin))
    shiver = 0.9 * math.sin(t * 47) + 0.6 * math.sin(t * 31)
    expr = pick(t, [(0, "sick"), (0.6, "blink"), (0.68, "sick"), (1.1, "fear"), (1.55, "sick"), (2.0, "blink")])
    droop = ease((t - 1.5) / 0.7) * 6
    ST.midgley(can, chain(cam.M(1.0), T(x, y), R(-8), S(s)), legs=False, seated=True, expr=expr, far="limp", near="limp",
               hfar=("limp", False, False), hnear=("limp", True, False), head_rot=10 + shiver + droop, far_rot=10,
               near_rot=-20 + shiver * 0.5, breathe=0.5 + 0.5 * math.sin(t * 2.0), head_dy=droop)
    post = dict(whip_in=("blur", (1, 0)) if t < 2 / FPS else None,
                whip_out=("zoom", None) if t > 2.2 - 3 / FPS else None)
    return can, post


# ------------------------------------------------------------------ S6  "He sold it / to the world."
NIGHT_AT = (380.0, 980.0, 0.82)


def S6(t, f):
    """MEDIUM -> EXTREME WIDE. Smug at the glowing pump; pull back to reveal the curve of the Earth
    and a line of cars driving round it."""
    x, y, s = NIGHT_AT
    u = ease((t - 0.1) / 1.6)
    cz = lerp(1.65, 0.86, u)
    cam = Cam(lerp(520, 540, u), lerp(1060, 1000, u), cz, roll=lerp(-2, 0, u), ref=(540, 1000, 0.86))
    cam.clamp(NI.BOX)
    can = ST.new_canvas()
    layer(can, NI, "night", "sky", cam)
    layer(can, NI, "night", "stars", cam)
    Mst = cam.M(0.2)
    rng = np.random.RandomState(8)
    from kit.ink import sparkle
    body = []
    for k in range(10):
        sx, sy = rng.uniform(-200, 1300), rng.uniform(-200, 900)
        tw = 0.5 + 0.5 * math.sin(t * 6 + k * 1.3)
        px_, py_ = pt(Mst, sx, sy)
        body.append(sparkle(px_, py_, r=(4 + 10 * tw) * cam.zoom(0.2)))
    fx.overlay(can, "".join(body), (0, 0, W, H))
    layer(can, NI, "night", "earth", cam)
    Me = cam.M(0.5)
    for i in range(14):
        a = math.radians(192 + ((i * 11.5 + t * 9) % 156))
        r = NI.EARTH_R + 2
        ex, ey = NI.EARTH_C[0] + math.cos(a) * r, NI.EARTH_C[1] + math.sin(a) * r
        car = ST.part(f"night.car.{i % 5}", lambda k=i: NI.car_svg(k), (-60, -70, 60, 5))
        place(can, car, chain(Me, T(ex, ey), R(math.degrees(a) + 90), S(0.6)))
    layer(can, NI, "night", "ground", cam)
    pump = ST.part("night.pump", NI.pump, NI.PUMP_BOX)
    place(can, pump, chain(cam.M(1.0), T(*NI.PUMP_AT), S(0.95)))
    gx, gy = pt(cam.M(1.0), NI.PUMP_AT[0], NI.PUMP_AT[1] - 0.95 * 1070)
    from kit.ink import path_el, ellipse_pts
    from kit import palette as C
    glow = 0.5 + 0.5 * math.sin(t * 5)
    fx.overlay(can, path_el(ellipse_pts(gx, gy, 150 * cz, 150 * cz, n=24), C.GOLD_L, 0.08 + 0.08 * glow),
               (gx - 170 * cz, gy - 170 * cz, gx + 170 * cz, gy + 170 * cz))
    expr = pick(t, [(0, "smug"), (0.5, "blink"), (0.58, "smug"), (1.1, "joy"), (1.7, "smug"), (2.1, "joy")])
    k = snap(t, 1.1)
    ST.midgley(can, chain(cam.M(1.0), T(x, y), S(s)), legs=True, expr=expr, far="hang", near="spread_near",
               hfar=("limp", False, False), hnear=("open", True, False), near_rot=lerp(-12, -26, k),
               wrist_near=lerp(-40, -70, k), head_rot=lerp(-2, -10, k), head_dy=-4 * k, breathe=0.5 + 0.5 * math.sin(t * 2.6))
    post = dict(whip_in=("zoom", None) if t < 2 / FPS else None, whip_out=None)
    return can, post


FUNCS = {"S1": S1, "S2": S2, "S3": S3, "S4": S4, "S5": S5, "S6": S6}
