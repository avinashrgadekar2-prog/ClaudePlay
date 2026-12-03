"""Locked palette for Vishwaroopa: five colours, plus a shade and light tone of the one skin, and mixes."""
INK = "#170b08"

BLUE = "#22408f"      # the one blue: Krishna's skin is mixed from it, night/cosmos, shadows
SKIN = "#e8865b"      # the one warm skin (Arjuna, the armies)
PALE = "#f6ead2"      # pale: horses, light, clouds, pearls
GOLD = "#f0a623"      # accent 1: pitambara, crowns, chariot, the thousand suns
CRIMSON = "#a52342"   # accent 2: Arjuna's cloth, flags, gems, fire

LOCKED = [BLUE, SKIN, PALE, GOLD, CRIMSON]


def _h(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    A, B = _h(a), _h(b)
    return "#%02x%02x%02x" % tuple(int(round(x + (y - x) * t)) for x, y in zip(A, B))


SKIN_SH = mix(SKIN, CRIMSON, 0.45)
SKIN_LT = mix(SKIN, PALE, 0.45)
KR = mix(BLUE, PALE, 0.36)          # Krishna's skin
KR_SH = mix(BLUE, PALE, 0.12)
KR_LT = mix(BLUE, PALE, 0.6)
WHITE = "#fffaf0"
HAIR = mix(INK, BLUE, 0.18)

DAY_SKY = mix(BLUE, "#d6ecff", 0.52)
DAY_SKY_HI = mix(BLUE, "#e4f2ff", 0.66)
SHADE = mix(mix(BLUE, CRIMSON, 0.28), PALE, 0.38)     # blue-violet shadow
SHADE_DK = mix(mix(BLUE, CRIMSON, 0.28), PALE, 0.15)
SAND = mix(GOLD, PALE, 0.5)                           # warm lit ground
SAND_HI = mix(GOLD, PALE, 0.72)
DUST = mix(PALE, SKIN, 0.22)
COSMOS = mix(BLUE, INK, 0.58)
COSMOS_HI = mix(BLUE, INK, 0.3)
FIRE = mix(GOLD, CRIMSON, 0.35)
