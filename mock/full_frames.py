# Full unit frames (player, pet, target) with only the top ("noon")
# chevron kept, and every kind of mob on the target (user, Dec 1 05:45).
# Drawn on the user's screenshot from Dec 1 05:35.
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
SRC = '/mnt/user-data/uploads/63555232-image.png'
FS = '../AetherHub/Media/Fonts/FiraSans-SemiBold.ttf'
GOLD, SILVER, NAVY, RINGBLUE = (255, 176, 0), (205, 212, 224), (14, 26, 48), (82, 124, 152)
SS = 4
shot = Image.open(SRC).convert('RGBA')

# frames: portrait center, ring radius, side chevrons to remove, level badge box
PLAYER = dict(c=(132.9, 197.6), r=53.0, chev=[(66, 182, 90, 214)], badge=(118, 236, 148, 264))
PET = dict(c=(192.4, 324.1), r=37.0, chev=[(143, 308, 165, 338)], badge=(180, 345, 206, 372))
TARGET = dict(c=(816.0, 197.7), r=52.8, chev=[(750, 182, 776, 214), (859, 182, 885, 214)], badge=(802, 236, 834, 266))

def strip_side_chevrons(im):
    a = np.asarray(im.convert('RGB')).astype(int); m = np.zeros(a.shape[:2], np.uint8)
    for f in (PLAYER, PET, TARGET):
        for x0, y0, x1, y1 in f['chev']:
            sub = a[y0:y1, x0:x1]
            gold = (sub[..., 0] > 90) & (sub[..., 0] > sub[..., 2] + 35) & (sub[..., 1] > sub[..., 2] + 10)
            m[y0:y1, x0:x1][gold] = 255
    m = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=2)
    out = cv2.inpaint(cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2BGR), m, 4, cv2.INPAINT_TELEA)
    return Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)).convert('RGBA')

def layer(im): return Image.new('RGBA', (im.size[0] * SS, im.size[1] * SS), (0, 0, 0, 0))
def done(im, L): return Image.alpha_composite(im, L.resize(im.size, Image.LANCZOS))

def ring(im, f, col, width=3.2, navy=True):
    L = layer(im); d = ImageDraw.Draw(L); cx, cy = f['c'][0] * SS, f['c'][1] * SS; r = f['r'] * SS
    if navy: d.ellipse((cx - r - 2 * SS, cy - r - 2 * SS, cx + r + 2 * SS, cy + r + 2 * SS), outline=NAVY + (255,), width=int(2 * SS))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col + (255,), width=int(width * SS))
    return done(im, L)

def wings(im, f, col):
    L = layer(im); d = ImageDraw.Draw(L); C, R = f['c'], f['r']
    k = R / 54
    for side in (-1, 1):
        for ang, length, wdt in ((38, 30, 9), (56, 38, 11), (74, 30, 9)):
            length, wdt = length * k, wdt * k
            a = math.radians(ang)
            bx, by = C[0] + side * math.cos(a) * (R - 4), C[1] - math.sin(a) * (R - 4)
            dirA = a - math.radians(30)
            left, right = [], []
            for i in range(25):
                t = i / 24
                x = bx + side * (math.cos(dirA) * length * t + 0.18 * length * t * t * math.sin(dirA))
                y = by - (math.sin(dirA) * length * t - 0.18 * length * t * t * math.cos(dirA))
                hw = wdt / 2 * (math.sin(math.pi * min(t * 1.15, 1)) ** 0.8) * (1 - 0.6 * t)
                nx, ny = math.sin(dirA) * side, math.cos(dirA)
                left.append((x - nx * hw, y - ny * hw)); right.append((x + nx * hw, y + ny * hw))
            poly = left + right[::-1]
            d.polygon([(x * SS, y * SS) for x, y in poly], fill=NAVY + (255,), outline=NAVY + (255,), width=int(2.4 * SS))
            cx = sum(x for x, _ in poly) / len(poly); cy = sum(y for _, y in poly) / len(poly)
            d.polygon([((cx + (x - cx) * 0.8) * SS, (cy + (y - cy) * 0.8) * SS) for x, y in poly], fill=col + (255,))
    return done(im, L)

def keep(im, src, boxes):
    for x0, y0, x1, y1 in boxes: im.alpha_composite(src.crop((x0, y0, x1, y1)), (x0, y0))
    return im

def badge_ring(im, f, col):
    x0, y0, x1, y1 = f['badge']; cx, cy = (x0 + x1) / 2 * SS, (y0 + y1) / 2 * SS; r = (x1 - x0) / 2 * 0.9 * SS
    L = layer(im); ImageDraw.Draw(L).ellipse((cx - r, cy - r, cx + r, cy + r), outline=f['_col'] + (255,), width=int(2.2 * SS))
    return done(im, L)

def skull(im, f):
    x0, y0, x1, y1 = f['badge']; cx, cy = (x0 + x1) / 2 * SS, (y0 + y1) / 2 * SS
    L = layer(im); d = ImageDraw.Draw(L); r = 13 * SS; RED, BONE = (200, 40, 40, 255), (245, 240, 230, 255)
    d.ellipse((cx - r - 2 * SS, cy - r - 2 * SS, cx + r + 2 * SS, cy + r + 2 * SS), fill=NAVY + (255,))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED)
    h = 7 * SS; d.ellipse((cx - h, cy - h - 2 * SS, cx + h, cy + h - 3 * SS), fill=BONE)
    d.rectangle((cx - 4 * SS, cy + 2 * SS, cx + 4 * SS, cy + 7 * SS), fill=BONE)
    for ex in (-3, 3): d.ellipse((cx + (ex - 2) * SS, cy - 3 * SS, cx + (ex + 2) * SS, cy + 1 * SS), fill=RED)
    for tx in (-2, 0, 2): d.line((cx + tx * SS, cy + 4 * SS, cx + tx * SS, cy + 7 * SS), fill=RED, width=SS)
    return done(im, L)

clean = strip_side_chevrons(shot)
# where a side chevron sat on a ring, put the blue ring back (player, pet, normal target)
for f in (PLAYER, PET):
    clean = ring(clean, f, RINGBLUE, width=2.6, navy=False)
    clean = keep(clean, shot, [f['badge']])

def scene(kind):
    im = ring(clean.copy(), TARGET, RINGBLUE, width=2.6, navy=False) if kind == 'normal' else clean.copy()
    if kind != 'normal':
        wing = SILVER if kind in ('rare', 'rareelite') else GOLD
        rc = SILVER if kind == 'rare' else GOLD
        im = wings(im, TARGET, wing)
        im = ring(im, TARGET, rc)
        im = keep(im, shot, [(803, 128, 832, 150)])            # the noon chevron on top
        if kind == 'boss': return skull(im, TARGET)
        TARGET['_col'] = rc
        im = keep(im, shot, [TARGET['badge']])
        return badge_ring(im, TARGET, rc)
    return keep(im, shot, [TARGET['badge']])

V = [('normal', 'Normal'), ('elite', 'Elite'), ('rare', 'Rare'), ('rareelite', 'Rare elite'), ('boss', 'Boss')]
panels = []
for k, t in V:
    im = scene(k).crop((40, 100, 943, 390))
    out = Image.new('RGBA', (im.size[0], im.size[1] + 36), (8, 12, 22, 255))
    out.alpha_composite(im, (0, 36))
    ImageDraw.Draw(out).text((12, 6), 'Target: ' + t, font=ImageFont.truetype(FS, 22), fill=GOLD)
    panels.append(out)
pw, ph = panels[0].size
sheet = Image.new('RGBA', (pw * 2 + 10, ph * 3 + 20), (8, 12, 22, 255))
for i, p in enumerate(panels): sheet.alpha_composite(p, ((i % 2) * (pw + 10), (i // 2) * (ph + 10)))
sheet.save('out_full_frames.png')
panels[1].save('out_full_frames_elite_actual.png')
print('ok')
