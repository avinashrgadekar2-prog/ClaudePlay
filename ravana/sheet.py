"""Design sheets: 1) the cast, 2) sets, props and the locked palette with three style frames."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from kit.ink import K
from kit.raster import svg_doc, rasterize
from kit.rig import place, chain, T, R, S
from kit.finish import finish
from kit import palette as C
import stage as ST
import keyframes as KF
from cast import rama as RH, rama_body as RB, ravana as VH, ravana_body as VB, matali as MH, common as CM
from sets import lanka as LK, chariots as CH

FONT = os.path.join(os.path.dirname(__file__), "fonts", "Fredoka.ttf")
OUT = os.path.join(os.path.dirname(__file__), "out")
os.makedirs(OUT, exist_ok=True)
TITLE = "RAMA CUT OFF RAVANA'S HEAD 100 TIMES"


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


def heads_row(can, d, mod, names, box, sc, x0, y0, step, crop=1.0, back=False, cols=None):
    cols = cols or len(names)
    for i, n in enumerate(names):
        im = draw_svg(mod.head(n) if not back else mod.head(n, back=True), box, sc)
        im = im.crop((0, 0, im.width, int(im.height * crop)))
        cx = x0 + (i % cols) * step[0]
        cy = y0 + (i // cols) * step[1]
        can.alpha_composite(im, (int(cx), int(cy)))
        label(d, (cx + im.width // 2, cy + im.height + 2), n.upper(), 22, anchor="ma")


def cast_sheet():
    W, H = 2880, 1800
    can = Image.new("RGBA", (W, H), PAPER + (255,))
    d = ImageDraw.Draw(can)
    label(d, (50, 34), TITLE, 58)
    label(d, (50, 104), "Design sheet 1 of 2  ·  the cast  ·  all drawn in code, original drawings that follow "
                        "the traditional iconography of your references", 28, weight="Medium")
    d.line([(50, 150), (W - 50, 150)], fill=INK, width=3)

    # --- Rama, full figure at full draw
    ST.rama(can, chain(T(290, 440), S(0.52)), expr="aim")
    label(d, (300, 900), "RAMA", 40, anchor="ma")
    label(d, (330, 946), "divine: lotus eyes · oval face · halo · blue skin · topknot", 21, anchor="ma",
          weight="Medium")
    # --- Rama heads
    heads_row(can, d, RH, ["calm", "blink", "aim", "resolve", "surprise", "speak", "smile"], RH.BOX, 0.39,
              650, 170, (192, 380), crop=0.95, cols=4)

    # --- Ravana, full figure with all ten heads
    ST.ravana(can, chain(T(1790, 520), S(0.4)), expr="sneer", far="sword_down")
    label(d, (1800, 900), "RAVANA", 40, anchor="ma")
    label(d, (1800, 946), "ten heads in a row · tall gold crowns · V brows + ash lines · curled moustache · gold on muscle",
          21, anchor="ma", weight="Medium")
    # --- Matali, seated
    ST.matali(can, chain(T(2600, 360), S(0.62)), expr="neutral")
    label(d, (2560, 900), "MATALI, the charioteer", 34, anchor="ma")
    label(d, (2560, 942), "small + wiry · forked white beard · tall turban", 21, anchor="ma", weight="Medium")
    d.line([(50, 990), (W - 50, 990)], fill=INK, width=2)

    # --- Ravana heads (main) + one back head
    heads_row(can, d, VH, ["sneer", "blink", "grin", "laugh", "roar", "shock", "pain"], VH.BOX, 0.34, 40, 1000,
              (168, 0), crop=0.8)
    im = draw_svg(VH.head("grin", turn=0.6, side=True), VH.BOX, 0.26)
    im = im.crop((0, 0, im.width, int(im.height * 0.8)))
    can.alpha_composite(im, (1225, 1040))
    label(d, (1225 + im.width // 2, 1040 + im.height + 2), "SIDE HEAD (x9)", 20, anchor="ma")
    im = draw_svg(VH.stump(), VH.BOX, 0.4)
    im = im.crop((0, int(im.height * 0.72), im.width, im.height))
    can.alpha_composite(im, (1180, 1560))
    label(d, (1180 + im.width // 2, 1560 + im.height + 4), "STUMP", 20, anchor="ma")
    # --- Matali heads
    heads_row(can, d, MH, ["neutral", "blink", "squint", "shock", "shout", "grimace"], MH.BOX, 0.33, 1420, 1000,
              (122, 0), crop=0.62)
    label(d, (1420, 1180), "", 20)

    # --- hands
    hy = 1390
    items = [(RB.hand_part("grip", True), "RAMA GRIP"), (RB.hand_part("hook", True), "HOOK"),
             (RB.hand_part("splay", False), "RELEASE (SHADE)"), (RB.hand_part("open", True), "OPEN"),
             (VB.hand_part("fist", True), "RAVANA FIST"), (VB.hand_part("grip", False), "GRIP (SHADE)")]
    from cast import matali_body as MB
    items.append((MB.hand_part("point", True), "MATALI POINT"))
    x = 1380
    for body, lab in items:
        im = draw_svg(body, (-160, -50, 160, 260), 0.8)
        can.alpha_composite(im, (x, hy))
        label(d, (x + im.width // 2, hy + im.height - 4), lab, 19, anchor="ma")
        x += im.width - 60
    # --- props: bow, arrow, Brahma's arrow, sword
    im = draw_svg(RB.bow(1.0), RB.BOW_BOX, 0.33)
    can.alpha_composite(im, (60, 1360))
    label(d, (60 + im.width // 2, 1360 + im.height + 2), "BOW", 20, anchor="ma")
    im = draw_svg(RB.arrow(), RB.arrow_box(), 0.6)
    can.alpha_composite(im, (180, 1480))
    label(d, (180 + im.width // 2, 1480 + im.height), "ARROW", 20, anchor="ma")
    im = draw_svg(RB.arrow(brahma=True), RB.arrow_box(), 0.6)
    can.alpha_composite(im, (180, 1600))
    label(d, (180 + im.width // 2, 1600 + im.height), "BRAHMA'S ARROW", 20, anchor="ma")
    im = draw_svg(VB.sword(), VB.SWORD_BOX, 0.42)
    can.alpha_composite(im, (620, 1380))
    label(d, (620 + im.width // 2, 1380 + im.height + 2), "SWORD", 20, anchor="ma")
    im = draw_svg(RB.quiver(), (-200, -160, 80, 290), 0.6)
    can.alpha_composite(im, (760, 1400))
    label(d, (760 + im.width // 2, 1400 + im.height + 2), "QUIVER", 20, anchor="ma")
    im = draw_svg(VH.crown(), (-230, -480, 230, -120), 0.5)
    can.alpha_composite(im, (930, 1420))
    label(d, (930 + im.width // 2, 1420 + im.height + 2), "RAVANA'S CROWN", 20, anchor="ma")
    out = finish(can, t=0.2, frame=1, vignette=False)
    out.save(os.path.join(OUT, "design_sheet_1_cast.png"))
    return out


def sets_sheet():
    W, H = 2880, 1800
    can = Image.new("RGBA", (W, H), PAPER + (255,))
    d = ImageDraw.Draw(can)
    label(d, (50, 34), TITLE, 58)
    label(d, (50, 104), "Design sheet 2 of 2  ·  the battlefield before Lanka, props, locked palette  ·  style frames with "
                        "the old-cartoon finish", 28, weight="Medium")
    d.line([(50, 150), (W - 50, 150)], fill=INK, width=3)
    frames = [("1  THE WIDE · Lanka, day", KF.wide_frame()),
              ("2  RAVANA CLOSE · the head grows back", KF.ravana_close()),
              ("3  MATALI REACTS · heads flying", KF.matali_close())]
    fw, fh = 560, 996
    finished = []
    for i, (lab, f) in enumerate(frames):
        fx_ = 50 + i * (fw + 40)
        full = finish(f, t=0.4, frame=i)
        full.save(os.path.join(OUT, f"style_frame_{i + 1}.png"))
        finished.append((fx_, full.resize((fw, fh), Image.LANCZOS)))
        d.rectangle([fx_ - 3, 177, fx_ + fw + 2, 180 + fh + 2], outline=INK, width=3)
        label(d, (fx_, 180 + fh + 16), lab, 26)
    notes = [
        "Light: sun high on the right; every figure splits into a lit and a shade tone along a hard diagonal.",
        "Day: pale blue sky, warm sun with halo and rays, blue-violet shadows on the plain.",
        "Lanka: gold gopurams on an indigo hill, blue sea at the horizon.",
        "Life in back: circling vultures, fluttering tower flags, drifting dust, Indra's banner, spinning wheels.",
        "Beheadings are bloodless: heads pop off, spin away, and a new one sprouts on the stump.",
    ]
    for i, t in enumerate(notes):
        label(d, (50, 1250 + i * 36), "·  " + t, 23, weight="Medium")
    # props row
    props = [(CH.wheel(10, name="rama"), CH.WHEEL_BOX, 0.5, "Rama's wheel"),
             (CH.rama_banner(0.3), CH.BANNER_BOX, 0.62, "Indra's banner"),
             (LK.flag(0.3), LK.FLAG_BOX, 1.1, "tower flag"),
             (LK.vulture(1, 0.6), LK.VULTURE_BOX, 1.2, "vulture"),
             (CH.ravana_car(), CH.RAVANA_CAR_BOX, 0.3, "Ravana's car")]
    x = 50
    for body, box, sc, lab in props:
        im = draw_svg(body, box, sc)
        can.alpha_composite(im, (x, 1760 - im.height - 34))
        label(d, (x + im.width // 2, 1734), lab, 20, anchor="ma")
        x += im.width + 36
    im = draw_svg(CH.rama_front(), CH.RAMA_FRONT_BOX, 0.36)
    can.alpha_composite(im, (x, 1760 - im.height - 34))
    label(d, (x + im.width // 2, 1734), "Indra's chariot", 20, anchor="ma")
    # palette
    sx, sy = 1900, 180
    label(d, (sx, sy), "LOCKED PALETTE", 40)
    roles = {
        "Blue": "Rama's skin, sky, sea; palest tones = lilac eye whites, clouds",
        "Indigo": "day shadows, Matali's tunic, Ravana's car, hair sheen",
        "Saffron + crimson": "both dhotis, Rama's upper cloth, crown flames, banners, tongues",
        "Gold": "Lanka, crowns, jewellery, bow, quiver, chariot, sun, Brahma's arrow",
        "Bronze skin": "Ravana and Matali",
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
