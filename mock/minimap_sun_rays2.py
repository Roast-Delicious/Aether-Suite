# Sun rays, new looks (user Dec 19 20:58: "I'm not crazy about how the sun
# rays look. Open to suggestions"; and "for all coronas and weather
# effects, I can see the circle cutting off the animation"). Clip 20-09-20
# showed why: every ray grows to the same length and fades at the same
# distance, so the moving light ends on a clean circle. Each option here
# has uneven reach, so the light never ends on a line.
# Base: refs/minimap_day_shield_src.png (Arathi, day; its old solid ring
# and short glow are taken out by mirroring the ground just outside them).
# Drawn the way AetherSkins draws the day: ring of light (ADD .7), day
# corona with two layers of rising heat, then the rays, all sunlight
# yellow (1, .88, .48).
#   Now   the current rays (3 sunburst layers growing 1 -> 1.19, pairs)
#   S1    Light shafts: ~11 broad soft beams of different lengths, each
#         fading in and out on its own beat, the set turning very slowly
#   S2    Eclipse streamers: many fine strands, mostly short, a few long,
#         barely moving, brightening and dimming slowly
#   S3    Glints: no rays; motes of light lift off the ring and fade at
#         different distances, over the heat shimmer
# Usage: python3 -I minimap_sun_rays2.py out.mp4
import sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
OUT = sys.argv[1]
src = np.asarray(Image.open(R + 'refs/minimap_day_shield_src.png').convert('RGB')).astype(np.float32)
CXf, CYf, RC0 = 399.3, 232.8, 151.5
X0, Y0, S = 180, 20, 400
H0, W0 = src.shape[:2]
yyf, xxf = np.mgrid[0:H0, 0:W0] + 0.5
rf = np.hypot(xxf - CXf, yyf - CYf)
# take out the old ring and glow: mirror the ground across r = 178
RM = 178.0
band = (rf > RC0 - 6) & (rf < RM)
k = np.where(band, (2 * RM - rf) / np.maximum(rf, 1), 1.0)
mx = (CXf + (xxf - CXf) * k - 0.5).astype(np.float32); my = (CYf + (yyf - CYf) * k - 0.5).astype(np.float32)
mir = cv2.remap(src, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
blend = np.clip((rf - (RC0 - 6)) / 3, 0, 1)[..., None] * band[..., None]
clean = src * (1 - blend) + mir * blend
frame = src[Y0:Y0 + S, X0:X0 + S]; plate = clean[Y0:Y0 + S, X0:X0 + S]
CX, CY, RC = CXf - X0, CYf - Y0, RC0
MAPR = RC * 399.3 / 409.5
yy, xx = np.mgrid[0:S, 0:S] + 0.5
rpx = np.hypot(xx - CX, yy - CY); ang = np.arctan2(-(yy - CY), xx - CX)
d_out = np.clip(rpx - RC, 0, None)
btn = np.zeros((S, S), np.float32)
for bx, by, br in ((293, 126, 16), (506, 126, 16), (280, 330, 16), (398, 50, 15)):
    btn[np.hypot(xx - (bx - X0), yy - (by - Y0)) < br] = 1
btn[(yy > 396 - Y0)] = 1
vis = 1 - cv2.GaussianBlur(btn, (0, 0), 0.8)
outside = np.clip((rpx - RC) / 2 + 0.5, 0, 1)
MED = R + 'AetherHub/Media/'
def art(n): return np.asarray(Image.open(MED + n + '.tga'))[..., 3].astype(np.float32) / 255
def place(a, span, scale=1.0, rot=0.0):
    size = 2 * span * MAPR * scale; h = a.shape[0]; kk = h / size
    c, s_ = math.cos(rot), math.sin(rot); dx, dy = xx - CX, yy - CY
    u = (c * dx - s_ * dy) * kk + h / 2; v = (s_ * dx + c * dy) * kk + h / 2
    return cv2.remap(a, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
ring = place(art('mm_ring_light'), 1.2821)
cday = place(art('mm_glow_day'), 2.2); outm = place(art('mm_ring_outside'), 2.2)
RAYS = art('mm_rays'); heat = art('mm_heat')
FD = 2 * 2.2 * MAPR
fx = ((xx - CX) / FD + 0.5).astype(np.float32); fy = ((yy - CY) / FD + 0.5).astype(np.float32)
def scroll(span, u0, v0):
    m1 = ((u0 + fx * span) % 1) * 256; m2 = ((v0 + fy * span) % 1) * 256
    return cv2.remap(heat, m1, m2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
SUN = np.array([1, 0.88, 0.48])

def base_light(t):
    fl = 0.82 + 0.1 * math.sin(t * 2.1) * math.sin(t * 3.7 + 1) + 0.08 * math.sin(t * 5.3)
    n1, n2 = scroll(3, 0, t * 0.16), scroll(5, 0.37, t * 0.29)
    return cday * (0.35 * fl + 0.154 * n1 + 0.102 * n2) * outside + ring * 0.7

def rays_now(t):
    out = np.zeros_like(rpx)
    for i in range(3):
        u = t / 4 + i / 3; cyc = math.floor(u); p = u - cyc
        a = math.sin(math.pi * p) ** 1.5 * 0.5
        rot = ((cyc * 3 + i + 1) * 2.39996) % (2 * math.pi)
        w = 0.5 + 0.5 * math.sin(t * 7 + (i + 1) * 2.1); fl = 0.85 + 0.15 * math.sin(t * 5.3 + (i + 1) * 1.7)
        out += (place(RAYS, 2.2, 1 + 0.19 * p, rot) * (0.25 + 0.75 * w) + place(RAYS, 2.2, 1 + 0.19 * p, rot + 0.07) * (0.25 + 0.75 * (1 - w))) * a * fl
    return out * outm

def dang(a, b): return (a - b + math.pi) % (2 * math.pi) - math.pi
rng = np.random.default_rng(4)
SHAFTS = [dict(a=rng.uniform(0, 2 * math.pi), w=math.radians(rng.uniform(4, 10)), L=MAPR * rng.uniform(0.25, 0.85),
               per=rng.choice([6, 8, 12]), ph=rng.uniform(0, 1), k=rng.uniform(0.6, 1.0)) for _ in range(11)]
def shafts(t):
    out = np.zeros_like(rpx); spin = t * 2 * math.pi / 240
    for s in SHAFTS:
        e = math.sin(math.pi * (((t / s['per']) + s['ph']) % 1)) ** 2 * s['k']
        if e < 0.01: continue
        da = dang(ang, s['a'] + spin)
        w = s['w'] * (1 + d_out / (MAPR * 1.2))                          # beams widen a little as they go
        tip = np.exp(-(d_out / s['L']) ** 1.6 * 2.2)                    # each its own length, a soft tip
        out += e * np.exp(-(da / w) ** 2) * tip
    return 0.95 * out * outm
STREAM = []
r2 = np.random.default_rng(9)
for _ in range(70):
    L = MAPR * (0.08 + 0.75 * r2.uniform(0, 1) ** 3)                    # mostly short, a few long
    STREAM.append(dict(a=r2.uniform(0, 2 * math.pi), w=math.radians(r2.uniform(0.5, 1.4)), L=L, c=r2.uniform(-1, 1) * 0.0012,
                       per=r2.choice([6, 12]), ph=r2.uniform(0, 1)))
def streamers(t):
    out = np.zeros_like(rpx)
    for s in STREAM:
        e = 0.55 + 0.45 * math.sin(2 * math.pi * (t / s['per'] + s['ph']))
        da = dang(ang, s['a'] + s['c'] * d_out + 0.004 * math.sin(t * 0.5 + s['ph'] * 6))
        out += e * np.exp(-(da / (s['w'] * (1 + d_out / 60))) ** 2) * np.exp(-(d_out / s['L']) ** 1.3 * 2.0)
    return 0.55 * out * outm
r3 = np.random.default_rng(13)
MOTES = [dict(a=r3.uniform(0, 2 * math.pi), per=r3.choice([3, 4, 6]), ph=r3.uniform(0, 1), reach=r3.uniform(14, 70),
              sz=r3.uniform(1.2, 2.4), drift=r3.uniform(-0.15, 0.15)) for _ in range(60)]
def glints(t):
    out = np.zeros_like(rpx)
    for m in MOTES:
        u = ((t / m['per']) + m['ph']) % 1
        rr = RC + 2 + m['reach'] * (1 - (1 - u) ** 2)                    # lifts off, slows
        a = m['a'] + m['drift'] * u
        x, y = CX + rr * math.cos(a), CY - rr * math.sin(a)
        e = math.sin(math.pi * u) ** 1.5 * (0.7 + 0.3 * math.sin(t * 9 + m['ph'] * 20))
        x0, x1, y0, y1 = int(max(0, x - 8)), int(min(S, x + 9)), int(max(0, y - 8)), int(min(S, y + 9))
        if x0 >= x1 or y0 >= y1: continue
        d = np.hypot(xx[y0:y1, x0:x1] - x, yy[y0:y1, x0:x1] - y)
        out[y0:y1, x0:x1] += e * (np.exp(-(d / m['sz']) ** 2) * 0.9 + np.exp(-(d / (m['sz'] * 3.5)) ** 2) * 0.18)
    return out * outm

OPTS = [('Now', rays_now, 1.0), ('S1 Light shafts', shafts, 1.0), ('S2 Eclipse streamers', streamers, 1.0),
        ('S3 Glints', glints, 1.15)]
def draw(t, fn, kb):
    light = base_light(t) * kb + fn(t)
    lit = np.minimum(np.clip(light * vis, 0, 1.2)[..., None] * SUN, 1.0)
    img = plate + 255 * lit
    return np.clip(img * (1 - btn[..., None]) + frame * btn[..., None], 0, 255)

if __name__ == '__main__':
    font = ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf', 19)
    T = 380; W, H = T * 2 + 6, T * 2 + 6
    FPS, SECS = 24, 12
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', OUT],
                          stdin=subprocess.PIPE)
    for i in range(FPS * SECS):
        t = i / FPS
        canvas = Image.new('RGB', (W, H))
        for kk, (name, fn, kb) in enumerate(OPTS):
            tl = Image.fromarray(draw(t, fn, kb).astype(np.uint8)).crop((10, 0, 390, 380))
            d = ImageDraw.Draw(tl); d.rectangle((0, 0, T, 27), fill=(8, 16, 34)); d.text((8, 3), name, font=font, fill=(255, 176, 0))
            canvas.paste(tl, ((kk % 2) * (T + 6), (kk // 2) * (T + 6)))
        ff.stdin.write(np.asarray(canvas).tobytes())
        if i == FPS * 3: canvas.save(OUT.rsplit('.', 1)[0] + '.png')
    ff.stdin.close(); ff.wait()
