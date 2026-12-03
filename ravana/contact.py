"""Contact sheet: one still per shot with its shot-list line."""
import os
from PIL import Image, ImageDraw
import render as RD
from sheet import font, INK, PAPER

ROWS = [
    (40, "S1  0.0-2.4s  WIDE", "Rama draws and looses; the arrow crosses the field and Ravana's middle head pops off and sails away.",
     "aim > resolve  ·  roar > shock, all nine side heads shock  ·  slow push-in, shake on the hit  ·  vultures, flags, dust"),
    (92, "S2  2.4-4.8s  CLOSE-UP", "The stump bubbles, a new head springs out grinning; a second arrow takes it, it grows again, laughing.",
     "grin > shock > laugh  ·  side heads laugh and bob  ·  spring overshoot on each regrowth  ·  blur-whip in"),
    (194, "S3  4.8-7.2s  REACTION", "Matali gapes, hands up, as severed heads stream past; then he jabs his own chest and shouts.",
     "shock/grimace jitter > shout + point  ·  punch-in and roll on the turn  ·  zoom-whip in"),
    (236, "S4  7.2-10s  INSERT > REACTION", "Brahma's arrow streaks into the heart medallion; flash; all ten faces shock; the arrow flies home.",
     "laugh > shock > pain  ·  sword tumbles away, arms flail, he topples at the waist  ·  pull-back to end"),
]


def build():
    tw, th = 600, 1067
    W = 4 * tw + 5 * 40
    H = 180 + th + 280
    can = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(can)
    d.text((40, 36), "SHOT LIST  ·  10-second test  ·  one still per shot", font=font(56), fill=INK)
    d.text((40, 110), "4 shots, 2.4 s each · wide, close-up, reaction, insert · reactions in 2 of 4 shots · "
                      "5-frame whips between shots · captions burned in", font=font(28, "Medium"), fill=INK)
    for i, (f, head, what, how) in enumerate(ROWS):
        im = RD.frame(f).resize((tw, th), Image.LANCZOS)
        x = 40 + i * (tw + 40)
        y = 180
        can.paste(im, (x, y))
        d.rectangle([x - 3, y - 3, x + tw + 2, y + th + 2], outline=INK, width=3)
        d.text((x, y + th + 14), head, font=font(30), fill=INK)
        d.multiline_text((x, y + th + 58), _wrap(what, 50) + "\n" + _wrap(how, 56), font=font(21, "Medium"), fill=INK,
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
