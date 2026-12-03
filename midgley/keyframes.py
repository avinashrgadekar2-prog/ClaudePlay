"""Three style frames (one per set) used on the design sheet."""
import math

from kit.rig import place, chain, T, R, S
from kit.finish import finish
import stage as ST
from sets import pressroom as PR, miami as MI, night as NI


def press_frame(expr="smug", gus_expr="shock", pip_expr="squint"):
    can = ST.new_canvas()
    L = dict((n, (p, d)) for n, p, d in ST.set_layers(PR, "press"))
    place(can, L["wall"][0], T(0, 0), scale_hint=1.0)
    hand_s = ST.part("press.clock.second", lambda: PR.clock_hand("second"), PR.CLOCK_BOX)
    hand_m = ST.part("press.clock.minute", lambda: PR.clock_hand("minute"), PR.CLOCK_BOX)
    place(can, hand_m, chain(T(*PR.CLOCK_C), R(120)))
    place(can, hand_s, chain(T(*PR.CLOCK_C), R(200)))
    place(can, L["shaft"][0], T(0, 0), scale_hint=1.0)
    ST.midgley(can, chain(T(600, 760), S(0.95)), expr=expr, far="spread_far", near="spread_near",
               hfar=("open", False, True), hnear=("open", True, False), wrist_far=-70, wrist_near=60, legs=False)
    place(can, L["table"][0], T(0, 0), scale_hint=1.0)
    place(can, L["crowd"][0], T(0, 40), scale_hint=1.0)
    ST.pip(can, chain(T(890, 1540), S(-0.95, 0.95)), expr=pip_expr)
    ST.gus(can, chain(T(250, 1520), S(0.95)), expr=gus_expr)
    return can


def miami_frame(expr="sick"):
    can = ST.new_canvas()
    L = dict((n, (p, d)) for n, p, d in ST.set_layers(MI, "miami"))
    for n in ("sky", "sea", "palms"):
        place(can, L[n][0], T(0, 0), scale_hint=1.0)
    for i, (x, y) in enumerate(MI.PALM_TOPS):
        for k, a in enumerate((-160, -120, -60, -20, 30, 200)):
            fr = ST.part(f"miami.frond.{i}.{k}", lambda s=i * 10 + k: MI.frond(seed=s), MI.FROND_BOX)
            place(can, fr, chain(T(x, y), R(a)))
    for k, (gx, gy, f) in enumerate(((420, 520, 0.6), (560, 600, -0.4), (300, 660, 0.1))):
        g = ST.part(f"miami.gull.{k}.{f}", lambda s=k, ff=f: MI.gull(s, ff), MI.GULL_BOX)
        place(can, g, chain(T(gx, gy), S(0.8)))
    place(can, L["terrace"][0], T(0, 0), scale_hint=1.0)
    place(can, L["chair"][0], T(0, 0), scale_hint=1.0)
    ST.midgley(can, chain(T(560, 1170), R(-8), S(0.82)), expr=expr, far="limp", near="limp", hfar=("limp", False, False),
               hnear=("limp", True, False), legs=False, seated=True, head_rot=10, far_rot=10, near_rot=-20)
    return can


def night_frame(expr="smug"):
    can = ST.new_canvas()
    L = dict((n, (p, d)) for n, p, d in ST.set_layers(NI, "night"))
    for n in ("sky", "stars", "earth", "ground"):
        place(can, L[n][0], T(0, 0), scale_hint=1.0)
    pump = ST.part("night.pump", NI.pump, NI.PUMP_BOX)
    place(can, pump, chain(T(*NI.PUMP_AT), S(0.95)))
    ST.midgley(can, chain(T(380, 980), S(0.82)), expr=expr, far="hang", near="spread_near",
               hfar=("limp", False, False), hnear=("open", True, False), near_rot=-30, wrist_near=-40, legs=True)
    return can


if __name__ == "__main__":
    import sys
    from PIL import Image
    frames = [press_frame(), miami_frame(), night_frame()]
    out = [finish(f, t=0.5, frame=i) for i, f in enumerate(frames)]
    W = 540
    sheet = Image.new("RGB", (W * 3 + 40, 960 + 20), "white")
    for i, f in enumerate(out):
        sheet.paste(f.resize((W, 960), Image.LANCZOS), (i * (W + 20), 10))
    sheet.save("build/dev/keyframes.png")
    out[0].save("build/dev/key_press.png")
