"""Contact sheet: one still per shot with its shot-list line."""
import os
from PIL import Image, ImageDraw
import render as RD
from sheet import font, hexrgb, INK, PAPER

ROWS = [
    (40, "S1  0.0-2.2s  MEDIUM CLOSE-UP", "Midgley tips the skull bottle onto his cupped palm over the brass basin.",
     "smug > blink > grin  ·  push-in 1.75>1.98x, slight roll  ·  set defocused, dust in the shaft"),
    (75, "S2  2.2-3.3s  EXTREME CLOSE-UP", "Bottle under his nose; eyes shut, nostrils flared, head tips back.",
     "sniff > grin > sniff  ·  slow push + roll  ·  blur-whip in/out"),
    (118, "S3  3.3-4.4s  TWO-SHOT REACTION + PROP", "Clock races a full minute; Gus's cigar drops, Pip squints then gapes.",
     "Gus shock snap w/ overshoot  ·  lateral drift  ·  Midgley keeps sniffing behind"),
    (152, "S4  4.4-5.5s  WIDE", "Palms snap open, chin up: 'Safe!' Pip's flash pops, Gus scribbles.",
     "smug > grin  ·  push-in + shake on the flash  ·  flash smoke, cigar smoke, crowd"),
    (185, "S5  5.5-7.7s  WIDE > CLOSE-UP", "Miami 1923: slumped in a deckchair under a blanket, sweating, shivering.",
     "sick > blink > fear (punch-in on 'it poisoned him') > sick  ·  gulls, waves, palms"),
    (285, "S6  7.7-10s  MEDIUM > EXTREME WIDE", "Smug at the glowing pump; pull back to the curve of the Earth.",
     "smug > blink > grin  ·  pull-back reveal  ·  cars circle the globe, stars twinkle"),
]


def build():
    tw, th = 600, 1067
    W = 3 * tw + 4 * 40
    H = 200 + 2 * (th + 230)
    can = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(can)
    d.text((40, 36), "SHOT LIST  ·  10-second test  ·  one still per shot", font=font(56), fill=INK)
    d.text((40, 110), "6 shots · picture change every ~1.7 s · whips between every shot · reaction on screen in 2 of 6 shots",
           font=font(28, "Medium"), fill=INK)
    for i, (f, head, what, how) in enumerate(ROWS):
        im = RD.frame(f).resize((tw, th), Image.LANCZOS)
        x = 40 + (i % 3) * (tw + 40)
        y = 180 + (i // 3) * (th + 230)
        can.paste(im, (x, y))
        d.rectangle([x - 3, y - 3, x + tw + 2, y + th + 2], outline=INK, width=3)
        d.text((x, y + th + 14), head, font=font(30), fill=INK)
        d.multiline_text((x, y + th + 58), _wrap(what, 46) + "\n" + _wrap(how, 52), font=font(22, "Medium"), fill=INK,
                         spacing=6)
    out = os.path.join(RD.OUT, "contact_sheet.png")
    can.save(out)
    return out


def _wrap(s, n):
    words, lines, cur = s.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    return "\n".join(lines)


if __name__ == "__main__":
    print(build())
