"""Cut-out rig: parts on their own transparent layers with pivots, placed per frame
with one affine transform each (camera x parent x local)."""
import math

import numpy as np
from PIL import Image

from .ink import K
from .raster import svg_doc, rasterize

SS = 2.0  # parts are rasterised at 2x the display scale


def T(x, y):
    return np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], float)


def R(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)


def S(sx, sy=None):
    sy = sx if sy is None else sy
    return np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1]], float)


def chain(*ms):
    out = np.eye(3)
    for m in ms:
        out = out @ m
    return out


class Part:
    """A drawing on its own layer. draw() returns an SVG body in units.
    box = (x0, y0, x1, y1) units; pivot in units."""

    _mem = {}

    def __init__(self, name, draw, box, pivot=(0, 0)):
        self.name = name
        self.draw = draw
        self.box = box
        self.pivot = pivot

    def image(self, scale):
        scale = round(scale * 8) / 8.0  # bucket so close shots share renders
        key = (self.name, scale)
        if key not in Part._mem:
            K.scale = scale
            K.ids = 0
            x0, y0, x1, y1 = self.box
            svg = svg_doc(self.draw(), x0, y0, x1, y1, scale * SS)
            im = rasterize(svg).convert("RGBa")
            Part._mem[key] = (im, scale * SS)
            if len(Part._mem) > 400:
                Part._mem.pop(next(iter(Part._mem)))
        return Part._mem[key]


def place(canvas, part, M, scale_hint=None, opacity=1.0):
    """Draw part onto canvas (PIL RGBA) with M: 3x3 mapping part units -> canvas px."""
    if scale_hint is None:
        scale_hint = math.sqrt(abs(np.linalg.det(M[:2, :2])))
    im, pxu = part.image(max(0.2, scale_hint))
    x0, y0, x1, y1 = part.box
    # src px = (unit - box0) * pxu
    Sm = np.array([[pxu, 0, -x0 * pxu], [0, pxu, -y0 * pxu], [0, 0, 1]])
    corners = np.array([[x0, y0, 1], [x1, y0, 1], [x1, y1, 1], [x0, y1, 1]]).T
    oc = (M @ corners)[:2]
    bx0 = int(math.floor(max(0, oc[0].min())))
    by0 = int(math.floor(max(0, oc[1].min())))
    bx1 = int(math.ceil(min(canvas.width, oc[0].max())))
    by1 = int(math.ceil(min(canvas.height, oc[1].max())))
    if bx1 <= bx0 or by1 <= by0:
        return
    A = Sm @ np.linalg.inv(M) @ T(bx0, by0)
    data = (A[0, 0], A[0, 1], A[0, 2], A[1, 0], A[1, 1], A[1, 2])
    sub = im.transform((bx1 - bx0, by1 - by0), Image.AFFINE, data=data, resample=Image.BICUBIC)
    sub = sub.convert("RGBA")
    if opacity < 0.999:
        a = np.asarray(sub).copy()
        a[..., 3] = (a[..., 3] * opacity).astype(np.uint8)
        sub = Image.fromarray(a, "RGBA")
    canvas.alpha_composite(sub, (bx0, by0))


def local(part, x, y, rot=0.0, sx=1.0, sy=None):
    """matrix placing part's pivot at (x, y) in parent units, rotated about the pivot."""
    px, py = part.pivot
    return chain(T(x, y), R(rot), S(sx, sy), T(-px, -py))
