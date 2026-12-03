"""Custom Shorts thumbnail: one big word over Ravana's face."""
import math
import os

from PIL import Image, ImageDraw

from kit.finish import finish
from kit.rig import chain, T, R, S
import fx
import camera as CA
import keyframes as KF
import stage as ST


def build(word="100×", fn="thumbnail_100x.png", expr="grin", word_y=1085, rot=5):
    can = ST.new_canvas()
    cam = CA.Cam(700, 880, 2.3, roll=-3, ref=(540, 960, 1.0))
    CA.backdrop(can, cam, 1.2, blur=11)
    s = 0.98
    base = (540, 1170)
    Mcar = chain(T(base[0] + 20 * s, base[1] + KF.RAVANA_RISE * s), R(-3), S(s))
    KF.ravana_chariot(can, Mcar, expr=expr, far="sword_up", near="hip_near",
                      back_exprs=["laugh", "grin", "laugh", "roar", "grin", "laugh", "grin", "roar", "laugh"],
                      back_rot=[(-1) ** i * 5 for i in range(9)])
    img = finish(can, t=0.3, frame=7).convert("RGBA")
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = fx._font(300)
    ink = (23, 11, 8)
    d.text((552, word_y + 14), word, font=f, anchor="mm", fill=ink + (170,), stroke_width=26, stroke_fill=ink + (170,))
    d.text((540, word_y), word, font=f, anchor="mm", fill=(255, 226, 26, 255), stroke_width=22, stroke_fill=ink + (255,))
    layer = layer.rotate(rot, resample=Image.BICUBIC, center=(540, word_y))
    out = Image.alpha_composite(img, layer).convert("RGB")
    fn = os.path.join(os.path.dirname(__file__), "out", fn)
    out.save(fn)
    return fn


if __name__ == "__main__":
    print(build())
