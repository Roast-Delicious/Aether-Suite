# Check of the built art (Dec 19): the sun's streamer sheets and outward heat
# composited the way AetherSkins draws them (STREAM_A .55 x each sheet's beat,
# heat layers' SetTexCoord windows), next to the approved mock (S2 + H1, 55%).
import sys, math, numpy as np
from PIL import Image
R = '/home/claude/aether-suite/'
OUT_I = sys.argv[1]
src = open(R + 'mock/minimap_sun_heat.py').read()
sys.argv = ['x', '/dev/null']
exec(src.split("font = ImageFont")[0])
BASE_L = [s['L'] for s in STREAM]
for s, L in zip(STREAM, BASE_L): s['L'] = L * 0.55
SHEETS = [place(art('mm_streams_%d' % k), 1.5) for k in (1, 2, 3)]
PER = [(6, 0.0), (12, 0.37), (12, 0.71)]
def game(t):
    st = sum(0.55 * (0.55 + 0.45 * math.sin(2 * math.pi * (t / p + ph))) * sh for sh, (p, ph) in zip(SHEETS, PER)) * outm
    light = light_with(t, h1) + st
    lit = np.minimum(np.clip(light * vis, 0, 1.2)[..., None] * SUN, 1.0)
    img = plate + 255 * lit
    return np.clip(img * (1 - btn[..., None]) + frame * btn[..., None], 0, 255)
a = frame_of(3.0, h1)[0:380, 10:390]; b = game(3.0)[0:380, 10:390]
Image.fromarray(np.concatenate([a, np.zeros((380, 6, 3)), b], 1).astype(np.uint8)).save(OUT_I)
