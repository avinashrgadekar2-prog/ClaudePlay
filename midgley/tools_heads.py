"""dev: render Midgley expression heads side by side"""
import sys
from PIL import Image
from kit.ink import K
from kit.raster import svg_doc, rasterize
from cast import midgley_head as MH

names = sys.argv[1:] or list(MH.EXPR)
K.scale = 1.6
ims = []
for n in names:
    K.ids = 0
    x0, y0, x1, y1 = MH.BOX
    ims.append(rasterize(svg_doc(MH.head(n), x0, y0, x1, y1, K.scale, bg='#d9cce9')))
W = sum(i.width for i in ims); H = max(i.height for i in ims)
sheet = Image.new('RGB', (W, H), 'white')
x = 0
for i in ims:
    sheet.paste(i, (x, 0)); x += i.width
sheet.save('build/dev/heads.png'); print(sheet.size)
