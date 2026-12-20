# Dusk colors on the minimap ring (user Dec 19 20:10: "the transition period
# uses some sort of a purple color, maybe it's too deep? or could it use a
# two-tone mix like red and purple to represent the transition from day to
# night?"; clip 20-09-20, Wetlands at dusk, the ring at violet).
# Animated: each tile plays the whole dusk (8:30 to 9:30 pm on the realm
# clock) the way AetherSkins draws it: the ring of light (ADD, alpha .7 day
# -> .5 night), the day corona, heat and rays fading out by sw, the night
# halo, corona and soft rays fading in, every layer in the path color.
# Two-tone options use Texture:SetGradient("VERTICAL", bottom, top) on each
# layer: bottom = the horizon's color, top = the sky's.
# Usage: python3 -I minimap_twilight.py <clip frame png, 2304x1440> out.mp4
import sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
src, OUT = sys.argv[1], sys.argv[2]
full = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
X0, Y0, SW_, SH_ = 1950, 0, 354, 396
frame = full[Y0:Y0 + SH_, X0:X0 + SW_].copy()
CX, CY = 2133.0 - X0, 210.5 - Y0
RC = 137.6                                  # the ring's line (fitted on the clip)
MAPR = RC * 399.3 / 409.5
yy, xx = np.mgrid[0:SH_, 0:SW_] + 0.5
rpx = np.hypot(xx - CX, yy - CY)
btn = np.zeros((SH_, SW_), np.float32)      # buttons, the crest and the pill stay on top
for bx, by, br in ((2036.5, 112.5, 19), (2228.5, 112.5, 19), (2025.5, 296, 19), (2035, 134, 9), (2132.5, 38, 24)):
    btn[np.hypot(xx - (bx - X0), yy - (by - Y0)) < br] = 1
btn[(yy > 352) & (np.abs(xx - (2134 - X0)) < 56)] = 1
btn[(yy < 22) & (np.abs(xx - (2132 - X0)) < 22)] = 1
vis = 1 - cv2.GaussianBlur(btn, (0, 0), 0.8)
# the ground under the glow: a smooth fit to the ground just outside it
RB = MAPR + 74
band = (rpx > MAPR - 0.5) & (rpx < RB)
fitm = (rpx > RB) & (rpx < RB + 50) & (btn < 0.5)
A = np.stack([np.ones_like(xx), xx, yy, xx * yy, xx ** 2, yy ** 2], -1)
plate = frame.copy()
rng = np.random.default_rng(1)
grain = cv2.GaussianBlur(rng.normal(0, 4, (SH_, SW_)).astype(np.float32), (0, 0), 1.2)
for c in range(3):
    coef = np.linalg.lstsq(A[fitm], frame[..., c][fitm], rcond=None)[0]
    plate[..., c] = np.where(band & (btn < 0.5), A @ coef + grain, frame[..., c])
plate = np.clip(plate, 0, 255)
MED = R + 'AetherHub/Media/'
def art(n): return np.asarray(Image.open(MED + n + '.tga'))[..., 3].astype(np.float32) / 255
def place(a, span, scale=1.0, rot=0.0):
    size = 2 * span * MAPR * scale; h = a.shape[0]; k = h / size
    c, s_ = math.cos(rot), math.sin(rot); dx, dy = xx - CX, yy - CY
    u = (c * dx - s_ * dy) * k + h / 2; v = (s_ * dx + c * dy) * k + h / 2
    return cv2.remap(a, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
ring = place(art('mm_ring_light'), 1.2821 * 0.99)      # 1.5 px in, to sit on the clip's ring
cday = place(art('mm_glow_day'), 2.2); cnight = place(art('mm_glow_night'), 2.2)
halo = place(art('mm_night_halo'), 2.2); outm = place(art('mm_ring_outside'), 2.2)
RAYS_D, RAYS_N = art('mm_rays'), art('mm_rays_soft')
heat = art('mm_heat')
FD = 2 * 2.2 * MAPR
fx = ((xx - CX) / FD + 0.5).astype(np.float32); fy = ((yy - CY) / FD + 0.5).astype(np.float32)
def scroll(span, u0, v0):
    mx = ((u0 + fx * span) % 1) * 256; my = ((v0 + fy * span) % 1) * 256
    return cv2.remap(heat, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
NAVY = np.array([0.012, 0.025, 0.055]) * 255
outside = (rpx > MAPR - 1).astype(np.float32)
def gv(span): return np.clip(0.5 + (CY - yy) / (2 * span * MAPR), 0, 1)[..., None]   # 0 bottom .. 1 top of a layer
G_RING, G_GLOW = gv(1.2821), gv(2.2)

C = {k: np.array(v) for k, v in dict(
    day=(1, 0.88, 0.48), amber=(1, 0.5, 0.12), violet=(0.65, 0.49, 0.92), silver=(206 / 255, 220 / 255, 240 / 255),
    lavender=(0.80, 0.70, 0.95), red=(1.0, 0.30, 0.20), purple=(0.70, 0.54, 0.93)).items()}
def path(names, f):
    n = len(names) - 1; f = min(max(f, 0), 1)
    k = min(int(f * n), n - 1); u = f * n - k; u = u * u * (3 - 2 * u)
    return C[names[k]] + (C[names[k + 1]] - C[names[k]]) * u
def pale(c): return 0.55 + 0.45 * c
OPTS = [
    ('Now: violet', lambda f: (path(['day', 'amber', 'violet', 'silver'], f),) * 2),
    ('T1 Soft lavender', lambda f: (path(['day', 'amber', 'lavender', 'silver'], f),) * 2),
    ('T2 Red and purple', lambda f: (path(['day', 'amber', 'red', 'silver'], f),
                                     path(['day', 'amber', 'purple', 'silver'], f))),
    ('T3 Purple comes down', lambda f: (path(['day', 'amber', 'red', 'purple', 'silver'], f * 1.3 - 0.3),
                                        path(['day', 'amber', 'red', 'purple', 'silver'], f * 1.3))),
]
def tint(g, bot, top): return bot[None, None] + (top - bot)[None, None] * g   # SetGradient("VERTICAL", bottom, top)

def dusk(t, f, bot, top, nd=1.0):
    # nd: night brightness (Dec 19 20:24, user on T3: "the brightness
    # should dim a bit at night"): scales the night layers and the ring's
    # night alpha; the dark halo stays
    sw = 1 - f                                        # how much of the day look shows
    img = plate.copy()
    h = halo * (1 - sw) * vis * outside               # the night halo (dark, BLEND) comes back
    img = img * (1 - h[..., None]) + NAVY * h[..., None]
    flicker = 0.82 + 0.1 * math.sin(t * 2.1) * math.sin(t * 3.7 + 1) + 0.08 * math.sin(t * 5.3)
    breath = 0.72 + 0.28 * math.sin(t * 2 * math.pi / 4)
    n1, n2 = scroll(3, 0, t * 0.16), scroll(5, 0.37, t * 0.29)
    main = tint(G_GLOW, bot, top); pl = tint(G_GLOW, pale(bot), pale(top))
    day_l = (cday * 0.35 * flicker)[..., None] * main + (cday * n1 * 0.154)[..., None] * pl + (cday * n2 * 0.102)[..., None] * main
    night_l = (cnight * 0.095 * breath)[..., None] * main + (cnight * 0.076 * breath * 0.31)[..., None] * pl \
        + (cnight * n1 * 0.063)[..., None] * pl + (cnight * n2 * 0.038)[..., None] * main
    rays_d = np.zeros_like(rpx); rays_n = np.zeros_like(rpx)
    for i in range(3):
        for per, alpha, tex, acc in ((4.0, 0.5, RAYS_D, rays_d), (6.0, 0.26, RAYS_N, rays_n)):
            u = t / per + i / 3; cyc = math.floor(u); p = u - cyc
            a = math.sin(math.pi * p) ** 1.5 * alpha
            rot = ((cyc * 3 + i + 1) * 2.39996) % (2 * math.pi)
            acc += place(tex, 2.2, 1 + 0.19 * p, rot) * a * outm
    light = (day_l + rays_d[..., None] * main) * sw + (night_l + rays_n[..., None] * main) * (1 - sw) * nd
    light = light * outside[..., None]
    ring_c = tint(G_RING, bot, top) * (ring * (0.5 * nd + (0.7 - 0.5 * nd) * sw))[..., None]
    img = img + 255 * (light + ring_c) * vis[..., None]
    return np.clip(img * (1 - btn[..., None]) + frame * btn[..., None], 0, 255)

T3 = OPTS[3][1]
OPTS2 = [('T3 (as before)', T3, 1.0), ('T3, night 20% dimmer', T3, 0.8), ('T3, night 35% dimmer', T3, 0.65)]
if __name__ == '__main__':
    ROUND2 = len(sys.argv) > 3 and sys.argv[3] == '2'
    if ROUND2: OPTS = [(n, fn) for n, fn, _ in OPTS2]
    ND = [nd for _, _, nd in OPTS2] if ROUND2 else [1.0] * 4
    font = ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf', 19)
    small = ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf', 16)
    TW = SW_; TH = SH_
    W, H = TW * 2 + 6, TH * 2 + 6
    FPS, HOLD, RUN = 24, 1.0, 14.0
    HOLD_END = 4.0 if ROUND2 else HOLD
    if ROUND2: W, H = TW * 3 + 12, TH
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', OUT],
                          stdin=subprocess.PIPE)
    total = HOLD + RUN + HOLD_END
    for i in range(int(FPS * total)):
        t = i / FPS
        f = min(max((t - HOLD) / RUN, 0), 1)
        mins = 20 * 60 + 30 + f * 60
        clock = '%d:%02d pm' % (mins // 60 - 12, mins % 60)
        canvas = Image.new('RGB', (W, H))
        for k, (name, fn) in enumerate(OPTS):
            bot, top = fn(f)
            tl = Image.fromarray(dusk(t, f, bot, top, ND[k]).astype(np.uint8))
            d = ImageDraw.Draw(tl); d.rectangle((0, 0, TW, 27), fill=(8, 16, 34))
            d.text((8, 3), name, font=font, fill=(255, 176, 0))
            d.text((TW - 8, 5), clock, font=small, fill=(200, 210, 225), anchor='ra')
            canvas.paste(tl, (k * (TW + 6), 0) if ROUND2 else ((k % 2) * (TW + 6), (k // 2) * (TH + 6)))
        ff.stdin.write(np.asarray(canvas).tobytes())
        if (abs(t - (total - 1)) < 0.5 / FPS) if ROUND2 else (abs(f - 0.6) < 0.5 / (FPS * RUN)): canvas.save(OUT.rsplit('.', 1)[0] + '.png')
    ff.stdin.close(); ff.wait()
