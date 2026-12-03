"""Locked palette for 'Arjuna saw the army dead before the war began'.

Five colour families, each with one shade tone and one light tone:
  shyam blue      : Krishna's skin, the pale day sky; its palest tones are the lilac eye whites and clouds
  cosmic violet   : the universe inside the cosmic form, blue-violet day shadow, mouths
  peacock teal    : the peacock feather, Arjuna's armour, Hanuman's banner
  gold            : Krishna's yellow silk, crowns, jewellery, the chariot, the sun, the light of a thousand suns
  wheat + coral   : skin for Arjuna and the warriors; coral for lips, tongues, gems, flowers
Plus the two inks.
"""
from .ink import INK, FINE  # noqa: F401

SKY = "#cfdcf6"          # pale blue day sky
LILAC = "#e6e0f5"        # eye whites, clouds
LILAC_L = "#f8f5fc"      # teeth, white beard, Arjuna's dhoti

KRISHNA_D = "#2a3d8f"    # shyam blue: deep, not Rama's pale blue
KRISHNA = "#4a69cf"
KRISHNA_L = "#93acf0"

VIOLET_D = "#1a1136"     # the cosmos
VIOLET = "#3b2876"
VIOLET_L = "#8c7fd4"     # blue-violet day shadow
LILAC_D = VIOLET_L
INDIGO_D, INDIGO, INDIGO_L = VIOLET_D, VIOLET, VIOLET_L

TEAL_D = "#0e5557"
TEAL = "#1f9688"
TEAL_L = "#8bdcc4"

GOLD_D = "#9a6410"
GOLD = "#f0b528"
GOLD_L = "#fde689"

SKIN_D = "#a4633a"       # wheat
SKIN = "#dca06b"
SKIN_L = "#f5d0a2"
RED_D = "#7c1d2c"        # coral family
RED = "#d84a40"
SAFFRON, SAFFRON_L = RED, "#f28a6c"

MOUTH = "#22102c"
NAIL = "#5a2a1c"
NAIL_BLUE = "#18234e"
GLINT = "#fff8e6"

KRISHNA_SKIN = (KRISHNA_D, KRISHNA, KRISHNA_L)
WHEAT = (SKIN_D, SKIN, SKIN_L)
BRONZE = WHEAT

FAMILIES = [
    ("Shyam blue", [KRISHNA_D, KRISHNA, KRISHNA_L, SKY, LILAC]),
    ("Cosmic violet", [VIOLET_D, VIOLET, VIOLET_L]),
    ("Peacock teal", [TEAL_D, TEAL, TEAL_L]),
    ("Gold", [GOLD_D, GOLD, GOLD_L]),
    ("Wheat + coral", [SKIN_D, SKIN, SKIN_L, RED_D, RED]),
    ("Ink", [INK, FINE]),
]
