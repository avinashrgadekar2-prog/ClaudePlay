"""Hand-inked cartoon-cel kit: every line is a filled, variable-width polygon (never SVG stroke).

Coordinates are SVG user units (y down). All randomness is seeded per call from a string key,
so a part redraws identically on every frame and only what the caller changes moves.
"""
import math
import subprocess
import zlib

import numpy as np

INK = "#170b08"     # warm sepia-black
LINE = [1.0]        # global line-weight multiplier, set per part so screen width stays 3-5 px
FINE = "#4d140a"    # finest strokes, dark red, slightly see-through


def rng(key):
    return np.random.default_rng(zlib.crc32(str(key).encode()))


# ---------------------------------------------------------------- geometry
def catmull(pts, closed=False, res=10):
    P = np.asarray(pts, float)
    if len(P) < 2:
        return P
    if closed:
        P = np.vstack([P[-1], P, P[0], P[1]])
    else:
        P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    t = np.linspace(0, 1, res, endpoint=False)[:, None]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        out.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2][None])
    return np.vstack(out)


def resample(P, step=2.5):
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    L = cum[-1]
    if L < 1e-6:
        return P[:1], 0.0
    n = max(3, int(L / step) + 1)
    s = np.linspace(0, L, n)
    return np.stack([np.interp(s, cum, P[:, 0]), np.interp(s, cum, P[:, 1])], 1), L


def _normals(P):
    d = np.gradient(P, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
    return np.stack([-d[:, 1], d[:, 0]], 1)


def _smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def pathd(poly, closed=True):
    s = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in poly)
    return s + ("Z" if closed else "")


# ---------------------------------------------------------------- ink
def ink(pts, w=4.0, key="ink", taper=0.22, wob=0.7, col=INK, op=1.0, press=0.35, closed=False,
        tip=0.06, start_blunt=False):
    """A dip-pen stroke: Catmull-Rom path, pressure swell, pointed ends, slight wobble."""
    r = rng(key)
    w = w * LINE[0]
    P, L = resample(catmull(pts, closed), 2.0)
    if L < 1.0 or len(P) < 3:
        return ""
    n = _normals(P)
    s = np.linspace(0, 1, len(P))
    ph = r.uniform(0, 6.283, 4)
    a = s * L
    wv = wob * (0.6 * np.sin(a / 41 + ph[0]) + 0.4 * np.sin(a / 14 + ph[1]))
    P = P + n * wv[:, None]
    width = w * (1 + press * (0.65 * np.sin(a / 57 + ph[2]) + 0.35 * np.sin(a / 19 + ph[3])))
    if not closed:
        tl = min(L * taper, 9 * w) / L
        e1 = np.ones_like(s) if start_blunt else _smooth(s / tl)
        e2 = _smooth((1 - s) / tl)
        width = width * (tip + (1 - tip) * np.minimum(e1, e2))
    left = P + n * width[:, None] / 2
    right = P - n * width[:, None] / 2
    o = f' fill-opacity="{op}"' if op < 1 else ""
    return f'<path d="{pathd(np.vstack([left, right[::-1]]))}" fill="{col}"{o}/>'


def fine(pts, w=2.0, key="fine", op=0.72, col=FINE, **kw):
    return ink(pts, w=w, key=key, col=col, op=op, **kw)


def densify(pts, closed=False, step=6.0):
    """Linear densify so Catmull-Rom keeps corners sharp (masonry, towers, planks)."""
    P = np.asarray(pts, float)
    if closed:
        P = np.vstack([P, P[:1]])
    out = []
    for a, b in zip(P[:-1], P[1:]):
        n = max(1, int(np.linalg.norm(b - a) / step))
        for i in range(n):
            out.append(a + (b - a) * i / n)
    if not closed:
        out.append(P[-1])
    return np.array(out)


def outline(pts, w=4.0, key="ol", parts=2, overlap=0.05, sharp=False, **kw):
    """Closed contour drawn as a few overlapping pen strokes (lifted pen), each tapered.
    sharp=True keeps polygon corners (built things)."""
    r = rng(key + "o")
    if sharp:
        C, L = resample(densify(pts, True, 3.0), 2.0)
    else:
        C, L = resample(catmull(pts, True), 2.0)
    n = len(C)
    start = int(r.uniform(0, n))
    C = np.roll(C, -start, axis=0)
    C = np.vstack([C, C[:max(2, int(n * overlap))]])
    out = []
    m = len(C)
    cuts = np.linspace(0, m - 1, parts + 1).astype(int)
    for i in range(parts):
        a = max(0, cuts[i] - int(n * overlap / 2))
        b = min(m, cuts[i + 1] + int(n * overlap / 2))
        seg = C[a:b:3]
        if len(seg) > 2:
            out.append(ink(seg, w=w, key=f"{key}{i}", taper=0.12, **kw))
    return "".join(out)


def fill(pts, col, key="f", jit=1.0, op=1.0, closed=True, sharp=False):
    """Flat fill with a hand-cut, jittered edge."""
    r = rng(key + "f")
    P, L = resample(densify(pts, True, 3.0) if sharp else catmull(pts, closed), 3.0)
    if jit:
        n = _normals(P)
        ph = r.uniform(0, 6.283, 2)
        a = np.linspace(0, L, len(P))
        P = P + n * (jit * (0.6 * np.sin(a / 23 + ph[0]) + 0.4 * np.sin(a / 7 + ph[1])))[:, None]
    o = f' fill-opacity="{op}"' if op < 1 else ""
    return f'<path d="{pathd(P)}" fill="{col}"{o}/>'


def shape(pts, col, key, w=4.0, parts=2, jit=1.0, line=True, op=1.0, sharp=False):
    s = fill(pts, col, key, jit, op, sharp=sharp)
    if line:
        s += outline(pts, w, key, parts, sharp=sharp)
    return s


def poly(pts, col, op=1.0):
    """Hard-edged flat polygon (light / shadow planes)."""
    o = f' fill-opacity="{op}"' if op < 1 else ""
    return f'<path d="{pathd(np.asarray(pts, float))}" fill="{col}"{o}/>'


def ellipse_pts(cx, cy, rx, ry, n=12, rot=0.0):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c, s = math.cos(rot), math.sin(rot)
    x, y = rx * np.cos(t), ry * np.sin(t)
    return np.stack([cx + c * x - s * y, cy + s * x + c * y], 1)


def disc(cx, cy, r, col, op=1.0):
    o = f' fill-opacity="{op}"' if op < 1 else ""
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.2f}" fill="{col}"{o}/>'


# ---------------------------------------------------------------- texture marks
def inside(R, p):
    x, y = p
    c = False
    n = len(R)
    for i in range(n):
        x1, y1 = R[i]
        x2, y2 = R[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1:
            c = not c
    return c


def ticks(region, n, key, length=7, w=2.0, ang=None, col=INK, op=1.0, spread=0.6):
    """Short ink ticks scattered inside a polygon region."""
    r = rng(key)
    R = np.asarray(region, float)
    x0, y0 = R.min(0)
    x1, y1 = R.max(0)
    out = []
    tries = 0
    while len(out) < n and tries < n * 40:
        tries += 1
        p = np.array([r.uniform(x0, x1), r.uniform(y0, y1)])
        if not inside(R, p):
            continue
        a = (ang if ang is not None else r.uniform(0, math.pi)) + r.uniform(-spread, spread) * 0.5
        l = length * r.uniform(0.6, 1.2)
        d = np.array([math.cos(a), math.sin(a)]) * l / 2
        out.append(ink([p - d, p + d], w=w * r.uniform(0.8, 1.2), key=f"{key}{len(out)}",
                       taper=0.5, wob=0.1, col=col, op=op))
    return "".join(out)


def dots(region, n, key, rad=1.4, col=INK, op=1.0):
    r = rng(key)
    R = np.asarray(region, float)
    x0, y0 = R.min(0)
    x1, y1 = R.max(0)
    out, tries = [], 0
    while len(out) < n and tries < n * 40:
        tries += 1
        p = (r.uniform(x0, x1), r.uniform(y0, y1))
        if inside(R, p):
            out.append(disc(p[0], p[1], rad * r.uniform(0.7, 1.3), col, op))
    return "".join(out)


def dash_row(pts, key, dash=8, gap=5, w=2.2, ang=0.5, col=INK, op=1.0):
    """A row of small slanted dashes following a curve (fur, wool, knit)."""
    r = rng(key)
    P, L = resample(catmull(pts), 1.0)
    n = _normals(P)
    out = []
    a = r.uniform(0, gap)
    k = 0
    while a < L:
        i = min(len(P) - 1, int(a))
        t = np.array([n[i, 1], -n[i, 0]])
        d = (t * math.cos(ang) + n[i] * math.sin(ang)) * dash * r.uniform(0.7, 1.1) / 2
        p = P[i] + n[i] * r.uniform(-1, 1)
        out.append(ink([p - d, p + d], w=w, key=f"{key}{k}", taper=0.5, wob=0.1, col=col, op=op))
        a += dash * 0.5 + gap * r.uniform(0.7, 1.3)
        k += 1
    return "".join(out)


def crack(x, y, ang, length, key, w=3.0, depth=2, col=INK):
    """Branching crack."""
    r = rng(key)
    out = []

    def go(x, y, ang, length, w, d, k):
        pts = [(x, y)]
        seg = max(3, int(length / 14))
        for i in range(seg):
            ang += r.uniform(-0.5, 0.5)
            x += math.cos(ang) * length / seg
            y += math.sin(ang) * length / seg
            pts.append((x, y))
            if d > 0 and r.random() < 0.35:
                go(x, y, ang + r.choice([-1, 1]) * r.uniform(0.5, 1.1), length * 0.45, w * 0.65, d - 1,
                   f"{k}{i}")
        out.append(ink(pts, w=w, key=f"{key}{k}", taper=0.6, start_blunt=False, col=col))

    go(x, y, ang, length, w, depth, "c")
    return "".join(out)


def masonry(x0, y0, x1, y1, key, course=26, block=(40, 70), w=2.2, col=INK, op=0.9):
    """Broken course lines with staggered joints."""
    r = rng(key)
    out = []
    y = y0 + course * r.uniform(0.3, 1)
    row = 0
    while y < y1:
        x = x0
        while x < x1:
            l = r.uniform(*block)
            xa, xb = x + r.uniform(2, 6), min(x1, x + l - r.uniform(2, 8))
            if xb - xa > 8 and r.random() < 0.85:
                out.append(ink([(xa, y + r.uniform(-1, 1)), ((xa + xb) / 2, y + r.uniform(-1.5, 1.5)),
                                (xb, y + r.uniform(-1, 1))], w=w, key=f"{key}h{row}{x:.0f}", taper=0.3,
                               col=col, op=op))
            if r.random() < 0.7 and x + l < x1:
                out.append(ink([(x + l, y), (x + l + r.uniform(-1, 1), y + course - 3)], w=w * 0.9,
                               key=f"{key}v{row}{x:.0f}", taper=0.4, col=col, op=op))
            x += l
        y += course
        row += 1
    return "".join(out)


def scroll(cx, cy, s, key, col=INK, w=2.0, flip=1, op=1.0):
    """Brocade scroll: a curling spiral with a leaf."""
    t = np.linspace(0, 3.6 * math.pi, 26)
    rr = s * (1 - t / (4.2 * math.pi))
    pts = np.stack([cx + flip * rr * np.cos(t), cy + rr * np.sin(t)], 1)
    leaf = [(cx + flip * s, cy), (cx + flip * s * 1.6, cy - s * 0.6), (cx + flip * s * 2.2, cy - s * 0.2)]
    return (ink(pts[::-1], w=w, key=key, taper=0.4, col=col, op=op)
            + ink(leaf, w=w * 0.9, key=key + "l", taper=0.5, col=col, op=op))


def medallion(cx, cy, r, key, col_fill, col_line=INK, petals=8, w=2.2):
    out = [shape(ellipse_pts(cx, cy, r, r, 14), col_fill, key, w=w)]
    for i in range(petals):
        a = i * 2 * math.pi / petals
        p0 = (cx + math.cos(a) * r * 0.25, cy + math.sin(a) * r * 0.25)
        p1 = (cx + math.cos(a) * r * 0.78, cy + math.sin(a) * r * 0.78)
        out.append(ink([p0, p1], w=w * 0.8, key=f"{key}p{i}", taper=0.5, col=col_line))
    out.append(disc(cx, cy, r * 0.16, col_line))
    return "".join(out)


def eye(cx, cy, s, key, open_=1.0, look=(0, 0), brow=None, white="#fff6e6", iris=INK, w=3.0,
        lid_col=None, slant=0.0):
    """Almond eye with a lid: open_=1 full, 0 closed (a single lid curve)."""
    out = []
    if open_ <= 0.08:
        out.append(ink([(cx - s, cy), (cx, cy + s * 0.28), (cx + s, cy)], w=w, key=key + "c"))
        out.append(ink([(cx - s * 0.6, cy + s * 0.35), (cx + s * 0.5, cy + s * 0.42)], w=w * 0.5,
                       key=key + "c2", col=FINE, op=0.7))
        return "".join(out)
    h = s * 0.55 * open_
    top = [(cx - s, cy + slant * s), (cx - s * 0.3, cy - h), (cx + s * 0.4, cy - h * 0.95), (cx + s, cy - slant * s)]
    bot = [(cx + s, cy - slant * s), (cx + s * 0.2, cy + h * 0.75), (cx - s * 0.5, cy + h * 0.6)]
    almond = top + bot
    out.append(fill(almond, white, key + "w", jit=0.3))
    ir = s * 0.42
    ix, iy = cx + look[0] * s * 0.45, cy + look[1] * s * 0.2
    out.append(f'<clipPath id="cp{key}"><path d="{pathd(catmull(almond, True))}"/></clipPath>')
    out.append(f'<g clip-path="url(#cp{key})">{disc(ix, iy, ir, iris)}{disc(ix - ir*0.35, iy - ir*0.35, ir*0.28, white)}</g>')
    out.append(ink(top, w=w * 1.3, key=key + "t", taper=0.25))
    out.append(ink(bot, w=w * 0.6, key=key + "b", taper=0.4, col=FINE, op=0.8))
    return "".join(out)


def teeth(x0, x1, y, h, n, key, col="#fff6e6", w=1.6):
    out = []
    step = (x1 - x0) / n
    for i in range(n):
        xa = x0 + i * step
        out.append(fill([(xa + 0.5, y), (xa + step - 0.5, y), (xa + step - 1, y + h), (xa + 1, y + h)], col,
                        f"{key}{i}", jit=0.2))
        if i:
            out.append(ink([(xa, y), (xa, y + h * 0.8)], w=w, key=f"{key}l{i}", taper=0.5, col=FINE))
    return "".join(out)


def fingers(base, ang, lengths, spread, key, col, w=3.0, width=9):
    """Fan of capsule fingers from a knuckle line. Nails never pass the tip."""
    out = []
    bx, by = base
    for i, l in enumerate(lengths):
        a = ang + (i - (len(lengths) - 1) / 2) * spread
        ox = bx + math.cos(ang + math.pi / 2) * (i - (len(lengths) - 1) / 2) * width * 0.9
        oy = by + math.sin(ang + math.pi / 2) * (i - (len(lengths) - 1) / 2) * width * 0.9
        tx, ty = ox + math.cos(a) * l, oy + math.sin(a) * l
        nx, ny = -math.sin(a) * width / 2, math.cos(a) * width / 2
        pts = [(ox + nx, oy + ny), (tx + nx * 0.9, ty + ny * 0.9), (tx + math.cos(a) * width * 0.45, ty + math.sin(a) * width * 0.45),
               (tx - nx * 0.9, ty - ny * 0.9), (ox - nx, oy - ny)]
        out.append(shape(pts, col, f"{key}{i}", w=w * 0.8))
    return "".join(out)


# ---------------------------------------------------------------- composition helpers
def g(content, tx=0.0, ty=0.0, rot=0.0, sc=1.0, px=0.0, py=0.0, op=1.0, sx=None):
    """Group placed so local pivot (px,py) lands at (tx,ty), rotated rot degrees, scaled."""
    sxv = sc if sx is None else sx
    t = f"translate({tx:.2f},{ty:.2f}) rotate({rot:.3f}) scale({sxv:.4f},{sc:.4f}) translate({-px:.2f},{-py:.2f})"
    o = f' opacity="{op}"' if op < 1 else ""
    return f'<g transform="{t}"{o}>{content}</g>'


def svg_doc(w, h, body, bg=None, vb=None):
    vb = vb or f"0 0 {w} {h}"
    b = f'<rect width="100%" height="100%" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{vb}">'
            f'{b}{body}</svg>')


def render(svg, path, w=None, h=None):
    with open(path + ".svg", "w") as f:
        f.write(svg)
    cmd = ["rsvg-convert", path + ".svg", "-o", path]
    if w:
        cmd += ["-w", str(w)]
    if h:
        cmd += ["-h", str(h)]
    subprocess.run(cmd, check=True)
    return path
