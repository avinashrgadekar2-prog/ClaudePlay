"""dev: render cast figures on a plain sky canvas. usage: python3 tools_fig.py which"""
import sys
from PIL import Image
from kit.rig import chain, T, S
from kit import palette as C
import stage as ST

which = sys.argv[1] if len(sys.argv) > 1 else "rama"
can = ST.new_canvas(1600, 1300, (191, 202, 240, 255))
if which == "rama":
    ST.rama(can, chain(T(330, 520), S(0.62)), expr="aim")
    ST.rama(can, chain(T(1080, 520), S(0.62)), expr="calm", near="release", hnear="splay", draw=0.0)
elif which == "ravana":
    ST.ravana(can, chain(T(760, 600), S(0.6)), expr="sneer")
elif which == "matali":
    ST.matali(can, chain(T(500, 600), S(0.7)), expr="neutral")
    ST.matali(can, chain(T(1100, 600), S(0.7)), expr="shout", near="point_chest", hnear="point")
can.convert("RGB").save(f"build/dev/fig_{which}.png")
print("ok")
