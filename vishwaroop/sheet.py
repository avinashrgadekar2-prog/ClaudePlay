"""Design sheets: 1) the cast, 2) the battlefield, props, the locked palette and three style frames."""
import os

from PIL import Image, ImageDraw, ImageFont

from kit.ink import K
from kit.raster import svg_doc, rasterize
from kit.rig import chain, T, S, R
from kit.finish import finish
from kit import palette as C
import stage as ST
import keyframes as KF
import fx
from cast import (krishna as KH, krishna_body as KB, arjuna as AH, arjuna_body as AB, cosmic as CO,
                  warriors as WA)
from sets import kurukshetra as KU, chariot as CH

FONT = os.path.join(os.path.dirname(__file__), "fonts", "Fredoka.ttf")
OUT = os.path.join(os.path.dirname(__file__), "out")
os.makedirs(OUT, exist_ok=True)
TITLE = "ARJUNA SAW THE ARMY DEAD BEFORE THE WAR BEGAN"


def font(size, weight="Bold"):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_name(weight)
    return f


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


INK = hexrgb(C.INK)
PAPER = hexrgb(C.LILAC_L)


def draw_svg(body, box, scale):
    K.scale = scale
    K.ids = 0
    return rasterize(svg_doc(body, *box, scale))


def label(d, xy, text, size=34, fill=INK, anchor="la", weight="Bold"):
    d.text(xy, text, font=font(size, weight), fill=fill, anchor=anchor)


def heads_grid(can, d, fn, names, box, sc, x0, y0, step, cols, crop=(0.0, 1.0)):
    for i, n in enumerate(names):
        im = draw_svg(fn(n), box, sc)
        im = im.crop((0, int(im.height * crop[0]), im.width, int(im.height * crop[1])))
        cx = x0 + (i % cols) * step[0]
        cy = y0 + (i // cols) * step[1]
        can.alpha_composite(im, (int(cx), int(cy)))
        label(d, (cx + im.width // 2, cy + im.height + 2), n.upper(), 20, anchor="ma")


def cast_sheet():
    W, H = 2880, 1800
    can = Image.new("RGBA", (W, H), PAPER + (255,))
    d = ImageDraw.Draw(can)
    label(d, (50, 34), TITLE, 58)
    label(d, (50, 104), "Design sheet 1 of 2  ·  the cast  ·  all drawn in code: Krishna and the cosmic form drawn "
                        "divine, the caricature kept for the warriors", 28, weight="Medium")
    d.line([(50, 150), (W - 50, 150)], fill=INK, width=3)

    # --- Krishna, the charioteer, full figure
    ST.krishna(can, chain(T(250, 520), S(0.47)), expr="serene", halo=True)
    label(d, (250, 930), "KRISHNA", 40, anchor="ma")
    label(d, (250, 974), "divine · lotus eyes · peacock feather · yellow silk", 20, anchor="ma", weight="Medium")
    # --- Krishna heads
    heads_grid(can, d, lambda n: KH.head(n), ["serene", "blink", "smile", "bliss", "speak", "fierce", "kala"], KH.BOX,
               0.3, 480, 170, (150, 300), cols=4, crop=(0.05, 0.98))

    # --- the cosmic form
    ST.cosmic(can, chain(T(1440, 560), S(0.232)), expr="serene", t=0.3)
    label(d, (1440, 930), "THE COSMIC FORM", 40, anchor="ma")
    label(d, (1440, 974), "faces above faces · 16 arms with the divine weapons · the sky inside his body", 20,
          anchor="ma", weight="Medium")

    # --- Arjuna, bust with the bow, and his heads
    ST.arjuna(can, chain(T(1960, 470), S(0.5)), expr="resolve", near="rest", far="bow_far")
    label(d, (1990, 930), "ARJUNA", 40, anchor="ma")
    label(d, (1990, 974), "archer prince · tall kirita · thin moustache", 20, anchor="ma", weight="Medium")
    heads_grid(can, d, lambda n: AH.head(n), ["resolve", "blink", "sorrow", "awe", "shock", "fear", "pray"], AH.BOX,
               0.27, 2250, 175, (150, 330), cols=4, crop=(0.0, 0.96))
    d.line([(50, 1015), (W - 50, 1015)], fill=INK, width=2)

    # --- the warriors in the jaws
    x = 40
    for kind, pose in (("bhishma", "flail"), ("drona", "reach"), ("karna", "flail"), ("soldier", "reach")):
        im = draw_svg(WA.figure(kind, pose), WA.BOX, 0.27)
        can.alpha_composite(im, (x, 1040))
        label(d, (x + im.width // 2, 1040 + im.height), kind.upper(), 24, anchor="ma")
        x += im.width + 4
    label(d, (40, 1470), "THE WARRIORS (caricature, bloodless)", 30)
    label(d, (40, 1512), "Bhishma: long white beard · Drona: shaven head, tuft, ash lines · Karna: golden armour and",
          20, weight="Medium")
    label(d, (40, 1542), "sun earrings · soldiers: spiked helmets. Fear eyes = lilac discs, pinprick pupils.", 20,
          weight="Medium")

    # --- hands
    hy = 1060
    items = [(KB.hand_part("open", True), "KRISHNA: FEAR NOT"), (KB.hand_part("fist", False, True), "REINS (SHADE)"),
             (AB.hand_part("grip", True), "ARJUNA GRIP"), (AB.hand_part("splay", False, True), "SHOCK (SHADE)"),
             (CO.hand_part("point"), "COSMIC: CHAKRA"), (CO.hand_part("grip", True), "COSMIC GRIP")]
    x = 1110
    for body, lab in items:
        im = draw_svg(body, (-150, -40, 150, 250), 0.86)
        bb = im.getbbox()
        im = im.crop((bb[0] - 6, bb[1] - 6, bb[2] + 6, bb[3] + 6)).rotate(180)
        can.alpha_composite(im, (x, hy))
        label(d, (x + im.width // 2, hy + im.height + 4), lab, 17, anchor="ma")
        x += max(im.width, 200) + 46
    # --- props: Gandiva and the divine weapons
    im = draw_svg(AB.bow(True), AB.BOW_BOX, 0.3)
    im = im.rotate(90, expand=True)
    can.alpha_composite(im, (1110, 1330))
    label(d, (1110 + im.width // 2, 1330 + im.height + 2), "GANDIVA", 20, anchor="ma")
    x = 1460
    for kind in ("chakra", "conch", "mace", "lotus", "sword", "trident", "flame"):
        im = draw_svg(CO.item(kind), CO.ITEM_BOX, 0.36)
        im = im.crop((0, 0, im.width, int(im.height * 0.78)))
        can.alpha_composite(im, (x, 1300))
        label(d, (x + im.width // 2, 1300 + im.height + 2), kind.upper(), 20, anchor="ma")
        x += im.width + 10
    im = draw_svg(AB.guard(), (-120, -80, 120, 90), 0.6)
    can.alpha_composite(im, (2560, 1340))
    label(d, (2560 + im.width // 2, 1340 + im.height + 2), "SHOULDER GUARD", 18, anchor="ma")
    im = draw_svg(CO.collar(), CO.COLLAR_BOX, 0.6)
    can.alpha_composite(im, (2580, 1460))
    label(d, (2580 + im.width // 2, 1460 + im.height + 2), "COSMIC COLLAR", 18, anchor="ma")
    label(d, (1110, 1640), "Light from the upper right on everyone: one shade tone, one light tone, split on a hard "
                           "diagonal. Every hand: one lit, one in shade, rings and nails.", 20, weight="Medium")
    out = finish(can, t=0.2, frame=1, vignette=False)
    out.save(os.path.join(OUT, "design_sheet_1_cast.png"))
    return out


def sets_sheet():
    W, H = 2880, 1800
    can = Image.new("RGBA", (W, H), PAPER + (255,))
    d = ImageDraw.Draw(can)
    label(d, (50, 34), TITLE, 58)
    label(d, (50, 104), "Design sheet 2 of 2  ·  Kurukshetra, the chariot, the jaws, the locked palette  ·  style "
                        "frames with the old-cartoon finish and captions", 28, weight="Medium")
    d.line([(50, 150), (W - 50, 150)], fill=INK, width=3)
    labels = ["1  THE WIDE · the form over the armies", "2  ARJUNA REACTS · the bow slips",
              "3  THE JAWS · the warriors go in"]
    fw, fh = 560, 996
    finished = []
    for i, ((n, fn, cap, cy), lab) in enumerate(zip(KF.FRAMES, labels)):
        fx_ = 50 + i * (fw + 40)
        full = fx.caption(finish(fn(), t=0.4, frame=i), cap, y=cy)
        full.save(os.path.join(OUT, f"style_frame_{i + 1}.png"))
        finished.append((fx_, full.resize((fw, fh), Image.LANCZOS)))
        d.rectangle([fx_ - 3, 177, fx_ + fw + 2, 180 + fh + 2], outline=INK, width=3)
        label(d, (fx_, 180 + fh + 16), lab, 26)
    notes = [
        "Day: pale blue sky, a warm sun on the right, long thin clouds, blue-violet shadows on pale earth.",
        "Kurukshetra: a flat plain; both armies drawn up as long ranks of banners, parasols, elephants and chariots.",
        "The cosmic form stands behind the far ranks, so the armies are tiny lines at his feet.",
        "Life in back: pennants flutter, dust drifts, horses stamp, the monkey banner streams, his arms sway.",
        "The jaws: giant teeth around a throat full of stars. The warriors fall in, bloodless, and vanish.",
    ]
    for i, t in enumerate(notes):
        label(d, (50, 1250 + i * 36), "·  " + t, 23, weight="Medium")
    props = [(CH.wheel(10), CH.WHEEL_BOX, 0.42, "chariot wheel"),
             (CH.banner(0.3), CH.BANNER_BOX, 0.5, "the monkey banner"),
             (CH.horse(0.3, near=True), CH.HORSE_BOX, 0.33, "white horse"),
             (KU.pennant(0.3, 60, C.TEAL), KU.PENNANT_BOX, 1.0, "pennant"),
             (CH.back() + CH.front(), (-380, -1300, 940, 60), 0.2, "Arjuna's chariot")]
    x = 50
    for body, box, sc, lab in props:
        im = draw_svg(body, box, sc)
        can.alpha_composite(im, (x, 1760 - im.height - 34))
        label(d, (x + im.width // 2, 1734), lab, 20, anchor="ma")
        x += im.width + 40
    # palette
    sx, sy = 1900, 180
    label(d, (sx, sy), "LOCKED PALETTE", 40)
    roles = {
        "Shyam blue": "Krishna's skin, the sky; palest tones = eye whites, clouds",
        "Cosmic violet": "the cosmic body and arms, day shadows, far armies, hair sheen",
        "Peacock teal": "the feather, Arjuna's armour, wheel rims, gems, grass",
        "Gold": "crowns, jewellery, the yellow silk, the chariot, the aura, the sun",
        "Wheat + coral": "Arjuna's and the warriors' skin, the earth; lips, banners, gums",
        "Ink": "sepia-black line #170b08; finest strokes dark red",
    }
    y = sy + 64
    for fam, cols in C.FAMILIES:
        label(d, (sx, y), fam.upper(), 28)
        label(d, (sx, y + 34), roles[fam], 19, weight="Medium")
        for j, c in enumerate(cols):
            x0 = sx + j * 188
            d.rectangle([x0, y + 66, x0 + 170, y + 136], fill=hexrgb(c), outline=INK, width=3)
            label(d, (x0 + 6, y + 142), c, 19, weight="Medium")
        y += 210
    out = finish(can, t=0.6, frame=2, vignette=False)
    for fx_, img in finished:
        out.paste(img, (fx_, 180))
    out.save(os.path.join(OUT, "design_sheet_2_sets_palette.png"))
    return out


if __name__ == "__main__":
    cast_sheet()
    sets_sheet()
    print("ok")
