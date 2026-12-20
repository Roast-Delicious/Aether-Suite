# Check of the built R2b art (Dec 20): mm_streams_1..3 drawn the way
# AetherSkins_Streams draws them (each sheet 1.5/2.2 of the glow, grown by
# up to 11% and faded over 4 s, staggered, turned each cycle), next to the
# approved mock (R2b at 50%).
import sys, math, numpy as np
from PIL import Image
R = '/home/claude/aether-suite/'
OUT_I = sys.argv[1]
src = open(R + 'mock/minimap_sun_r2b_len.py').read()
sys.argv = ['x', '/dev/null']
exec(src.split("OPTS_L = [")[0])
ART = [art('mm_streams_%d' % k) for k in (1, 2, 3)]
def game(t):
    st = np.zeros_like(rpx)
    for i in range(3):
        u = t / 4 + i / 3; cyc = math.floor(u); p = u - cyc
        st += 0.75 * math.sin(math.pi * p) ** 1.2 * place(ART[i], 1.5, 1 + 0.11 * p, ((cyc * 3 + i + 1) * 2.39996) % (2 * math.pi))
    light = light_with(t, h1) + st * outm
    lit = np.minimum(np.clip(light * vis, 0, 1.2)[..., None] * SUN, 1.0)
    img = plate + 255 * lit
    return np.clip(img * (1 - btn[..., None]) + frame * btn[..., None], 0, 255)
rows = [np.concatenate([frame_len(t, 0.5)[0:380, 10:390], np.zeros((380, 6, 3)), game(t)[0:380, 10:390]], 1) for t in (1.0, 2.6)]
Image.fromarray(np.concatenate(rows, 0).astype(np.uint8)).save(OUT_I)
