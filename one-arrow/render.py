"""Render stills, the contact sheet, and the video (one mp4 per shot, joined with the concat demuxer)."""
import math
import os
import subprocess
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import functools

import engine as E
import shots as X

PUSH = 12 / 30     # the outgoing shot's push (or pull) toward its match shape
SETTLE = 14 / 30   # the incoming shot's move from the matched framing into its own
SPOT = (540, 860)  # where the matched shape sits on screen at the cut (clear of the caption)

# Match cuts: the outgoing shot pushes in (or pulls out) on a shape; the next shot opens on a matching shape at
# the same screen position and size, then pushes/pulls into its own framing. A straight cut on matching shapes.
MATCH = {
    0: dict(a="face", b="face", zf=3.0),     # Ravana's laughing face  -> Rama's face (push in, keeps pushing)
    1: dict(a="fist", b="fist", zf=2.0),     # Rama's fist on the bow  -> Ravana's raised fist (push in, pull out)
    2: dict(a="plate", b="plate", zf=1.5),   # Ravana's chest plate    -> the same plate in the insert (push)
    3: dict(a="plate", b="plate", zf=0.75),  # the cracked plate        -> the falling Ravana's plate (pull out)
}


def shot_state(i, t):
    X.MARKS.clear()
    res = X.SHOTS[i].fn(t)
    return res, dict(X.MARKS)


def raw(i, t, cam_over=None):
    (bg, fg, cam, ref, blur, post), _ = shot_state(i, t)
    img = E.compose(bg, fg, cam_over or cam, ref, blur)
    if post:
        img = post(img)
    return img


def lerp_cam(cam, mark, z_to, spot, u):
    """Blend from the shot's own camera (u=0) to a camera that puts `mark` at screen `spot` at zoom z_to (u=1).
    Zoom moves in log space and the mark's screen position glides, so the move reads as one camera push."""
    x, y, z, r = cam
    zz = math.exp(math.log(z) + (math.log(z_to) - math.log(z)) * u)
    ox, oy = (mark[0] - x) * z, (mark[1] - y) * z              # mark's screen offset from centre now
    tx, ty = spot[0] - E.W / 2, spot[1] - E.H / 2               # wanted offset at the cut
    sx, sy = ox + (tx - ox) * u, oy + (ty - oy) * u
    return (mark[0] - sx / zz, mark[1] - sy / zz, zz, r * (1 - u))


def end_state(i):
    """Camera and on-screen size of the match shape on the outgoing shot's last frame."""
    sh = X.SHOTS[i]
    t = sh.dur - 1 / E.FPS
    (_, _, cam, _, _, _), mk = shot_state(i, t)
    m = MATCH[i]
    x, y, s = mk[m["a"]]
    z_end = cam[2] * m["zf"]
    return s * z_end


def frame(i, t):
    """Finished frame of shot i at local time t. Ends with a push on the match shape; starts on the matching shape
    framed identically, then moves into its own framing. Straight cut in between: no dissolve, no effect."""
    sh = X.SHOTS[i]
    (bg, fg, cam, ref, blur, post), mk = shot_state(i, t)
    over = None
    if i in MATCH and t > sh.dur - PUSH:
        m = MATCH[i]
        u = min(1.0, (t - (sh.dur - PUSH)) / (PUSH - 1 / E.FPS))
        u = E.ease(u) * 0.5 + u * u * 0.5                       # starts gently, still moving at the cut
        over = lerp_cam(cam, mk[m["a"]], cam[2] * m["zf"], SPOT, u)
    elif i - 1 in MATCH and t < SETTLE:
        if "_end" not in MATCH[i - 1]:
            MATCH[i - 1]["_end"] = end_state(i - 1)
        m = MATCH[i - 1]
        x, y, s = mk[m["b"]]
        size_px = m["_end"] * (1.04 if m["zf"] > 1 else 0.96)   # carry the motion one step on
        z0 = size_px / s
        u = 1 - t / SETTLE
        u = u * u * (3 - 2 * u) * 0.5 + u * 0.5
        over = lerp_cam(cam, (x, y), z0, SPOT, u)
    img = E.compose(bg, fg, over or cam, ref, blur)
    if post:
        img = post(img)
    gt = X.STARTS[i] + t
    img = E.finish_frame(img, gt)
    return E.caption(img, gt)


def build():
    for m in ("night", "dawn"):
        E.build_layers(m)


def stills(times, path="out/contact_sheet.png"):
    build()
    ims = []
    for i, t in times:
        t0 = time.time()
        im = frame(i, t)
        im.save(f"out/still_s{i + 1}.png")
        ims.append(im)
        print(f"still s{i + 1} t={t} {time.time() - t0:.1f}s", flush=True)
    return ims


def contact(ims, notes, path="out/contact_sheet.png"):
    tw, th = 432, 768
    sheet = Image.new("RGB", (40 + len(ims) * (tw + 30), th + 420), (244, 228, 192))
    d = ImageDraw.Draw(sheet)
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 30)
    F2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19)
    d.text((40, 20), "ONE ARROW — contact sheet (one still per shot)", font=F, fill=(23, 11, 8))
    for k, (im, note) in enumerate(zip(ims, notes)):
        x = 40 + k * (tw + 30)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, 80))
        y = 80 + th + 14
        for line in note.split("\n"):
            d.text((x, y), line, font=F2, fill=(23, 11, 8))
            y += 25
    sheet.save(path)


def video(out="out/one_arrow.mp4"):
    build()
    os.makedirs("out/shots", exist_ok=True)
    files = []
    for i, sh in enumerate(X.SHOTS):
        n = int(round(sh.dur * E.FPS))
        fn = f"out/shots/s{i + 1}.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                              "-s", f"{E.W}x{E.H}", "-r", str(E.FPS), "-i", "-", "-c:v", "libx264", "-crf", "17",
                              "-preset", "medium", "-pix_fmt", "yuv420p", fn], stdin=subprocess.PIPE)
        t0 = time.time()
        for f in range(n):
            im = frame(i, f / E.FPS)
            p.stdin.write(np.asarray(im.convert("RGB")).tobytes())
        p.stdin.close()
        p.wait()
        print(f"shot {i + 1}: {n} frames in {time.time() - t0:.0f}s", flush=True)
        files.append(fn)
    with open("out/shots/list.txt", "w") as f:
        for fn in files:
            f.write(f"file '{os.path.basename(fn)}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "out/shots/list.txt",
                    "-c", "copy", out], check=True)
    print("wrote", out)


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    if sys.argv[1:] == ["video"]:
        video()
    else:
        times = [(0, 1.45), (1, 1.5), (2, 1.75), (3, 0.42), (4, 1.95)]
        notes = [
            "1  WIDE  0.0–2.2s\nRavana (chariot): neutral→smug→\nten heads laugh in a wave\nVanaras flinch (reaction)\nCam: slow push-in, drift",
            "2  CLOSE-UP  2.2–4.4s\nRama: neutral→blink→focus\nnocks, draws to the cheek\nLakshmana blurred behind\nCam: drift, punch-in on glint",
            "3  MEDIUM  4.4–6.6s\nRavana: anger, fist up,\nchest heaving → shock,\nrecoil, hands fly up\nArrow streaks in · Cam: push",
            "4  INSERT  6.6–7.7s\nArrow hits the gold plate:\nflash, cracks branch, sparks\nCam: snap zoom + shake",
            "5  WIDE  7.7–10.0s\nRavana topples, heads droop\none by one; Lakshmana +\nvanaras cheer; Rama joy\nNight→dawn · Cam: pull-out",
        ]
        contact(stills(times), notes)
