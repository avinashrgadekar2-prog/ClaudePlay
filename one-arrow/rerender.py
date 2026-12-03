"""Re-render chosen shots (1-based) and re-join: python3 rerender.py 5"""
import os, subprocess, sys, time
import numpy as np
import render as Rn, engine as E, shots as X
os.chdir(os.path.dirname(os.path.abspath(__file__)))
Rn.build()
for n in map(int, sys.argv[1:]):
    i = n - 1
    fn = f"out/shots/s{n}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                          f"{E.W}x{E.H}", "-r", str(E.FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset",
                          "medium", "-pix_fmt", "yuv420p", fn], stdin=subprocess.PIPE)
    t0 = time.time()
    for f in range(int(round(X.SHOTS[i].dur * E.FPS))):
        p.stdin.write(np.asarray(Rn.frame(i, f / E.FPS).convert("RGB")).tobytes())
    p.stdin.close(); p.wait()
    print(f"shot {n} in {time.time() - t0:.0f}s", flush=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "out/shots/list.txt", "-c",
                "copy", "out/one_arrow.mp4"], check=True)
print("joined")
