"""Camera, motion helpers and the Lanka backdrop with its background life."""
import math

import numpy as np

from kit.rig import place, chain, T, R, S
from kit import palette as C
import stage as ST
import fx
from sets import lanka as LK

FPS = 30
W, H = 1080, 1920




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



def backdrop(can, cam, t, blur=0.0, life=True, layers=("sky", "lanka", "plain", "debris")):
    """Lanka set with parallax, plus background life: circling vultures, fluttering tower flags, drifting dust.
    blur > 0 renders it on its own canvas and defocuses it (close-ups)."""
    target = can if blur <= 0 else ST.new_canvas(can.width, can.height, (0, 0, 0, 0))
    for name in layers:
        layer(target, LK, "lanka", name, cam)
        if name == "lanka" and life:
            Ml = cam.M(0.3)
            for i, (fx_, fy_) in enumerate(LK.TOWER_FLAGS):
                ph = round((t * 1.3 + i * 0.27) * 8) / 8 % 1.0
                fl = ST.part(f"lanka.flag.{ph:.3f}", lambda p=ph: LK.flag(p), LK.FLAG_BOX)
                place(target, fl, chain(Ml, T(fx_, fy_ - 20), S(0.8)), scale_hint=min(1.0, cam.zoom(0.3)))
        if name == "sky" and life:
            Ms = cam.M(0.2)
            for i, (ox, oy, r, sp) in enumerate(((620, 520, 120, 0.6), (300, 700, 90, -0.8), (900, 640, 70, 0.9))):
                a = t * sp + i * 2.1
                x, y = ox + math.cos(a) * r, oy + math.sin(a) * r * 0.35
                flap = math.sin(t * 7 + i * 1.7)
                fq = round(flap * 3) / 3
                v = ST.part(f"lanka.vulture.{i}.{fq:.2f}", lambda s=i, f=fq: LK.vulture(s, f), LK.VULTURE_BOX)
                sx = 1 if math.cos(a) * sp > 0 else -1
                place(target, v, chain(Ms, T(x, y), S(0.55 * sx, 0.55)), scale_hint=min(1.0, cam.zoom(0.2)))
    if life:
        Mp = cam.M(0.6)
        for i, (x, y) in enumerate(((180, 1280), (760, 1220), (420, 1500), (980, 1380))):
            p = pt(Mp, x, y)
            z = cam.zoom(0.6)
            fx.smoke(target, p, t + i * 1.3, seed=20 + i, n=4, rise=160 * z, size=26 * z, drift=60 * z, rate=0.22,
                     op=0.5, col=C.GOLD_L)
    if blur > 0:
        target = fx.defocus(target, blur)
        can.alpha_composite(target)
    return can
