"""Design sheets: 1) cast, 2) sets + props + locked palette."""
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
from cast import midgley_head as MH, midgley_body as MB, reporters as RP
from sets import pressroom as PR, miami as MI, night as NI

FONT = os.path.join(os.path.dirname(__file__), "fonts", "Fredoka.ttf")
OUT = os.path.join(os.path.dirname(__file__), "out")
os.makedirs(OUT, exist_ok=True)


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


def cast_sheet():
    W, H = 2880, 1800
    can = Image.new("RGBA", (W, H), PAPER + (255,))
    d = ImageDraw.Draw(can)
    label(d, (60, 40), "HE WASHED HIS HANDS IN POISON FOR THE CAMERAS", 58)
    label(d, (60, 112), "Design sheet 1 of 2  ·  the cast  ·  all drawn in code, original caricatures (not likenesses)", 30,
          weight="Medium")
    d.line([(60, 160), (W - 60, 160)], fill=INK, width=3)

    # --- Midgley full figure
    ST.midgley(can, chain(T(380, 600), S(0.82)), expr="smug", far="spread_far", near="spread_near",
               hfar=("open", False, True), hnear=("open", True, False), wrist_far=-70, wrist_near=60, legs=True)
    label(d, (380, 1640), "THOMAS MIDGLEY JR.", 40, anchor="ma")
    label(d, (380, 1690), "tall + thin · giant dome · round specs · pencil moustache", 24, anchor="ma", weight="Medium")

    # --- Midgley expression heads 3x3
    names = ["neutral", "blink", "smug", "joy", "shock", "anger", "sniff", "sick", "fear"]
    hs = 0.74
    x0, y0 = 760, 180
    cw, ch = 330, 410
    for i, n in enumerate(names):
        cx = x0 + (i % 3) * cw
        cy = y0 + (i // 3) * ch
        im = draw_svg(MH.head(n), MH.BOX, hs * 1.2)
        im = im.crop((0, 0, im.width, int(im.height * 0.84)))
        can.alpha_composite(im, (cx + (cw - im.width) // 2, cy))
        label(d, (cx + cw // 2, cy + im.height + 2), n.upper(), 26, anchor="ma")
    # --- hands + bottle
    hx, hy = 760, 1460
    items = [("open", True, "LIT"), ("open", False, "SHADE"), ("cup", True, "CUP"), ("grip", True, "GRIP"),
             ("limp", False, "LIMP")]
    for i, (k, lit, lab) in enumerate(items):
        im = draw_svg(MB.hand_part(k, lit), MB.HAND_BOX, 0.95)
        can.alpha_composite(im, (hx + i * 190, hy))
        label(d, (hx + i * 190 + im.width // 2, hy + 214), lab, 22, anchor="ma")
    im = draw_svg(MB.bottle(), MB.BOTTLE_BOX, 0.8)
    can.alpha_composite(im, (hx + 5 * 190 + 10, hy))
    label(d, (hx + 5 * 190 + 10 + im.width // 2, hy + 214), "POISON", 22, anchor="ma")

    # --- Gus
    gx = 2060
    ST.gus(can, chain(T(gx, 560), S(0.72)), expr="neutral")
    label(d, (gx, 1060), "GUS, the newsman", 36, anchor="ma")
    label(d, (gx, 1100), "huge · fedora + press card · jowls · cigar", 22, anchor="ma", weight="Medium")
    for i, n in enumerate(["blink", "shock", "grimace"]):
        im = draw_svg(RP.gus_head(n), RP.GUS_HEAD_BOX, 0.42)
        can.alpha_composite(im, (gx + 230, 200 + i * 205))
        label(d, (gx + 230 + im.width // 2, 200 + i * 205 + im.height - 10), n.upper(), 20, anchor="ma")
    # --- Pip
    px = 2240
    ST.pip(can, chain(T(px, 1380), S(0.78)), expr="neutral", arm_rot=-28)
    label(d, (px, 1720), "PIP, the photographer", 36, anchor="ma")
    label(d, (px, 1764), "short · flat cap · walrus moustache · flash pan", 22, anchor="ma", weight="Medium")
    for i, n in enumerate(["squint", "shock"]):
        im = draw_svg(RP.pip_head(n), RP.PIP_HEAD_BOX, 0.5)
        can.alpha_composite(im, (px + 250, 1190 + i * 190))
        label(d, (px + 250 + im.width // 2, 1190 + i * 190 + im.height - 6), n.upper(), 20, anchor="ma")
    out = finish(can, t=0.2, frame=1, vignette=False)
    out.save(os.path.join(OUT, "design_sheet_1_cast.png"))
    return out


def sets_sheet():
    W, H = 2880, 1800
    can = Image.new("RGBA", (W, H), PAPER + (255,))
    d = ImageDraw.Draw(can)
    label(d, (60, 40), "HE WASHED HIS HANDS IN POISON FOR THE CAMERAS", 58)
    label(d, (60, 112), "Design sheet 2 of 2  ·  sets, props, locked palette  ·  style frames with the old-cartoon finish", 30,
          weight="Medium")
    d.line([(60, 160), (W - 60, 160)], fill=INK, width=3)
    frames = [("1  PRESS ROOM · 30 Oct 1924 · day", KF.press_frame()),
              ("2  MIAMI TERRACE · 1923 · day", KF.miami_frame()),
              ("3  THE WORLD · night", KF.night_frame())]
    fw, fh = 560, 996
    finished = []
    for i, (lab, f) in enumerate(frames):
        fx = 60 + i * (fw + 40)
        full = finish(f, t=0.4, frame=i)
        full.save(os.path.join(OUT, f"style_frame_{i + 1}.png"))
        finished.append((fx, full.resize((fw, fh), Image.LANCZOS)))
        d.rectangle([fx - 3, 197, fx + fw + 2, 200 + fh + 2], outline=INK, width=3)
        label(d, (fx, 200 + fh + 18), lab, 28)
    notes = [
        "Light: two flat tones split by hard diagonals.",
        "Interior: one warm window shaft on a cool room.",
        "Day: pale blue sky, warm sun, blue-violet shade.",
        "Night: salmon-lit surfaces, cobalt shadow, pale moon + halo.",
        "Life in back: smoke, dust in the shaft, gulls, waves, stars, cars.",
    ]
    for i, t in enumerate(notes):
        label(d, (60, 1290 + i * 40), "·  " + t, 26, weight="Medium")
    # props row
    px, py = 60, 1520
    props = [(MB.bottle(), MB.BOTTLE_BOX, 0.8, "bottle"),
             (PR.clock_hand("second"), PR.CLOCK_BOX, 1.4, "clock hand"),
             (RP.pip_flash_arm(), RP.PIP_FLASH_BOX, 0.55, "flash pan"),
             (NI.car_svg(0), (-60, -70, 60, 5), 1.5, "1920s car"),
             (NI.pump(), NI.PUMP_BOX, 0.2, "pump"),
             (MI.gull(1, 0.6), MI.GULL_BOX, 1.4, "gull"),
             (RP.gus_pencil_hand(), RP.GUS_PENCIL_BOX, 0.9, "pencil")]
    x = 1100
    for body, box, sc, lab in props:
        im = draw_svg(body, box, sc)
        if x + im.width > 1880:
            break
        can.alpha_composite(im, (x, 1740 - im.height - 40))
        label(d, (x + im.width // 2, 1712), lab, 20, anchor="ma")
        x += im.width + 30
    # palette
    sx, sy = 1900, 200
    label(d, (sx, sy), "LOCKED PALETTE", 40)
    roles = {
        "Cobalt": "suits, interior + night shadow, sea, sky",
        "Salmon skin": "whole cast; night-lit surfaces",
        "Lilac": "eye whites, shirts, teeth, walls, shock discs",
        "Gold": "window light, brass, flash, glints, amber glass",
        "Red": "bow tie, tongue, skull label, pump, knit vest",
        "Ink": "sepia-black line #170b08; finest strokes dark red",
    }
    y = sy + 70
    for fam, cols in C.FAMILIES:
        label(d, (sx, y), fam.upper(), 28)
        label(d, (sx, y + 34), roles[fam], 20, weight="Medium")
        for j, c in enumerate(cols):
            x0 = sx + j * 230
            d.rectangle([x0, y + 70, x0 + 210, y + 150], fill=hexrgb(c), outline=INK, width=3)
            label(d, (x0 + 6, y + 156), c, 20, weight="Medium")
        y += 230
    out = finish(can, t=0.6, frame=2, vignette=False)
    for fx, img in finished:
        out.paste(img, (fx, 200))
    out.save(os.path.join(OUT, "design_sheet_2_sets_palette.png"))
    return out


if __name__ == "__main__":
    cast_sheet()
    sets_sheet()
