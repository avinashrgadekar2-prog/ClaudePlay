"""dev: assemble Midgley full figure with the rig"""
import sys
import numpy as np
from PIL import Image
from kit.rig import Part, place, chain, T, R, S, local
from cast import midgley_head as MH, midgley_body as MB

def build(expr='smug', far='spread_far', near='spread_near', hfar=('open', False, False), hnear=('open', True, True), scale=0.5, W=800, H=1000, ox=400, oy=330, head_rot=0):
    can = Image.new('RGBA', (W, H), (217, 204, 233, 255))
    cam = chain(T(ox, oy), S(scale))
    torso = Part('m.torso', lambda: MB.torso(), MB.TORSO_BOX, (0, 0))
    head = Part(f'm.head.{expr}', lambda: MH.head(expr), MH.BOX, MH.NECK)
    col = Part('m.collar', MB.collar, MB.COLLAR_BOX, (0, 0))
    def arm_hand(pose, near_, hspec):
        a = Part(f'm.arm.{pose}.{near_}', lambda: MB.arm(pose, near_), MB.ARM_BOX, (0, 0))
        kind, lit, flip = hspec
        h = Part(f'm.hand.{kind}.{lit}.{flip}', lambda: MB.hand_part(kind, lit, flip), MB.HAND_BOX, (0, 0))
        return a, h
    sh_f, sh_n = MB.SH_FAR, MB.SH_NEAR
    af, hf = arm_hand(far, False, hfar)
    an, hn = arm_hand(near, True, hnear)
    Mf = chain(cam, T(*sh_f))
    wx, wy, wa = MB.wrist(far)
    place(can, hf, chain(Mf, T(wx, wy), R(wa)))
    place(can, af, Mf)
    place(can, torso, cam)
    place(can, head, chain(cam, local(head, 0, 0, head_rot)))
    place(can, col, cam)
    Mn = chain(cam, T(*sh_n))
    place(can, an, Mn)
    wx, wy, wa = MB.wrist(near)
    place(can, hn, chain(Mn, T(wx, wy), R(wa)))
    return can

a = build()
b = build('neutral', far='pour', near='cup', hfar=('grip', False, False), hnear=('cup', True, True))
c = Image.new('RGBA', (1600, 1000)); c.paste(a, (0, 0)); c.paste(b, (800, 0))
c.save('build/dev/fig.png')
