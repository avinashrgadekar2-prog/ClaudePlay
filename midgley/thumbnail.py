"""Custom Shorts thumbnail: one big word over Midgley's face."""
import math
import os

from PIL import Image, ImageDraw

from kit.finish import finish
from kit.rig import chain, T, R, S
import fx
import shots as SH
import stage as ST


def build(word="POISON", cx=700, cy=610, z=1.85, nr=-14, fn="thumbnail_poison.png"):
    x, y, s = SH.MID_AT
    cam = SH.Cam(cx, cy, z, roll=-3)
    can = ST.new_canvas()
    can = SH.press_back(can, cam, 1.0, blur=12)
    kw = dict(legs=False, expr="joy", far="hang", near="nose_near", hfar=("limp", False, False), hnear=("grip", True, False),
              near_rot=SH.SNIFF["arm_rot"] + nr, head_rot=-4)
    Mw = chain(cam.M(1.0), T(x, y), S(s))
    m0 = ST.midgley(None, Mw, draw=False, **kw)
    bang = 8 - SH.wrot(m0["near_hand"])
    prop = dict(draw=ST.bottle_prop(open_=False), M=chain(T(0, 80), R(bang), T(0, -95)), under=True)
    ST.midgley(can, Mw, near_prop=prop, **kw)
    img = finish(can, t=0.3, frame=7).convert("RGBA")
    # the word, big, over the face
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = fx._font(250)
    ink = (23, 11, 8)
    d.text((548, 712), word, font=f, anchor="mm", fill=ink + (170,), stroke_width=22, stroke_fill=ink + (170,))
    d.text((540, 700), word, font=f, anchor="mm", fill=(255, 226, 26, 255), stroke_width=18, stroke_fill=ink + (255,))
    layer = layer.rotate(4, resample=Image.BICUBIC, center=(540, 700))
    out = Image.alpha_composite(img, layer).convert("RGB")
    fn = os.path.join(os.path.dirname(__file__), "out", fn)
    out.save(fn)
    return fn


if __name__ == "__main__":
    print(build())
