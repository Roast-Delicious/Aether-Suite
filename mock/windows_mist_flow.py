# Mist floating right to left (user Dec 15 11:19: "I'd like the mist to float
# right to left off screen in a believable loop"). Both layers flow left at
# different speeds (the nearer one faster, for depth) and rise and fall a
# little on slow waves; the image tiles, so it never jumps or restarts.
import os, subprocess, math
import numpy as np
from PIL import Image, ImageDraw
src = open('/home/claude/aether-suite/mock/windows_mist_anim.py').read().split('def make_mist(t):')[0]
exec(src)
UNITS = 0.7       # mock px per texture px for layer A (as before)
def make_mist(t):
    def m(w, h, seed=3):
        yy, xx = np.mgrid[0:h, 0:w]
        # in game: layer A crosses one tile (300 units) in 18 s, B in 28 s, both leftward;
        # vertical: slow sine waves, a few units up and down
        ax = xx * 0.7 + t * N / 18;  ay = yy * 0.7 + 6 * math.sin(2 * math.pi * t / 23)
        bx = xx * 1.1 + t * N / 28;  by = yy * 1.1 + 9 * math.sin(2 * math.pi * t / 31 + 1.3)
        n = 0.65 * A[ay.astype(int) % N, ax.astype(int) % N] + 0.35 * B[by.astype(int) % N, bx.astype(int) % N]
        haze = np.clip((n - 0.2) / 0.55, 0, 1) ** 1.3
        haze = haze * 0.8 + (1 - yy / h) * 0.2 * haze
        base = np.array(PANEL, float); hi = np.array((34, 52, 74), float)
        rgb = base + (hi - base) * haze[..., None] * 0.9
        return Image.fromarray(np.dstack([rgb, np.full((h, w), 255)]).astype(np.uint8), 'RGBA')
    return m
d = '/home/claude/mk/mistflow'; os.makedirs(d, exist_ok=True)
FPS, SECS = 24, 20
for i in range(FPS * SECS):
    globals()['mist'] = make_mist(i / FPS)
    window('mist').convert('RGB').save('%s/f%03d.png' % (d, i))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', d + '/f%03d.png', '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2',
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', '/home/claude/mk/mist_flow_left.mp4'], check=True)
print('ok')
