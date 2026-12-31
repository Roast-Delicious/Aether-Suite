# The clear night's minimap light, softer (user Dec 30 20:56 "don't you think this is too
# bright?"). Takes the addon's own moon layers off his frame, then lays them back dimmer.
# Usage: python3 -I mock/moon_dimmer.py frame.png out.png
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
M = '/home/claude/aether-suite/AetherHub/Media/'; K = 1.2821
im = np.asarray(Image.open(sys.argv[1]).convert('RGB').crop((1844, 0, 2304, 440))).astype(np.float32) / 255
CX, CY, R = 2135.3 - 1844, 211., 134.5; yy, xx = np.mgrid[0:440, 0:460].astype(np.float32); rr = np.hypot(xx - CX, yy - CY) / R
def tex(n, span):
    t = np.asarray(Image.open(M + n + '.tga').convert('RGBA')).astype(np.float32) / 255; h, w = t.shape[:2]
    return cv2.remap(t, (((xx - CX) / R / span + 1) / 2 * w - .5).astype(np.float32), (((yy - CY) / R / span + 1) / 2 * h - .5).astype(np.float32), cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
def fit():
    global CX, CY, R, rr
    best = None; g = im.min(2)
    for r in np.arange(132, 141, .5):
        for cx in (CX0 - 2, CX0 - 1, CX0, CX0 + 1, CX0 + 2):
            for cy in (210., 211., 212., 213.):
                a = np.radians(np.arange(0, 360, 2.)); v = np.mean([g[np.round(cy + r * q * np.sin(a)).astype(int), np.round(cx + r * q * np.cos(a)).astype(int)] for q in (1.0, 1.015)])
                if best is None or v > best[0]: best = (v, cx, cy, r)
    t = np.asarray(Image.open(M + 'mm_ring_light.tga').convert('RGBA')).astype(float); w = t.shape[0]; row = (t[w // 2, w // 2:, 3] * t[w // 2, w // 2:, :3].mean(1)); peak = row.argmax() / (w / 2) * K
    CX, CY, R = best[1], best[2], best[3] * 1.0075 / peak; rr = np.hypot(xx - CX, yy - CY) / R; print('map at', CX + 1844, CY, 'radius', round(R, 1), 'ring peak at', round(peak, 3))
CX0 = CX; fit()
LAY = [('corona', tex('mm_moon_corona', 1.75), (.80, .83, .88), 0), ('core', tex('mm_moon_core', 1.75), (1, 1, 1), 0),
       ('shine', tex('mm_moon_add', 1.75), (1, 1, 1), 1), ('rim', tex('mm_ring_light', K), (1, 1, 1), 0), ('lit', tex('mm_ring_light', K), (.808, .863, .941), 1)]
NOW = dict(corona=1., core=1., shine=.18, rim=.55, lit=.325)
def lay(b, s):
    for n, t, c, add in LAY:
        a = (t[..., 3] * s[n])[..., None]; q = t[..., :3] * np.float32(c); b = b + q * a if add else b * (1 - a) + q * a
        b = b.clip(0, 1)
    return b
b = im.copy(); left = np.ones(rr.shape, np.float32)                    # take them off, last first
for n, t, c, add in LAY[::-1]:
    a = (t[..., 3] * NOW[n])[..., None]; q = t[..., :3] * np.float32(c)
    b = b - q * a if add else (b - q * a) / np.maximum(1 - a, .05)
    if not add: left *= 1 - a[..., 0]
bad = ((left < .45) | (im.min(2) > .93)) & (rr > .93)                   # too covered to see through: filled in from round it
bad |= (rr > .965) & (rr < 1.10)
b = cv2.inpaint((b.clip(0, 1) * 255).astype(np.uint8), cv2.dilate(bad.astype(np.uint8), np.ones((3, 3), np.uint8)), 7, cv2.INPAINT_TELEA).astype(np.float32) / 255
Image.fromarray((b * 255).astype(np.uint8)).save('/tmp/moon_bare.png')
def keepui(o):
    m = np.zeros(rr.shape, np.float32)
    for dx, dy, r in ((-98, -98.5, 21), (94.5, -98.5, 21), (-109.5, 85.5, 19)): m = np.maximum(m, np.clip(r - np.hypot(xx - CX - dx, yy - CY - dy) + .5, 0, 1))
    m = np.maximum(m, ((yy > CY + 143) & (abs(xx - CX) < 95)).astype(np.float32)); return o * (1 - m[..., None]) + im * m[..., None]
OPT = [('Now', None), ('A  a third softer', dict(corona=.65, core=.65, shine=.12, rim=.30, lit=.15)),
       ('B  half', dict(corona=.50, core=.42, shine=.08, rim=.18, lit=.09)), ('C  a quarter: a quiet silver line', dict(corona=.26, core=.16, shine=.04, rim=.16, lit=.05))]
S = Image.new('RGB', (460 * 2 * 3 // 2 + 10, 440 * 2 * 3 // 2 + 10)); F = ImageFont.truetype(M + 'Fonts/FiraSans-Bold.ttf', 24)
for i, (n, s) in enumerate(OPT):
    o = im if s is None else keepui(lay(b, s)); t = Image.fromarray((o.clip(0, 1) * 255).astype(np.uint8)).resize((690, 660), Image.LANCZOS)
    d = ImageDraw.Draw(t); d.rectangle((0, 624, d.textlength(n, font=F) + 22, 660), fill=(8, 16, 34)); d.text((10, 627), n, font=F, fill=(255, 176, 0)); S.paste(t, (i % 2 * 700, i // 2 * 670))
S.save(sys.argv[2])
chk = lay(b, NOW); print('rebuilt "now" vs his frame, mean difference round the map (0-255): %.1f' % (abs(chk - im)[(rr > .93) & (rr < 1.5)].mean() * 255))
