"""Design sheet: palette, cast expressions, props."""
import os
import numpy as np
from PIL import Image
import kit
from kit import g, svg_doc, render, fill, shape, ellipse_pts
import cast as C, figs as F, props as P
from palette import LOCKED, PALE, mix, SAND, DAY_SKY
from finish import finish

os.makedirs("out", exist_ok=True)
W, H = 3000, 2300
o = [f'<rect width="{W}" height="{H}" fill="{PALE}"/>']
for i, c in enumerate(LOCKED):
    o.append(f'<rect x="{60 + i * 130}" y="40" width="110" height="110" fill="{c}"/>')
# figures
a, _, _ = F.arjuna("resolve")
o.append(g(a, 300, 1150, 0, 1))
k, _, _ = F.krishna("calm", af=(-20, 150), ab=(10, 8), hf="abhaya", hb="open")
o.append(g(k, 700, 1150, 0, 1))
pr = [(15, 150), (-15, -150)]
a2, _, _ = F.arjuna("pray", af=F.ik(C.SH_F, (10, -600), C.UA, C.FA, 1), ab=F.ik(C.SH_B, (-10, -600), C.UA, C.FA, -1),
                    hf="pray", hb="pray", bow=False)
o.append(g(a2, 1100, 1150, 0, 1))
# expressions
for i, e in enumerate(["neutral", "resolve", "look", "anguish", "weep", "cry", "awe", "terror", "pray", "glow", "hope", "fierce"]):
    o.append(g(C.a_head(e), 1450 + (i % 6) * 250, 460 + (i // 6) * 330, 0, 1.0))
for i, e in enumerate(["calm", "smile", "speak", "knowing", "divine", "look"]):
    o.append(g(C.k_head(e), 1450 + i * 250, 1120, 0, 1.0))
# chariot + team
ch = P.chariot_back(flag_t=0.5) + P.chariot_front(wheel_rot=10)
o.append(g(P.team(0.3) , 1450 + 640 * 0.75, 2230, 0, 0.75))
o.append(g(ch, 1450, 2230, 0, 0.75))
o.append(g(P.elder("bhishma"), 300, 2230, 0, 0.8))
o.append(g(P.elder("drona"), 600, 2230, 0, 0.8))
for i in range(4):
    o.append(g(P.soldier(f"s{i}", "k" if i < 2 else "p"), 820 + i * 60, 2230, 0, 1.5))
o.append(g(P.elephant("el"), 1150, 2230, 0, 0.6))
render(svg_doc(W, H, "".join(o)), "out/_sheet.png")
im = np.asarray(Image.open("out/_sheet.png").convert("RGB"))
Image.fromarray(finish(im, 0, vignette=False, scale=W / 1080 * 0.4)).save("out/sheet.png")
print("ok")
