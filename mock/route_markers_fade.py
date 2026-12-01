# Route markers faded until you point at one (user, Dec 1 04:41), the route
# info in their tooltip, and the flight map's stop glow made round and gold
# (user, Dec 1 05:01: "green square ... could we go with one of ours,
# circular?"). Drawn on the user's screenshots from Dec 1 05:01.
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
U = '/mnt/user-data/uploads/'
FB = '../AetherHub/Media/Fonts/FiraSans-Bold.ttf'; FS = '../AetherHub/Media/Fonts/FiraSans-SemiBold.ttf'
FR = '../AetherHub/Media/Fonts/FiraSans-Regular.ttf'
GOLD, BLUE, NAVY, WHITE, GRAY = (255, 176, 0), (77, 166, 255), (19, 40, 74), (240, 240, 240), (160, 166, 178)
SS = 4

def marker(n, size, alpha=1.0):
    M = size * SS; L = Image.new('RGBA', (M, M), (0, 0, 0, 0)); d = ImageDraw.Draw(L); c = M / 2
    r = M / 2 - SS; d.ellipse((c - r, c - r, c + r, c + r), fill=GOLD + (255,))
    r2 = r * 0.82; d.ellipse((c - r2, c - r2, c + r2, c + r2), fill=NAVY + (255,))
    d.text((c, c + SS), str(n), font=ImageFont.truetype(FB, int(M * 0.5)), fill=GOLD + (255,), anchor='mm')
    im = L.resize((size, size), Image.LANCZOS)
    a = np.asarray(im).copy(); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8)
    return Image.fromarray(a)

def soft_glow(im, xy, r, alpha):
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.ellipse((xy[0] - r, xy[1] - r, xy[0] + r, xy[1] + r), fill=GOLD + (int(130 * alpha),))
    return Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(r / 2.4)))

def put(im, n, xy, size, alpha, glow=True):
    if glow: im = soft_glow(im, xy, size * 0.95, alpha)
    m = marker(n, size, alpha)
    im.alpha_composite(m, (int(xy[0] - size / 2), int(xy[1] - size / 2)))
    return im

def tooltip(lines, width=300):
    # the new tooltip look (Skins 1.10.0): navy, blue edge, gold title + gold line
    fT, fL, fS = ImageFont.truetype(FS, 17), ImageFont.truetype(FR, 15), ImageFont.truetype(FR, 13)
    h = 16 + 24 + 8 + sum(20 if k != 'small' else 18 for k, _ in lines[1:]) + 10
    t = Image.new('RGBA', (width, h), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.rectangle((0, 0, width - 1, h - 1), fill=(14, 26, 48, 245), outline=BLUE + (230,))
    d.text((12, 10), lines[0][1], font=fT, fill=GOLD)
    d.line((12, 36, width - 12, 36), fill=GOLD + (200,))
    y = 44
    for kind, text in lines[1:]:
        col = {'white': WHITE, 'gray': GRAY, 'blue': BLUE, 'small': (130, 136, 150), 'gold': GOLD}[kind]
        d.text((12, y), text, font=fS if kind == 'small' else fL, fill=col)
        y += 18 if kind == 'small' else 20
    return t

def label(im, text):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(FS, 18)
    d.rectangle((0, 0, im.size[0], 30), fill=(10, 18, 34, 235))
    d.text((10, 5), text, font=f, fill=GOLD)
    return im

def inpaint(im, mask):
    a = cv2.cvtColor(np.asarray(im.convert('RGB')), cv2.COLOR_RGB2BGR)
    out = cv2.inpaint(a, mask, 5, cv2.INPAINT_TELEA)
    return Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)).convert('RGBA')

# ---------- 1. world map, Auberdine: today / faded / pointing at it ----------
world = Image.open(U + '89b939fa-image.png').convert('RGBA').crop((270, 330, 640, 560))
world = world.resize((world.size[0] * 2, world.size[1] * 2), Image.LANCZOS)   # 2x zoom
AT, S = (2 * (418 - 270), 2 * (448 - 330)), 46       # on the Auberdine icons
a = label(put(world.copy(), 1, AT, S, 1.0), 'Today: solid, covers the town icons')
b = label(put(world.copy(), 1, AT, S, 0.5), 'New: faded (50%), icons show through')
c = put(world.copy(), 1, AT, S, 1.0)
tip = tooltip([
    ('title', 'Next quest hub: Auberdine'),
    ('white', 'Darkshore  37.0, 44.1  ·  30 yards'),
    ('blue', 'Pick up 3 quests  ·  ~0.1 level'),
    ('white', 'Turn in: none here'),
    ('gray', 'Then: fly to Astranaar, ~4 min'),
    ('small', 'Click for directions  ·  Right-click to remove'),
], width=330)
c.alpha_composite(tip, (AT[0] + 34, AT[1] - 40))
c = label(c, 'New, pointing at it: solid + route info')
row = Image.new('RGBA', (a.size[0] * 3 + 20, a.size[1]), (8, 12, 22, 255))
for i, im in enumerate((a, b, c)): row.alpha_composite(im, (i * (a.size[0] + 10), 0))
row.save('out_rmark_world.png')

# ---------- 2. minimap: marker 2 today vs faded ----------
mm = Image.open(U + 'c7898594-image.png').convert('RGBA').crop((1935, 70, 2241, 400))
MM = (2127 - 1935, 366 - 70)
mask = np.zeros((mm.size[1], mm.size[0]), np.uint8); cv2.circle(mask, (MM[0] + 3, MM[1]), 18, 255, -1)
clean = inpaint(mm, mask)
mm2 = lambda alpha: put(clean.copy(), 2, MM, 22, alpha, glow=False)
m1 = label(mm2(1.0).resize((mm.size[0] * 2, mm.size[1] * 2), Image.LANCZOS), 'Minimap today')
m2 = label(mm2(0.4).resize((mm.size[0] * 2, mm.size[1] * 2), Image.LANCZOS), 'New: faded (40%)')
row = Image.new('RGBA', (m1.size[0] * 2 + 10, m1.size[1]), (8, 12, 22, 255))
row.alpha_composite(m1, (0, 0)); row.alpha_composite(m2, (m1.size[0] + 10, 0))
row.save('out_rmark_minimap.png')

# ---------- 3. flight map: green square -> round gold glow ----------
fm = Image.open(U + '9ebddbf6-image.png').convert('RGBA')
NODE = (147, 179)
arr = np.asarray(fm.convert('RGB')).astype(int)
mask = np.zeros(arr.shape[:2], np.uint8)
box = arr[160:200, 126:170]
green = (box[..., 1] > box[..., 0] + 25) & (box[..., 1] > box[..., 2] + 25)
mask[160:200, 126:170][green] = 255
mask = cv2.dilate(mask, np.ones((3, 3), np.uint8))
fclean = inpaint(fm, mask)
def ring(im, xy, r, w):
    L = Image.new('RGBA', (im.size[0] * SS, im.size[1] * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    x, y = xy[0] * SS, xy[1] * SS; R = r * SS
    d.ellipse((x - R, y - R, x + R, y + R), outline=GOLD + (255,), width=int(w * SS))
    return Image.alpha_composite(im, L.resize(im.size, Image.LANCZOS))
gold = ring(soft_glow(fclean.copy(), NODE, 30, 1.0), NODE, 15, 2.2)
f1 = label(fm.resize((fm.size[0] * 2, fm.size[1] * 2), Image.LANCZOS), 'Today: green square')
f2 = label(gold.resize((fm.size[0] * 2, fm.size[1] * 2), Image.LANCZOS), 'New: round, Aether gold')
row = Image.new('RGBA', (f1.size[0] * 2 + 10, f1.size[1]), (8, 12, 22, 255))
row.alpha_composite(f1, (0, 0)); row.alpha_composite(f2, (f1.size[0] + 10, 0))
row.save('out_flight_glow.png')
print('ok')
