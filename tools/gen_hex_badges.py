# Hex badges (AetherFrames 1.27.0; user Dec 22 05:09-06:08, option E of
# mock/badges_hires.py): the level hex at 6 o'clock on every crest and the
# target's threat hex at 1 o'clock, in place of the coins and the round gem.
# 128 px, pointy top and bottom, the hex's corners on the box's circle.
#   badge_hex        solid white hex (the drop shadow; tinted black)
#   badge_hex_rim    the rim: a white-to-dark metal ramp, tinted by the game
#                    (blue on your crests, the target's ring color on it)
#   badge_hex_face   the navy face inside the rim (its own colors)
#   badge_hex_fill   the threat fill inside the rim: a white ramp, tinted
#                    gray or amber by the game
#   badge_hex_blood  the threat fill when it's on you: the blood's own reds
#                    (sampled from liq_blood_full: body ~(62,7,5), lit edge
#                    up to (255,28,24); user 05:24 "match the color of blood")
#   python3 tools/gen_hex_badges.py
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gen_skins_art import write_rgba
MEDIA = os.path.join(HERE, '..', 'AetherHub', 'Media')

N, SS = 128, 4
INNER = 0.85            # the face and fill, of the hex's size (the rim is the rest)
M = N * SS
yy, xx = (np.mgrid[0:M, 0:M] + 0.5) / M * 2 - 1       # -1..1, y down
V = (yy + 1) / 2                                       # 0 top .. 1 bottom


def hex_inside(r):
    """pointy-top hex with its corners at radius r (of the half box)"""
    ax, ay = np.abs(xx), np.abs(yy)
    c30 = np.cos(np.pi / 6)
    return (ax <= r * c30) & (ax * 0.5 + ay * c30 <= r * c30)


def down(a):
    return a.reshape(N, SS, N, SS, *a.shape[2:]).mean((1, 3))


def ramp(stops):
    t = V[..., None]
    out = np.zeros(V.shape + (3,), np.float32)
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        k = np.clip((t - t0) / (t1 - t0), 0, 1)
        sel = (t >= t0) & (t <= t1)
        out = np.where(sel, np.array(c0) * (1 - k) + np.array(c1) * k, out)
    return out


def save(name, rgb, mask):
    a = down(mask.astype(np.float32))
    prem = down(rgb * mask[..., None])
    rgbd = np.where(a[..., None] > 1e-4, prem / np.maximum(a[..., None], 1e-4), 0)
    im = np.concatenate([np.clip(rgbd, 0, 1), a[..., None]], 2)
    write_rgba(os.path.join(MEDIA, name + '.tga'), Image.fromarray((im * 255 + 0.5).astype(np.uint8), 'RGBA'))
    print('ok', name)


R = 0.97                 # a hair inside the box, so the edge antialiases
outer, inner = hex_inside(R), hex_inside(R * INNER)
white = np.ones(V.shape + (3,), np.float32)
save('badge_hex', white, outer)
save('badge_hex_rim', ramp([(0, (1, 1, 1)), (0.5, (0.86, 0.86, 0.86)), (1, (0.32, 0.32, 0.32))]), outer)
save('badge_hex_face', ramp([(0, (0.13, 0.17, 0.27)), (1, (0.035, 0.055, 0.10))]), inner)
save('badge_hex_fill', ramp([(0, (1, 1, 1)), (1, (0.45, 0.45, 0.45))]), inner)
save('badge_hex_blood', ramp([(0, (0.62, 0.07, 0.06)), (0.18, (0.40, 0.04, 0.03)), (1, (0.16, 0.02, 0.015))]), inner)
