"""Contact sheet: one still per shot with its shot-list line."""
import os
from PIL import Image, ImageDraw
import render as RD
from sheet import font, INK, PAPER

ROWS = [
    (46, "S1  0.0-2.4s  CLOSE-UP", "On the chariot Krishna lifts his hand; a white-gold light bursts open behind him.",
     "serene > smile  ·  palm up, then the arm flung high  ·  flash + shake on the reveal  ·  slow push-in"),
    (118, "S2  2.4-4.8s  WIDE", "The cosmic form towers over Kurukshetra; the armies are tiny lines at his feet.",
     "camera tilts up and pulls out to reveal the faces  ·  16 arms sway  ·  pennants, dust, horses stamp"),
    (176, "S3  4.8-7.2s  REACTION", "Arjuna's eyes go wide, his hair stands on end, the bow slips from his hand.",
     "resolve > awe > SHOCK (lilac discs)  ·  hands fly up  ·  bow tumbles past the rail  ·  shake + punch-in"),
    (248, "S4  7.2-10s  INSERT", "Inside the jaws: Bhishma, Drona, Karna and soldiers are pulled in toward the starry throat.",
     "warriors spin and shrink into the dark, bloodless  ·  speed ticks rush inward  ·  the jaws bite at the end"),
]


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


def build():
    tw, th = 600, 1067
    W = 4 * tw + 5 * 40
    H = 180 + th + 280
    can = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(can)
    d.text((40, 36), "SHOT LIST  ·  10-second short  ·  one still per shot", font=font(56), fill=INK)
    d.text((40, 110), "4 shots, ~2.4 s each · close-up, wide, reaction, insert · reaction in 1 of 4 (25%) · "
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


if __name__ == "__main__":
    print(build())
