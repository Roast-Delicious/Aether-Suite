# B3 animated (user Dec 15 08:18: "I love B3. Will the mist be animated?").
# Two layers of tileable haze drifting slowly in different directions,
# like the game would do by sliding one texture's coordinates.
import numpy as np
from PIL import Image
src = open('/home/claude/aether-suite/mock/windows_wispy.py').read().split('opts = [')[0]
exec(src)
N = 256
def tile_noise(seed, cutoff):
    rng = np.random.default_rng(seed)
    f = np.fft.fft2(rng.standard_normal((N, N)))
    ky, kx = np.meshgrid(np.fft.fftfreq(N), np.fft.fftfreq(N), indexing='ij')
    f *= np.exp(-(kx ** 2 + ky ** 2) / (2 * cutoff ** 2))
    n = np.real(np.fft.ifft2(f)); return (n - n.min()) / (n.max() - n.min())
A, B = tile_noise(1, 0.012), tile_noise(2, 0.022)
SPEED = float(__import__('os').environ.get('SPEED', '1'))
def make_mist(t):
    def m(w, h, seed=3):
        yy, xx = np.mgrid[0:h, 0:w]
        # layer A drifts right and up, B drifts left, slower: ~90 s and ~140 s a loop in game
        ax = (xx * 0.7 + t * SPEED * N / 90) % N; ay = (yy * 0.7 - t * SPEED * N / 300) % N
        bx = (xx * 1.1 - t * SPEED * N / 140) % N; by = (yy * 1.1) % N
        n = 0.65 * A[ay.astype(int), ax.astype(int)] + 0.35 * B[by.astype(int), bx.astype(int)]
        haze = np.clip((n - 0.2) / 0.55, 0, 1) ** 1.3
        haze = haze * 0.8 + (1 - yy / h) * 0.2 * haze
        base = np.array(PANEL, float); hi = np.array((34, 52, 74), float)
        rgb = base + (hi - base) * haze[..., None] * 0.9
        return Image.fromarray(np.dstack([rgb, np.full((h, w), 255)]).astype(np.uint8), 'RGBA')
    return m
import os, subprocess
d = '/home/claude/mk/mistf'; os.makedirs(d, exist_ok=True)
FPS = 24; SECS = 6
for i in range(FPS * SECS):
    t = i / FPS                      # seconds of video; SPEED = game seconds per video second
    globals()['mist'] = make_mist(t)
    window('mist').convert('RGB').save('%s/f%03d.png' % (d, i))
out = '/home/claude/mk/mist_x%d.mp4' % int(SPEED)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', d + '/f%03d.png', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', out], check=True)
print(out)
