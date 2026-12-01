# Elite / rare / boss on the target frame (user, Dec 1 05:36: "unit frames
# do not differentiate between normal and elite mobs"). Drawn on the user's
# Wrathtail Sea Witch screenshot (05:35). Normal: today's blue ring. Elite:
# Aether gold ring + flat gold wings. Rare: silver. Rare elite: gold ring,
# silver wings. Boss: gold ring + wings, a skull instead of the level.
import math
from PIL import Image, ImageDraw, ImageFont
SRC = '/mnt/user-data/uploads/63555232-image.png'
FB = '../AetherHub/Media/Fonts/FiraSans-Bold.ttf'; FS = '../AetherHub/Media/Fonts/FiraSans-SemiBold.ttf'
GOLD, SILVER, NAVY = (255, 176, 0), (205, 212, 224), (14, 26, 48)
SS, Z = 4, 2                      # supersample, zoom of the result
C, R_OUT, R_IN = (817.5, 197.5), 54, 44
BADGE = (817.5, 250)
import sys, numpy as np, cv2
NOCHEV = '--nochev' in sys.argv       # Dec 1 05:43: the same, without the chevrons
base = Image.open(SRC).convert('RGBA').crop((500, 110, 943, 285))
OX, OY = 500, 110
CHEVS = [(750, 182, 776, 214), (859, 182, 885, 214), (803, 128, 832, 150)]
if NOCHEV:
    a = np.asarray(base.convert('RGB')).astype(int); m = np.zeros(a.shape[:2], np.uint8)
    for x0, y0, x1, y1 in CHEVS:
        sub = a[y0 - OY:y1 - OY, x0 - OX:x1 - OX]
        gold = (sub[..., 0] > 90) & (sub[..., 0] > sub[..., 2] + 35) & (sub[..., 1] > sub[..., 2] + 10)
        m[y0 - OY:y1 - OY, x0 - OX:x1 - OX][gold] = 255
    m = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=2)
    out = cv2.inpaint(cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2BGR), m, 4, cv2.INPAINT_TELEA)
    base = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)).convert('RGBA')

def layer(): return Image.new('RGBA', (base.size[0] * SS, base.size[1] * SS), (0, 0, 0, 0))
def P(x, y): return ((x - OX) * SS, (y - OY) * SS)
def done(im, L): return Image.alpha_composite(im, L.resize(im.size, Image.LANCZOS))

def ring(im, col, width=3.2):
    L = layer(); d = ImageDraw.Draw(L); cx, cy = P(*C); r = R_OUT * SS
    d.ellipse((cx - r - 2 * SS, cy - r - 2 * SS, cx + r + 2 * SS, cy + r + 2 * SS), outline=NAVY + (255,), width=int(2 * SS))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col + (255,), width=int(width * SS))
    return done(im, L)

def wings(im, col):
    # three swept feathers each side, leaf-shaped and curving outward from the
    # ring's upper half (a flat take on Blizzard's elite dragon); navy edge
    L = layer(); d = ImageDraw.Draw(L)
    for side in (-1, 1):
        for ang, length, wdt in ((38, 30, 9), (56, 38, 11), (74, 30, 9)):
            a = math.radians(ang)
            bx, by = C[0] + side * math.cos(a) * (R_OUT - 4), C[1] - math.sin(a) * (R_OUT - 4)
            dirA = a - math.radians(30)                       # leans outward
            left, right = [], []
            N = 24
            for i in range(N + 1):
                t = i / N
                bend = math.radians(-18) * t * t              # tip curls further out
                da = dirA + bend
                x = bx + side * math.cos(dirA) * length * t + side * math.cos(da) * 0
                y = by - math.sin(dirA) * length * t - length * 0.12 * t * t * 0
                x = bx + side * (math.cos(dirA) * length * t + 0.18 * length * t * t * math.sin(dirA))
                y = by - (math.sin(dirA) * length * t - 0.18 * length * t * t * math.cos(dirA))
                hw = wdt / 2 * (math.sin(math.pi * min(t * 1.15, 1)) ** 0.8) * (1 - 0.6 * t)
                nx, ny = math.sin(dirA) * side, math.cos(dirA)
                left.append((x - nx * hw, y - ny * hw)); right.append((x + nx * hw, y + ny * hw))
            poly = left + right[::-1]
            d.polygon([P(x, y) for x, y in poly], fill=NAVY + (255,), outline=NAVY + (255,), width=int(2.4 * SS))
            cx = sum(x for x, _ in poly) / len(poly); cy = sum(y for _, y in poly) / len(poly)
            d.polygon([P(cx + (x - cx) * 0.8, cy + (y - cy) * 0.8) for x, y in poly], fill=col + (255,))
    return done(im, L)

def keep(im, boxes):
    # put the original chevrons and level badge back on top
    for x0, y0, x1, y1 in boxes:
        im.alpha_composite(base.crop((x0 - OX, y0 - OY, x1 - OX, y1 - OY)), (x0 - OX, y0 - OY))
    return im

def skull(im):
    L = layer(); d = ImageDraw.Draw(L); cx, cy = P(*BADGE); r = 13 * SS
    d.ellipse((cx - r - 2 * SS, cy - r - 2 * SS, cx + r + 2 * SS, cy + r + 2 * SS), fill=NAVY + (255,))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(200, 40, 40, 255))
    h = 7 * SS
    d.ellipse((cx - h, cy - h - 2 * SS, cx + h, cy + h - 3 * SS), fill=(245, 240, 230, 255))
    d.rectangle((cx - 4 * SS, cy + 2 * SS, cx + 4 * SS, cy + 7 * SS), fill=(245, 240, 230, 255))
    for ex in (-3, 3):
        d.ellipse((cx + (ex - 2) * SS, cy - 3 * SS, cx + (ex + 2) * SS, cy + 1 * SS), fill=(200, 40, 40, 255))
    for tx in (-2, 0, 2):
        d.line((cx + tx * SS, cy + 4 * SS, cx + tx * SS, cy + 7 * SS), fill=(200, 40, 40, 255), width=SS)
    return done(im, L)

def badge_ring(im, col):
    L = layer(); d = ImageDraw.Draw(L); cx, cy = P(*BADGE); r = 13.5 * SS
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col + (255,), width=int(2.2 * SS))
    return done(im, L)

def variant(kind):
    im = base.copy()
    if kind == 'normal':
        if NOCHEV:
            im = ring(im, (74, 128, 182), width=2.4)    # today's blue ring, redrawn where the chevrons were
            im = keep(im, [(802, 236, 834, 266)])
        return im
    wing = SILVER if kind in ('rare', 'rareelite') else GOLD
    rc = SILVER if kind == 'rare' else GOLD
    im = wings(im, wing)
    im = ring(im, rc)
    if not NOCHEV: im = keep(im, CHEVS)                                                  # chevrons
    if kind == 'boss': im = skull(im)
    else:
        im = keep(im, [(802, 236, 834, 266)])                                           # level badge
        im = badge_ring(im, rc)
    return im

def label(im, text, sub):
    out = Image.new('RGBA', (im.size[0], im.size[1] + 52), (8, 12, 22, 255))
    out.alpha_composite(im, (0, 52)); d = ImageDraw.Draw(out)
    d.text((12, 6), text, font=ImageFont.truetype(FS, 22), fill=GOLD)
    d.text((12, 31), sub, font=ImageFont.truetype(FS, 15), fill=(160, 166, 178))
    return out

V = [('normal', 'Normal', 'Blue ring, as today'), ('elite', 'Elite', 'Gold ring + gold wings'),
     ('rare', 'Rare', 'Silver ring + silver wings'), ('rareelite', 'Rare elite', 'Gold ring + silver wings'),
     ('boss', 'Boss', 'Gold ring + wings, skull for level')]
panels = [label(variant(k).resize((base.size[0] * Z, base.size[1] * Z), Image.LANCZOS), t, s) for k, t, s in V]
pw, ph = panels[0].size
sheet = Image.new('RGBA', (pw * 2 + 10, ph * 3 + 20), (8, 12, 22, 255))
for i, p in enumerate(panels): sheet.alpha_composite(p, ((i % 2) * (pw + 10), (i // 2) * (ph + 10)))
sheet.save('out_elite_frames%s.png' % ('_nochev' if NOCHEV else ''))
# actual size, side by side: normal vs elite
a = Image.new('RGBA', (base.size[0] * 2 + 10, base.size[1]), (8, 12, 22, 255))
a.alpha_composite(variant('normal'), (0, 0)); a.alpha_composite(variant('elite'), (base.size[0] + 10, 0))
a.save('out_elite_actual%s.png' % ('_nochev' if NOCHEV else ''))
print('ok')
