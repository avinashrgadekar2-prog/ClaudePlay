"""Camera, motion helpers and the Kurukshetra backdrop with its background life."""
import math

import numpy as np

from kit.rig import place, chain, T, R, S
from kit import palette as C
import stage as ST
import fx
from sets import kurukshetra as KU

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



def backdrop(can, cam, t, blur=0.0, life=True, layers=("sky", "armies", "plain")):
    """Kurukshetra with parallax, plus background life: flags fluttering along the far ranks, drifting dust,
    birds crossing. blur > 0 renders it on its own canvas and defocuses it (close-ups)."""
    target = can if blur <= 0 else ST.new_canvas(can.width, can.height, (0, 0, 0, 0))
    for name in layers:
        layer(target, KU, "kuru", name, cam)
        if name == "armies" and life:
            Ma = cam.M(0.35)
            for i in range(9):
                x = -300 + i * 200
                ph = round((t * 1.6 + i * 0.31) * 8) / 8 % 1.0
                col = (C.RED, C.GOLD, C.TEAL)[i % 3]
                fl = ST.part(f"kuru.pennant.{ph:.3f}.{i % 3}", lambda p=ph, c=col: KU.pennant(p, 60, c), KU.PENNANT_BOX)
                ST.line(target, [pt(Ma, x, KU.HORIZON - 20), pt(Ma, x, KU.HORIZON - 110)], w=3 * cam.zoom(0.35),
                        col=C.VIOLET_D)
                place(target, fl, chain(Ma, T(x, KU.HORIZON - 110)), scale_hint=min(1.0, cam.zoom(0.35)))
    if life:
        Mp = cam.M(0.6)
        for i, (x, y) in enumerate(((100, 1320), (700, 1290), (400, 1420), (950, 1360))):
            p = pt(Mp, x, y)
            z = cam.zoom(0.6)
            fx.smoke(target, p, t + i * 1.3, seed=20 + i, n=4, rise=120 * z, size=24 * z, drift=80 * z, rate=0.2,
                     op=0.45, col=C.SKIN_L)
    if blur > 0:
        target = fx.defocus(target, blur)
        can.alpha_composite(target)
    return can
