# Ledger route markers (user, Nov 30 17:16: "ledger should place markers for
# each step"; picked route stops). Numbered markers on the next three quest
# hubs. Drawn on the user's minimap screenshot (17:01) and on a stand-in map
# (the minimap's own picture, enlarged: no world-map screenshot yet).
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
SRC = '/mnt/user-data/uploads/81be1fb4-image.png'
FB = '../AetherHub/Media/Fonts/FiraSans-Bold.ttf'; FS = '../AetherHub/Media/Fonts/FiraSans-SemiBold.ttf'
GOLD, BLUE, NAVY, WHITE = (255, 176, 0), (77, 166, 255), (19, 40, 74), (240, 240, 240)
SS = 4
def marker(kind, n, size, dim=False):
    M = size * SS; L = Image.new('RGBA', (M, M), (0, 0, 0, 0)); d = ImageDraw.Draw(L); c = M / 2
    if kind == 'disc':          # navy disc, gold rim, gold number
        r = M / 2 - SS; d.ellipse((c - r, c - r, c + r, c + r), fill=GOLD + (255,))
        r2 = r * 0.82; d.ellipse((c - r2, c - r2, c + r2, c + r2), fill=NAVY + (255,)); col = GOLD
    elif kind == 'pin':         # Aether-blue pin, white number
        r = M * 0.36; cy = M * 0.38
        d.polygon([(c - r * 0.62, cy + r * 0.78), (c + r * 0.62, cy + r * 0.78), (c, M - SS * 2)], fill=(10, 30, 60, 255))
        d.ellipse((c - r - SS, cy - r - SS, c + r + SS, cy + r + SS), fill=(10, 30, 60, 255))
        d.polygon([(c - r * 0.55, cy + r * 0.7), (c + r * 0.55, cy + r * 0.7), (c, M - SS * 4)], fill=BLUE + (255,))
        d.ellipse((c - r, cy - r, c + r, cy + r), fill=BLUE + (255,)); col = WHITE; c_y = cy
    else:                       # 'gold': solid gold disc, navy number
        r = M / 2 - SS; d.ellipse((c - r, c - r, c + r, c + r), fill=(10, 20, 40, 255))
        r2 = r - SS * 1.5; d.ellipse((c - r2, c - r2, c + r2, c + r2), fill=GOLD + (255,)); col = NAVY
    f = ImageFont.truetype(FB, int(M * (0.5 if kind != 'pin' else 0.42)))
    d.text((c, (c_y if kind == 'pin' else c) + SS), str(n), font=f, fill=col + (255,), anchor='mm')
    im = L.resize((size, size), Image.LANCZOS)
    if dim: a = np.asarray(im).copy(); a[..., 3] = (a[..., 3] * 0.75).astype(np.uint8); im = Image.fromarray(a)
    return im
def glow(im, xy, r):
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.ellipse((xy[0] - r, xy[1] - r, xy[0] + r, xy[1] + r), fill=GOLD + (110,))
    return Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(r / 2.5)))
def dotted(im, pts, col=GOLD):
    L = Image.new('RGBA', (im.size[0] * SS, im.size[1] * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(math.hypot(x1 - x0, y1 - y0) / 9)
        for i in range(n):
            t = (i + 0.5) / n; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            d.ellipse(((x - 1.8) * SS, (y - 1.8) * SS, (x + 1.8) * SS, (y + 1.8) * SS), fill=(10, 20, 40, 200))
            d.ellipse(((x - 1.2) * SS, (y - 1.2) * SS, (x + 1.2) * SS, (y + 1.2) * SS), fill=col + (235,))
    return Image.alpha_composite(im, L.resize(im.size, Image.LANCZOS))

shot = Image.open(SRC).convert('RGBA')
mmA = Image.open('out_mm_A_real.png').convert('RGBA')   # the minimap in the new look A
# stand-in zone map: the minimap's picture, enlarged and framed
mapbg = shot.crop((95, 115, 289, 309)).resize((520, 520), Image.LANCZOS)
mapbg = ImageEnhance.Brightness(mapbg.convert('RGB')).enhance(1.15).convert('RGBA')
STOPS = [(140, 360), (320, 170), (420, 400)]        # stand-in spots for hubs 1-3
MM_C, MM_R = (192, 211.5), 140                      # minimap: stop 1 off the map, on the ring's edge

def option(kind, line=False, next_big=False):
    # world map stand-in
    w = mapbg.copy()
    if line: w = dotted(w, STOPS)
    for i, (x, y) in enumerate(STOPS, 1):
        s = 46 if (not next_big or i == 1) else 38
        if next_big and i == 1: w = glow(w, (x, y), 40)
        m = marker(kind, i, s, dim=(next_big and i > 1))
        oy = -s // 2 if kind == 'pin' else 0
        w.alpha_composite(m, (x - s // 2, y - s // 2 + oy))
    # minimap: stop 1 clamps to the edge in its direction, 2 and 3 too far to show
    mm = mmA.copy()
    ang = math.radians(25); s = 26
    x, y = MM_C[0] + MM_R * math.cos(ang), MM_C[1] + MM_R * math.sin(ang)
    if next_big: mm = glow(mm, (x, y), 20)
    mm.alpha_composite(marker(kind, 1, s), (int(x - s / 2), int(y - s / 2 - (s / 2 if kind == 'pin' else 0))))
    return w, mm

OPTS = [('A', 'Navy discs, gold numbers', dict(kind='disc', next_big=True)),
        ('B', 'A, plus a dotted route line', dict(kind='disc', line=True, next_big=True)),
        ('C', 'Blue pins, white numbers', dict(kind='pin')),
        ('D', 'Gold discs, navy numbers', dict(kind='gold', line=True))]
fl = ImageFont.truetype(FS, 26); fs = ImageFont.truetype(FS, 17)
W1, H1 = 520, 520; W2, H2 = shot.size
rowh = max(H1, H2) + 60
sheet = Image.new('RGB', (W1 + W2 + 60, rowh * len(OPTS) + 50), (14, 16, 22)); d = ImageDraw.Draw(sheet)
d.text((20, 14), 'Left: a stand-in map (your minimap, enlarged). Right: your minimap, actual size; hub 1 is off the map, so it sits on the edge.', font=fs, fill=(190, 195, 205))
for i, (k, name, kw) in enumerate(OPTS):
    w, mm = option(**kw)
    y = 50 + i * rowh
    d.text((20, y), f'{k}  {name}', font=fl, fill=GOLD)
    sheet.paste(w.convert('RGB'), (20, y + 40)); sheet.paste(mm.convert('RGB'), (W1 + 40, y + 40))
    w.convert('RGB').save(f'out_lmark_{k}_map.png'); mm.convert('RGB').save(f'out_lmark_{k}_mm.png')
sheet.save('out_lmark_compare.png')
# zoom of A's markers
w, mm = option(**OPTS[0][2])
w.crop((100, 160, 480, 470)).resize((760, 620), Image.LANCZOS).convert('RGB').save('out_lmark_A_zoom.png')
print('ok')
