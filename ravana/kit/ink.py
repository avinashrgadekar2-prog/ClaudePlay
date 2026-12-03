"""Core ink kit: every line in the film is a filled, variable-width polygon made here.

Units: drawings are made in "units". K.scale is how many output pixels (at 1080 wide)
one unit covers in the shot the part is rendered for. Line widths, wobble and jitter
are given in output pixels and divided by K.scale, so a close-up redrawn at scale 2.4
keeps the same 3-5 px dip-pen line as a wide shot.

Nothing here uses SVG stroke.
"""
import hashlib
import math

import numpy as np

INK = "#170b08"      # warm sepia-black
FINE = "#4d140a"     # dark red for the finest strokes
FINE_OP = 0.72


class Ctx:
    scale = 1.0      # output px per unit
    ids = 0          # clip-path id counter (reset per document)


K = Ctx()


def P(v):
    """output px -> units"""
    return v / K.scale


def RNG(seed):
    return np.random.default_rng(abs(int(seed)) % (2**32))


def seed_of(name):
    return int(hashlib.md5(name.encode()).hexdigest()[:8], 16)


class Pen:
    """Random source for one body part. Reseeded from the part name so the part
    redraws identically every frame and every expression."""

    def __init__(self, name):
        self.name = name
        self.r = np.random.default_rng(seed_of(name))

    def s(self):
        return int(self.r.integers(0, 2**31 - 1))

    def u(self, a=0.0, b=1.0, n=None):
        return self.r.uniform(a, b, n)


class Noise1:
    def __init__(self, seed, n=97):
        self.v = RNG(seed).uniform(-1, 1, n)
        self.n = n

    def __call__(self, x):
        x = np.asarray(x, float)
        i = np.floor(x).astype(int)
        f = x - i
        f = f * f * (3 - 2 * f)
        a = self.v[i % self.n]
        b = self.v[(i + 1) % self.n]
        return a + (b - a) * f


def smoothstep(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- geometry
def crspline(pts, closed=False, step=None):
    """Centripetal Catmull-Rom through pts -> dense polyline."""
    p = np.asarray(pts, float)
    if step is None:
        step = P(2.5)
    if len(p) < 2:
        return p
    if len(p) == 2 and not closed:
        d = np.linalg.norm(p[1] - p[0])
        n = max(2, int(d / step))
        t = np.linspace(0, 1, n)[:, None]
        return p[0] * (1 - t) + p[1] * t
    if closed:
        q = np.vstack([p[-1], p, p[0], p[1]])
    else:
        q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(q) - 2):
        p0, p1, p2, p3 = q[i - 1], q[i], q[i + 1], q[i + 2]
        d = np.linalg.norm(p2 - p1)
        n = max(2, int(d / step))

        def tj(ti, a, b):
            return ti + max(np.linalg.norm(b - a), 1e-4) ** 0.5

        t0 = 0.0
        t1 = tj(t0, p0, p1)
        t2 = tj(t1, p1, p2)
        t3 = tj(t2, p2, p3)
        t = np.linspace(t1, t2, n, endpoint=False)[:, None]
        a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
        a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
        a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
        b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2
        b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
        c = (t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2
        out.append(c)
    if not closed:
        out.append(p[-1][None])
    return np.vstack(out)


def densify(pts, closed=False, step=None):
    """Straight-edged polyline, resampled (for hard-cut shapes)."""
    p = np.asarray(pts, float)
    if step is None:
        step = P(4)
    q = np.vstack([p, p[:1]]) if closed else p
    out = []
    for a, b in zip(q[:-1], q[1:]):
        n = max(1, int(np.linalg.norm(b - a) / step))
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(a * (1 - t) + b * t)
    if not closed:
        out.append(p[-1][None])
    return np.vstack(out)


def normals(c, closed=False):
    if closed:
        t = np.roll(c, -1, 0) - np.roll(c, 1, 0)
    else:
        t = np.gradient(c, axis=0)
    t = t / (np.linalg.norm(t, axis=1, keepdims=True) + 1e-9)
    return np.stack([-t[:, 1], t[:, 0]], 1)


def arclen(c, closed=False):
    q = np.vstack([c, c[:1]]) if closed else c
    seg = np.hypot(*np.diff(q, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    L = s[-1]
    return (s[:len(c)] / max(L, 1e-9)), L


def ellipse_pts(cx, cy, rx, ry, n=16, a0=0.0, sweep=2 * math.pi, rot=0.0):
    t = a0 + np.linspace(0, sweep, n, endpoint=(sweep < 2 * math.pi - 1e-6))
    x = rx * np.cos(t)
    y = ry * np.sin(t)
    cr, sr = math.cos(rot), math.sin(rot)
    return np.stack([cx + x * cr - y * sr, cy + x * sr + y * cr], 1)


def lerp(a, b, t):
    return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


# ---------------------------------------------------------------- svg out
def fmt(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def pd(poly, closed=True):
    poly = np.asarray(poly)
    if len(poly) == 0:
        return ""
    s = "M" + " L".join(f"{fmt(x)},{fmt(y)}" for x, y in poly)
    return s + ("Z" if closed else "")


def path_el(poly, fill, op=1.0):
    if len(poly) < 3:
        return ""
    o = "" if op >= 0.999 else f' fill-opacity="{op:.2f}"'
    return f'<path d="{pd(poly)}" fill="{fill}"{o}/>'


def group(items, transform=None, op=None, clip=None):
    attrs = ""
    if transform:
        attrs += f' transform="{transform}"'
    if op is not None and op < 0.999:
        attrs += f' opacity="{op:.2f}"'
    if clip:
        attrs += f' clip-path="url(#{clip})"'
    body = "".join(i for i in _flat(items) if i)
    return f"<g{attrs}>{body}</g>"


def _flat(items):
    if isinstance(items, str):
        yield items
        return
    for i in items:
        if isinstance(i, str):
            yield i
        elif i is not None:
            yield from _flat(i)


def clip_def(poly):
    """returns (defs_string, id). Put defs_string before use."""
    K.ids += 1
    cid = f"k{K.ids}"
    return f'<clipPath id="{cid}"><path d="{pd(poly)}"/></clipPath>', cid


def clipped(shape_poly, items):
    d, cid = clip_def(shape_poly)
    return d + group(items, clip=cid)


def tr(x=0, y=0, rot=0, sx=1, sy=1):
    s = f"translate({fmt(x)},{fmt(y)})"
    if rot:
        s += f" rotate({rot:.2f})"
    if sx != 1 or sy != 1:
        s += f" scale({sx:.3f},{sy:.3f})"
    return s


# ---------------------------------------------------------------- ink
def ink(pts, w=4.0, col=INK, op=1.0, taper=(0.22, 0.32), peak=0.42, press=0.35,
        wob=0.7, seed=0, minw=0.06, closed=False, spline=True):
    """Dip-pen stroke: Catmull-Rom smoothed centreline, pressure swell, tapered
    pointed ends, slight wobble. w is the full width in output px at the swell."""
    pts = np.asarray(pts, float)
    if len(pts) < 2:
        return ""
    c = crspline(pts, closed=closed, step=P(2.0)) if spline else densify(pts, closed, step=P(2.0))
    if len(c) < 2:
        return ""
    s, L = arclen(c, closed)
    Lpx = L * K.scale
    if Lpx < 0.5:
        return ""
    n = normals(c, closed)
    nz1 = Noise1(seed)
    nz2 = Noise1(seed + 911)
    c = c + n * (P(wob) * nz1(s * Lpx / 40.0))[:, None]
    W = P(w)
    if closed:
        prof = np.ones_like(s)
    else:
        a = s / max(taper[0], 1e-3)
        b = (1 - s) / max(taper[1], 1e-3)
        prof = np.minimum(smoothstep(a) ** 0.55, smoothstep(b) ** 0.55)
        prof = minw + (1 - minw) * prof
    swell = (1 - press) + press * np.exp(-((s - peak) / 0.33) ** 2)
    width = W * prof * swell * (1 + 0.2 * nz2(s * Lpx / 26.0 + 3.0))
    left = c + n * (width / 2)[:, None]
    right = c - n * (width / 2)[:, None]
    if closed:
        return f'<path d="{pd(left)} {pd(right[::-1])}" fill="{col}" fill-rule="evenodd"' + (
            f' fill-opacity="{op:.2f}"' if op < 0.999 else "") + "/>"
    poly = np.vstack([left, right[::-1]])
    return path_el(poly, col, op)


def fine(pts, w=2.0, seed=0, op=FINE_OP, **kw):
    """finest strokes: dark red, slightly see-through"""
    return ink(pts, w=w, col=FINE, op=op, seed=seed, **kw)


def outline(pts, w=4.0, seed=0, closed=True, breaks=3, col=INK, spline=True, gap=0.012,
            taper=(0.18, 0.18), press=0.45, wob=0.7):
    """Contour drawn as a few separate pen strokes with tiny overlaps/gaps, never
    as one even loop."""
    c = crspline(pts, closed=closed, step=P(3.0)) if spline else densify(pts, closed, step=P(3.0))
    n = len(c)
    if n < 3:
        return ""
    rng = RNG(seed)
    out = []
    if closed:
        start = int(rng.integers(0, n))
        cuts = np.sort(rng.uniform(0, 1, breaks - 1)) if breaks > 1 else np.array([])
        cuts = np.concatenate([[0], cuts, [1]])
        for i in range(breaks):
            a = cuts[i] - (0.02 if rng.random() < 0.6 else -gap)
            b = cuts[i + 1] + 0.02
            idx = (start + (np.arange(int(a * n), int(b * n) + 1))) % n
            seg = c[idx]
            if len(seg) < 3:
                continue
            k = max(1, len(seg) // 14)
            sub = np.vstack([seg[::k], seg[-1:]])
            out.append(ink(sub, w=w, col=col, seed=int(rng.integers(1e9)), taper=taper, press=press,
                           peak=rng.uniform(0.3, 0.7), wob=wob))
    else:
        cuts = np.sort(rng.uniform(0.25, 0.75, max(0, breaks - 1)))
        cuts = np.concatenate([[0], cuts, [1]])
        for i in range(len(cuts) - 1):
            a, b = cuts[i], cuts[i + 1]
            ia = max(0, int(a * n) - (2 if i else 0))
            ib = min(n, int(b * n) + 2)
            seg = c[ia:ib]
            if len(seg) < 2:
                continue
            k = max(1, len(seg) // 14)
            sub = np.vstack([seg[::k], seg[-1:]])
            out.append(ink(sub, w=w, col=col, seed=int(rng.integers(1e9)), taper=taper, press=press,
                           peak=rng.uniform(0.3, 0.7), wob=wob))
    return "".join(out)


def blob(pts, fill, jit=0.9, seed=0, op=1.0, smooth=True):
    """Flat fill with a hand-cut (jittered) edge."""
    c = crspline(pts, closed=True, step=P(3.0)) if smooth else densify(pts, True, step=P(3.0))
    if len(c) < 3:
        return ""
    if jit > 0:
        s, L = arclen(c, True)
        nz = Noise1(seed + 17)
        c = c + normals(c, True) * (P(jit) * nz(s * L * K.scale / 22.0))[:, None]
    return path_el(c, fill, op)


def shape(pts, fill, w=4.0, seed=0, jit=0.9, smooth=True, breaks=3, line=True, col=INK, op=1.0):
    """fill + pen outline"""
    out = [blob(pts, fill, jit=jit, seed=seed, smooth=smooth, op=op)]
    if line:
        out.append(outline(pts, w=w, seed=seed + 5, closed=True, breaks=breaks, spline=smooth, col=col))
    return "".join(out)


def halfplane(angle_deg, through, size=4000):
    """big quad covering the side of a line (for hard diagonal light splits)."""
    a = math.radians(angle_deg)
    d = np.array([math.cos(a), math.sin(a)])
    n = np.array([-d[1], d[0]])
    p = np.asarray(through, float)
    return np.array([p - d * size, p + d * size, p + d * size + n * size, p - d * size + n * size])


# ---------------------------------------------------------------- marks
def ticks(points, length=6, angle=None, w=1.8, fine_ink=True, seed=0, jitter_ang=25, op=None):
    """Short tick marks at given points. angle in degrees (None = random)."""
    rng = RNG(seed)
    out = []
    for (x, y) in points:
        a = math.radians((rng.uniform(0, 180) if angle is None else angle) + rng.uniform(-jitter_ang, jitter_ang))
        L = P(length) * rng.uniform(0.7, 1.25)
        dx, dy = math.cos(a) * L / 2, math.sin(a) * L / 2
        mx, my = rng.normal(0, P(0.4), 2)
        pts = [(x - dx, y - dy), (x + mx, y + my), (x + dx, y + dy)]
        if fine_ink:
            out.append(ink(pts, w=w, col=FINE, op=FINE_OP if op is None else op, seed=int(rng.integers(1e9)),
                           taper=(0.4, 0.5), press=0.2, wob=0.2))
        else:
            out.append(ink(pts, w=w, seed=int(rng.integers(1e9)), taper=(0.4, 0.5), press=0.2, wob=0.2,
                           op=1.0 if op is None else op))
    return "".join(out)


def dots(points, r=1.2, col=FINE, op=FINE_OP, seed=0):
    rng = RNG(seed)
    out = []
    for (x, y) in points:
        rr = P(r) * rng.uniform(0.7, 1.3)
        e = ellipse_pts(x, y, rr, rr * rng.uniform(0.75, 1.0), n=7, rot=rng.uniform(0, 3))
        out.append(path_el(e, col, op))
    return "".join(out)


def scatter_in(poly, n, seed=0, margin=0.0):
    """random points inside polygon (rejection sampling)."""
    poly = np.asarray(poly, float)
    rng = RNG(seed)
    x0, y0 = poly.min(0)
    x1, y1 = poly.max(0)
    out = []
    tries = 0
    while len(out) < n and tries < n * 60:
        tries += 1
        p = (rng.uniform(x0, x1), rng.uniform(y0, y1))
        if point_in(p, poly):
            out.append(p)
    return out


def point_in(p, poly):
    x, y = p
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def dash_row(curve, spacing=7, length=5, w=1.8, ang=60, seed=0, col=FINE, op=FINE_OP):
    """Row of small dashes along a curve (knit, wool, fur)."""
    c = crspline(curve, step=P(1.5))
    s, L = arclen(c)
    n = max(1, int(L * K.scale / spacing))
    rng = RNG(seed)
    tang = np.gradient(c, axis=0)
    out = []
    for i in range(n):
        t = (i + 0.5) / n
        k = min(len(c) - 1, int(t * (len(c) - 1)))
        x, y = c[k]
        base = math.degrees(math.atan2(tang[k][1], tang[k][0]))
        a = math.radians(base + ang + rng.uniform(-12, 12))
        Ld = P(length) * rng.uniform(0.75, 1.2)
        dx, dy = math.cos(a) * Ld / 2, math.sin(a) * Ld / 2
        out.append(ink([(x - dx, y - dy), (x + dx, y + dy)], w=w, col=col, op=op,
                       seed=int(rng.integers(1e9)), taper=(0.45, 0.45), press=0.15, wob=0.15))
    return "".join(out)


def cracks(start, length=60, branches=2, seed=0, w=2.2, ang=90):
    """branching crack from start (units). length in output px"""
    rng = RNG(seed)
    out = []

    def walk(p, a, L, depth):
        pts = [p]
        steps = max(3, int(L / 9))
        for _ in range(steps):
            a += rng.uniform(-35, 35)
            r = math.radians(a)
            p = (p[0] + math.cos(r) * P(9), p[1] + math.sin(r) * P(9))
            pts.append(p)
        out.append(ink(pts, w=w * (0.8 ** depth), col=INK if depth == 0 else FINE, op=1 if depth == 0 else FINE_OP,
                       seed=int(rng.integers(1e9)), taper=(0.1, 0.6), press=0.3))
        if depth < 2:
            for _ in range(branches if depth == 0 else 1):
                k = int(rng.integers(1, len(pts)))
                walk(pts[k], a + rng.choice([-1, 1]) * rng.uniform(30, 60), L * 0.45, depth + 1)

    walk(start, ang, length, 0)
    return "".join(out)


def hatch_ticks_in(poly, n, length=6, angle=None, seed=0, w=1.7, fine_ink=True):
    return ticks(scatter_in(poly, n, seed=seed), length=length, angle=angle, seed=seed + 1, w=w,
                 fine_ink=fine_ink)


def sparkle(x, y, r=14, col="#fff8e8", seed=0, rot=0.0):
    """four-point glint"""
    R = P(r)
    pts = []
    for i in range(8):
        a = math.radians(rot + i * 45)
        rr = R if i % 2 == 0 else R * 0.18
        if i % 4 == 2:
            rr = R * 0.6
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    return path_el(np.array(pts), col, 0.95)


# ---------------------------------------------------------------- warps
def jaw_warp(pts, mouth_y, chin_y, drop, cx=0.0, widen=0.06):
    """Jaw-drop: everything below the mouth line moves down; chin and jowls follow."""
    p = np.array(pts, float)
    if drop == 0:
        return p
    t = smoothstep((p[:, 1] - mouth_y) / max(chin_y - mouth_y, 1e-6))
    p[:, 1] += drop * t
    p[:, 0] = cx + (p[:, 0] - cx) * (1 + widen * t * (drop / max(chin_y - mouth_y, 1)))
    return p
