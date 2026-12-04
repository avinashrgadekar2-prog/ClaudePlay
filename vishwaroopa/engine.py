"""Engine: camera with parallax, static layers as images, compose, finish and captions."""
import io
import math
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import kit
import world as Wd
from finish import finish

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
LAY = os.path.join(OUT, "layers")
os.makedirs(LAY, exist_ok=True)
CAP_FONT = "/usr/share/fonts/truetype/quicksand/Quicksand-Bold.ttf"
YELLOW, CAP_EDGE = (255, 226, 26), (23, 11, 8)

DEPTH = {"sky": 0.2, "back": 0.55, "mid": 1.0, "chars": 1.0, "fg": 1.2}
REF = (1500.0, 700.0)

# static layers: (name, fn, x0, y0, x1, y1)
STATIC = {"back": (Wd.back, -400, 0, 3800, 720), "field": (Wd.field, -400, Wd.GROUND - 20, 3600, 2900)}


class line_weight:
    def __init__(self, scale):
        self.v = min(1.6, max(0.45, 1.0 / max(scale, 1e-3)))

    def __enter__(self):
        self.old = kit.LINE[0]
        kit.LINE[0] = self.v

    def __exit__(self, *a):
        kit.LINE[0] = self.old


def lw_for(scale):
    return round(min(1.6, max(0.45, 1.0 / max(scale, 1e-3))), 1)


def build_layers():
    for mode in ("day", "cosmos"):
        for name, (fn, x0, y0, x1, y1) in STATIC.items():
            p = os.path.join(LAY, f"{mode}_{name}.png")
            if os.path.exists(p):
                continue
            body = fn(mode)
            svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{x1 - x0}" height="{y1 - y0}" '
                   f'viewBox="{x0} {y0} {x1 - x0} {y1 - y0}">{body}</svg>')
            subprocess.run(["rsvg-convert", "-o", p], input=svg.encode(), check=True)


def layer_img(mode, name, op=1.0):
    _, x0, y0, x1, y1 = STATIC[name]
    o = f' opacity="{op:.3f}"' if op < 1 else ""
    return f'<image href="layers/{mode}_{name}.png" x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}"{o}/>'


def cam_tf(cam, depth, ref=None):
    x, y, z, r = cam
    d = depth
    R = ref or REF
    xd = R[0] + (x - R[0]) * d
    yd = R[1] + (y - R[1]) * d
    zd = z ** d if d <= 1 else z * (1 + (d - 1) * 0.15)
    return f"translate({W / 2},{H / 2}) rotate({r * d:.3f}) scale({zd:.5f}) translate({-xd:.2f},{-yd:.2f})"


def rasterise(items, cam, ref=None):
    body = "".join(s if k == "screen" else f'<g transform="{cam_tf(cam, DEPTH[k], ref)}">{s}</g>' for k, s in items)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{body}</svg>'
    p = os.path.join(OUT, f"_frame{os.getpid()}.svg")
    with open(p, "w") as f:
        f.write(svg)
    png = subprocess.run(["rsvg-convert", p], capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGBA")


def compose(bg, fg, cam, blur=0.0, ref=None):
    if blur <= 0.3:
        return rasterise(bg + fg, cam, ref).convert("RGB")
    b = rasterise(bg, cam, ref).filter(ImageFilter.GaussianBlur(blur))
    f = rasterise(fg, cam, ref)
    b.alpha_composite(f)
    return b.convert("RGB")


# ---------------------------------------------------------------- motion helpers
def snap(dt, amp=0.22, freq=26.0, decay=7.0):
    if dt < 0:
        return 0.0
    return 1.0 + amp * math.exp(-decay * dt) * math.sin(freq * dt)


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def keys(t, ks, mode="snap"):
    v = ks[0][1]
    for i in range(1, len(ks)):
        t0, nv = ks[i]
        if t < t0:
            break
        pv = v
        if mode == "snap":
            k = snap(t - t0)
        else:
            t1 = ks[i + 1][0] if i + 1 < len(ks) else t0 + 0.5
            k = ease((t - t0) / max(1e-3, t1 - t0))
        if isinstance(nv, tuple):
            v = tuple(a + (b - a) * k for a, b in zip(pv, nv))
        else:
            v = pv + (nv - pv) * k
    return v


def glide(t, ks):
    """Eased move from key to key (each value held, then eased to the next over the gap)."""
    if t <= ks[0][0]:
        return ks[0][1]
    for i in range(len(ks) - 1):
        t0, a = ks[i]
        t1, b = ks[i + 1]
        if t0 <= t <= t1:
            u = ease((t - t0) / (t1 - t0))
            if isinstance(a, tuple):
                return tuple(x + (y - x) * u for x, y in zip(a, b))
            return a + (b - a) * u
    return ks[-1][1]


def pick(t, ks):
    v = ks[0][1]
    for t0, nv in ks:
        if t >= t0:
            v = nv
    return v


# ---------------------------------------------------------------- captions
def caption(img, t, caps, end):
    cur = None
    for i, (t0, txt) in enumerate(caps):
        t1 = caps[i + 1][0] if i + 1 < len(caps) else end
        if t0 <= t < t1:
            cur = (txt, t0)
    if not cur:
        return img
    txt, t0 = cur
    dim = int(round((t - t0) * FPS)) < 3
    size = 100
    font = ImageFont.truetype(CAP_FONT, size)
    d = ImageDraw.Draw(img)
    while d.textbbox((0, 0), txt, font=font, stroke_width=10)[2] > W - 90:
        size -= 4
        font = ImageFont.truetype(CAP_FONT, size)
    bb = d.textbbox((0, 0), txt, font=font, stroke_width=10)
    x = (W - (bb[2] - bb[0])) / 2 - bb[0]
    y = 1540
    fill = tuple(int(c * 0.55 + e * 0.45) for c, e in zip(YELLOW, CAP_EDGE)) if dim else YELLOW
    d.text((x, y), txt, font=font, fill=fill, stroke_width=10, stroke_fill=CAP_EDGE)
    d.text((x, y), txt, font=font, fill=fill, stroke_width=3, stroke_fill=fill)
    return img


def finish_frame(img, t):
    return Image.fromarray(finish(np.asarray(img), t, seed=5))
