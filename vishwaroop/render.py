"""Render the 10-second scene: per-shot mp4s (whips inside), concat with stream copy."""
import os
import subprocess
import sys
import time

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from kit.finish import finish
import fx
import shots as SH

OUT = os.path.join(os.path.dirname(__file__), "out")
BUILD = os.path.join(os.path.dirname(__file__), "build")


def shot_of(f):
    for name, a, b in SH.SHOTS:
        if a <= f < b:
            return name, a, b
    raise ValueError(f)


def caption_at(f):
    cur = None
    for start, text in SH.CAPTIONS:
        if f >= start:
            cur = (start, text)
    return cur


def _shift(img, dx, dy):
    if abs(dx) < 0.5 and abs(dy) < 0.5:
        return img
    a = np.asarray(img.convert("RGB"))
    a = ndi.shift(a, (dy, dx, 0), order=1, mode="nearest")
    return Image.fromarray(a, "RGB").convert("RGBA")


def frame(f, with_caption=True):
    name, a, b = shot_of(f)
    t = (f - a) / SH.FPS
    can, post = SH.FUNCS[name](t, f)
    # whip out: last 3 frames of the shot; whip in: first 2 frames
    i_out = f - (b - 3)
    i_in = f - a
    wo, wi = post.get("whip_out"), post.get("whip_in")
    if wo and i_out >= 0:
        kind, d = wo
        k = (i_out + 1) / 3.0
        if kind == "blur":
            can = _shift(can, -d[0] * 160 * k * k, -d[1] * 160 * k * k)
            can = fx.blur_whip(can, 260 * k * k, d)
        else:
            can = fx.zoom_whip(can, 0.35 + 0.65 * k)
    if wi and i_in < 2:
        kind, d = wi
        k = (2 - i_in) / 2.0
        if kind == "blur":
            can = _shift(can, d[0] * 140 * k * k, d[1] * 140 * k * k)
            can = fx.blur_whip(can, 220 * k * k, d)
        else:
            can = fx.zoom_whip(can, 0.8 * k)
    if post.get("tint"):
        can = fx.flash_tint(can, post["tint"])
    img = finish(can, t=f / SH.FPS, frame=f)
    if with_caption:
        c = caption_at(f)
        if c:
            start, text = c
            img = fx.caption(img, text, y=SH.CAPTION_Y[name], dim=(f - start) < 3)
    return img


def render_shot(name, a, b):
    d = os.path.join(BUILD, "frames", name)
    os.makedirs(d, exist_ok=True)
    for f in range(a, b):
        fn = os.path.join(d, f"{f:04d}.png")
        if os.path.exists(fn):
            continue
        frame(f).save(fn + ".tmp.png", compress_level=1)
        os.replace(fn + ".tmp.png", fn)
    mp4 = os.path.join(BUILD, f"{name}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(SH.FPS), "-start_number", str(a), "-i",
                    os.path.join(d, "%04d.png"), "-frames:v", str(b - a), "-c:v", "libx264", "-crf", "17", "-preset", "slow",
                    "-pix_fmt", "yuv420p", "-r", str(SH.FPS), mp4], check=True)
    return mp4


def render_all(names=None):
    mp4s = []
    for name, a, b in SH.SHOTS:
        if names and name not in names:
            mp4s.append(os.path.join(BUILD, f"{name}.mp4"))
            continue
        t0 = time.time()
        mp4s.append(render_shot(name, a, b))
        print(name, f"{time.time() - t0:.1f}s", flush=True)
    lst = os.path.join(BUILD, "concat.txt")
    with open(lst, "w") as fh:
        for m in mp4s:
            fh.write(f"file '{m}'\n")
    final = os.path.join(OUT, "vishwaroop_test_10s.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    "-movflags", "+faststart", final], check=True)
    return final


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        fs = [int(x) for x in sys.argv[2:]]
        os.makedirs(os.path.join(BUILD, "dev"), exist_ok=True)
        ims = [frame(f) for f in fs]
        w = 360
        sheet = Image.new("RGB", (w * len(ims), 640), "white")
        for i, im in enumerate(ims):
            sheet.paste(im.resize((w, 640), Image.LANCZOS), (i * w, 0))
            im.save(os.path.join(BUILD, "dev", f"still_{fs[i]:04d}.png"))
        sheet.save(os.path.join(BUILD, "dev", "stills.png"))
    else:
        print(render_all(sys.argv[1:] or None))
