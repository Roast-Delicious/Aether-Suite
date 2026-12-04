# Continent-map quest counts, round 2 (user Dec 4 10:00: "if the numbers are
# on every map, it will be difficult to tell which goes where"). Four ways:
#  1 icons + numbers; hovering a badge lights up its zone
#  2 one journal-style disc per zone (gold ? if anything is ready, ... if only
#    open), the total beside it
#  3 no markers: hover a zone for its counts and list
#  4 discs only on zones with something ready to turn in + hover any zone
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = '/home/claude/aether-suite/'
FD = R + 'AetherHub/Media/Fonts/FiraSans-'
def F(n, w='Regular'): return ImageFont.truetype(FD + w + '.ttf', n)
GOLD = (255, 176, 0); BLUE = (77, 166, 255); NAVY = (19, 40, 74); WHITE = (240, 244, 250)
DIM = (150, 156, 171); ELITE = (215, 140, 255); DUNG = (120, 200, 255); BG = (14, 18, 26)
SRC = Image.open('/mnt/user-data/uploads/b4afbbc1-image.png').convert('RGB')
CROP = (380, 140, 800, 700)
# zone middles (approximate) with (name, ready, open)
ZONES = [((535, 350), ("Loch Modan", 2, 1)), ((672, 272), ("Arathi Highlands", 0, 3)), ((632, 490), ("Wetlands", 2, 3)),
         ((505, 585), ("Dun Morogh", 2, 0)), ((612, 640), ("Redridge Mountains", 0, 2))]
HOVER = 2          # the zone the mouse is over in the hover pictures (Wetlands)
SS = 4

def zone_mask(seed, thr=100):
    a = np.array(SRC); g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)
    walls = (g < thr).astype(np.uint8)
    x, y = seed
    best = None
    for r in range(0, 12):                     # snap the seed onto the zone's own (lighter) ground
        for dx in range(-r, r + 1):
            for dy in (-r, r):
                if g[y + dy, x + dx] >= thr + 15: best = (x + dx, y + dy); break
            if best: break
        if best: break
    m = np.zeros((a.shape[0] + 2, a.shape[1] + 2), np.uint8); m[1:-1, 1:-1] = walls
    free = ((1 - walls) * 255).astype(np.uint8)
    cv2.floodFill(free, m, best, 128)
    mask = (free == 128).astype(np.uint8)
    mask = cv2.dilate(mask, np.ones((3, 3), np.uint8))
    return mask

def highlight(img, mask):
    a = np.array(img).astype(float)
    k = mask[..., None].astype(float) * 0.35
    a = a * (1 - k) + np.array([255, 236, 170]) * k        # Blizzard-style warm highlight
    edge = cv2.morphologyEx(mask, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
    a[edge > 0] = [255, 220, 120]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

def disc(d, cx, cy, r, kind):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NAVY + (235,))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD, width=max(2, int(r * 0.16)))
    if kind == 'ready':
        d.text((cx, cy + r * 0.05), '?', font=F(int(r * 1.45), 'Bold'), fill=GOLD, anchor='mm')
    else:
        for i in (-1, 0, 1):
            d.ellipse([cx + i * r * 0.42 - r * 0.13, cy - r * 0.13, cx + i * r * 0.42 + r * 0.13, cy + r * 0.13], fill=GOLD)

def outlined(d, xy, t, font, fill, anchor='lm'):
    d.text(xy, t, font=font, fill=fill, anchor=anchor, stroke_width=int(2.2 * SS), stroke_fill=NAVY)

def markers(style, img):
    big = img.resize((img.width * SS, img.height * SS), Image.LANCZOS).convert('RGBA')
    lay = Image.new('RGBA', big.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = F(18 * SS, 'Bold'); fi = F(13 * SS, 'Bold')
    for (x, y), (name, ready, open_) in ZONES:
        X, Y = x * SS, y * SS
        if style == 1:                      # ? n  ... n
            items = [(t, n, c) for t, n, c in (('?', ready, GOLD), ('…', open_, BLUE)) if n]
            ws = [d.textlength(t, font=fi) + 2 * SS + d.textlength(str(n), font=f) for t, n, c in items]
            cx = X - (sum(ws) + 7 * SS * (len(items) - 1)) / 2
            for (t, n, c), w in zip(items, ws):
                outlined(d, (cx, Y + SS), t, fi, c); cx += d.textlength(t, font=fi) + 2 * SS
                outlined(d, (cx, Y), str(n), f, c); cx += d.textlength(str(n), font=f) + 7 * SS
        elif style in (2, 4):
            if style == 4 and not ready: continue
            r = 9 * SS
            disc(d, X - 6 * SS, Y, r, 'ready' if ready else 'open')
            total = ready + open_ if style == 2 else ready
            outlined(d, (X - 6 * SS + r + 3 * SS, Y), str(total), f, WHITE)
    big.alpha_composite(lay)
    return big.convert('RGB').resize(img.size, Image.LANCZOS)

def tooltip(name, ready, open_, counts_line=True):
    S = 2
    rows = [(name, GOLD, 'SemiBold')]
    if counts_line:
        rows.append((f"{ready} ready to turn in  ·  {open_} in progress", WHITE, 'Regular'))
    rows.append(('Ready to turn in:', BLUE, 'Regular'))
    q = [(('30', (255, 210, 0)), 'Cleansing the Eye', None), (('31', (255, 210, 0)), 'Plea to the Alliance', None)]
    rows += q[:ready]
    rows.append(('In progress:', BLUE, 'Regular'))
    rows += [(('30', (255, 210, 0)), 'Death to the Dragonmaw', ('Elite', ELITE)),
             (('32', (255, 140, 40)), 'Gleaning Our Future', ('Elite', ELITE)),
             (('27', (60, 200, 60)), 'The Day After', ('Dungeon: Gnomeregan', DUNG))][:open_]
    f = F(14 * S)
    W, lh = 340 * S, 19 * S
    H = len(rows) * lh + 16 * S
    im = Image.new('RGB', (W, H), (16, 24, 40)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, H - 1], outline=BLUE, width=S)
    y = 8 * S
    for ln in rows:
        if isinstance(ln[0], tuple):
            (lv, lc), title, tag = ln
            x = 14 * S
            d.text((x, y), '[' + lv + ']', font=f, fill=lc); x += d.textlength('[' + lv + '] ', font=f)
            d.text((x, y), title, font=f, fill=WHITE); x += d.textlength(title + '  ', font=f)
            if tag: d.text((x, y), tag[0], font=f, fill=tag[1])
        else:
            d.text((6 * S, y), ln[0], font=F(14 * S, ln[2]), fill=ln[1])
        y += lh
    return im.resize((W // S, H // S), Image.LANCZOS)

def cursor(img, x, y):
    d = ImageDraw.Draw(img)
    d.polygon([(x, y), (x, y + 16), (x + 4, y + 12), (x + 8, y + 19), (x + 10, y + 18), (x + 6, y + 11), (x + 11, y + 11)], fill=(255, 255, 255), outline=(0, 0, 0))

def panel(style):
    (x, y), (name, ready, open_) = ZONES[HOVER]
    plain = markers(style, SRC) if style != 3 else SRC.copy()
    lit = highlight(SRC, zone_mask((x, y)))
    hov = markers(style, lit) if style != 3 else lit
    tip = tooltip(name, ready, open_, counts_line=style in (3, 4))
    hc = hov.crop(CROP)
    mx, my = x - CROP[0] + 14, y - CROP[1] + 10        # cursor just right of the zone middle
    cursor(hc, mx, my)
    canvas = Image.new('RGB', (hc.width, hc.height), BG); canvas.paste(hc, (0, 0))
    tx = min(mx + 18, canvas.width - tip.width - 4); ty = my + 20
    pc = plain.crop(CROP)
    return pc, canvas, tip, (tx, ty)

if __name__ == '__main__':
    names = {1: '1  Icons + numbers; hover a badge: its zone lights up',
             2: '2  One disc per zone (gold ? = something ready, ... = only open), total beside it',
             3: '3  No markers: hover a zone for its counts and quests',
             4: '4  Discs only where something is ready (my pick) + hover any zone'}
    cw, ch = CROP[2] - CROP[0], CROP[3] - CROP[1]
    tiles = []
    for k in (1, 2, 3, 4):
        pc, hc, tip, (tx, ty) = panel(k)
        t = Image.new('RGB', (cw * 2 + 30 + 200, ch + 50), BG)
        d = ImageDraw.Draw(t)
        d.text((10, 8), names[k], font=F(17, 'SemiBold'), fill=WHITE)
        d.text((10, 30), 'at a glance', font=F(13), fill=DIM); d.text((cw + 20, 30), 'pointing at Wetlands', font=F(13), fill=DIM)
        t.paste(pc, (10, 48)); t.paste(hc, (cw + 20, 48))
        t.paste(tip, (cw + 20 + tx, 48 + ty))
        tiles.append(t)
    W = max(x.width for x in tiles); H = sum(x.height for x in tiles)
    out = Image.new('RGB', (W, H), BG); y = 0
    for t in tiles: out.paste(t, (0, y)); y += t.height
    out.save(R + 'mock/out_continent_badges2.png'); print(out.size)
