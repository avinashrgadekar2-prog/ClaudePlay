"""Locked palette for 'He washed his hands in poison for the cameras'.

Five colour families, each with one shade tone and one light tone:
  blue  : cobalt        (suits, night shadow, interior shadow)
  skin  : salmon        (whole cast; also lit surfaces at night)
  pale  : lilac         (eye whites, shirts, teeth, walls, shock discs)
  accent: gold          (light shafts, brass, flash, glints)
  accent: red           (bow tie, tongue, poison label, pump)
Plus the two inks.
"""
from .ink import INK, FINE  # noqa: F401

COBALT = "#2d48a5"
COBALT_D = "#1d2e72"
COBALT_L = "#7f97d8"
SKY = "#b3c4ec"          # day sky: palest cobalt

SKIN = "#ec8467"
SKIN_D = "#c25a4c"
SKIN_L = "#f8b196"

LILAC = "#d9cce9"
LILAC_D = "#a493c6"      # blue-violet day shadow
LILAC_L = "#f1eaf7"

GOLD = "#e2a63a"
GOLD_D = "#a87028"
GOLD_L = "#f6d684"

RED = "#c3382a"
RED_D = "#87231a"

MOUTH = "#3a0e0a"        # mouth interior (ink family)
NAIL = "#6e2216"
GLINT = "#fff6e6"

FAMILIES = [
    ("Cobalt", [COBALT_D, COBALT, COBALT_L, SKY]),
    ("Salmon skin", [SKIN_D, SKIN, SKIN_L]),
    ("Lilac", [LILAC_D, LILAC, LILAC_L]),
    ("Gold", [GOLD_D, GOLD, GOLD_L]),
    ("Red", [RED_D, RED]),
    ("Ink", [INK, FINE]),
]
