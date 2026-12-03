"""Shot engine: camera + parallax, cached cut-out parts, static set layers as images, finish, captions."""
import functools
import io
import math
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import kit
import sets as S
from finish import finish

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
LAY = os.path.join(OUT, "layers")
os.makedirs(LAY, exist_ok=True)
CAP_FONT = "/usr/share/fonts/truetype/quicksand/Quicksand-Bold.ttf"
YELLOW, CAP_EDGE = (255, 226, 26), (23, 11, 8)


# ---------------------------------------------------------------- caching of drawn parts
def cache_module(mod, names):
    """Wrap a module's drawing functions so each (args, line weight) is drawn once, then reused.
    Fixed seeds already make redraws identical; this just makes them free."""
    for n in names:
        fn = getattr(mod, n)
        if getattr(fn, "_cached", False):
            continue

        @functools.lru_cache(maxsize=2048)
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


class line_weight:
    """Context: draw parts with a line multiplier so on-screen strokes stay 3-5 px at any scale."""
    def __init__(self, scale):
        self.v = min(1.6, max(0.45, 1.0 / max(scale, 1e-3)))

    def __enter__(self):
        self.old = kit.LINE[0]
        kit.LINE[0] = self.v

    def __exit__(self, *a):
        kit.LINE[0] = self.old


# ---------------------------------------------------------------- static set layers
LAYERS = ["sky", "back", "mid", "fg"]


def build_layers(mode):
    fns = {"sky": S.sky_static, "back": S.back_static, "mid": S.mid_static, "fg": S.fg_static}
    for name in LAYERS:
        p = os.path.join(LAY, f"{mode}_{name}.png")
        if name == "back":
            fns[name](mode)          # registers flame sockets even when the png is cached
        if os.path.exists(p):
            continue
        body = fns[name](mode)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{S.SW}" height="{S.BOT - S.TOP}" '
               f'viewBox="0 {S.TOP} {S.SW} {S.BOT - S.TOP}">{body}</svg>')
        subprocess.run(["rsvg-convert", "-o", p], input=svg.encode(), check=True)


def layer_img(mode, name, op=1.0):
    o = f' opacity="{op:.3f}"' if op < 1 else ""
    return (f'<image href="layers/{mode}_{name}.png" x="0" y="{S.TOP}" width="{S.SW}" '
            f'height="{S.BOT - S.TOP}"{o}/>')


# ---------------------------------------------------------------- camera
def clamp_cam(x, y, z):
    hw, hh = W / 2 / z * 1.02, H / 2 / z * 1.02
    x = min(max(x, hw), S.SW - hw)
    y = min(max(y, S.TOP + hh), S.BOT - hh)
    return x, y


def cam_tf(cam, depth, ref):
    """cam = (x, y, zoom, rot). depth 1 = character plane; <1 farther (moves less); >1 nearer."""
    x, y, z, r = cam
    d = depth
    xd = ref[0] + (x - ref[0]) * d
    yd = ref[1] + (y - ref[1]) * d
    zd = z ** d if d <= 1 else z * (1 + (d - 1) * 0.15)
    xd, yd = clamp_cam(xd, yd, zd)
    return f"translate({W / 2},{H / 2}) rotate({r * d:.3f}) scale({zd:.5f}) translate({-xd:.2f},{-yd:.2f})"


DEPTH = {"sky": 0.25, "back": 0.55, "mid": 1.0, "chars": 1.0, "fg": 1.18}


def set_items(mode, t, op=1.0, with_fg=False):
    """Set layers in back-to-front order as (depth, svg)."""
    a = f' opacity="{op:.3f}"' if op < 1 else ""
    wrap = (lambda s: f"<g{a}>{s}</g>") if op < 1 else (lambda s: s)
    items = [("sky", wrap(layer_img(mode, "sky") + S.sky_anim(mode, t))),
             ("back", wrap(S.back_smoke(mode, t) + layer_img(mode, "back") + S.back_flames(mode, t))),
             ("mid", wrap(layer_img(mode, "mid") + S.mid_anim(mode, t)))]
    if with_fg:
        items.append(("fg", wrap(layer_img(mode, "fg"))))
    return items


def rasterise(items, cam, ref, transparent=False):
    body = "".join(f'<g transform="{cam_tf(cam, DEPTH[k], ref)}">{s}</g>' for k, s in items)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{body}</svg>'
    p = os.path.join(OUT, f"_frame{os.getpid()}.svg")
    with open(p, "w") as f:
        f.write(svg)
    png = subprocess.run(["rsvg-convert", p], capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGBA")


def compose(bg_items, fg_items, cam, ref, blur=0.0):
    """Background (set) and foreground (characters, fg props) passes; blur throws the set out of focus."""
    if blur <= 0:
        img = rasterise(bg_items + fg_items, cam, ref)
        return img.convert("RGB")
    bg = rasterise(bg_items, cam, ref).filter(ImageFilter.GaussianBlur(blur))
    fg = rasterise(fg_items, cam, ref, transparent=True)
    bg.alpha_composite(fg)
    return bg.convert("RGB")


# ---------------------------------------------------------------- motion helpers
def snap(dt, amp=0.22, freq=26.0, decay=7.0):
    """Pose change that lands in one frame, then overshoots and settles on a spring."""
    if dt < 0:
        return 0.0
    return 1.0 + amp * math.exp(-decay * dt) * math.sin(freq * dt)


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def keys(t, ks, mode="snap"):
    """ks: [(t0, value), ...] sorted. Snap (spring overshoot) or ease between values. Values: float or tuple."""
    v = ks[0][1]
    for i in range(1, len(ks)):
        t0, nv = ks[i]
        if t < t0:
            break
        pv = v
        if mode == "snap":
            k = snap(t - t0)
        else:
            t1 = ks[i + 1][0] if i + 1 < len(ks) else t0 + 0.4
            k = ease((t - t0) / max(1e-3, t1 - t0)) if mode == "ease" else 1.0
        if isinstance(nv, tuple):
            v = tuple(a + (b - a) * k for a, b in zip(pv, nv))
        else:
            v = pv + (nv - pv) * k
    return v


def pick(t, ks):
    """Discrete switch (expressions): last value whose time has passed."""
    v = ks[0][1]
    for t0, nv in ks:
        if t >= t0:
            v = nv
    return v


# ---------------------------------------------------------------- captions
CAPS = [("Lanka burns.", 0.0), ("Ten heads laugh.", 1.1), ("Rama draws", 2.2), ("one arrow.", 3.3),
        ("Ravana roars—", 4.4), ("it flies!", 5.5), ("Straight through.", 6.6), ("Ten heads fall.", 7.7),
        ("Dawn.", 8.8)]
CAP_LEN = 1.1


def caption(img, t, y=1560):
    cur = None
    for txt, t0 in CAPS:
        if t0 <= t < t0 + CAP_LEN:
            cur = (txt, t0)
    if not cur:
        return img
    txt, t0 = cur
    frame_in = int(round((t - t0) * FPS))
    dim = frame_in < 3
    font = ImageFont.truetype(CAP_FONT, 104)
    d = ImageDraw.Draw(img)
    bb = d.textbbox((0, 0), txt, font=font, stroke_width=10)
    x = (W - (bb[2] - bb[0])) / 2 - bb[0]
    fill = tuple(int(c * 0.55 + e * 0.45) for c, e in zip(YELLOW, CAP_EDGE)) if dim else YELLOW
    d.text((x, y), txt, font=font, fill=fill, stroke_width=10, stroke_fill=CAP_EDGE)
    d.text((x, y), txt, font=font, fill=fill, stroke_width=3, stroke_fill=fill)   # bolder, rounded body
    return img


def finish_frame(img, t, seed=3):
    return Image.fromarray(finish(np.asarray(img), t, seed=seed))
