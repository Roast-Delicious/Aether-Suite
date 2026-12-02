# Minimap dawn and dusk (user Dec 2 04:14): Forever only says day or night,
# so Aether would make its own half hour either side of each switch.
# Night -> dawn (silver warms through rose-gold) -> day gold -> dusk (gold
# cools through amber and violet) -> night silver; the night-sky halo fades
# in at dusk and out at dawn; the moon and sun icons cross-fade.
# Drawn on refs/minimap_night2_src.png: the built glow/halo is taken out
# (background pulled in from further out along each ray) and redrawn.
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/Aether-Suite/'
FB = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'
src = np.asarray(Image.open(R + 'refs/minimap_night2_src.png').convert('RGB')).astype(np.float32)
H, W = src.shape[:2]
CX, CY, RO = 220.5, 225.0, 154.5
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
dx, dy = xx - CX, yy - CY; rr = np.hypot(dx, dy); ux, uy = dx / np.maximum(rr, 1), dy / np.maximum(rr, 1)
# 1) background without the glow/halo: rays from r in [RO, RO+40] sample r+44
band = (rr >= RO + 0.5) & (rr < RO + 40)
mx = np.where(band, CX + ux * (rr + 44), xx); my = np.where(band, CY + uy * (rr + 44), yy)
bg = cv2.remap(src, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
bg = cv2.GaussianBlur(bg, (0, 0), 1.2) * band[..., None] + src * (~band)[..., None]
# keep things that sit on top of the glow in game: the ring's buttons, the
# swords, the pills, the zoom +/-
keep = np.zeros((H, W), np.float32)
for bx, by in ((114.3, 116.3), (328.8, 115.5), (101, 321)):
    keep[np.hypot(xx - bx, yy - by) < 22] = 1
sw = ((src[..., 0] > 150) & (src[..., 2] < 120)) | ((src[..., 0] > 165) & (src[..., 1] > 175) & (src[..., 2] > 195))
sw &= (yy > 18) & (yy < 70) & (xx > 185) & (xx < 258)
keep = np.maximum(keep, cv2.dilate(sw.astype(np.float32), np.ones((3, 3))))
keep[yy > 385] = 1
pm = (src[..., 0] > 150) & (src[..., 1] > 130) & (yy > 300) & (xx > 325)
keep = np.maximum(keep, cv2.dilate(pm.astype(np.float32), np.ones((3, 3))))
o = np.clip(rr - RO, 0, None)
# ring band pixels and their shading (recoloured per phase)
ring = (rr > RO - 6) & (rr < RO + 0.8) & (keep < 0.5)
ringL = (src[..., 0] * 0.3 + src[..., 1] * 0.59 + src[..., 2] * 0.11) / 225
N1 = cv2.GaussianBlur(np.random.default_rng(3).standard_normal((H * 2, W)).astype(np.float32), (0, 0), 7)
N1 /= N1.std()
# sun icon from the day shot, round-cut, for the cross-fade at the moon's spot
sun_src = np.asarray(Image.open(R + 'refs/minimap_sword_src.png').convert('RGB')).astype(np.float32)
SUN = sun_src[107 - 23:107 + 23, 316 - 23:316 + 23]
MOON = src[116 - 23:116 + 23, 329 - 23:329 + 23].copy()
sy, sx = np.mgrid[0:46, 0:46]; disc = np.clip(22.5 - np.hypot(sx - 22.5, sy - 22.5), 0, 1)[..., None]
C = {'silver': (206, 220, 240), 'rose': (245, 168, 170), 'gold': (255, 176, 0), 'amber': (255, 128, 30), 'violet': (165, 125, 235)}
def mix(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def path(keys, t):   # keys: list of colors along 0..1
    n = len(keys) - 1; k = min(int(t * n), n - 1); f = t * n - k
    f = f * f * (3 - 2 * f)
    return mix(C[keys[k]], C[keys[k + 1]], f)
# the 12 s loop: night hold, dawn, day hold, dusk
PHASES = [('Night', 2.0), ('Dawn  (5:00 - 6:00)', 4.0), ('Day', 2.0), ('Dusk  (20:30 - 21:30)', 4.0)]
TOT = sum(d for _, d in PHASES)
def state(sec):
    acc = 0
    for name, d in PHASES:
        if sec < acc + d:
            f = (sec - acc) / d
            if name == 'Night': return name, C['silver'], 1.0, 0.0, f
            if name == 'Day': return name, C['gold'], 0.0, 1.0, f
            if name.startswith('Dawn'): return name, path(['silver', 'rose', 'gold'], f), 1 - f, f, f
            return name, path(['gold', 'amber', 'violet', 'silver'], f), f, 1 - f, f
        acc += d
def frame(sec):
    name, col, halo, sun, f = state(sec)
    img = bg.copy()
    a = 0.55 * halo * np.exp(-o / 13.0) * (rr >= RO)
    img = img * (1 - a[..., None]) + np.array([10, 20, 42.]) * a[..., None]
    sh = np.roll(N1, -int(sec / TOT * H * 2), axis=0)[:H]
    heat = np.clip(0.5 + 0.35 * sh, 0, 1) ** 1.5
    g = np.exp(-o / 9.0) * (rr >= RO) * (0.5 + 0.7 * heat) * 0.85
    img = img + np.array(col)[None, None] * g[..., None]
    rc = np.array(col)
    img[ring] = np.clip(rc[None] * np.clip(ringL[ring], 0.55, 1.1)[:, None], 0, 255)
    img = img * (1 - keep[..., None]) + src * keep[..., None]
    ic = MOON * (1 - sun) + SUN * sun
    reg = img[116 - 23:116 + 23, 329 - 23:329 + 23]
    img[116 - 23:116 + 23, 329 - 23:329 + 23] = reg * (1 - disc) + ic * disc
    return np.clip(img, 0, 255).astype(np.uint8), name
if __name__ == '__main__':
    font = ImageFont.truetype(FB, 17)
    frames = []
    FPS = 8
    for i in range(int(TOT * FPS)):
        sec = i / FPS
        im, name = frame(sec)
        c = Image.fromarray(im).crop((40, 0, 405, 470))
        canvas = Image.new('RGB', (c.width + 20, c.height + 44), (20, 22, 28))
        canvas.paste(c, (10, 40))
        d = ImageDraw.Draw(canvas)
        d.text((12, 10), name, font=font, fill=(240, 240, 245))
        # a little timeline bar
        x0, x1 = 210, canvas.width - 14
        d.rounded_rectangle([x0, 16, x1, 24], 4, fill=(45, 50, 62))
        d.rounded_rectangle([x0, 16, x0 + (x1 - x0) * sec / TOT, 24], 4, fill=(255, 176, 0))
        frames.append(canvas)
    frames[0].save(R + 'mock/out_dawn_dusk.gif', save_all=True, append_images=frames[1:], duration=int(1000 / FPS), loop=0)
    for k, s in (('night', 1.0), ('dawn', 4.0), ('day', 7.0), ('dusk', 9.0), ('dusk2', 10.6)):
        Image.fromarray(frame(s)[0]).crop((40, 0, 405, 470)).save('/tmp/dd_%s.png' % k)
    print(len(frames))
