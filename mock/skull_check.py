# The shipped skull art (not the mockup's) at its in-game size and place, on
# the user's frame: python3 mock/skull_check.py <frame.png> <out.png>
import sys, os
out = sys.argv[2]; sys.argv = sys.argv[:2]
import numpy as np, skull_marks as S
from PIL import Image
M = os.path.join(S.H, '..', 'AetherHub', 'Media', 'mark_'); PX = 1.168; CR = 80     # screen px per unit, the crest's size
def cell(name, frac, up, glow=0):
    im = Image.open(M + name + '.tga').convert('RGBA')
    if glow: g = Image.open(M + 'rareglow.tga').convert('RGBA'); g.putalpha(g.getchannel('A').point(lambda v: round(v * glow))); im.alpha_composite(g)
    return S.place(im, CR * frac * PX, CR * up * PX - S.R)
S.sheet([('Elite', 'the game file', cell('elite', .685, .546)), ('Rare', 'star at rest', cell('rare', .685, .546)), ('Rare', 'star burning', cell('rare', .685, .546, 1)),
         ('Rare elite', 'star halfway', cell('rareelite', .685, .546, .5)), ('Boss', '', cell('boss', .75, .577)), ('Rare, small', 'target of target art, enlarged', S.place(Image.open(M + 'rare_s.tga').convert('RGBA'), CR * .685 * PX, CR * .546 * PX - S.R))], out, 2)
