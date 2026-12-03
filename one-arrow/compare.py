"""Side-by-side: the user's references next to our designs."""
from PIL import Image, ImageDraw, ImageFont
U = "/root/.claude/uploads/5391a05d-b926-5c1b-975e-c6915e0aba18/"
refs_r = ["dde2961d-image.jpg", "071c9939-image.jpg", "2ed4e50f-image.jpg"]
refs_v = ["ecc42fed-image.jpg", "90180f04-image.jpg", "343e8ff8-image.jpg"]
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 34)
cv = Image.new("RGB", (2400, 2000), "#f4e4c0")
d = ImageDraw.Draw(cv)

def fit(im, w, h):
    im = im.convert("RGB"); im.thumbnail((w, h)); return im

def row(y, refs, ours, label):
    d.text((40, y), label, font=F, fill="#170b08")
    x = 40
    for r in refs:
        im = fit(Image.open(U + r), 470, 860); cv.paste(im, (x, y + 60)); x += im.width + 20
    d.text((x + 20, y + 20), "ours →", font=F, fill="#4d140a")
    for o, box in ours:
        im = fit(Image.open(o).crop(box), 600, 860); cv.paste(im, (x + 20, y + 60)); x += im.width + 20

row(20, refs_r, [("out/c_ravana_smug.png", (0, 0, 1120, 1200))], "RAVANA: references")
row(1000, refs_v, [("out/c_rama_draw.png", (100, 150, 1000, 1180))],
    "RAMA: references")
cv.save("out/compare_refs.png")
