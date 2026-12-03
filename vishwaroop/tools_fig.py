"""dev: render cast figures on a plain sky canvas. usage: python3 tools_fig.py which"""
import sys
from kit.rig import chain, T, S
import stage as ST

which = sys.argv[1] if len(sys.argv) > 1 else "krishna"
can = ST.new_canvas(1600, 1300, (207, 220, 246, 255))
if which == "krishna":
    ST.krishna(can, chain(T(420, 430), S(0.85)), expr="serene", halo=True)
    ST.krishna(can, chain(T(1150, 430), S(0.85)), expr="smile", near="reveal", far="rest_far", hfar="open", legs=False)
elif which == "arjuna":
    ST.arjuna(can, chain(T(420, 470), S(0.75)), expr="resolve")
    ST.arjuna(can, chain(T(1150, 470), S(0.75)), expr="shock", near="drop", hnear="splay", far="awe_far", hfar="splay",
              bow="falling")
elif which == "cosmic":
    ST.cosmic(can, chain(T(800, 560), S(0.38)))
can.convert("RGB").save(f"build/dev/fig_{which}.png")
print("ok")
