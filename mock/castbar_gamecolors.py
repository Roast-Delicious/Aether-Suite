# Flame colors from the game's own spell-type colors (COMBATLOG_DEFAULT_COLORS
# .schoolColoring, read in the user's WoW: Forever client Dec 15 16:02):
#   1 physical 1,1,0   2 holy 1,.9,.5   4 fire 1,.5,0   8 nature .3,1,.3
#   16 frost .5,1,1    32 shadow .5,.5,1   64 arcane 1,.5,1
# Each flame: dark ember, the game's color in the middle, near-white at the head.
import os, sys, numpy as np
__file__ = '/home/claude/aether-suite/mock/castbar_wispy.py'
exec(open(__file__).read().split("if os.environ.get('B2')")[0])
from PIL import Image, ImageDraw
GAME = {'physical': (1, 1, 0), 'holy': (1, .9, .5), 'fire': (1, .5, 0), 'nature': (.3, 1, .3),
        'frost': (.5, 1, 1), 'shadow': (.5, .5, 1), 'arcane': (1, .5, 1)}
def pal(c):
    c = np.array(c) * 255; w = np.array((255, 255, 255))
    return [tuple(c * 0.28), tuple(c * 0.62), tuple(c), tuple(c + (w - c) * 0.45), tuple(c + (w - c) * 0.85)]
for k, c in GAME.items(): SCHOOLS[k] = pal(c)
SCHOOLS['drainlife'] = pal((0.3, 1, 0.3))
ROWS = [('physical', 'Aimed Shot', 'physical (1, 1, 0)'), ('arcane', 'Arcane Missiles', 'arcane (1, .5, 1)'),
        ('fire', 'Fireball', 'fire (1, .5, 0)'), ('frost', 'Frostbolt', 'frost (.5, 1, 1)'),
        ('nature', 'Scare Beast', 'nature (.3, 1, .3)'), ('shadow', 'Shadow Bolt', 'shadow (.5, .5, 1)'),
        ('holy', 'Holy Light', 'holy (1, .9, .5)'), ('drainlife', 'Drain Life', 'Drain Life: green (exception)')]
tiles = []
for sc, sp, cap in ROWS:
    img = row(2.0, 'x', comet_flare, 13.0, sc, sp, 3.0, False, cap)
    tiles.append(img[:150, 200:CW])
im = np.vstack([np.hstack(tiles[i:i + 2]) for i in range(0, 8, 2)])
Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save('/home/claude/mk/castbar_gamecolors.png'); print(im.shape)
