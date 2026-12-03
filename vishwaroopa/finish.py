"""Old-cartoon finish applied to a whole composed frame (captions go on after this)."""
import numpy as np
from scipy.ndimage import gaussian_filter, shift as ndshift


def _blur(a, s):
    return gaussian_filter(a, sigma=(s, s, 0)) if a.ndim == 3 else gaussian_filter(a, s)


def finish(img, t=0.0, seed=0, scale=1.0, vignette=True):
    """img: HxWx3 uint8 or float in 0..1. t: seconds (drives slow mottling and grain).
    scale: frame width / 1080, so pixel radii stay true at other sizes."""
    a = img.astype(np.float32) / 255.0 if img.dtype == np.uint8 else img.astype(np.float32)
    H, W, _ = a.shape
    k = scale
    # 1. soften the ink about 1 px
    a = _blur(a, 0.55 * k)
    # 2. unsharp radius 5, 60 % -> faint pale rim on every stroke
    a = a + 0.6 * (a - _blur(a, 5.0 * k))
    a = np.clip(a, 0, 1)
    # 3. slow, slight mottling on flat fills (low-frequency, drifting)
    r = np.random.default_rng(seed)
    gh, gw = max(4, H // 90), max(4, W // 90)
    n1 = r.standard_normal((gh, gw)).astype(np.float32)
    n2 = r.standard_normal((gh, gw)).astype(np.float32)
    ph = 0.5 + 0.5 * np.sin(t * 0.9)
    n = n1 * ph + n2 * (1 - ph)
    from PIL import Image
    nm = np.asarray(Image.fromarray(n).resize((W, H), Image.BICUBIC), np.float32)
    nm = gaussian_filter(nm, 6 * k)
    lum = a.mean(2, keepdims=True)
    a = a * (1 + 0.022 * nm[..., None] * np.clip(lum * 1.6, 0, 1))
    # 4. colour channels blurred more than brightness, shifted 2 px off-register
    Y = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    Cb = a[..., 2] - Y
    Cr = a[..., 0] - Y
    Cb = ndshift(gaussian_filter(Cb, 2.2 * k), (0, -2 * k), order=1, mode="nearest")
    Cr = ndshift(gaussian_filter(Cr, 2.2 * k), (1 * k, 2 * k), order=1, mode="nearest")
    R = Y + Cr
    B = Y + Cb
    G = (Y - 0.299 * R - 0.114 * B) / 0.587
    a = np.clip(np.stack([R, G, B], 2), 0, 1)
    # 5. gentle bloom
    br = np.clip((a.max(2, keepdims=True) - 0.86) / 0.14, 0, 1) * a
    a = a + 0.14 * _blur(br, 16 * k)
    # 6. warm tone
    a = a * np.array([1.035, 1.0, 0.93], np.float32)
    # 7. blacks lifted to deep brown
    lift = np.array([0.075, 0.045, 0.032], np.float32)
    a = lift + a * (1 - lift)
    # 8. light vignette
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    if not vignette:
        xx = xx * 0 + W / 2
        yy = yy * 0 + H / 2
    d = ((xx / W - 0.5) ** 2 / 0.25 + (yy / H - 0.5) ** 2 / 0.25)
    a = a * (1 - 0.2 * np.clip(d - 0.35, 0, 1.2)[..., None])
    # 9. fine grain in brightness only
    gr = np.random.default_rng(int(t * 30) + 7 * seed).standard_normal((H, W)).astype(np.float32)
    a = a + 0.016 * gr[..., None]
    return (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
