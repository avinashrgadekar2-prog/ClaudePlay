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

TRANS = 8 / 30   # dissolve length, inside the outgoing shot's file
SETTLE = 0.35    # how long the incoming camera takes to reach its own framing

# Match points (world coords of each shot): the outgoing camera pushes toward a_anchor; the incoming shot opens
# framed on b_anchor at b_start zoom and carries the same motion on into its own framing.
MATCH = {
    0: dict(a_anchor=(1200, 834), zf=1.22, b_anchor=(1156, 1342), b_start=0.88),     # Ravana's face -> Rama's face
    1: dict(a_anchor=(1704, 1496), zf=1.16, b_anchor=(1200, 1560), b_start=0.9),    # arrowhead -> Ravana's face
    2: dict(a_anchor=(1226, 1740), zf=1.6, b_anchor=(1200, 1204), b_start=0.86),   # chest plate -> same plate
    3: dict(a_anchor=(1200, 1204), zf=0.86, b_anchor=(1300, 1144), b_start=1.14),   # pull out from the plate
}


def raw(i, t):
    bg, fg, cam, ref, blur, post = X.SHOTS[i].fn(max(t, -TRANS))
    x, y, z, r = cam
    sh = X.SHOTS[i]
    # outgoing: in the last TRANS seconds push (or pull) toward the match point, ease-in so velocity is continuous
    if i in MATCH and t > sh.dur - TRANS:
        m = MATCH[i]
        u = E.ease((t - (sh.dur - TRANS)) / TRANS)
        z *= 1 + (m["zf"] - 1) * u
        x += (m["a_anchor"][0] - x) * 0.6 * u
        y += (m["a_anchor"][1] - y) * 0.6 * u
    # incoming: opens on the match point and settles into its own framing
    if i - 1 in MATCH and t < SETTLE:
        m = MATCH[i - 1]
        e = E.ease((t + TRANS) / (TRANS + SETTLE))
        z *= m["b_start"] + (1 - m["b_start"]) * e
        x = m["b_anchor"][0] + (x - m["b_anchor"][0]) * e
        y = m["b_anchor"][1] + (y - m["b_anchor"][1]) * e
    img = E.compose(bg, fg, (x, y, z, r), ref, blur)
    if post:
        img = post(img)
    return img


def frame(i, t):
    """Finished frame of shot i at local time t; its last TRANS seconds dissolve into the next shot,
    whose clock is already running (negative local time), so nothing freezes."""
    sh = X.SHOTS[i]
    tail = sh.dur - t
    if i + 1 < len(X.SHOTS) and tail <= TRANS:
        u = E.ease(1 - tail / TRANS)
        img = Image.blend(raw(i, t), raw(i + 1, t - sh.dur), u)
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
