"""Old-cartoon finish, applied to the whole composed frame (captions go on after)."""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

_MOTTLE = {}


def _mottle_field(h, w, seed, cell=90):
    key = (h, w, seed, cell)
    if key not in _MOTTLE:
        rng = np.random.default_rng(seed)
        small = rng.normal(0, 1, (h // cell + 3, w // cell + 3)).astype(np.float32)
        big = ndi.zoom(small, cell, order=3)[:h, :w]
        big = ndi.gaussian_filter(big, cell * 0.35)
        big /= (np.abs(big).max() + 1e-6)
        _MOTTLE[key] = big
    return _MOTTLE[key]


def finish(img, t=0.0, frame=0, strength=1.0, vignette=True):
    """img: PIL RGB/RGBA (1080x1920). t: seconds (drives slow mottling). Returns PIL RGB."""
    im = img.convert("RGB")
    # 1. soften the ink by about 1 px
    im = im.filter(ImageFilter.GaussianBlur(0.75))
    # 2. unsharp: radius 5, 60 percent -> faint pale rim around each stroke
    im = im.filter(ImageFilter.UnsharpMask(radius=5, percent=60, threshold=0))
    a = np.asarray(im).astype(np.float32) / 255.0
    h, w, _ = a.shape

    # 3. slow, slight mottling of flat fills (two fields cross-faded over time)
    ph = (t * 0.35) % 1.0
    k = int(t * 0.35)
    m = (_mottle_field(h, w, 100 + k) * (1 - ph) + _mottle_field(h, w, 101 + k) * ph)
    m2 = _mottle_field(h, w, 7, cell=36)
    a = a * (1 + (0.028 * m + 0.012 * m2)[..., None] * strength)

    # 4. colour channels blurred more than brightness, shifted ~2 px off-register
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    Y = 0.299 * r + 0.587 * g + 0.114 * b
    cb = b - Y
    cr = r - Y
    cb = ndi.gaussian_filter(cb, 2.2)
    cr = ndi.gaussian_filter(cr, 2.2)
    cr = ndi.shift(cr, (0, 2.0), order=1, mode="nearest")
    cb = ndi.shift(cb, (1.0, -1.5), order=1, mode="nearest")
    r = Y + cr
    b = Y + cb
    g = (Y - 0.299 * r - 0.114 * b) / 0.587
    a = np.stack([r, g, b], -1)

    # 5. gentle bloom
    lum = a.mean(-1)
    bright = np.clip((lum - 0.72) / 0.28, 0, 1)[..., None] * a
    bloom = np.stack([ndi.gaussian_filter(bright[..., c], 16) for c in range(3)], -1)
    a = a + 0.22 * bloom * strength

    # 6. warm tone
    a = a * np.array([1.035, 1.0, 0.93], np.float32) + np.array([0.012, 0.004, -0.004], np.float32)

    # 7. blacks lifted to deep brown
    lift = np.array([30, 17, 12], np.float32) / 255.0
    a = lift + a * (1 - lift * 0.9)

    # 8. light vignette
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rr = (((xx - w / 2) / (w * 0.62)) ** 2 + ((yy - h / 2) / (h * 0.62)) ** 2)
    if vignette:
        a = a * (1 - 0.22 * np.clip(rr, 0, 1.6) ** 1.4 * strength)[..., None]

    # 9. fine grain in brightness only
    rng = np.random.default_rng(1000 + frame)
    grain = rng.normal(0, 0.018, (h, w)).astype(np.float32)
    grain = ndi.gaussian_filter(grain, 0.6)
    a = a + grain[..., None] * strength

    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")
