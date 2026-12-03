"""Locked palette for 'Rama cut off Ravana's head 100 times'.

Five colour families, each with one shade tone and one light tone:
  indigo : blue-violet day shadow, armour, deep sky; its palest tones are the lilac eye whites and teeth
  teal   : Rama's skin, the sea
  gold   : Lanka, crowns, chariot, the sun, Rama's silk, Brahma's arrow
  bronze : skin for Ravana and Matali
  crimson: Ravana's silks, banners, tongues, gums, tilak
Plus the two inks.
"""
from .ink import INK, FINE  # noqa: F401

INDIGO_D = "#22205a"
INDIGO = "#3e3f95"
INDIGO_L = "#8b8bd0"     # blue-violet day shadow
SKY = "#bfcaf0"          # pale blue day sky
LILAC = "#d9d3f0"        # eye whites, clouds
LILAC_L = "#f3f0fb"      # teeth, white beard
LILAC_D = INDIGO_L

TEAL_D = "#1c5752"
TEAL = "#3a8e84"
TEAL_L = "#90cdb9"

GOLD_D = "#94601a"
GOLD = "#e2a231"
GOLD_L = "#f8db80"

SKIN_D = "#83401f"       # bronze
SKIN = "#c06f3b"
SKIN_L = "#eca773"

RED_D = "#6c1420"
RED = "#b72a2f"

MOUTH = "#3a0c12"        # mouth interior (ink family)
NAIL = "#5c1a14"
NAIL_TEAL = "#173f3b"
GLINT = "#fff6e6"

RAMA_SKIN = (TEAL_D, TEAL, TEAL_L)
BRONZE = (SKIN_D, SKIN, SKIN_L)

FAMILIES = [
    ("Indigo", [INDIGO_D, INDIGO, INDIGO_L, SKY, LILAC]),
    ("Teal", [TEAL_D, TEAL, TEAL_L]),
    ("Gold", [GOLD_D, GOLD, GOLD_L]),
    ("Bronze skin", [SKIN_D, SKIN, SKIN_L]),
    ("Crimson", [RED_D, RED]),
    ("Ink", [INK, FINE]),
]
