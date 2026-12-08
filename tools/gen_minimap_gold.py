# Minimap ring C + glow (user, Dec 1 06:58-07:08; mockup mock/minimap_glow.py).
#  * ring_plain/day/night.tga: 1024x1024, a solid Aether-gold band from the
#    map's edge (r 404 of 512, as before) to r 415: about 4 screen pixels on
#    the user's minimap (the old navy band, 404-430, was about 9.7).
#  * mm_glow_day.tga: soft glow just outside the ring, white + alpha (tinted
#    gold in game), wider, a little stronger over the top half (heat rises).
#    Also the mask the heat shimmer is drawn through.
#  * mm_glow_night.tga: tighter and crisper (tinted white-blue in game).
#  * mm_heat.tga: tileable soft noise, white + alpha; scrolls upward through
#    the day glow's mask, two layers at different speeds = shimmering heat.
#  * mm_night_band.tga: the night glow, bright on one side and fading round
#    the ring; turned slowly in game = a band of pale light drifting round.
# Same geometry as the ring: textures span +-K map radii, centered.
import math, struct, numpy as np
from PIL import Image, ImageDraw
MEDIA = '/home/claude/aether-suite/AetherHub/Media/'
GOLD = (255, 176, 0)

def write(n, a):          # a: HxWx4 uint8, top-left origin
    h, w = a.shape[:2]
    with open(MEDIA + n + '.tga', 'wb') as fh:
        fh.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8))
        fh.write(a[::-1][..., [2, 1, 0, 3]].tobytes())

def white(alpha):
    a = np.zeros(alpha.shape + (4,), np.uint8); a[..., :3] = 255
    a[..., 3] = np.clip(np.round(alpha * 255), 0, 255).astype(np.uint8); return a

# --- the ring
N, S = 1024, 8
B = N * S; c = B / 2
RI, RO = 404, 415
im = Image.new('RGBA', (B, B), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.ellipse((c - RO * S, c - RO * S, c + RO * S, c + RO * S), fill=GOLD + (255,))
d.ellipse((c - RI * S, c - RI * S, c + RI * S, c + RI * S), fill=(0, 0, 0, 0))
ring = np.asarray(im.resize((N, N), Image.LANCZOS)).copy()
ring[..., :3][ring[..., 3] > 0] = GOLD        # straight (not premultiplied) gold, no dark fringe
write('ring_plain', ring)   # (ring_day/ring_night retired Dec 2: ring_white is tinted in game)
# night: the ring turns silver (user Dec 1 20:12, mockup mock/night_glow.py "A")
SILVER = (206, 220, 240)

# dawn and dusk (Dec 2): one white ring tinted in game (gold, silver and the
# colors in between)
ringW = ring.copy(); ringW[..., :3][ringW[..., 3] > 0] = (255, 255, 255)
write('ring_white', ringW)

# --- glows (512: soft, no need for more). Dec 3 (user 02:35, a hard edge
# round the halo on dark ground): the glow art spans KG = 1.75 map radii, not
# the ring's K, so the tails have room to fade right out before the edge.
M = 512
K_RING, KG = 1.2821, 1.75
y, x = np.mgrid[0:M, 0:M] + 0.5
r = np.hypot(x - M / 2, y - M / 2) * (1024 / M) * (KG / K_RING)   # in ring texels
R_EDGE = 512 * KG / K_RING
up = np.clip((M / 2 - y) / (M * 0.31), -1, 1)            # +1 at the top
PX = 2.68                                                # ring texels per screen pixel (user's minimap)
def glow(width_px, k, top):
    o = np.clip((r - RO) / (width_px * PX), 0, None)
    a = np.where(r >= RO - 2, np.exp(-k * o), 0.0)
    w = np.clip((R_EDGE - 30 - r) / 140, 0, 1); a = a * w * w * (3 - 2 * w)   # a long, smooth fade to nothing well before the edge
    a *= (1 - top) + top * (0.75 + 0.35 * up) / 1.1
    return a
write('mm_glow_day', white(glow(22, 3.2, 1.0)))
# night (Dec 1 20:12): wider and softer than before (falloff ~9 px, was ~4),
# and a soft navy "night sky" halo under it (tinted navy, normal blend in
# game) so the silver has something dark to shine against on bright ground
write('mm_glow_night', white(glow(18, 2.0, 0.0)))
write('mm_night_halo', white(0.55 * glow(13, 1.0, 0.0)))
ang = np.arctan2(-(y - M / 2), x - M / 2)
band = (np.cos(ang) * 0.5 + 0.5) ** 3                    # bright on the right, fading round
write('mm_night_band', white(glow(18, 2.0, 0.0) * band))

# --- heat noise: tileable (made periodic in frequency space)
T = 256
rng = np.random.default_rng(3)
def noise(sigma):
    n = rng.standard_normal((T, T)); f = np.fft.fft2(n)
    ky = np.fft.fftfreq(T)[:, None]; kx = np.fft.fftfreq(T)[None, :]
    f *= np.exp(-2 * (math.pi * sigma) ** 2 * (kx ** 2 + ky ** 2))
    n = np.real(np.fft.ifft2(f)); return (n - n.mean()) / n.std()
n = noise(9.0) * 0.7 + noise(3.5) * 0.3
# stretched upward a little (wisps), as heat shimmer is
write('mm_heat', white(np.clip(0.5 + 0.38 * n, 0, 1) ** 1.6))
print('ok')
