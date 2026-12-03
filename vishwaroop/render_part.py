import sys, time
import render as RD, shots as SH
for name, a, b in SH.SHOTS:
    if name in sys.argv[1:]:
        t0 = time.time(); RD.render_shot(name, a, b); print(name, f"{time.time()-t0:.0f}s", flush=True)
