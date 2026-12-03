"""Design sheet: locked palette, cast (poses + expressions), props, set (night + dawn)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from kit import g, svg_doc, render
from finish import finish
import rama as R, ravana as V, allies as A, rig, sets as S
from palette import *
from kit import FINE

OUT = "out"
BG = CREAM
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT2 = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def panel(body, w, h, name, bg=BG):
    p = f"{OUT}/{name}.png"
    render(svg_doc(w, h, body, bg=bg), p)
    a = np.asarray(Image.open(p).convert("RGB"))
    Image.fromarray(finish(a, 0.0, seed=7, vignette=name.startswith("set"))).save(p)
    return Image.open(p)


def rama_standing(X, Y, expr="neutral"):
    b = [g(R.hair(), X + R.NECK[0], Y + R.NECK[1]), g(R.sash(), X, Y)]
    u, f, _ = rig.arm(R, R.SH_B, 8, 6, "b", (X, Y), {"hnd": "open"})
    b += [u, f, g(R.body(), X, Y), g(R.head(expr), X + R.NECK[0], Y + R.NECK[1])]
    u, f, w = rig.arm(R, R.SH_F, -14, -18, "f", (X, Y), {"hnd": "fist"})
    b += [g(R.bow(), w[0] + 2, w[1] + 18), u, f]
    return "".join(b)


def rama_draw(X, Y):
    b = [g(R.hair(stream=1), X + R.NECK[0], Y + R.NECK[1]), g(R.sash(flutter=1), X, Y)]
    b.append(g(R.body(), X, Y))
    b.append(g(R.head("focus"), X + R.NECK[0], Y + R.NECK[1], -4))
    # bow arm straight out to screen-right
    uf, ff, wf = rig.arm(R, R.SH_F, -88, -2, "f", (X, Y), {"hnd": "fist"})
    # drawing arm: elbow out to the left, hand at the cheek
    ub, fb, wb = rig.arm(R, R.SH_B, 100, 152, "b", (X, Y), {"hnd": "pinch"})
    gx, gy = wf[0] + 4, wf[1] + 16
    b.append(g(R.bow(string_to=(wb[0] - gx, wb[1] - gy)), gx, gy))
    ang = math.degrees(math.atan2(gy - wb[1], gx - wb[0]))
    b.append(g(R.arrow(length=440, lit=True), wb[0], wb[1], ang))
    b += [uf, ff, ub, fb]
    return "".join(b)


def ravana_smug(X, Y, expr="smug"):
    b = [g(V.heads_back(expr), X + V.NECK[0], Y + V.NECK[1])]
    u, f, _ = rig.arm(V, V.SH_B, 35, -92, "b", (X, Y))
    b += [u, f, g(V.body(), X, Y), g(V.head(expr), X + V.NECK[0], Y + V.NECK[1])]
    u, f, _ = rig.arm(V, V.SH_F, -35, 92, "f", (X, Y))
    b += [u, f]
    return "".join(b)


def ravana_roar(X, Y):
    b = [g(V.heads_back("anger"), X + V.NECK[0], Y + V.NECK[1])]
    u, f, _ = rig.arm(V, V.SH_B, 30, -70, "b", (X, Y))
    b += [u, f, g(V.body(), X, Y), g(V.head("anger"), X + V.NECK[0], Y + V.NECK[1] + 6, 0)]
    u, f, w = rig.arm(V, V.SH_F, -150, -30, "f", (X, Y))
    b += [u, f]
    return "".join(b)


def lak(X, Y, expr="neutral", cheer=False):
    b = [g(A.l_quiver(), X, Y)]
    kw = dict(upper_fn=A.l_upper, fore_fn=A.l_fore)
    a = (150, 12) if cheer else (8, 4)
    u, f, _ = rig.arm(A, A.SH_B, a[0], a[1], "b", (X, Y), {"hnd": "fist" if cheer else "open"}, **kw)
    b += [u, f, g(A.l_body(), X, Y), g(A.l_head(expr), X + A.NECK[0], Y + A.NECK[1])]
    a = (-150, -12) if cheer else (-8, -4)
    u, f, _ = rig.arm(A, A.SH_F, a[0], a[1], "f", (X, Y), {"hnd": "fist" if cheer else "open"}, **kw)
    b += [u, f]
    return "".join(b)


def set_frame(mode, t=0.0, cam_x=660):
    body = "".join([S.sky(mode, t), S.back(mode, t), S.mid(mode, t), S.fg(mode, t)])
    return panel(g(body, -cam_x, 0), 1080, 1920, f"set_{mode}", bg=None)


if __name__ == "__main__":
    W = 2400
    sheet = Image.new("RGB", (W, 5480), BG)
    d = ImageDraw.Draw(sheet)
    F1, F2, F3 = ImageFont.truetype(FONT, 64), ImageFont.truetype(FONT, 34), ImageFont.truetype(FONT2, 26)
    d.text((80, 50), "ONE ARROW  —  design sheet", font=F1, fill=INK)
    d.text((80, 130), "Lanka, the last night of the war. Hand-inked cel, drawn in code.", font=F3, fill=FINE)

    # palette strip
    y0 = 200
    d.text((80, y0), "LOCKED PALETTE", font=F2, fill=INK)
    sw = LOCKED + [("Skin shade", SKIN_SH), ("Skin light", SKIN_LT), ("Ink", INK), ("Fine ink", FINE)]
    for i, (nm, c) in enumerate(sw):
        x = 80 + i * 250
        d.rounded_rectangle((x, y0 + 60, x + 210, y0 + 200), 18, fill=c, outline=INK, width=4)
        d.text((x, y0 + 210), nm, font=F3, fill=INK)
        d.text((x, y0 + 242), c, font=F3, fill=FINE)
    d.text((80, y0 + 290), "Rama's blue skin follows your references: mixed from cobalt + cream "
           f"({RAMA}, shade {RAMA_SH}, light {RAMA_LT}).", font=F3, fill=INK)
    d.text((80, y0 + 324), "Night: lit = salmon, shadow = cobalt, pale moon.   Dawn: sky pale blue, "
           "lit = warm cream, shadow = blue-violet.", font=F3, fill=INK)

    # Rama row
    y = 560
    d.text((80, y), "RAMA  —  lead", font=F2, fill=INK)
    d.text((80, y + 44), "tall, slim, blue; topknot + streaming hair, gold bow taller than he is, quiver fan",
           font=F3, fill=FINE)
    p = panel(rama_standing(300, 1150), 620, 1180, "c_rama_stand")
    sheet.paste(p, (40, y + 80))
    p = panel(rama_draw(420, 1150), 1000, 1180, "c_rama_draw")
    sheet.paste(p, (600, y + 80))
    heads = "".join(g(R.hair(), 130 + (i % 2) * 250, 420 + (i // 2) * 470, 0, 1.15) +
                    g(R.head(e), 130 + (i % 2) * 250, 420 + (i // 2) * 470, 0, 1.15)
                    for i, e in enumerate(["neutral", "blink", "focus", "joy"]))
    p = panel(heads, 560, 960, "c_rama_heads")
    sheet.paste(p, (1640, y + 160))
    for i, e in enumerate(["neutral", "blink", "focus (aim)", "joy"]):
        d.text((1680 + (i % 2) * 250, y + 1100 + (i // 2) * 0), "", font=F3, fill=INK)
    d.text((1660, y + 1120), "neutral · blink · focus · joy", font=F3, fill=INK)

    # Ravana row
    y = 1840
    d.text((80, y), "RAVANA  —  lead", font=F2, fill=INK)
    d.text((80, y + 44), "huge, bare-chested; ten heads in a row under tall dome crowns, horned main crown,"
           " curled moustache, red brocade dhoti, gold pectoral plate (the arrow's target)", font=F3, fill=FINE)
    p = panel(ravana_smug(560, 1150), 1120, 1200, "c_ravana_smug")
    sheet.paste(p, (40, y + 90))
    heads = "".join(g(V.head(e, f"hh{e}"), 150 + (i % 2) * 280, 400 + (i // 2) * 470, 0, 1.25)
                    for i, e in enumerate(["smug", "anger", "shock", "fall"]))
    p = panel(heads, 580, 960, "c_ravana_heads")
    sheet.paste(p, (1150, y + 150))
    d.text((1180, y + 1120), "smug · anger · shock · fall", font=F3, fill=INK)
    p = panel(ravana_roar(330, 1150).replace("", ""), 660, 1200, "c_ravana_roar")
    p = p.resize((540, 980))
    sheet.paste(p, (1820, y + 160))
    d.text((1860, y + 1120), "roar pose", font=F3, fill=INK)

    # Lakshmana + vanaras
    y = 3160
    d.text((80, y), "LAKSHMANA  —  supporting", font=F2, fill=INK)
    d.text((80, y + 44), "shorter, stockier; curly hair + gold headband, round shield + sword", font=F3, fill=FINE)
    p = panel(lak(260, 1000) + g(A.l_head("joy"), 560, 420, 0, 1.2) + g(A.l_head("shock"), 560, 800, 0, 1.2) +
              lak(900, 1000, "joy", cheer=True), 1160, 1060, "c_lak")
    sheet.paste(p, (40, y + 90))
    d.text((80, y + 1160), "neutral · joy · shock · cheer pose", font=F3, fill=INK)
    d.text((1260, y), "VANARA SOLDIERS  —  extras", font=F2, fill=INK)
    d.text((1260, y + 44), "hunched, fur ruff, S-tail, club; one drawing per pose + breathing bob", font=F3, fill=FINE)
    p = panel(g(A.vanara("idle", "v1"), 230, 760) + g(A.vanara("cheer", "v2"), 700, 760), 1060, 900, "c_vanara")
    sheet.paste(p, (1260, y + 160))
    d.text((1300, y + 1080), "idle · cheer", font=F3, fill=INK)

    # Props
    y = 4400
    d.text((80, y), "PROPS", font=F2, fill=INK)
    props = (g(R.bow(), 120, 470, 0, 0.95) + g(R.arrow(lit=True), 260, 200) + g(V.sword(), 520, 760, 70, 1.0) +
             g(V.body(crack_amt=0.0), 1180, 1080, 0, 1.2) + g(V.body(crack_amt=1.0), 1840, 1080, 0, 1.2))
    p = panel(props, 2320, 900, "c_props")
    sheet.paste(p, (40, y + 60))
    d.text((80, y + 980), "bow · arrow · Ravana's moon-blade · pectoral plate, before and after the arrow",
           font=F3, fill=INK)

    sheet.save(f"{OUT}/sheet_cast.png")

    # Set sheet
    n = set_frame("night", 0.6)
    dn = set_frame("dawn", 0.6)
    ss = Image.new("RGB", (2400, 2260), BG)
    d2 = ImageDraw.Draw(ss)
    d2.text((80, 40), "SET  —  battlefield before burning Lanka", font=F1, fill=INK)
    d2.text((80, 120), "layers: sky · Lanka walls + towers (back) · battlefield (mid) · foreground mound   "
            "life: fire, smoke, embers, birds, banners, grass", font=F3, fill=FINE)
    ss.paste(n, (80, 200))
    ss.paste(dn, (1240, 200))
    d2.text((80, 2140), "NIGHT  (shots 1–4, start of 5)", font=F2, fill=INK)
    d2.text((1240, 2140), "DAWN  (end of shot 5)", font=F2, fill=INK)
    ss.save(f"{OUT}/sheet_set.png")
