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

SRC = '/home/claude/aether-suite/tools/art_src/'   # art used only as input by other tools, not shipped
def write(n, a, to=None):  # a: HxWx4 uint8, top-left origin
    h, w = a.shape[:2]
    with open((to or MEDIA) + n + '.tga', 'wb') as fh:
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
K_RING, KG = 1.2821, 2.2     # Dec 18: 1.75 -> 2.2, room for the wider corona and its rays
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
# Dec 18 (user 02:23-05:49, mocks mock/minimap_corona*.py, picked M2 + S3,
# then Y3 sunlight yellow; "go" 06:03): the ring is made of light (no solid
# band while the glow is on), with a wide, see-through corona; rays stream
# outward from it. Sizes in the mock's units (its clip: 2.964 ring texels a
# pixel), converted to ring texels here.
MPX = 2.964                      # ring texels per mock pixel
RC = 409.5                       # the ring's middle line (RI..RO), ring texels
def corona(cw, ck):
    d = (r - RC) / MPX           # mock pixels outside the ring's line
    o = np.clip(d / (cw * PX / MPX), 0, None)
    a = np.where(d >= 0, np.exp(-ck * o ** 1.3), 0.0)
    w = np.clip((R_EDGE - 30 - r) / 140, 0, 1); return a * w * w * (3 - 2 * w)
write('mm_glow_day', white(corona(42, 2.0)))       # sun: the steady half of the corona
write('mm_glow_night', white(corona(46, 1.5)))     # moon
# (the night halo and band left the game with the E1 moon, Dec 19; the halo is
# still the shape of the rain's shadow, so it is kept for tools/gen_sky_art.py)
write('mm_night_halo', white(0.5 * glow(24, 1.0, 0.0) * (r >= RC)), SRC)
ang = np.arctan2(-(y - M / 2), x - M / 2)
# the mask the rays are seen through: only outside the ring's line
dd = (r - RC) / MPX
write('mm_ring_outside', white(np.clip(dd / 2.0, 0, 1) ** 1.0 * (r < R_EDGE - 4)))

# rays (glow-sized art; the game scales each layer 1.0 -> 1.19 as it fades
# in and out, so the rays grow outward from the ring): soft streaks round the
# ring, full brightness inside the ring's line (hidden by mm_ring_outside),
# fading out over L mock pixels past it.
def rays(kmax, sharp, L, ck, seed):
    g = np.random.default_rng(seed)
    v = np.zeros_like(ang)
    for k in range(5, kmax):
        v += g.standard_normal() / k ** 0.6 * np.cos(k * ang + g.uniform(0, 6.283))
    v = (v - v.mean()) / v.std()
    pat = np.clip(0.5 + 0.45 * v, 0, 1) ** sharp
    o = np.clip(dd, 0, None) / L
    w = np.clip((R_EDGE - 30 - r) / 140, 0, 1)
    return pat * np.exp(-ck * o ** 1.3) * w * w * (3 - 2 * w)
# (mm_rays / mm_rays_soft, drawn by rays() above, were retired with the 1.26-1.29 sun and moon)

# the ring itself as light (ring-sized art, 1:1 ring texels): a soft core on
# its line and a little light spilling inward over the map's edge
yr, xr = np.mgrid[0:1024, 0:1024] + 0.5
d1 = (np.hypot(xr - 512, yr - 512) - RC) / MPX
core = np.exp(-(d1 / 2.7) ** 2) + 0.35 * np.exp(-np.clip(-d1, 0, None) / 4) * (d1 < 0)
write('mm_ring_light', white(np.clip(core, 0, 1) * (d1 > -40)))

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
