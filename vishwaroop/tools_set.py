"""dev: render the battlefield and the chariot with horses and riders"""
from kit.rig import chain, T, S, R, place
import stage as ST
from sets import kurukshetra as KU

can = ST.new_canvas(1080, 1920, (207, 220, 246, 255))
for n, p, d in ST.set_layers(KU, "kuru"):
    place(can, p, chain(T(540, 960), S(0.6), T(-540, -1000)))
ST.chariot(can, chain(T(250, 1500), S(0.36)), t=0.3)
can.convert("RGB").save("build/dev/set_kuru.png")
print("ok")
