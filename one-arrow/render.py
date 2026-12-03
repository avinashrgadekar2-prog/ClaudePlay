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

ZT = 9 / 30   # zoom-through: frames pushing in at the end of a shot, and pulling out at the start of the next
GOLD_RGB = (226, 164, 42)

# Each seam is hidden inside a flat gold area that fills the whole frame on both sides of the cut.
# (shot, local time, guessed world point, search zoom): the exact point is found by find_anchor().
SEAMS = {
    0: dict(a=(0, 2.2, (1241, 1119), 3.0), b=(1, 0.0, (1124, 1583), 2.0)),    # Ravana's belt  -> Rama's quiver
    1: dict(a=(1, 2.2, (1690, 1496), 2.5), b=(2, 0.0, (1240, 1892), 2.0)),    # arrowhead      -> Ravana's belt
    2: dict(a=(2, 2.2, (1260, 1742), 2.5), b=(3, 0.0, (1200, 1204), 1.2)),    # chest plate    -> chest plate
    3: dict(a=(3, 1.1, (1200, 1204), 1.2), b=(4, 0.0, (1300, 1144), 4.0)),    # cracked plate  -> falling plate
}
ANCHORS = {}


def raw(i, t, cam_over=None):
    bg, fg, cam, ref, blur, post = X.SHOTS[i].fn(t)
    img = E.compose(bg, fg, cam_over or cam, ref, blur)
    if post:
        img = post(img)
    return img


def find_anchor(i, t, guess, zs, win=260):
    """The gold point farthest from any line near `guess`, and the zoom at which gold fills the frame."""
    from scipy.ndimage import distance_transform_edt
    _, _, cam, _, _, _ = X.SHOTS[i].fn(t)
    img = np.asarray(raw(i, t, (guess[0], guess[1], zs, cam[3])).convert("RGB")).astype(int)
    gold = (np.abs(img - np.array(GOLD_RGB)).sum(2) < 40)
    dist = distance_transform_edt(gold)
    cy, cx = E.H // 2, E.W // 2
    box = dist[cy - win:cy + win, cx - win:cx + win]
    py, px = np.unravel_index(np.argmax(box), box.shape)
    r_px = box[py, px]
    # undo the camera (rotation included) to get the world point
    dx, dy = px - win, py - win
    rr = math.radians(-cam[3])
    wx = guess[0] + (dx * math.cos(rr) - dy * math.sin(rr)) / zs
    wy = guess[1] + (dx * math.sin(rr) + dy * math.cos(rr)) / zs
    z_fill = zs * math.hypot(E.W / 2, E.H / 2) / max(r_px - 3, 1) * 1.08
    return (wx, wy), z_fill, r_px


def anchors():
    if ANCHORS:
        return ANCHORS
    for k, sd in SEAMS.items():
        for side in ("a", "b"):
            i, t, guess, zs = sd[side]
            t = min(t, X.SHOTS[i].dur - 1e-3)
            pt, zf, r = find_anchor(i, t, guess, zs)
            ANCHORS[(k, side)] = (pt, zf)
            print(f"seam {k}{side}: shot {i + 1} at {pt[0]:.1f},{pt[1]:.1f}  clear r={r:.0f}px  fill zoom {zf:.1f}",
                  flush=True)
    return ANCHORS


def zoom_cam(cam, anchor, z_fill, u):
    """u: 0 = the shot's own camera, 1 = filled with gold at the anchor. Zoom is interpolated in log space;
    the anchor glides to the frame centre in screen space so it never leaves the frame."""
    x, y, z, r = cam
    zz = math.exp(math.log(z) + (math.log(z_fill) - math.log(z)) * u)
    ox, oy = (anchor[0] - x) * z, (anchor[1] - y) * z      # anchor's screen offset under the shot's camera
    k = 1 - u
    return (anchor[0] - ox * k / zz, anchor[1] - oy * k / zz, zz, r * k)


def frame(i, t):
    """Finished frame of shot i at local time t. Ends push into gold; starts pull out of gold. No dissolve."""
    sh = X.SHOTS[i]
    A = anchors()
    cam = X.SHOTS[i].fn(t)[2]
    over = None
    if i in SEAMS and t > sh.dur - ZT:                      # push in to fill
        pt, zf = A[(i, "a")]
        u = (t - (sh.dur - ZT)) / ZT                       # reaches 1 on the shot's last frame
        u = min(1.0, u * ZT / (ZT - 1 / E.FPS))
        over = zoom_cam(cam, pt, zf, u ** 2)               # accelerate in
    elif i - 1 in SEAMS and t < ZT:                         # pull out of fill
        pt, zf = A[(i - 1, "b")]
        u = 1 - t / ZT
        over = zoom_cam(cam, pt, zf, u ** 2)               # decelerate out
    img = raw(i, t, over)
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
