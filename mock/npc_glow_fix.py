# The trainer glow as built was fainter than look 2 of npc_interest.py, which he
# picked (user Dec 29 07:47: "still no glow", with Kah Mistrunner glowing in the
# clip). Real art (wp_glow.tga) on that clip's Thunder Bluff map.
# usage: npc_glow_fix.py <clip frame 2304x1440> <out dir>
import sys, os, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H_ = os.path.dirname(os.path.realpath(__file__)) + '/../AetherHub/Media/'
im = np.asarray(Image.open(sys.argv[1]).convert('RGB'), np.float32) / 255
A = np.asarray(Image.open(H_ + 'wp_glow.tga').convert('RGBA'), np.float32)[..., 3] / 255
PX, PY, D = 552.6, 539.0, 17.0                          # Kah's pin: middle, across
def halo(c, x, y, size, a, z=1, col=(.30, .65, 1)):
    n, m = c.shape[:2]; yy, xx = np.mgrid[0:n, 0:m].astype(np.float32); s = size * z; k = A.shape[0]
    q = cv2.remap(A, (((xx + .5) - x * z) / s + .5) * k - .5, (((yy + .5) - y * z) / s + .5) * k - .5, cv2.INTER_LINEAR, borderValue=0) * a
    c[:] = c + (np.float32(col) - c) * np.clip(q, 0, 1)[..., None]
def pin(src, z): return np.clip(cv2.resize(src, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC), 0, 1) if z > 1 else src.copy()
def cell(kind, t, x0, y0, w, h, z):
    src = im[y0:y0 + h, x0:x0 + w]; c = pin(src, z); x, y = PX - x0, PY - y0
    if kind:
        b = .5 + .5 * math.cos(t * 2 * math.pi / 3.2)
        n, m = c.shape[:2]; yy, xx = np.mgrid[0:n, 0:m].astype(np.float32); disk = lambda px, py: np.clip((D / 2 + .3 - np.hypot((xx + .5) / z - px, (yy + .5) / z - py)) * z, 0, 1)[..., None]
        keep = c.copy(); halo(c, x, y, 2.9 * D, .5 + .5 * b, z)                       # the haze under every icon
        k = disk(x - 6.3, y + 8); c[:] = keep * k + c * (1 - k)                       # the vendor next to her
        flip = cv2.warpAffine(keep, np.float32([[-1, 0, 2 * x * z - 1], [0, -1, 2 * y * z - 1]]), (m, n)); own = keep * (1 - k) + flip * k      # what the vendor covered
        k = disk(x, y); c[:] = own * k + c * (1 - k)                                  # hers on top
    return (np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)
F = lambda n: ImageFont.truetype(H_ + 'Fonts/FiraSans-SemiBold.ttf', n); fps = 15; p = None
for i in range(int(3.2 * fps)):
    t = i / fps; cols = []
    for k, name in enumerate(('Installed now', 'Fixed: your soft glow, at full strength')):
        lab = Image.new('RGB', (700, 40), (10, 18, 32)); ImageDraw.Draw(lab).text((12, 20), name, (255, 176, 0) if k else (170, 176, 190), F(21), anchor='lm')
        cols.append(np.vstack([np.asarray(lab), np.hstack([cell(k, t, 330, 420, 420, 280, 1), cell(k, t, int(PX) - 35, int(PY) - 35, 70, 70, 4)])]))
    f = np.vstack(cols)
    if p is None: p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (f.shape[1], f.shape[0]), '-r', str(fps), '-i', '-', '-vf', 'split[a][b];[a]palettegen=stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=4', sys.argv[2] + '/trainer_glow_fixed.gif'], stdin=subprocess.PIPE)
    p.stdin.write(f.tobytes())
    if i in (0, 24): Image.fromarray(f).save(sys.argv[2] + '/gf%d.png' % i)
p.stdin.close(); p.wait()
