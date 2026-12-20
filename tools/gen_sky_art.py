# Art for the minimap's sky (user Dec 19 20:24-21:50, mocks
# mock/minimap_sun_short.py, mock/minimap_edge_fix.py,
# mock/minimap_rain_anim.py). White + alpha TGAs, tinted in game.
#  * mm_streams_1..3 (512, spanning +-1.5 map radii): the sun's eclipse
#    streamers (S2 at 55% length), 70 fine strands of uneven length, split
#    into three sheets that brighten and dim on their own beats in game.
#  * mm_beams_soft_1..3 (512, +-2.0 radii): the moon's soft beams, 13 of
#    uneven length split into three sheets (each fades in and out and turns
#    a new way each cycle). Uneven reach = no circle where the light stops.
#  * mm_ring_sheen (1024, +-K like mm_ring_light): the ring line lit only at
#    the upper left (cos^3 around 125 deg): rain's wet sheen.
#  * mm_rain_shadow (512, +-2.2): the dark wet shadow round the map in rain
#    (the night halo's shape, 1.8x, capped).
#  * mm_mist (256, tileable): soft noise, thresholded: rain's drifting mist.
#  * mm_cloud_dark, mm_cloud_lit (256, tileable): cloud shapes (wider noise)
#    and their lit tops, blown across the map's face in rain.
#  * mm_face (256, +-1 radius): the map's circle with a soft edge (a mask).
#  * fx_drop_dark, fx_drop_lite (64): a water drop's body and rim (blended
#    dark) and its glint and gathered light (added).
#  * fx_trail (16 x 128): the wet trail a running drop leaves (soft line,
#    strongest at the bottom).
import math, struct, numpy as np, cv2
from PIL import Image
MEDIA = '/home/claude/aether-suite/AetherHub/Media/'
def write(n, alpha):
    a = np.zeros(alpha.shape + (4,), np.uint8); a[..., :3] = 255
    a[..., 3] = np.clip(np.round(alpha * 255), 0, 255).astype(np.uint8)
    h, w = a.shape[:2]
    with open(MEDIA + n + '.tga', 'wb') as fh:
        fh.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8))
        fh.write(a[::-1][..., [2, 1, 0, 3]].tobytes())
def read(n): return np.asarray(Image.open(MEDIA + n + '.tga'))[..., 3].astype(np.float32) / 255
RCR = 409.5 / 399.3                      # the ring's line, in map radii (mm_ring_light's peak)
MAPR_PX = 147.7                          # the mock's map radius in pixels (widths below were tuned there)
def polar(N, span):
    yy, xx = np.mgrid[0:N, 0:N] + 0.5
    x = (xx - N / 2) / (N / 2) * span; y = (N / 2 - yy) / (N / 2) * span
    return np.hypot(x, y), np.arctan2(y, x)
def dang(a, b): return (a - b + math.pi) % (2 * math.pi) - math.pi

# --- sun streamers (same random draw as mock/minimap_sun_rays2.py's STREAM)
r, th = polar(512, 1.5); d = np.clip(r - RCR, 0, None)
rng = np.random.default_rng(9)
sheets = [np.zeros_like(r) for _ in range(3)]
for j in range(70):
    L = (0.08 + 0.75 * rng.uniform(0, 1) ** 3) * 0.55                 # map radii, 55% (user 21:50)
    s = dict(a=rng.uniform(0, 2 * math.pi), w=math.radians(rng.uniform(0.5, 1.4)), L=L,
             c=rng.uniform(-1, 1) * 0.0012 * MAPR_PX, per=rng.choice([6, 12]), ph=rng.uniform(0, 1))
    da = dang(th, s['a'] + s['c'] * d)
    sheets[j % 3] += np.exp(-(da / (s['w'] * (1 + d / (60 / MAPR_PX)))) ** 2) * np.exp(-(d / s['L']) ** 1.3 * 2.0) * (r > RCR - 0.01)
for k, sh in enumerate(sheets, 1): write('mm_streams_%d' % k, np.clip(sh, 0, 1))

# --- moon beams (uneven soft beams, mock/minimap_edge_fix.py)
r, th = polar(512, 2.0); d = np.clip(r - RCR, 0, None)
rng = np.random.default_rng(21)
sheets = [np.zeros_like(r) for _ in range(3)]
for j in range(13):
    a, w, L = rng.uniform(0, 2 * math.pi), math.radians(rng.uniform(6, 13)), rng.uniform(0.18, 0.7)
    rng.choice([6, 9, 12]); rng.uniform(0, 1)
    sheets[j % 3] += np.exp(-(dang(th, a) / (w * (1 + d))) ** 2) * np.exp(-(d / L) ** 1.5 * 2.2) * (r > RCR - 0.01)
for k, sh in enumerate(sheets, 1): write('mm_beams_soft_%d' % k, np.clip(sh, 0, 1))

# --- the wet sheen on the ring
ringl = read('mm_ring_light'); N = ringl.shape[0]
yy, xx = np.mgrid[0:N, 0:N] + 0.5
write('mm_ring_sheen', ringl * np.clip(np.cos(np.arctan2(N / 2 - yy, xx - N / 2) - math.radians(125)), 0, 1) ** 3)

# --- the rain's dark shadow
write('mm_rain_shadow', np.clip(read('mm_night_halo') * 1.8, 0, 1))

# --- mist and clouds (tileable: blurred on a 3x3 tiling of mm_heat)
heat = read('mm_heat')
def blurwrap(a, s):
    b = cv2.GaussianBlur(np.tile(a, (3, 3)), (0, 0), s)[256:512, 256:512]
    return (b - b.min()) / np.ptp(b)
soft, cloud = blurwrap(heat, 5), blurwrap(heat, 9)
write('mm_mist', np.clip((soft - 0.3) * 1.9, 0, 1))
write('mm_cloud_dark', np.clip((cloud - 0.32) * 2.4, 0, 1))
write('mm_cloud_lit', np.clip((cloud - 0.32) * 2.4 - 0.25, 0, 1) / 0.75)

# --- the map's face (a mask): 1 inside, soft edge over the last 6 px of 148
r, th = polar(256, 1.0)
write('mm_face', np.clip((1 - 1 / MAPR_PX - r) / (6 / MAPR_PX), 0, 1))

# --- a water drop (64 px, the drop's radius 26 px; a little taller than wide)
yy, xx = np.mgrid[0:64, 0:64] + 0.5
x, y = (xx - 32) / 26, (yy - 32) / 26
dd = np.hypot(x, y / 1.12)
body = np.clip(1 - dd, 0, 1) ** 0.6 * 0.38
rim = np.exp(-((dd - 0.86) / 0.18) ** 2) * 0.55 * (dd < 1.15)
write('fx_drop_dark', np.clip((body + rim) / 0.75, 0, 1))
spec = np.exp(-((np.hypot(x + 0.38, y + 0.42)) / 0.32) ** 2)
low = np.exp(-((np.hypot(x - 0.1, y - 0.5)) / 0.4) ** 2) * 0.45
write('fx_drop_lite', np.clip(spec + low, 0, 1))

# --- a running drop's trail
yy, xx = np.mgrid[0:128, 0:16] + 0.5
write('fx_trail', np.exp(-((xx - 8) / 4.0) ** 2) * (0.3 + 0.7 * yy / 128))
print('ok')
