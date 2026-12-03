"""Render: stills / contact sheet / the video (parallel chunks joined with stream copy)."""
import os
import subprocess
import sys
import time
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import engine as E
import film as Fm

N = int(round(Fm.T_END * E.FPS))


CAPS_SCREEN = [(Fm.screen(ts), txt) for ts, txt in Fm.CAPS]


def frame(t):
    bg, fg, cam, blur, fl = Fm.scene(Fm.story(t))
    img = E.compose(bg, fg, cam, blur)
    if fl > 0.005:
        a = np.asarray(img).astype(np.float32)
        img = Image.fromarray((a + (255 - a) * fl).clip(0, 255).astype(np.uint8))
    img = E.finish_frame(img, t)
    return E.caption(img, t, CAPS_SCREEN, Fm.T_END)


def _chunk(args):
    k, f0, f1 = args
    fn = f"out/chunks/c{k:03d}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{E.W}x{E.H}", "-r", str(E.FPS), "-i", "-", "-c:v", "libx264", "-crf", "17",
                          "-preset", "medium", "-pix_fmt", "yuv420p", fn], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(np.asarray(frame(f / E.FPS).convert("RGB")).tobytes())
    p.stdin.close()
    p.wait()
    return fn


def video(out="out/vishwaroopa.mp4", size=30):
    E.build_layers()
    os.makedirs("out/chunks", exist_ok=True)
    jobs = [(k, f, min(N, f + size)) for k, f in enumerate(range(0, N, size))]
    t0 = time.time()
    with Pool(4) as pool:
        files = []
        for i, fn in enumerate(pool.imap(_chunk, jobs)):
            files.append(fn)
            print(f"chunk {i + 1}/{len(jobs)} {time.time() - t0:.0f}s", flush=True)
    with open("out/chunks/list.txt", "w") as f:
        for fn in files:
            f.write(f"file '{os.path.basename(fn)}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "out/chunks/list.txt",
                    "-c", "copy", out], check=True)
    print(f"wrote {out} in {time.time() - t0:.0f}s", flush=True)


def stills(ts, path="out/check.png", cols=8):
    E.build_layers()
    with Pool(4) as pool:
        ims = pool.map(frame, ts)
    tw, th = 270, 480
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 26)), (244, 228, 192))
    d = ImageDraw.Draw(sheet)
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
    for i, (t, im) in enumerate(zip(ts, ims)):
        x, y = (i % cols) * tw, (i // cols) * (th + 26)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 6, y + th + 3), f"{t:.1f}s", font=F, fill=(23, 11, 8))
    sheet.save(path)
    print("wrote", path)


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    if sys.argv[1:2] == ["video"]:
        video()
    else:
        stills([float(a) for a in sys.argv[1:]])
