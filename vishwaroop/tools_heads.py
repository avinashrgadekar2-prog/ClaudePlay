"""dev: render expression heads side by side. usage: python3 tools_heads.py module [expr...]"""
import importlib, sys
from PIL import Image
from kit.ink import K
from kit.raster import svg_doc, rasterize

mod = importlib.import_module("cast." + sys.argv[1])
fn = getattr(mod, sys.argv[2]) if len(sys.argv) > 2 and not sys.argv[2] in getattr(mod, "EXPR", {}) else mod.head
names = [a for a in sys.argv[2:] if a in getattr(mod, "EXPR", {})] or list(mod.EXPR)
K.scale = float(__import__("os").environ.get("SC", 1.1))
box = getattr(mod, "BOX")
ims = []
for n in names:
    K.ids = 0
    ims.append(rasterize(svg_doc(mod.head(n), *box, K.scale, bg="#cfdcf6")))
W = sum(i.width for i in ims); H = max(i.height for i in ims)
sheet = Image.new("RGB", (W, H), "white")
x = 0
for i in ims:
    sheet.paste(i, (x, 0)); x += i.width
sheet.save(f"build/dev/heads_{sys.argv[1]}.png"); print(sheet.size)
