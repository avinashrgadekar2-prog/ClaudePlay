"""Three style frames for the design sheet: the wide, Ravana's close-up, Matali's reaction."""
import math

import numpy as np

from kit.rig import place, chain, T, R, S
from kit import palette as C
import stage as ST
import camera as CA
from sets import chariots as CH
from cast import ravana as VH


def rama_chariot(can, M, t=0.0, expr="aim", near="draw", hnear="hook", draw=1.0, matali_expr="neutral",
                 matali_kw=None, spin=0.0, rama_kw=None, arrow_on=True):
    """Indra's chariot with Rama standing in it and Matali on the driving board. M: chariot local -> canvas.
    Rama's torso is placed so his feet stand on the floor (y = 0)."""
    s = ST.scale_of(M)
    back = ST.part("chariot.rama.back", CH.rama_back, CH.RAMA_BACK_BOX)
    place(can, back, M)
    ph = round((t * 1.1) * 8) / 8 % 1.0
    bn = ST.part(f"chariot.rama.banner.{ph:.3f}", lambda p=ph: CH.rama_banner(p), CH.BANNER_BOX)
    place(can, bn, chain(M, T(*CH.RAMA_POLE), T(0, 10)))
    kw = dict(expr=expr, near=near, hnear=hnear, draw=draw, arrow_on=arrow_on)
    kw.update(rama_kw or {})
    mats = ST.rama(can, chain(M, T(-60, -800)), **kw)
    front = ST.part("chariot.rama.front", CH.rama_front, CH.RAMA_FRONT_BOX)
    place(can, front, M)
    mk = dict(expr=matali_expr)
    mk.update(matali_kw or {})
    ST.matali(can, chain(M, T(470, -430), S(0.9)), **mk)
    wh = ST.part(f"chariot.wheel.rama.{spin % 45:.0f}", lambda sp=spin % 45: CH.wheel(sp, name="rama"), CH.WHEEL_BOX)
    place(can, wh, chain(M, T(*CH.RAMA_WHEEL)))
    return mats


RAVANA_RISE = 700      # Ravana's neck base above the floor of his car: the rail meets his waist


def ravana_chariot(can, M, expr="roar", spin=0.0, **kw):
    car = ST.part("chariot.ravana", CH.ravana_car, CH.RAVANA_CAR_BOX)
    kw.setdefault("legs", False)
    mats = ST.ravana(can, chain(M, T(-20, -RAVANA_RISE)), expr=expr, **kw)
    place(can, car, M)
    wh = ST.part(f"chariot.wheel.ravana.{spin % 45:.0f}", lambda sp=spin % 45: CH.wheel(sp, dark=True, name="ravana"),
                 CH.WHEEL_BOX)
    place(can, wh, chain(M, T(*CH.RAVANA_WHEEL)))
    return mats


def wide_frame(t=0.4):
    can = ST.new_canvas()
    cam = CA.Cam(540, 960, 1.0)
    CA.backdrop(can, cam, t, blur=3)
    ravana_chariot(can, chain(cam.M(1.0), T(770, 1090), S(0.34)), expr="roar", far="sword_up")
    rama_chariot(can, chain(cam.M(1.0), T(300, 1930), S(0.9)), t=t, expr="aim",
                 rama_kw=dict(far_rot=-22, near_rot=-12, head_rot=-6))
    CA.layer(can, __import__("sets.lanka", fromlist=["x"]), "lanka", "fg", cam)
    return can


def ravana_close(t=0.6):
    can = ST.new_canvas()
    cam = CA.Cam(700, 900, 2.2, ref=(540, 960, 1.0))
    CA.backdrop(can, cam, t, blur=7)
    M = chain(T(560, 1060), S(0.82))
    ST.ravana(can, M, expr="grin", grow=0.82, far="sword_up", legs=False,
              back_exprs=["laugh", "grin", "sneer", "roar", "grin", "roar", "laugh", "sneer", "grin"])
    return can


def matali_close(t=0.8):
    can = ST.new_canvas()
    cam = CA.Cam(860, 760, 1.9, roll=4, ref=(540, 960, 1.0))
    CA.backdrop(can, cam, t, blur=8)
    # severed heads tumbling past behind him
    for (x, y, r, sc, e) in ((250, 520, -40, 0.42, "shock"), (840, 380, 30, 0.36, "pain"), (130, 980, 70, 0.3, "laugh")):
        ST.ravana_head_only(can, chain(T(x, y), R(r), S(sc)), expr=e)
    front = ST.part("chariot.rama.front", CH.rama_front, CH.RAMA_FRONT_BOX)
    place(can, front, chain(T(-208, 1720), S(1.72)))
    ST.matali(can, chain(T(600, 980), S(1.55)), expr="shock", near="throw_up_near", far="throw_up_far", hnear="splay",
              hfar="splay")
    return can


if __name__ == "__main__":
    from PIL import Image
    from kit.finish import finish
    frames = [wide_frame(), ravana_close(), matali_close()]
    out = [finish(f, t=0.5, frame=i) for i, f in enumerate(frames)]
    W = 540
    sheet = Image.new("RGB", (W * 3 + 40, 960), "white")
    for i, f in enumerate(out):
        sheet.paste(f.resize((W, 960), Image.LANCZOS), (i * (W + 20), 0))
    sheet.save("build/dev/keyframes.png")
    for i, f in enumerate(out):
        f.save(f"build/dev/key_{i}.png")
