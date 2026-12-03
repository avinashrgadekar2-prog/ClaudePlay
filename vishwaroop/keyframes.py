"""Three style frames for the design sheet: the cosmic form over Kurukshetra, Arjuna's reaction, the jaws insert."""
import math

import numpy as np

from kit.rig import place, chain, T, R, S
from kit import palette as C
import stage as ST
import camera as CA
import fx
from sets import kurukshetra as KU
from cast import cosmic as CO, warriors as WA

COSMIC_FEET = 1480.0    # local y of the cosmic form's soles


def warrior_part(kind, pose, mood="fear"):
    return ST.part(f"warrior.{kind}.{pose}.{mood}", lambda: WA.figure(kind, pose, mood), WA.BOX)


def wide_frame(t=0.4):
    can = ST.new_canvas()
    cam = CA.Cam(540, 960, 1.0)
    CA.backdrop(can, cam, t, layers=("sky",))
    s = 0.45
    M = chain(cam.M(0.3), T(540, KU.HORIZON + 40 - COSMIC_FEET * s), S(s))
    ST.cosmic(can, M, expr="serene", t=t)
    CA.backdrop(can, cam, t, layers=("armies", "plain"))
    ST.chariot(can, chain(cam.M(1.0), T(150, 1870), S(0.27)), t=t,
               arjuna_kw=dict(expr="awe", near="rest", far="awe_far", hfar="splay", bow="held"))
    return can


def arjuna_close(t=0.8):
    can = ST.new_canvas()
    cam = CA.Cam(700, 1000, 1.8, ref=(540, 960, 1.0))
    CA.backdrop(can, cam, t, blur=8, layers=("sky", "armies", "plain"))
    # the light of the form pours in from the upper right
    place(can, ST.part("cosmic.aura", CO.aura, CO.AURA_BOX), chain(T(980, 260), S(0.9)))
    Mcar = chain(T(640, 1800), S(1.3 / 0.92))
    place(can, ST.part("car.back", __import__("sets.chariot", fromlist=["x"]).back,
                       __import__("sets.chariot", fromlist=["x"]).BACK_BOX), Mcar)
    ST.arjuna(can, chain(Mcar, T(-120, -580), S(0.92)), expr="shock", near="drop", hnear="splay", far="awe_far",
              hfar="splay", bow=None)
    CHm = __import__("sets.chariot", fromlist=["x"])
    place(can, ST.part("car.front", CHm.front, CHm.FRONT_BOX), Mcar)
    place(can, ST.bow_part(False), chain(T(880, 1430), R(48), S(1.15)))
    return can


def jaws_insert(t=1.0):
    can = ST.new_canvas()
    place(can, ST.part("cosmic.jaws.1.0", lambda: CO.jaws(1.0), CO.JAWS_BOX), chain(T(0, 0)))
    # speed ticks pulling toward the throat
    for k in range(28):
        a = k / 28 * 2 * math.pi + 0.1
        r0, r1 = 700, 380
        ST.line(can, [(540 + math.cos(a) * r0, 960 + math.sin(a) * r0 * 1.1),
                      (540 + math.cos(a) * r1, 960 + math.sin(a) * r1 * 1.1)], w=4, col=C.LILAC_L, op=0.5, seed=k)
    for (kind, pose, x, y, r, s) in (("soldier", "flail", 560, 1000, 160, 0.13), ("soldier", "reach", 470, 880, -120, 0.16),
                                     ("drona", "reach", 300, 720, -28, 0.36), ("karna", "flail", 790, 1180, 34, 0.4),
                                     ("bhishma", "flail", 560, 930, 8, 0.5)):
        place(can, warrior_part(kind, pose), chain(T(x, y), R(r), S(s)))
    return can


FRAMES = [("wide", wide_frame, "A thousand suns", 1340), ("arjuna", arjuna_close, "Arjuna saw", 1640),
          ("jaws", jaws_insert, "already dead,", 1560)]

if __name__ == "__main__":
    from PIL import Image
    from kit.finish import finish
    out = []
    for i, (n, fn, cap, cy) in enumerate(FRAMES):
        f = finish(fn(), t=0.5, frame=i)
        out.append(fx.caption(f, cap, y=cy))
    W = 540
    sheet = Image.new("RGB", (W * 3 + 40, 960), "white")
    for i, f in enumerate(out):
        sheet.paste(f.resize((W, 960), Image.LANCZOS), (i * (W + 20), 0))
    sheet.save("build/dev/keyframes.png")
    for i, f in enumerate(out):
        f.save(f"build/dev/key_{i}.png")
    print("ok")
