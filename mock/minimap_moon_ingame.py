# Check of the built moon art (Dec 19, E1): mm_moon_* composited the way
# AetherSkins draws them (sky BLEND .82, stars BLEND, corona BLEND gray-white,
# core BLEND white, shine ADD .18, rim BLEND .55 of mm_ring_light), next to
# the approved mock, on the gray and purple Darnassus frames.
import sys, math, numpy as np
from PIL import Image
R = '/home/claude/aether-suite/'
OUT_C = sys.argv[1]
src = open(R + 'mock/minimap_moon_eclipse.py').read()
sys.argv = ['x', '/dev/null']
exec(src.split("OPTS_E = [")[0])
FR = {k: fr_of(k) for k in ('gray', 'purple')}
def P(n, span): return place(art(n), span)
L = dict(sky=P('mm_moon_sky', 1.5), s1=P('mm_moon_stars_1', 1.5), s2=P('mm_moon_stars_2', 1.5), cor=P('mm_moon_corona', 1.75),
         core=P('mm_moon_core', 1.75), add=P('mm_moon_add', 1.75), rim=P('mm_ring_light', 1.2821))
def game(fr):
    img = blend(fr.copy(), L['sky'] * 0.82 * vis, SKY)
    img = blend(img, np.clip(L['s1'] + L['s2'], 0, 1) * 0.78 * vis, np.ones(3))
    img = blend(img, L['cor'] * vis, WHITE_OUT)
    img = blend(img, L['core'] * vis, np.ones(3))
    img = addl(img, L['add'] * 0.18 * vis, np.ones(3))
    img = blend(img, L['rim'] * 0.55 * vis, np.ones(3))
    return np.clip(img * (1 - btn[..., None]) + fr * btn[..., None], 0, 255)
rows = [np.concatenate([eclipse(FR[k], 2.0, WHITE_IN, WHITE_OUT, True), np.zeros((SH_, 6, 3)), game(FR[k])], 1) for k in FR]
Image.fromarray(np.clip(np.concatenate(rows, 0), 0, 255).astype(np.uint8)).save(OUT_C)
