"""Locked palette for 'Rama cut off Ravana's head 100 times'.

Five colour families, each with one shade tone and one light tone:
  blue            : Rama's skin, the sky, the sea; its palest tones are the lilac eye whites
  indigo          : blue-violet day shadow, Matali's tunic, Ravana's chariot, the hill
  saffron+crimson : dhotis, Rama's upper cloth, banners, mouths, gums, tilak, gems
  gold            : Lanka, crowns, jewellery, bow, chariot, the sun, Brahma's arrow
  bronze          : skin for Ravana and Matali
Plus the two inks.
"""
from .ink import INK, FINE  # noqa: F401

INDIGO_D = "#23235f"
INDIGO = "#3c3f93"
INDIGO_L = "#8b8bd0"     # blue-violet day shadow
SKY = "#c8d4f3"          # pale blue day sky
LILAC = "#e0daf3"        # eye whites, clouds
LILAC_L = "#f4f1fb"      # teeth, white beard
LILAC_D = INDIGO_L

# Rama's blue (kept under the TEAL names the cast modules use)
TEAL_D = "#4a63c0"
TEAL = "#7f9de6"
TEAL_L = "#b6c8f5"
BLUE_D, BLUE, BLUE_L = TEAL_D, TEAL, TEAL_L

GOLD_D = "#94601a"
GOLD = "#e2a231"
GOLD_L = "#f8db80"

SKIN_D = "#9c5530"       # bronze
SKIN = "#d68c58"
SKIN_L = "#f2bf8e"

RED_D = "#6c1420"
RED = "#b72a2f"
SAFFRON = "#e8722a"
SAFFRON_L = "#f7a65a"

MOUTH = "#3a0c12"        # mouth interior (ink family)
NAIL = "#5c1a14"
NAIL_TEAL = "#26306e"
GLINT = "#fff6e6"

RAMA_SKIN = (TEAL_D, TEAL, TEAL_L)
BRONZE = (SKIN_D, SKIN, SKIN_L)

FAMILIES = [
    ("Blue", [TEAL_D, TEAL, TEAL_L, SKY, LILAC]),
    ("Indigo", [INDIGO_D, INDIGO, INDIGO_L]),
    ("Saffron + crimson", [RED_D, RED, SAFFRON, SAFFRON_L]),
    ("Gold", [GOLD_D, GOLD, GOLD_L]),
    ("Bronze skin", [SKIN_D, SKIN, SKIN_L]),
    ("Ink", [INK, FINE]),
]
