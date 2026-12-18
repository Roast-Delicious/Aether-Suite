# Check of the built art (Dec 18): composite AetherSkins' layers from the
# actual .tga files, at the sizes and alphas the code uses, over the clip.
import sys, math, numpy as np, cv2
from PIL import Image
R = '/home/claude/aether-suite/'
SRC3, OUT3 = sys.argv[1], sys.argv[2]
code = open(R + 'mock/minimap_corona_anim.py').read(); code = code[:code.index('FPS, SECS')]
sys.argv = ['x', SRC3, '/dev/null']; exec(code)
MED = R + 'AetherHub/Media/'
def art(n): return np.asarray(Image.open(MED + n + '.tga'))[..., 3].astype(np.float32) / 255
MAPR = ROPX * (512 / 1.2821) / 415
def place(a, span_radii, scale=1.0, rot=0.0):
    # a square art spanning +-span_radii map radii, centred on the map
    size = 2 * span_radii * MAPR * scale
    h = a.shape[0]
    k = h / size
    c = math.cos(rot); s_ = math.sin(rot)
    dx = xx - CX; dy = yy - CY
    u = (c * dx - s_ * dy) * k + h / 2; v = (s_ * dx + c * dy) * k + h / 2
    return cv2.remap(a, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
ring = art('mm_ring_light'); out_m = place(art('mm_ring_outside'), 2.2)
gday, gnight, halo, band = art('mm_glow_day'), art('mm_glow_night'), art('mm_night_halo'), art('mm_night_band')
rays_s, rays_m = art('mm_rays'), art('mm_rays_soft')
SUN = np.array([1, 0.88, 0.48]); COLDc = np.array([0.84, 0.91, 1])
def layers(t, day):
    add = np.zeros((Hc, Wc, 3), np.float32); hal = np.zeros((Hc, Wc), np.float32)
    if day:
        add += place(ring, 1.2821)[..., None] * 0.7 * SUN
        fl = 0.82 + 0.1 * math.sin(t * 2.1) * math.sin(t * 3.7 + 1) + 0.08 * math.sin(t * 5.3)
        gd = place(gday, 2.2)
        add += gd[..., None] * 0.35 * fl * SUN
        add += (gd * heat(0, 3, t * 0.16) * 0.154 + gd * heat(0.37, 5, t * 0.29) * 0.102)[..., None] * SUN
        per, al, R_ = 4, 0.5, rays_s
    else:
        add += place(ring, 1.2821)[..., None] * 0.5 * np.array([206, 220, 240]) / 255
        br = 0.72 + 0.28 * math.sin(t * 2 * math.pi / 4)
        add += place(gnight, 2.2)[..., None] * 0.095 * br * COLDc
        add += place(band, 2.2, 1, -t * 2 * math.pi / 12)[..., None] * 0.076 * br
        hal = place(halo, 2.2)
        per, al, R_ = 6, 0.26, rays_m
    for i in range(3):
        u = t / per + i / 3; cyc = math.floor(u); p = u - cyc
        sc = 1 + 0.19 * p; a = math.sin(math.pi * p) ** 1.5 * al
        rot = ((cyc * 3 + i) * 2.39996) % (2 * math.pi)
        C = SUN if day else COLDc
        if day:
            w = 0.5 + 0.5 * math.sin(t * 7 + i * 2.1); f = 0.85 + 0.15 * math.sin(t * 5.3 + i * 1.7)
            add += (place(R_, 2.2, sc, rot) * a * f * (0.25 + 0.75 * w) + place(R_, 2.2, sc, rot + 0.07) * a * f * (0.25 + 0.75 * (1 - w)))[..., None] * out_m[..., None] * C
        else:
            add += place(R_, 2.2, sc, rot)[..., None] * a * out_m[..., None] * C
    v = vis[..., None]
    img = nor * (1 - (hal * vis)[..., None]) + NAVY * (hal * vis)[..., None]
    return np.clip(img + 255 * add * v, 0, 255)
tiles = []
for t in (1.0, 2.3):
    for day in (False, True):
        tiles.append(layers(t, day)[:, 150:520].astype(np.uint8))
row1 = np.concatenate([tiles[0], np.zeros((330, 6, 3), np.uint8), tiles[1]], 1)
row2 = np.concatenate([tiles[2], np.zeros((330, 6, 3), np.uint8), tiles[3]], 1)
Image.fromarray(np.concatenate([row1, np.zeros((6, row1.shape[1], 3), np.uint8), row2], 0)).save(OUT3)
