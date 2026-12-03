"""Per-frame effects drawn in canvas pixels: poison stream, smoke, dust motes, flash,
whips, captions."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

from kit.ink import K, INK, FINE, blob, ink, outline, path_el, ellipse_pts, sparkle, fine, RNG, Noise1
from kit.raster import svg_doc, rasterize
from kit import palette as C


def overlay(can, body, bbox):
    """rasterise an SVG body given in canvas px within bbox and composite it."""
    x0, y0, x1, y1 = [int(v) for v in bbox]
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(can.width, x1), min(can.height, y1)
    if x1 <= x0 or y1 <= y0 or not body:
        return
    K.scale = 1.0
    K.ids = 0
    im = rasterize(svg_doc(body, x0, y0, x1, y1, 1.0))
    can.alpha_composite(im, (x0, y0))


def stream(can, p0, p1, t, width=13, seed=1):
    """poison pouring from p0 (bottle mouth) to p1 (palm), wobbling, with splash droplets."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    L = np.linalg.norm(d)
    if L < 4:
        return
    n = np.array([-d[1], d[0]]) / L
    nz = Noise1(seed)
    pts = []
    for u in np.linspace(0, 1, 9):
        wob = nz(u * 3 + t * 9) * 5 * math.sin(math.pi * u)
        pts.append(p0 + d * u + n * wob)
    body = [ink(pts, w=width, col=C.LILAC_L, op=0.9, seed=seed, taper=(0.05, 0.05), press=0.2, wob=0.4)]
    body.append(ink([q + n * width * 0.25 for q in pts], w=max(3, width * 0.22), col=C.LILAC_D, op=0.8, seed=seed + 1,
                    taper=(0.1, 0.4)))
    body.append(ink([q - n * width * 0.15 for q in pts], w=max(2, width * 0.12), col=C.GLINT, op=0.9, seed=seed + 3,
                    taper=(0.3, 0.5)))
    body.append(ink([q - n * width * 0.55 for q in pts], w=2.0, col=FINE, op=0.6, seed=seed + 2, taper=(0.2, 0.3)))
    rng = RNG(int(t * 30) + seed)
    for k in range(7):
        a = math.radians(rng.uniform(-170, -10))
        r = rng.uniform(14, 46)
        q = p1 + np.array([math.cos(a), math.sin(a)]) * r
        rr = rng.uniform(3, 6.5) * max(1.0, width / 13)
        drop = np.array([q + [0, -rr * 1.3], q + [rr, 0], q + [0, rr], q + [-rr, 0]])
        body.append(blob(drop, C.LILAC_L, jit=0.2, seed=k))
        body.append(outline(drop, w=1.6, seed=k + 9, breaks=1))
    body.append(sparkle(*(p0 + d * 0.3 + n * 3), r=10, rot=t * 200))
    x0, y0 = np.minimum(p0, p1) - 70
    x1, y1 = np.maximum(p0, p1) + 70
    overlay(can, "".join(body), (x0, y0, x1, y1))


def wet_glints(can, centre, t, r=40, n=4):
    rng = RNG(5)
    body = []
    for k in range(n):
        a = rng.uniform(0, 6.28)
        q = (centre[0] + math.cos(a) * r * rng.uniform(0.3, 1), centre[1] + math.sin(a) * r * rng.uniform(0.3, 1))
        tw = 0.5 + 0.5 * math.sin(t * 14 + k * 2.1)
        body.append(sparkle(q[0], q[1], r=5 + 9 * tw, rot=k * 20))
    overlay(can, "".join(body), (centre[0] - r - 30, centre[1] - r - 30, centre[0] + r + 30, centre[1] + r + 30))


def smoke(can, origin, t, seed=0, n=5, rise=260, size=22, drift=40, rate=0.35, op=0.55, col=None):
    col = col or C.LILAC_L
    body = []
    ox, oy = origin
    for i in range(n):
        age = (t * rate + i / n) % 1.0
        sw = math.sin(age * 5 + i + seed) * drift * age
        x = ox + sw + age * drift * 0.6
        y = oy - age * rise
        r = size * (0.4 + 1.6 * age)
        pts = ellipse_pts(x, y, r, r * 0.8, n=9, rot=age * 2 + i)
        a = op * (1 - age) ** 1.2 * min(1, age * 6)
        if a < 0.03:
            continue
        body.append(blob(pts, col, op=a, jit=2.5, seed=seed * 10 + i))
        body.append(outline(pts, w=1.8, col=FINE, seed=seed * 10 + i + 5, breaks=2) if a > 0.25 else "")
    overlay(can, "".join(body), (ox - drift * 2 - size * 3, oy - rise - size * 3, ox + drift * 2 + size * 3, oy + size * 3))


def dust(can, M, region, t, n=26, seed=3, scale=1.0):
    """gold motes drifting in a light shaft; region in world units, M world->canvas"""
    x0, y0, x1, y1 = region
    rng = RNG(seed)
    body = []
    for i in range(n):
        bx, by = rng.uniform(x0, x1), rng.uniform(y0, y1)
        ph = rng.uniform(0, 6.28)
        x = bx + math.sin(t * 0.7 + ph) * 30 + t * 12
        y = by + math.cos(t * 0.5 + ph) * 24 - t * 8
        p = M @ np.array([x, y, 1])
        r = rng.uniform(1.5, 3.5) * scale
        tw = 0.5 + 0.5 * math.sin(t * 3 + ph)
        body.append(path_el(ellipse_pts(p[0], p[1], r, r, n=6), C.GOLD_L, 0.35 + 0.5 * tw))
        if i % 7 == 0:
            body.append(sparkle(p[0], p[1], r=4 + 6 * tw, col=C.GOLD_L))
    overlay(can, "".join(body), (0, 0, can.width, can.height))


def flash_burst(can, centre, k):
    """k: 0..1 life of the flash-powder burst"""
    if k <= 0 or k >= 1:
        return
    cx, cy = centre
    R = 60 + 260 * min(1, k * 3)
    a = (1 - k) ** 1.5
    pts = []
    for i in range(24):
        ang = i * math.pi / 12 + k
        r = R if i % 2 == 0 else R * 0.42
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    body = [path_el(ellipse_pts(cx, cy, R * 1.3, R * 1.3, n=20), C.GOLD_L, 0.25 * a),
            path_el(np.array(pts), C.LILAC_L, 0.85 * a),
            path_el(ellipse_pts(cx, cy, R * 0.35, R * 0.35, n=12), C.GLINT, a)]
    body.append(outline(np.array(pts), w=2.4, col=FINE, seed=4, breaks=3) if a > 0.3 else "")
    overlay(can, "".join(body), (cx - R * 1.4, cy - R * 1.4, cx + R * 1.4, cy + R * 1.4))


def flash_tint(img, amount):
    if amount <= 0:
        return img
    a = np.asarray(img).astype(np.float32)
    a[..., :3] = a[..., :3] + (255 - a[..., :3]) * amount * np.array([1.0, 0.95, 0.8])
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), img.mode)


def blur_whip(img, amount, direction=(1, 0)):
    """directional motion blur (amount in px)"""
    if amount < 1:
        return img
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    n = max(2, int(amount / 4))
    acc = np.zeros_like(a)
    for i in range(n):
        s = (i / (n - 1) - 0.5) * amount
        acc += ndi.shift(a, (s * direction[1], s * direction[0], 0), order=0, mode="nearest")
    return Image.fromarray((acc / n).astype(np.uint8), "RGB").convert("RGBA")


def zoom_whip(img, amount):
    """radial zoom blur; amount 0..1"""
    if amount < 0.01:
        return img
    base = img.convert("RGB")
    w, h = base.size
    acc = np.zeros((h, w, 3), np.float32)
    n = max(8, int(6 + amount * 42))  # enough copies that the smear reads as one streak, not stepped rings
    for i in range(n):
        s = 1 + amount * 0.35 * i / (n - 1)
        im = base.resize((int(w * s), int(h * s)), Image.BILINEAR)
        l = (im.width - w) // 2
        t = (im.height - h) // 2
        acc += np.asarray(im.crop((l, t, l + w, t + h))).astype(np.float32)
    return Image.fromarray((acc / n).astype(np.uint8), "RGB").convert("RGBA")


def defocus(img, radius):
    if radius <= 0.3:
        return img
    a = np.asarray(img).astype(np.float32)
    out = np.stack([ndi.gaussian_filter(a[..., c], radius) for c in range(a.shape[2])], -1)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), img.mode)


# ------------------------------------------------------------------ captions
FONT = os.path.join(os.path.dirname(__file__), "fonts", "Fredoka.ttf")
_FONTS = {}


def _font(size):
    if size not in _FONTS:
        f = ImageFont.truetype(FONT, size)
        f.set_variation_by_name("Bold")
        _FONTS[size] = f
    return _FONTS[size]


def caption(img, text, y=1560, dim=False, size=104):
    """bold rounded yellow, dark outline, lower middle. Burned on after the finish."""
    im = img.convert("RGBA")
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = _font(size)
    lines = [text]
    if d.textlength(text, font=f) > 960:
        words = text.split()
        mid = len(words) // 2
        lines = [" ".join(words[:mid]), " ".join(words[mid:])]
    ink_rgb = (23, 11, 8)
    yellow = (255, 226, 26)
    if dim:
        yellow = (150, 132, 30)
    for i, ln in enumerate(lines):
        yy = y + (i - (len(lines) - 1) / 2) * size * 1.05
        # soft drop shadow then outline then fill
        d.text((540 + 4, yy + 7), ln, font=f, anchor="mm", fill=ink_rgb + (150,), stroke_width=10, stroke_fill=ink_rgb + (150,))
        d.text((540, yy), ln, font=f, anchor="mm", fill=yellow + (255,), stroke_width=9, stroke_fill=ink_rgb + (255,))
    return Image.alpha_composite(im, layer).convert("RGB")
