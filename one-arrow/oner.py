"""One Arrow as a single continuous shot (a oner).

Everyone stands in one world the whole time. Scenes change only through camera moves: pushes, pulls and pans
that carry straight on from one beat to the next. There are no cuts. The camera follows a spline through keyframes
(x, y, log zoom) with continuous velocity, so it never stops and never jumps.

    python3 oner.py stills      -> out/oner_check.png (frames across the timeline)
    python3 oner.py video       -> out/one_arrow.mp4 (rendered in parallel chunks, joined with stream copy)
"""
import math
import os
import subprocess
import sys
import time
from multiprocessing import Pool

import numpy as np
from PIL import Image

import engine as E
import shots as X
import rama as R
import ravana as V
import allies as A
import rig
from engine import snap, ease, keys, pick
from kit import g

DUR = 10.0
N = int(DUR * E.FPS)
REF = (1300, 1300)

# ---------------------------------------------------------------- staging (one world, fixed marks)
RV, SV = (1550.0, 1470.0), 0.8      # Ravana's feet on the chariot deck
RA, SA = (560.0, 1640.0), 0.8       # Rama
LK, SL = (880.0, 1735.0), 0.72      # Lakshmana, in front of Rama, below the line of the arrow
CHARIOT = (RV[0] - 110 * SV, RV[1] + 122 * SV)

ORDER = [0, 5, 1, 6, 2, 7, 3, 8, 4]
CHEEK = (-70.0, -728.0)

T_RAISE, T_NOCK, T_DRAW = 2.55, 2.8, 2.85     # Rama
T_ANGER, T_FIST = 3.9, 4.15                   # Ravana
T_REL = 5.62                                  # the release
T_SEE = 6.25                                  # Ravana sees it coming
T_HIT = 6.62                                  # impact
T_FALL, T_LAND = 7.7, 8.5
T_DAWN = 8.6


def wpt(root, sc, p, rot=0.0):
    return X.world(root, sc, p, rot)


# ---------------------------------------------------------------- Rama
def rama_pose(t):
    """(expr, af, ab, hb, head_rot, nock, breathe)."""
    expr = pick(t, [(0, "neutral"), (1.3, "blink"), (1.38, "neutral"), (2.7, "blink"), (2.78, "focus"),
                    (3.4, "blink"), (3.48, "focus"), (4.5, "blink"), (4.58, "focus"), (T_REL, "focus"),
                    (8.2, "joy"), (9.3, "blink"), (9.38, "joy")])
    af = keys(t, [(0, (-14.0, -18.0)), (T_RAISE, (-88.0, -2.0))])
    if t >= 7.2:
        k = ease((t - 7.2) / 0.8)
        af = (-88 + (-14 + 88) * k, -2 + (-18 + 2) * k)
    nock = T_NOCK <= t < T_REL
    _, _, wf = rig.arm(R, R.SH_F, -88, -2, "f")
    grip = (wf[0] + 16, wf[1])
    start = (grip[0] - 120, grip[1] - 6)
    if t < T_NOCK:
        ab, hb = (8.0, 6.0), "open"
    elif t < T_REL:
        u = ease((t - T_DRAW) / 0.7)
        trem = math.sin(t * 40) * 1.2 * u
        tgt = (start[0] + (CHEEK[0] - start[0]) * u, start[1] + (CHEEK[1] - start[1]) * u + trem)
        ab, hb = X.ik((R.SH_B[0], R.SH_B[1]), tgt, R.UA, R.FA, sign=-1), "pinch"
    else:
        # the release: the string hand flies back past the cheek and opens, on a spring
        k = min(1.25, snap(t - T_REL, amp=0.3))
        back = (CHEEK[0] - 70 * k, CHEEK[1] - 20 * k)
        ab, hb = X.ik((R.SH_B[0], R.SH_B[1]), back, R.UA, R.FA, sign=-1), "open"
        if t >= 7.2:
            k2 = ease((t - 7.2) / 0.8)
            ab = (ab[0] + (8 - ab[0]) * k2, ab[1] + (6 - ab[1]) * k2)
    head_rot = keys(t, [(0, 0.0), (T_RAISE, -4.0), (T_REL, -1.0), (8.2, 3.0)])
    still = 1 - ease((t - 3.6) / 0.2) + ease((t - T_REL) / 0.3)
    breathe = math.sin(t * 2.2) * 3 * min(1.0, still)
    return expr, af, ab, hb, head_rot, nock, breathe


def rama_draw(t, lw):
    expr, af, ab, hb, head_rot, nock, breathe = rama_pose(t)
    glint = 1.0 if (t * 8) % 2 < 1.4 else 0.0
    fig, grip, wb = X.drawn(lw, X.rama_fig, expr, af, ab, hb, head_rot, 0.6 + 0.4 * math.sin(t * 3),
                            0.5 + 0.5 * math.sin(t * 2.6), X.q(breathe, 1), nock, nock, glint)
    return fig, grip, wb


def _release_geometry():
    """Arrow at full draw, in world coords: nock, direction, tip."""
    t = T_REL - 1 / E.FPS
    expr, af, ab, hb, head_rot, nock, breathe = rama_pose(t)
    _, grip, wb = X.rama_fig(expr, af, ab, hb, head_rot, 0.6, 0.5, X.q(breathe, 1), True, True, 1.0)
    ang = math.atan2(grip[1] - wb[1], grip[0] - wb[0])
    nock_w = wpt(RA, SA, wb)
    return nock_w, ang


NOCK_W, ANG = _release_geometry()
PLATE_W = wpt(RV, SV, (0, -560))
DIRX, DIRY = math.cos(ANG), math.sin(ANG)


def arrow_tip(t):
    """World position of the flying arrow's tip (release -> plate)."""
    tip0 = (NOCK_W[0] + (440 + 44) * SA * DIRX, NOCK_W[1] + (440 + 44) * SA * DIRY)
    tip1 = (PLATE_W[0] + 14 * SV, PLATE_W[1])
    u = min(1.0, max(0.0, (t - T_REL) / (T_HIT - T_REL)))
    u = u * (0.85 + 0.15 * u)          # leaves fast, a touch faster still
    return tip0[0] + (tip1[0] - tip0[0]) * u, tip0[1] + (tip1[1] - tip0[1]) * u, tip0, tip1


FLIGHT_ANG = math.degrees(math.atan2(arrow_tip(T_HIT)[3][1] - arrow_tip(T_HIT)[2][1],
                                     arrow_tip(T_HIT)[3][0] - arrow_tip(T_HIT)[2][0]))


# ---------------------------------------------------------------- Ravana
def ravana_draw(t, lw):
    laugh = 1.1 <= t < T_ANGER
    angry = T_ANGER <= t < T_SEE
    shock = t >= T_SEE
    fallen = t >= T_FALL
    if t < T_ANGER:
        main = pick(t, [(0, "neutral"), (0.4, "smug"), (0.75, "fall"), (0.82, "smug"), (2.6, "fall"),
                        (2.68, "smug")])
    else:
        main = pick(t, [(T_ANGER, "anger"), (4.9, "fall"), (4.97, "anger"), (T_SEE, "shock"),
                        (T_FALL + 0.15, "fall")])
    side, wob = [], []
    for i in range(9):
        o = ORDER.index(i)
        if t < T_ANGER:
            on = laugh and t >= 1.1 + 0.06 * o
            side.append("smug" if (on or t >= 0.5) else "neutral")
            b = -abs(math.sin((t - 1.1) * 16 + i)) * 10 if on else math.sin(t * 3 + i) * 3
            wob.append((0, X.q(b, 2), 0))
        elif not fallen:
            side.append("shock" if t >= T_SEE + 0.03 * o else "anger")
            wob.append((0, X.q(math.sin(t * 9 + i) * 4, 2), 0))
        else:
            t0 = T_FALL - 0.1 + 0.07 * o
            side.append("fall" if t >= t0 else "shock")
            k = min(1.2, snap(t - t0)) if t >= t0 else 0
            wob.append((0, X.q(14 * k, 2), X.q(22 * k * (-1 if V.SIDE[i][0] < 0 else 1), 2)))
    af = keys(t, [(0, (-35.0, 92.0)), (T_FIST, (-150.0, -30.0)), (T_SEE, (-118.0, -48.0))])
    ab = keys(t, [(0, (35.0, -92.0)), (T_FIST, (30.0, -70.0)), (T_SEE, (122.0, 46.0))])
    if laugh:
        head_rot = -6.0 * min(1, snap(t - 1.1))
        head_dy = -abs(math.sin((t - 1.1) * 16)) * 8
        heave = 0.012 * abs(math.sin((t - 1.1) * 16))
    elif angry:
        a = t - T_ANGER
        head_rot = keys(a, [(0, -6.0), (0.3, -5.0), (0.75, 5.0), (1.2, -3.0), (1.7, 4.0)])
        head_dy = keys(a, [(0, 0.0), (0.05, 10.0)])
        heave = 0.018 * abs(math.sin(a * 7)) if a > 0.3 else 0.0
    elif shock and not fallen:
        head_rot, head_dy, heave = -8.0 * min(1.2, snap(t - T_SEE)), -16.0, 0.0
    else:
        head_rot, head_dy, heave = 0.0, 0.0, 0.0
    if t < 1.1:
        head_rot, head_dy, heave = 0.0, math.sin(t * 2.5) * 2, 0.006 * math.sin(t * 2.5)
    crack = ease((t - T_HIT) / 0.25) if t >= T_HIT else 0.0
    rv = X.drawn(lw, X.ravana_fig, main, side, af, ab, head_dy, head_rot, wob, crack, X.q(heave, 0.002))
    if t >= T_HIT:
        vib = 3 * math.exp(-6 * (t - T_HIT)) * math.sin(60 * t)
        rv += g(X.drawn(lw, R.arrow, length=440, lit=t < 8.0), 0, -560, FLIGHT_ANG + vib, 1, 440 + 30, 0)
    # recoil at the hit, then the fall (pivot at the feet), with a bounce on landing
    rot = 0.0
    if t >= T_HIT:
        rot = 4.0 * min(1.2, snap(t - T_HIT))
    if fallen:
        u = min(1.0, (t - T_FALL) / (T_LAND - T_FALL))
        rot = 4 + 76 * u ** 2.2
        if t > T_LAND:
            rot = 80 + 5 * math.exp(-6 * (t - T_LAND)) * math.sin(22 * (t - T_LAND))
    jolt = 22 * snap(t - T_HIT) * math.exp(-5 * (t - T_HIT)) if t >= T_HIT and not fallen else 0.0
    return rv, rot, jolt


def lak_draw(t, lw):
    expr = pick(t, [(0, "neutral"), (1.25, "shock"), (1.9, "neutral"), (3.2, "shock"), (3.9, "neutral"),
                    (T_REL + 0.1, "shock"), (7.95, "joy")])
    cheer = keys(t, [(0, 0.0), (7.95, 1.0)])
    return X.drawn(lw, X.lak_fig, expr, X.q(min(cheer, 1.0), 0.05))


# ---------------------------------------------------------------- camera
def _fall_pt(t):
    u = min(1.0, (t - T_FALL) / (T_LAND - T_FALL))
    p = wpt(RV, SV, (0, -520), 4 + 76 * u ** 2.2)
    return p[0], p[1] + 60


def _cam_keys():
    rf = wpt(RV, SV, (0, -735))                 # Ravana's face
    af = wpt(RA, SA, (4, -778))                 # Rama's face
    tipd = (NOCK_W[0] + 484 * SA * DIRX, NOCK_W[1] + 484 * SA * DIRY)   # arrowhead at full draw
    fist = wpt(RV, SV, (150, -980))             # raised fist, roughly
    pl = PLATE_W
    trk = lambda tt, lead, z: (arrow_tip(tt)[0] + lead, arrow_tip(tt)[1] + 40, z)
    return [
        (0.0, 1150, 1170, 0.66),        # wide: Lanka burning, both armies
        (1.0, 1420, 1030, 0.98),        # push toward Ravana
        (1.9, rf[0], rf[1] + 40, 2.1),  # on the laughing face
        (2.25, 1080, 1000, 1.0),        # pan across the field, easing out a little
        (2.68, af[0] + 20, af[1] + 10, 3.0),     # Rama's face
        (3.2, 660, 1090, 1.45),         # pull back: the draw, Lakshmana beside him
        (3.85, tipd[0] - 30, tipd[1], 2.6),       # push on the arrowhead
        (4.2, 1260, 1000, 1.05),        # pan back across
        (4.6, rf[0], (rf[1] + fist[1]) / 2 + 80, 1.45),   # Ravana roars, fist up
        (5.15, rf[0] + 20, rf[1] + 60, 1.75),     # creeping in on the roar
        (5.42, 1150, 1020, 1.08),       # pan to Rama
        (5.68, NOCK_W[0] + 120, NOCK_W[1] + 20, 1.55),   # the release
        (6.0, *trk(6.0, 140, 1.4)),     # ride with the arrow
        (6.35, *trk(6.35, 120, 1.5)),
        (T_HIT, pl[0], pl[1], 2.6),     # into the plate
        (7.45, pl[0] + 10, pl[1], 2.85),
        (8.15, *_fall_pt(8.15), 1.25), # pull out, riding the fall
        (9.05, 1420, 1090, 0.78),
        (10.0, 1410, 1052, 0.56),       # wide: dawn, all of them
    ]


CAM_KEYS = _cam_keys()


def _spline(t, ks):
    """Catmull-Rom (non-uniform tangents) through (t, x, y, log z): continuous velocity, never stops."""
    ts = [k[0] for k in ks]
    vs = [(k[1], k[2], math.log(k[3])) for k in ks]
    i = max(0, min(len(ks) - 2, next((j for j in range(len(ts) - 1) if ts[j] <= t < ts[j + 1]), len(ts) - 2)))

    def tan(j):
        a, b = max(0, j - 1), min(len(ks) - 1, j + 1)
        return [(vs[b][c] - vs[a][c]) / (ts[b] - ts[a]) for c in range(3)]
    t0, t1 = ts[i], ts[i + 1]
    h = t1 - t0
    s = min(1.0, max(0.0, (t - t0) / h))
    m0, m1 = tan(i), tan(i + 1)
    h00, h10, h01, h11 = 2 * s**3 - 3 * s**2 + 1, s**3 - 2 * s**2 + s, -2 * s**3 + 3 * s**2, s**3 - s**2
    out = [h00 * vs[i][c] + h10 * h * m0[c] + h01 * vs[i + 1][c] + h11 * h * m1[c] for c in range(3)]
    return out[0], out[1], math.exp(out[2])


def camera(t):
    x, y, z = _spline(t, CAM_KEYS)
    r = 0.4 * math.sin(t * 0.9)
    if t >= T_HIT:
        dt = t - T_HIT
        sh = 26 * math.exp(-7 * dt) * math.sin(80 * t)
        x, y, r = x + sh / z, y + 0.6 * sh / z, r + sh * 0.05
        z *= 1 + 0.12 * (snap(dt) - 1) * math.exp(-2 * dt) + 0.06 * (1 - math.exp(-6 * dt)) * math.exp(-1.5 * dt)
    return (x, y, z, r)


# ---------------------------------------------------------------- the frame
def scene(t):
    cam = camera(t)
    z = cam[2]
    lw = lambda sc: X.q(sc * z, 0.1)
    # Ravana + chariot + arrow
    rv, rot, jolt = ravana_draw(t, lw(SV))
    root = (RV[0] + jolt, RV[1])
    ch = X.drawn(lw(SV), V.chariot)
    chars = X.at(rv, root[0], root[1], SV, rot) + X.at(ch, CHARIOT[0], CHARIOT[1], SV)
    if t >= T_LAND - 0.05:
        chars += X.dust(root[0] + 760 * SV, root[1] + 10, t - T_LAND, s=0.9)
    if t >= T_HIT:
        chars += X.sparks(PLATE_W[0] + jolt, PLATE_W[1], t - T_HIT, s=1.3)
    # Rama, Lakshmana
    fig, _, _ = rama_draw(t, lw(SA))
    lk = lak_draw(t, lw(SL))
    chars += X.at(fig, RA[0], RA[1], SA) + X.at(lk, LK[0], LK[1], SL)
    # the arrow in flight
    if T_REL <= t < T_HIT:
        tx, ty, tip0, _ = arrow_tip(t)
        d = math.hypot(tx - tip0[0], ty - tip0[1]) + 484 * SA
        trail = min(1.0, (t - T_REL) / 0.15)
        with E.line_weight(SA * z):
            chars += g(X.arrow_fly(d, 0, s=SA, trail=trail), NOCK_W[0], NOCK_W[1], FLIGHT_ANG)
    # vanaras in the foreground: flinch at the laugh, cheer at the fall
    flinch = keys(t, [(0, 0.0), (1.2, 1.0), (3.9, 0.0)], "ease")
    bob = lambda ph: math.sin(t * 4 + ph) * 4
    jump = lambda ph, t0: -abs(math.sin((t - t0) * 9 + ph)) * 16 if t >= t0 else 0
    v1 = X.drawn(0.85, A.vanara, "cheer" if t >= 7.9 else "idle", "va1", -1)
    v2 = X.drawn(0.85, A.vanara, "cheer" if t >= 8.02 else "idle", "va2", 1)
    front = (X.at(v1, 760, 1820 + bob(0) + 12 * flinch + jump(1, 7.9), 0.85, 8 * flinch)
             + X.at(v2, 1930, 1850 + bob(1.5) + 12 * flinch + jump(2, 8.02), 0.85, -8 * flinch))
    # set: night, dawn breaking at the end
    dawn = ease((t - T_DAWN) / 0.8)
    bg = E.set_items("night", t)
    fgl = E.layer_img("night", "fg")
    if dawn > 0:
        bg += [(k, f'<g opacity="{dawn:.3f}">{s}</g>') for k, s in E.set_items("dawn", t)]
        fgl += f'<g opacity="{dawn:.3f}">{E.layer_img("dawn", "fg")}</g>'
    bg.append(("fg", fgl))
    blur = 10 * ease((z - 1.15) / 1.2)
    post = None
    if T_HIT <= t < T_HIT + 0.2:
        post = lambda im: X.flash(im, 0.65 * math.exp(-22 * (t - T_HIT)))
    return bg, [("chars", chars), ("fg", front)], cam, blur, post


def frame(t):
    bg, fg, cam, blur, post = scene(t)
    img = E.compose(bg, fg, cam, REF, blur)
    if post:
        img = post(img)
    img = E.finish_frame(img, t)
    return E.caption(img, t)


# ---------------------------------------------------------------- output
def _chunk(args):
    k, f0, f1 = args
    fn = f"out/oner/c{k:02d}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{E.W}x{E.H}", "-r", str(E.FPS), "-i", "-", "-c:v", "libx264", "-crf", "17",
                          "-preset", "medium", "-pix_fmt", "yuv420p", fn], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(np.asarray(frame(f / E.FPS).convert("RGB")).tobytes())
    p.stdin.close()
    p.wait()
    return fn


def video(out="out/one_arrow.mp4", workers=4, size=30):
    for m in ("night", "dawn"):
        E.build_layers(m)
    os.makedirs("out/oner", exist_ok=True)
    jobs = [(k, f, min(N, f + size)) for k, f in enumerate(range(0, N, size))]
    t0 = time.time()
    with Pool(workers) as pool:
        files = pool.map(_chunk, jobs, chunksize=1)
    with open("out/oner/list.txt", "w") as f:
        for fn in files:
            f.write(f"file '{os.path.basename(fn)}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "out/oner/list.txt",
                    "-c", "copy", out], check=True)
    print(f"wrote {out} in {time.time() - t0:.0f}s", flush=True)


def stills(ts, path="out/oner_check.png"):
    for m in ("night", "dawn"):
        E.build_layers(m)
    with Pool(4) as pool:
        ims = pool.map(frame, ts)
    tw, th = 270, 480
    sheet = Image.new("RGB", (len(ims) * tw, th))
    for i, im in enumerate(ims):
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (i * tw, 0))
    sheet.save(path)
    print("wrote", path)


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    if sys.argv[1:2] == ["video"]:
        video()
    else:
        ts = [float(a) for a in sys.argv[2:]] or [0.0, 1.0, 1.9, 2.25, 2.68, 3.2, 3.85, 4.2, 4.6, 5.3]
        stills(ts)
