# Art for the minimap's sky (user Dec 19 20:24-21:50, mocks
# mock/minimap_sun_short.py, mock/minimap_edge_fix.py,
# mock/minimap_rain_anim.py). White + alpha TGAs, tinted in game.
#  * mm_streams_1..3 (512, spanning +-1.5 map radii): the sun's eclipse
#    streamers (S2 at 55% length, then R2b at half that, Dec 20), 70 fine
#    strands of uneven length on three sheets that stream out of the ring in
#    game; each strand runs on under the ring from .8 R.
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
    # map radii, 55% (user Dec 19 21:50), then half that (Dec 20 05:50, R2b at 50%)
    L = (0.08 + 0.75 * rng.uniform(0, 1) ** 3) * 0.55 * 0.5
    s = dict(a=rng.uniform(0, 2 * math.pi), w=math.radians(rng.uniform(0.5, 1.4)), L=L,
             c=rng.uniform(-1, 1) * 0.0012 * MAPR_PX, per=rng.choice([6, 12]), ph=rng.uniform(0, 1))
    da = dang(th, s['a'] + s['c'] * d)
    # Dec 20 (R2b): each strand runs on under the ring from .8 of its radius
    # (hidden by the ring mask), so as the game grows the sheet the strand
    # slides out of the ring and stays attached
    sheets[j % 3] += np.exp(-(da / (s['w'] * (1 + d / (60 / MAPR_PX)))) ** 2) * np.exp(-(d / s['L']) ** 1.3 * 2.0) * (r > 0.8 * RCR)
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

# --- the moon, E1 (user Dec 19 22:18 "Love your pick!", mock
# mock/minimap_moon_eclipse.py, from the user's lunar-eclipse photo): a dark
# night-sky backing with a soft ragged edge (mm_moon_sky, +-1.5 radii), faint
# stars on two sheets that twinkle apart (mm_moon_stars_1/2, +-1.5), and a
# white corona brightest at the rim, widest at the upper left
# (mm_moon_corona: the whole glow; mm_moon_core: its bright core;
# mm_moon_add: the core's added shine; all +-1.75). Mock pixels: map radius
# 134.17 (the Darnassus clip).
MPX_M = 134.17
def edge_noise(th):
    return sum(np.cos(j * th + p) * w for j, p, w in ((3, 1.1, .5), (5, 2.7, .35), (8, .4, .25), (13, 4.1, .15))) / 1.25
r, th = polar(512, 1.5); dpx = (r - RCR) * MPX_M
outside = np.clip(dpx + 1.5, 0, 1)
reach = 40 + 10 * edge_noise(th)
sky = np.clip(1 - np.clip(dpx, 0, None) / reach, 0, 1) ** 1.2 * outside
write('mm_moon_sky', sky)
rng = np.random.default_rng(8)
stars = [np.zeros_like(r), np.zeros_like(r)]
N = 512; tex_per_px = (N / 2) / 1.5 / MPX_M                 # texels per mock pixel
yy, xx = np.mgrid[0:N, 0:N] + 0.5
for j in range(60):
    a, rr, sz = rng.uniform(0, 2 * math.pi), rng.uniform(10, 40), rng.uniform(0.6, 1.2)
    rng.uniform(0, 6.3); rng.uniform(0.5, 1.5)
    rad = (RCR + rr / MPX_M) / 1.5 * (N / 2)
    sx, sy = N / 2 + rad * math.cos(a), N / 2 - rad * math.sin(a)
    dd = np.hypot(xx - sx, yy - sy) / tex_per_px
    stars[j % 2] += np.exp(-(dd / sz) ** 2) * sky
for k in (0, 1): write('mm_moon_stars_%d' % (k + 1), np.clip(stars[k], 0, 1))
r, th = polar(512, 1.75); dpx = np.clip((r - RCR) * MPX_M, 0, None)
outside = np.clip((r - RCR) * MPX_M + 1.5, 0, 1)
side = ((1 + np.cos(th - math.radians(150))) / 2) ** 1.5
w = 8 + 20 * side
core = np.exp(-(dpx / (w * 0.35)) ** 1.1)
tail = np.exp(-(dpx / w) ** 1.2)
nz = blurwrap(heat, 11)
u = ((th / (2 * math.pi)) * 9 % 1) * 256; v = ((dpx / 60) % 1) * 256
streak = 0.85 + 0.15 * cv2.remap(nz.astype(np.float32), u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
g = np.clip(core * 0.75 + tail * 0.45, 0, 1) * (0.55 + 0.45 * side) * streak * outside
write('mm_moon_corona', g)
write('mm_moon_core', g * core)
write('mm_moon_add', core * (0.55 + 0.45 * side) * outside)
print('moon ok')
