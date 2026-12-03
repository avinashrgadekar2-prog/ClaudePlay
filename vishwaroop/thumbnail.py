"""Custom Shorts thumbnail: one big word over Arjuna's shocked face, the cosmic form towering behind him."""
import os

from PIL import Image, ImageDraw

from kit.finish import finish
from kit.rig import chain, T, R, S, place
import fx
import camera as CA
import stage as ST
from sets import chariot as CH


def build(word="DEAD", fn="thumbnail_dead.png", word_y=760, rot=-5):
    can = ST.new_canvas()
    cam = CA.Cam(700, 1000, 1.8, ref=(540, 960, 1.0))
    CA.backdrop(can, cam, 1.0, blur=9)
    ST.cosmic(can, chain(T(700, 560), S(0.62)), expr="fierce", t=0.4)
    can2 = fx.defocus(can, 2)
    can = can2 if can2 is not None else can
    Mcar = chain(T(560, 2050), S(1.3 / 0.92 * 1.05))
    place(can, ST.part("car.back", CH.back, CH.BACK_BOX), Mcar)
    ST.arjuna(can, chain(Mcar, T(-120, -580), S(0.92)), expr="shock", near="drop", hnear="splay", far="awe_far",
              hfar="splay", bow=None)
    place(can, ST.part("car.front", CH.front, CH.FRONT_BOX), Mcar)
    img = finish(can, t=0.3, frame=7).convert("RGBA")
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = fx._font(330)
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
