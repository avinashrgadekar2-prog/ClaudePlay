"""Locked palette for One Arrow. Five colours; everything else is a mix of these or the ink."""

COBALT = "#2a45a8"    # blue: night shadow, Rama's dhoti, vanara banner
SKIN = "#ee7457"      # salmon: the whole cast's skin, and lit surfaces at night
CREAM = "#f4e4c0"     # pale: moon, cloth, eye whites, dawn light
GOLD = "#e2a42a"      # accent: crowns, bow, fire, vanara fur
RED = "#b3202c"       # accent: Ravana's brocade, tilak, fletching, flame cores

# skin gets exactly one darker and one lighter tone
SKIN_SH = "#c1473a"   # where something throws shade
SKIN_LT = "#f9a384"   # where fat or bone catches light


def mix(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


INK = "#170b08"
# set-only derived tones (mixes of the locked five, not new hues)
NIGHT_SKY = mix(COBALT, INK, 0.45)
NIGHT_SKY_HI = mix(COBALT, CREAM, 0.12)
DAY_SKY = mix(COBALT, "#ffffff", 0.5)
SHADE_DAY = mix(COBALT, SKIN, 0.35)      # blue-violet shadow by day
SMOKE = mix(COBALT, INK, 0.2)
WHITE = mix(CREAM, "#ffffff", 0.5)       # eye whites, glint

LOCKED = [("Cobalt", COBALT), ("Salmon skin", SKIN), ("Cream", CREAM), ("Gold", GOLD), ("Red", RED)]

# Rama's skin follows the references (blue), mixed from the locked cobalt + cream: not a new hue.
RAMA = mix(COBALT, CREAM, 0.45)
RAMA_SH = mix(COBALT, CREAM, 0.2)
RAMA_LT = mix(COBALT, CREAM, 0.68)
HORN = mix(RED, INK, 0.55)
WOOD = mix(GOLD, RED, 0.45)
