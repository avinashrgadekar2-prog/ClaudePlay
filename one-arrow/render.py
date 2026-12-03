"""Render stills, the contact sheet, and the video (one mp4 per shot, joined with the concat demuxer)."""
import math
import os
import subprocess
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import engine as E
import shots as X

TRANS = 0.2   # match-cut zoom length, inside the outgoing shot's file


def enter_factor(i, t):
    """Incoming shot starts zoomed and settles: push-in continues (0.75 -> 1) or pull-out continues (1.35 -> 1)."""
    if i == 0 or t >= TRANS:
        return 1.0
    start = 0.75 if X.SHOTS[i].enter == "push" else 1.35
    return start + (1 - start) * E.ease(t / TRANS)


def raw(i, t, zf=1.0):
    bg, fg, cam, ref, blur, post = X.SHOTS[i].fn(t)
    x, y, z, r = cam
    z *= enter_factor(i, t) * zf
    img = E.compose(bg, fg, (x, y, z, r), ref, blur)
    if post:
        img = post(img)
    return img


def zoom_blur(img, amt):
    """Cheap radial zoom blur for the match-cut whips."""
    if amt <= 0.01:
        return img
    a = np.asarray(img).astype(np.float32)
    acc = a.copy()
    n = 5
    for k in range(1, n):
        s = 1 + amt * 0.06 * k
        w, h = int(E.W * s), int(E.H * s)
        im = img.resize((w, h), Image.BILINEAR).crop(((w - E.W) // 2, (h - E.H) // 2, (w - E.W) // 2 + E.W,
                                                     (h - E.H) // 2 + E.H))
        acc += np.asarray(im).astype(np.float32)
    return Image.fromarray((acc / n).clip(0, 255).astype(np.uint8))


def frame(i, t):
    """Finished frame of shot i at local time t, including the outgoing whip in its last TRANS seconds."""
    sh = X.SHOTS[i]
    tail = sh.dur - t
    if i + 1 < len(X.SHOTS) and tail < TRANS:
        u = 1 - tail / TRANS
        nxt = X.SHOTS[i + 1]
        zf = 1 + 0.5 * E.ease(u) if nxt.enter == "push" else 1 - 0.3 * E.ease(u)
        a = raw(i, t, zf)
        b = raw(i + 1, 0.0)
        img = Image.blend(a, b, E.ease(u))
        img = zoom_blur(img, math.sin(math.pi * u) * 1.5)
    else:
        img = raw(i, t)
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
