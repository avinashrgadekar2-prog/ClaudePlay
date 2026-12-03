"""Stage: puts cast rigs and set layers together. Used by the design sheet and the shots."""
import numpy as np
from PIL import Image

from kit.rig import Part, place, chain, T, R, S, local
from cast import midgley_head as MH, midgley_body as MB, reporters as RP
from sets import pressroom as PR, miami as MI, night as NI

_P = {}


def part(name, fn, box, pivot=(0, 0)):
    if name not in _P:
        _P[name] = Part(name, fn, box, pivot)
    return _P[name]


def set_layers(mod, prefix):
    return [(n, part(f"{prefix}.{n}", fn, mod.BOX), d) for (n, fn, d) in mod.LAYERS]


# ------------------------------------------------------------------ Midgley
HEAD_SCALE = 1.2
HAND_SCALE = 1.22


def midgley(can, M, expr="neutral", far="hang", near="hang", hfar=("limp", False, False), hnear=("limp", True, False),
            head_rot=0.0, head_dy=0.0, far_rot=0.0, near_rot=0.0, wrist_far=0.0, wrist_near=0.0, legs=True,
            far_prop=None, near_prop=None, seated=False, breathe=0.0, near_over_head=False, draw=True, near_first=False,
            far_over=False):
    """M maps torso units (neck base = 0,0) to canvas px. breathe: 0..1 chest rise."""
    torso = part("m.torso.legs" if legs else "m.torso", (lambda: MB.torso(legs=True)) if legs else (lambda: MB.torso(legs=False)),
                 MB.TORSO_BOX if legs else MB.TORSO_BOX_NOLEGS)
    head = part(f"m.head.{expr}", lambda e=expr: MH.head(e), MH.BOX, MH.NECK)
    col = part("m.collar", MB.collar, MB.COLLAR_BOX)
    by = -6 * breathe

    def arm_and_hand(pose, near_, hspec, sh, rot, wr, prop):
        a = part(f"m.arm.{pose}.{near_}", lambda p=pose, n=near_: MB.arm(p, n), MB.ARM_BOX)
        kind, lit, flip = hspec
        h = part(f"m.hand.{kind}.{lit}.{flip}", lambda k=kind, l=lit, f=flip: MB.hand_part(k, l, f), MB.HAND_BOX)
        Ma = chain(M, T(sh[0], sh[1] + by), R(rot))
        wx, wy, wa = MB.wrist(pose)
        Mh = chain(Ma, T(wx, wy), R(wa + wr), S(HAND_SCALE))
        return a, h, Ma, Mh, prop

    far_ = arm_and_hand(far, False, hfar, MB.SH_FAR, far_rot, wrist_far, far_prop)
    near_ = arm_and_hand(near, True, hnear, MB.SH_NEAR, near_rot, wrist_near, near_prop)

    Mhead = chain(M, T(0, -4 + by + head_dy), R(head_rot), S(HEAD_SCALE), T(-MH.NECK[0], -MH.NECK[1]))
    mats = dict(far_hand=far_[3], near_hand=near_[3], far_arm=far_[2], near_arm=near_[2], head=Mhead)
    if not draw:
        return mats

    def draw_arm(x):
        a, h, Ma, Mh, prop = x
        if prop is not None and prop.get("under", True):
            prop["draw"](can, chain(Mh, prop["M"]))
        place(can, h, Mh)
        place(can, a, Ma)
        if prop is not None and not prop.get("under", True):
            prop["draw"](can, chain(Mh, prop["M"]))

    if near_first:
        draw_arm(near_)
    if not far_over:
        draw_arm(far_)
    place(can, head, Mhead)
    if seated:
        place(can, torso, chain(M, T(0, by)))
        place(can, col, chain(M, T(0, by)))
        place(can, part("m.blanket", MB.blanket, MB.BLANKET_BOX), M)
    else:
        place(can, torso, chain(M, T(0, by)))
        place(can, col, chain(M, T(0, by)))
    if far_over:
        draw_arm(far_)
    if not near_first:
        draw_arm(near_)
    return mats


def bottle_prop(open_=False):
    b = part(f"prop.bottle.{open_}", lambda: MB.bottle(tilt_open=open_), MB.BOTTLE_BOX)
    return lambda can, M: place(can, b, M)


# ------------------------------------------------------------------ reporters
def gus(can, M, expr="neutral", pencil=0.0, breathe=0.0, head_rot=0.0):
    body = part("gus.body", RP.gus_body, RP.GUS_BODY_BOX)
    head = part(f"gus.head.{expr}", lambda e=expr: RP.gus_head(e), RP.GUS_HEAD_BOX, RP.GUS_NECK)
    pen = part("gus.pencil", RP.gus_pencil_hand, RP.GUS_PENCIL_BOX)
    by = -5 * breathe
    Mh = chain(M, T(0, 24 + by), R(head_rot), T(-RP.GUS_NECK[0], -RP.GUS_NECK[1]))
    place(can, head, Mh)
    place(can, body, chain(M, T(0, by * 0.5)))
    place(can, pen, chain(M, T(20 + 6 * np.sin(pencil * 6.28), 200 + 4 * np.cos(pencil * 12.5)), R(-30 + 6 * np.sin(pencil * 6.28))))
    return dict(head=Mh, cigar=(Mh @ np.array([214, 71, 1]))[:2])


def pip(can, M, expr="neutral", arm_rot=-28.0, breathe=0.0, head_rot=0.0):
    body = part("pip.body", RP.pip_body, RP.PIP_BODY_BOX)
    head = part(f"pip.head.{expr}", lambda e=expr: RP.pip_head(e), RP.PIP_HEAD_BOX, RP.PIP_NECK)
    arm = part("pip.arm", RP.pip_flash_arm, RP.PIP_FLASH_BOX)
    by = -4 * breathe
    Ma = chain(M, T(-86, 34 + by), R(arm_rot))
    place(can, arm, Ma)
    place(can, body, M)
    Mh = chain(M, T(0, 14 + by), R(head_rot), T(-RP.PIP_NECK[0], -RP.PIP_NECK[1]))
    place(can, head, Mh)
    return dict(head=Mh, flash=(Ma @ np.array([30, -350, 1]))[:2])


def new_canvas(w=1080, h=1920, col=(0, 0, 0, 255)):
    return Image.new("RGBA", (w, h), col)
