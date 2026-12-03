"""SVG -> RGBA via rsvg-convert, cached on disk."""
import hashlib
import io
import os
import subprocess

import numpy as np
from PIL import Image

CACHE = os.environ.get("MIDGLEY_CACHE", os.path.join(os.path.dirname(__file__), "..", "build", "cache"))
os.makedirs(CACHE, exist_ok=True)


def svg_doc(body, x0, y0, x1, y1, px_per_unit, bg=None):
    """Wrap body (units) into a document whose pixel size is (x1-x0)*px_per_unit."""
    w = max(1, int(round((x1 - x0) * px_per_unit)))
    h = max(1, int(round((y1 - y0) * px_per_unit)))
    bgr = f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="{x0} {y0} {x1 - x0} {y1 - y0}">{bgr}{body}</svg>')


def rasterize(svg):
    key = hashlib.md5(svg.encode()).hexdigest()
    fn = os.path.join(CACHE, key + ".png")
    if not os.path.exists(fn):
        r = subprocess.run(["rsvg-convert", "-f", "png", "-o", fn + ".tmp"], input=svg.encode(),
                           capture_output=True)
        if r.returncode != 0:
            raise RuntimeError(r.stderr.decode()[:2000])
        os.replace(fn + ".tmp", fn)
    im = Image.open(fn)
    im.load()
    return im.convert("RGBA")
