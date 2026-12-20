# The moon, redesigned (user Dec 19 22:06, after N1-N3: "no, we need a
# redesign. The glow doesn't really look like anything"). Four looks, each
# painted on (BLEND) so it shows on bright ground (Darnassus, clip
# 22-02-40), each with an uneven outer edge (no circle):
#   M1 Lunar halo: a thin pale ring floating outside the map, the sky a
#      little darker inside it, shimmering slowly along its length
#   M2 Night sky: a band of navy night sky round the map with a ragged edge,
#      tiny stars twinkling in it
#   M3 Crescent: the ring lit on the moon button's side, fading into shadow
#      round the rest; a soft silver glow on the lit side
#   M4 Moon mist: pale silver wisps drifting slowly round the ring, thicker
#      near it, reaching out unevenly
# Today's faint glow is left in the frames (it barely shows).
# Usage: python3 -I minimap_moon_redesign.py out.mp4  (also out.png: stills on
# the purple and sky frames)
import sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
OUT_R = sys.argv[1]
sys.argv = ['x', R + 'refs/minimap_night_gray_src.png', '/dev/null']
exec(open(R + 'mock/minimap_twilight.py').read().split("T3 = OPTS[3][1]")[0])
CX, CY = 2134.0 - X0, 209.0 - Y0
rpx = np.hypot(xx - CX, yy - CY); ang = np.arctan2(-(yy - CY), xx - CX)
d = rpx - RC
outside = np.clip(d + 1.5, 0, 1)
SILV = np.array([0.86, 0.91, 1.0]); NAVYC = np.array([0.03, 0.05, 0.12]); DEEP = np.array([0.05, 0.07, 0.16])
heatb = cv2.GaussianBlur(np.tile(heat, (3, 3)), (0, 0), 4)[256:512, 256:512]
heatm = cv2.GaussianBlur(np.tile(heat, (3, 3)), (0, 0), 11)[256:512, 256:512]; heatm = (heatm - heatm.min()) / np.ptp(heatm)
heatb = (heatb - heatb.min()) / np.ptp(heatb)
def pnoise(k_ang, r_scale, rot, r_off=0.0, src=heatb):
    # noise in polar coordinates: around the ring k_ang tiles, outward by r_scale px per tile
    u = (((ang + rot) / (2 * math.pi)) * k_ang) % 1 * 256
    v = ((d / r_scale + r_off) % 1) * 256
    return cv2.remap(src, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
def blend(img, a, c): return img * (1 - a[..., None]) + c * 255 * a[..., None]
def addl(img, a, c): return img + 255 * a[..., None] * c
def edge_noise(rot, k=7):
    v = sum(np.cos(j * (ang + rot) + p) * w for j, p, w in ((3, 1.1, .5), (5, 2.7, .35), (8, .4, .25), (13, 4.1, .15)))
    return v / 1.25
def m1(fr, t):
    img = fr.copy()
    RH = RC + 24
    inner = np.clip((d - 3) / 4, 0, 1) * np.clip((RH - 3 - rpx) / 4, 0, 1)
    img = blend(img, inner * 0.28 * vis, NAVYC)                       # the sky a little darker inside the halo
    sh = 0.6 + 0.4 * pnoise(3, 400, -t * 2 * math.pi / 40, 0.2)          # slow shimmer along it
    core = np.exp(-((rpx - RH) / 1.6) ** 2)
    soft = np.exp(-((rpx - RH) / 6.0) ** 2) * (rpx > RH - 2) + np.exp(-((rpx - RH) / 3.0) ** 2) * (rpx <= RH - 2)
    img = blend(img, np.clip(core * 0.62 * sh + soft * 0.16 * sh, 0, 1) * vis, SILV)
    warm = np.exp(-((rpx - (RH - 2.2)) / 1.2) ** 2) * 0.10 * sh                 # a hint of warmth on the inner edge
    img = blend(img, warm * vis, np.array([1.0, 0.8, 0.7]))
    img = addl(img, (core * 0.12 * sh) * vis, SILV)
    ring_l = np.exp(-((rpx - RC) / 1.3) ** 2) * 0.35
    return blend(img, ring_l * vis, SILV)
r4 = np.random.default_rng(3)
STARS = [(r4.uniform(0, 2 * math.pi), r4.uniform(3, 24), r4.uniform(0.8, 1.7), r4.uniform(0, 6.3), r4.uniform(0.6, 1.8)) for _ in range(85)]
def m2(fr, t):
    img = fr.copy()
    reach = 20 + 9 * edge_noise(t * 2 * math.pi / 120)
    band = np.clip(1 - d / reach, 0, 1) ** 0.7 * outside
    img = blend(img, band * 0.78 * vis, DEEP)
    for a, rr, sz, ph, sp in STARS:
        x, y = CX + (RC + rr) * math.cos(a), CY - (RC + rr) * math.sin(a)
        tw = 0.55 + 0.45 * (0.5 + 0.5 * math.sin(t * sp * 2.2 + ph)) ** 3
        x0, x1, y0, y1 = int(x - 4), int(x + 5), int(y - 4), int(y + 5)
        if x0 < 0 or y0 < 0 or x1 > SW_ or y1 > SH_: continue
        dd = np.hypot(xx[y0:y1, x0:x1] - x, yy[y0:y1, x0:x1] - y)
        cross = np.exp(-(np.abs(xx[y0:y1, x0:x1] - x) / 0.35) ** 2 - (dd / 2.6) ** 2) + np.exp(-(np.abs(yy[y0:y1, x0:x1] - y) / 0.35) ** 2 - (dd / 2.6) ** 2)
        s = (np.exp(-(dd / sz) ** 2) + 0.4 * cross * (sz > 1.2)) * 1.3 * tw * vis[y0:y1, x0:x1] * np.clip(band[y0:y1, x0:x1] * 1.6, 0, 1)
        img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - np.clip(s, 0, 1)[..., None]) + 255 * np.clip(s, 0, 1)[..., None] * SILV
    ring_l = np.exp(-((rpx - RC) / 1.3) ** 2) * 0.45
    return blend(img, ring_l * vis, SILV)
MOON_A = math.radians(45)
def m3(fr, t):
    img = fr.copy()
    th = MOON_A + 0.06 * math.sin(t * 2 * math.pi / 30)
    lit = ((1 + np.cos(ang - th)) / 2) ** 2.2
    shade = ((1 + np.cos(ang - th - math.pi)) / 2) ** 2
    reach = 16 + 5 * edge_noise(0.7)
    sh = np.clip(1 - d / 10, 0, 1) * outside * shade
    img = blend(img, sh * 0.45 * vis, NAVYC)                          # the dark side
    glow = np.exp(-(np.clip(d, 0, None) / reach) ** 1.4 * 2.0) * outside * lit
    img = blend(img, glow * 0.55 * vis, SILV)
    img = addl(img, glow * 0.12 * vis, SILV)
    ring_l = np.exp(-((rpx - RC) / 1.5) ** 2) * (0.15 + 0.6 * lit)
    return blend(img, ring_l * vis, SILV)
def m4(fr, t):
    img = fr.copy()
    rot1, rot2 = t * 2 * math.pi / 60, -t * 2 * math.pi / 90
    n = 0.6 * pnoise(3, 90, rot1, t * 0.02, heatm) + 0.4 * pnoise(4, 70, rot2, -t * 0.03, heatm)
    reach = 26 + 12 * edge_noise(rot1 * 0.5)
    fall = np.exp(-(np.clip(d, 0, None) / reach) ** 1.3 * 1.6) * outside
    w = np.clip((n - 0.32) * 2.0, 0, 1) * fall
    img = blend(img, np.clip(w * 0.6 + fall * 0.08, 0, 1) * vis, SILV)
    ring_l = np.exp(-((rpx - RC) / 1.3) ** 2) * 0.45
    return blend(img, ring_l * vis, SILV)
OPTS_R = [('M1 Lunar halo', m1), ('M2 Night sky (my pick)', m2), ('M3 Crescent', m3), ('M4 Moon mist', m4)]
font = ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf', 19)
def lab(a, name):
    tl = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(tl)
    dr.rectangle((0, 0, SW_, 27), fill=(8, 16, 34)); dr.text((8, 3), name, font=font, fill=(255, 176, 0)); return np.asarray(tl)
def fr_of(name):
    full = np.asarray(Image.open(R + 'refs/minimap_night_%s_src.png' % name).convert('RGB')).astype(np.float32)
    return full[Y0:Y0 + SH_, X0:X0 + SW_]
FR = {k: fr_of(k) for k in ('gray', 'purple', 'sky')}
# stills on the purple and sky frames
rows = [np.concatenate([np.pad(lab(fn(FR[b], 2.0), nm), ((0, 0), (0, 6), (0, 0))) for nm, fn in OPTS_R], 1) for b in ('purple', 'sky')]
Image.fromarray(np.concatenate([np.pad(r_, ((0, 6), (0, 0), (0, 0))) for r_ in rows], 0).astype(np.uint8)).save(OUT_R.rsplit('.', 1)[0] + '.png')
W, H = SW_ * 2 + 6, SH_ * 2 + 6
FPS, SECS = 24, 10
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                       '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', OUT_R], stdin=subprocess.PIPE)
for i in range(FPS * SECS):
    t = i / FPS
    canvas = np.zeros((H, W, 3), np.uint8)
    for k, (nm, fn) in enumerate(OPTS_R):
        y0, x0 = (k // 2) * (SH_ + 6), (k % 2) * (SW_ + 6)
        canvas[y0:y0 + SH_, x0:x0 + SW_] = lab(fn(FR['gray'], t), nm)
    ff.stdin.write(canvas.tobytes())
ff.stdin.close(); ff.wait()
