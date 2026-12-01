# Unit frames with every chevron removed (user, Dec 1 05:52). The target's
# ring takes the color of its level bubble (how hard the mob is for you);
# elites and above get a vertical feather at the top where the chevron was,
# as part of the wings. Drawn on the user's screenshot from Dec 1 05:35.
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
SRC = '/mnt/user-data/uploads/63555232-image.png'
FS = '../AetherHub/Media/Fonts/FiraSans-SemiBold.ttf'
GOLD, SILVER, NAVY, RINGBLUE = (255, 176, 0), (205, 212, 224), (14, 26, 48), (82, 124, 152)
SS = 4
shot = Image.open(SRC).convert('RGBA')

# frames: portrait center, ring radius, side chevrons to remove, level badge box
PLAYER = dict(c=(132.9, 197.6), r=53.0, chev=[(66, 182, 90, 214), (118, 128, 148, 152)], badge=(118, 236, 148, 264))
PET = dict(c=(192.4, 324.1), r=37.0, chev=[(143, 308, 165, 338), (182, 270, 206, 292)], badge=(180, 345, 206, 372))
TARGET = dict(c=(816.0, 197.7), r=52.8, chev=[(750, 182, 776, 214), (859, 182, 885, 214), (803, 126, 832, 150)], badge=(802, 236, 834, 266))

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

def wings(im, f, col, centre=None):
    L = layer(im); d = ImageDraw.Draw(L); C, R = f['c'], f['r']
    k = R / 54
    blades = [(s, a, l, w, col) for s in (-1, 1) for a, l, w in ((38, 30, 9), (56, 38, 11), (74, 30, 9))]
    if centre: blades.append((1, 90, 34, 12, centre))      # the upright feather at noon
    for side, ang, length, wdt, bc in blades:
        if True:
            length, wdt = length * k, wdt * k
            a = math.radians(ang)
            bx, by = C[0] + side * math.cos(a) * (R - 4), C[1] - math.sin(a) * (R - 4)
            dirA = a - math.radians(30) if ang != 90 else a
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
            d.polygon([((cx + (x - cx) * 0.8) * SS, (cy + (y - cy) * 0.8) * SS) for x, y in poly], fill=bc + (255,))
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


FB = '../AetherHub/Media/Fonts/FiraSans-Bold.ttf'
DIFF = {'gray': (150, 150, 150), 'green': (64, 190, 64), 'yellow': GOLD, 'orange': (255, 128, 64), 'red': (225, 38, 38)}
LEVEL_FOR = {'gray': 14, 'green': 19, 'yellow': 24, 'orange': 26, 'red': 28}

def badge(im, f, col, text):
    cx, cy = 818 * SS, 250.6 * SS
    L = layer(im); d = ImageDraw.Draw(L); r = 14.4 * SS
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(10, 10, 12, 255))
    r2 = r - 1.8 * SS; d.ellipse((cx - r2, cy - r2, cx + r2, cy + r2), fill=col + (255,))
    font = ImageFont.truetype(FB, int((17 if len(text) <= 2 else 13.5) * SS))
    d.text((cx, cy + 0.5 * SS), text, font=font, fill=(250, 250, 250, 255), anchor='mm', stroke_width=int(1.6 * SS), stroke_fill=(10, 10, 12, 255))
    return done(im, L)

def skull(im):
    cx, cy = 818 * SS, 250.6 * SS
    L = layer(im); d = ImageDraw.Draw(L); r = 14.4 * SS; RED, BONE = (200, 40, 40, 255), (245, 240, 230, 255)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(10, 10, 12, 255))
    r2 = r - 1.8 * SS; d.ellipse((cx - r2, cy - r2, cx + r2, cy + r2), fill=RED)
    h = 7 * SS; d.ellipse((cx - h, cy - h - 2 * SS, cx + h, cy + h - 3 * SS), fill=BONE)
    d.rectangle((cx - 4 * SS, cy + 2 * SS, cx + 4 * SS, cy + 7 * SS), fill=BONE)
    for ex in (-3, 3): d.ellipse((cx + (ex - 2) * SS, cy - 3 * SS, cx + (ex + 2) * SS, cy + 1 * SS), fill=RED)
    for tx in (-2, 0, 2): d.line((cx + tx * SS, cy + 4 * SS, cx + tx * SS, cy + 7 * SS), fill=RED, width=SS)
    return done(im, L)

clean = strip_side_chevrons(shot)
for f in (PLAYER, PET):
    clean = ring(clean, f, RINGBLUE, width=2.6, navy=False)
    clean = keep(clean, shot, [f['badge']])

def scene(kind, diff='green'):
    im = clean.copy()
    col = (225, 38, 38) if kind == 'boss' else DIFF[diff]
    if kind == 'rare':        im = wings(im, TARGET, SILVER)                    # rare: side wings, no upright
    elif kind == 'elite':     im = wings(im, TARGET, GOLD, centre=GOLD)
    elif kind == 'rareelite': im = wings(im, TARGET, SILVER, centre=GOLD)
    elif kind == 'boss':      im = wings(im, TARGET, GOLD, centre=GOLD)
    im = ring(im, TARGET, col, width=3.2, navy=kind != 'normal')
    if kind == 'boss': return skull(im)
    lvl = str(LEVEL_FOR[diff]) + ('+' if kind in ('elite', 'rareelite') else '')
    return badge(im, TARGET, col, lvl)

def titled(im, t, sub, crop):
    im = im.crop(crop)
    out = Image.new('RGBA', (im.size[0], im.size[1] + 52), (8, 12, 22, 255))
    out.alpha_composite(im, (0, 52)); d = ImageDraw.Draw(out)
    d.text((12, 5), t, font=ImageFont.truetype(FS, 22), fill=GOLD)
    d.text((12, 31), sub, font=ImageFont.truetype(FS, 14), fill=(160, 166, 178))
    return out

def grid(panels, cols, name):
    pw, ph = panels[0].size; rows = (len(panels) + cols - 1) // cols
    sheet = Image.new('RGBA', (pw * cols + 10 * (cols - 1), ph * rows + 10 * (rows - 1)), (8, 12, 22, 255))
    for i, p in enumerate(panels): sheet.alpha_composite(p, ((i % cols) * (pw + 10), (i // cols) * (ph + 10)))
    sheet.save(name)

V = [('normal', 'Target: Normal', 'Ring in the level color, no wings'), ('elite', 'Target: Elite', 'Gold wings, upright gold feather, "19+"'),
     ('rare', 'Target: Rare', 'Silver side wings, no upright'), ('rareelite', 'Target: Rare elite', 'Silver wings, upright gold feather'),
     ('boss', 'Target: Boss', 'Gold wings + upright, red ring, skull')]
grid([titled(scene(k), t, s, (40, 100, 943, 390)) for k, t, s in V], 2, 'out_frames_v2.png')
# the same elite at each difficulty: ring follows the level bubble
D = [('gray', 'Gray: far below you'), ('green', 'Green: easy'), ('yellow', 'Yellow: your level'),
     ('orange', 'Orange: hard'), ('red', 'Red: very hard')]
Z = 2
grid([titled(scene('elite', k).resize((shot.size[0] * Z, shot.size[1] * Z), Image.LANCZOS), 'Elite, ' + t.split(':')[0].lower(), t, (1400, 220, 1830, 560)) for k, t in D], 5, 'out_frames_v2_levels.png')
print('ok')
