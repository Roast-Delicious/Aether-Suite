# Minimap night glow (user Dec 1 20:05: "the moon glow doesn't look really good
# or apparent"; shot refs/minimap_night_src.png over the bright Grom'gol ground).
# Why: the night glow is white ADDed onto the scene; on sand or snow there's
# nothing left to brighten. Fix ideas: a soft navy "night sky" halo under the
# glow (normal blend) so silver has something to shine against, plus the
# day glow's rising shimmer, slower and cool.
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/Aether-Suite/'
FB = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'
src = np.asarray(Image.open(R + 'refs/minimap_night_src.png').convert('RGB')).astype(float)
H, W = src.shape[:2]
CX, CY, RO = 286.0, 237.0, 154.5          # ring centre, outer edge (measured)
yy, xx = np.mgrid[0:H, 0:W]
r = np.hypot(xx - CX, yy - CY); o = np.clip(r - RO, 0, None)
out_mask = (r >= RO - 0.5).astype(float)
# the glow sits under the buttons, the swords and the pills in game: keep them clean
for bx, by, br in ((178, 125, 20), (393, 125, 20), (167, 331, 20)):
    out_mask[np.hypot(xx - bx, yy - by) < br] = 0
out_mask[392:, :] = 0
import cv2
out_mask = cv2.GaussianBlur(out_mask, (0, 0), 3) * (r >= RO - 0.5)
# the swords: only their own pixels, softly (they're thin, a box would show)
sw = ((src[..., 0] > 170) | (src[..., 2] > 170)) & (yy > 36) & (yy < 80) & (xx > 262) & (xx < 306)
out_mask *= 1 - cv2.GaussianBlur(sw.astype(float), (0, 0), 1.2).clip(0, 1)
def tile_noise(h, w, sigma, seed):
    q = np.random.default_rng(seed).standard_normal((h, w))
    f = np.fft.fft2(q); ky = np.fft.fftfreq(h)[:, None]; kx = np.fft.fftfreq(w)[None, :]
    f *= np.exp(-(kx ** 2 + ky ** 2) * (2 * math.pi * sigma) ** 2 / 2)
    n = np.real(np.fft.ifft2(f)); return (n - n.mean()) / n.std()
N1 = tile_noise(H, W, 7, 11); N2 = tile_noise(H, W, 2.8, 12)
SILVER = np.array([206, 220, 240.]); PALEST = np.array([240, 246, 255.])
NAVY = np.array([10, 20, 42.])
# the ring in silver (option A): gold band pixels -> silver, keeping their shading
ringband = (r > RO - 7) & (r < RO + 1.5)
gold = (src[..., 0] > 150) & (src[..., 2] < 110) & ringband
lum = (src[..., 0] * 0.3 + src[..., 1] * 0.59 + src[..., 2] * 0.11) / 200
silver_ring = src.copy(); silver_ring[gold] = np.clip(SILVER[None] * np.clip(lum[gold], 0.6, 1.15)[:, None], 0, 255)
def frame(t, ring_silver, halo, shimmer, boost=1.0):
    img = (silver_ring if ring_silver else src).copy()
    if halo:   # soft night sky just outside the ring
        a = 0.55 * np.exp(-o / 13.0) * out_mask
        img = img * (1 - a[..., None]) + NAVY * a[..., None]
    g = np.exp(-o / 9.0) * out_mask                          # the glow's shape
    breath = 0.8 + 0.2 * math.sin(2 * math.pi * t)
    if shimmer:   # rising cool shimmer, two layers (slower than the day heat)
        n1 = np.roll(N1, -int(t * H * 0.5), axis=0); n2 = np.roll(N2, -int(t * H), axis=0)
        heat = np.clip(0.5 + 0.38 * (0.7 * n1 + 0.3 * n2), 0, 1) ** 1.5
        a = np.clip(g * (0.45 + 0.75 * heat) * breath, 0, 1)
    else:
        a = np.clip(g * 0.6 * breath * boost, 0, 1)
    col = SILVER * 0.85 + PALEST * 0.15
    img = img + col * a[..., None] * 0.9                     # ADD, like the game
    return np.clip(img, 0, 255).astype(np.uint8)
opts = [('A', 'Silver ring + night-sky halo + cool shimmer', dict(ring_silver=True, halo=True, shimmer=True)),
        ('B', 'Gold ring kept + night-sky halo + cool shimmer', dict(ring_silver=False, halo=True, shimmer=True)),
        ('C', 'Today\'s glow, just brighter (no halo)', dict(ring_silver=False, halo=False, shimmer=False, boost=2.0))]
crop = (110, 40, 470, 420)
font = ImageFont.truetype(FB, 16)
frames = []
for i in range(24):
    t = i / 24; tiles = []
    for k, lab, kw in opts:
        c = Image.fromarray(frame(t, **kw)).crop(crop)
        tl = Image.new('RGB', (c.width + 20, c.height + 36), (20, 22, 28)); tl.paste(c, (10, 30))
        ImageDraw.Draw(tl).text((10, 6), k + '  ' + lab, font=font, fill=(230, 230, 235)); tiles.append(tl)
    sh = Image.new('RGB', (sum(t_.width for t_ in tiles) + 20, tiles[0].height), (10, 10, 12)); x = 0
    for t_ in tiles: sh.paste(t_, (x, 0)); x += t_.width + 10
    frames.append(sh)
frames[0].save(R + 'mock/out_night_glow.gif', save_all=True, append_images=frames[1:], duration=83, loop=0)
frames[6].save('/tmp/ng.png'); print(frames[0].size)
