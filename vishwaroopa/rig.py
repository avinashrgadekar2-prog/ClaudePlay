"""Forward kinematics for the cut-out rigs: each part is drawn once in its own frame and placed."""
import math
from kit import g


def arm(mod, sh, a1, a2, side, root=(0, 0), hand_kw=None, upper_fn=None, fore_fn=None):
    """Place upper arm at shoulder sh (body coords) rotated a1, forearm at elbow rotated a1+a2.
    Angles in degrees, 0 = hanging straight down, positive = swings toward -x (counter-clockwise on screen).
    Returns svg and wrist position."""
    x, y = root[0] + sh[0], root[1] + sh[1]
    up = (upper_fn or mod.upper)(side)
    s = g(up, x, y, a1)
    r1 = math.radians(a1)
    ex, ey = x - math.sin(r1) * mod.UA, y + math.cos(r1) * mod.UA
    fo = (fore_fn or mod.fore)(side, **(hand_kw or {}))
    s2 = g(fo, ex, ey, a1 + a2)
    r2 = math.radians(a1 + a2)
    wx, wy = ex - math.sin(r2) * mod.FA, ey + math.cos(r2) * mod.FA
    return s, s2, (wx, wy)
