# Continent-map quest counts without the box (user Dec 4 09:56): just numbers,
# ready in gold and open in blue or navy; and the hover list with each
# quest's level and whether it's elite or a dungeon quest.
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
FD = R + 'AetherHub/Media/Fonts/FiraSans-'
def F(n, w='Regular'): return ImageFont.truetype(FD + w + '.ttf', n)
GOLD = (255, 176, 0); BLUE = (77, 166, 255); NAVY = (19, 40, 74); WHITE = (240, 244, 250)
DIM = (150, 156, 171); ELITE = (215, 140, 255); DUNG = (120, 200, 255); BG = (14, 18, 26)
src = Image.open('/mnt/user-data/uploads/b4afbbc1-image.png').convert('RGB')
CROP = (380, 140, 800, 700)
# zone middles on the screenshot (approximate), with (ready, open)
SPOTS = [((535, 350), (2, 1)), ((672, 272), (0, 3)), ((632, 482), (1, 4)), ((505, 585), (2, 0)), ((612, 640), (1, 2))]
SS = 4

def text_outlined(d, xy, t, font, fill, outline, w):
    d.text(xy, t, font=font, fill=fill, anchor='lm', stroke_width=w, stroke_fill=outline)

def draw_badges(style):
    big = src.resize((src.width * SS, src.height * SS), Image.LANCZOS)
    d = ImageDraw.Draw(big)
    f = F(18 * SS, 'Bold'); fi = F(13 * SS, 'Bold')
    for (x, y), (ready, open_) in SPOTS:
        parts = []
        if ready: parts.append(('ready', ready))
        if open_: parts.append(('open', open_))
        # measure
        items = []
        for kind, n in parts:
            col = GOLD if kind == 'ready' else (BLUE if style in ('A', 'C') else NAVY)
            out = NAVY if (kind == 'ready' or style in ('A', 'C')) else (255, 236, 200)
            label = str(n)
            icon = None
            if style == 'C': icon = '?' if kind == 'ready' else '…'
            items.append((label, col, out, icon))
        widths = []
        for label, col, out, icon in items:
            w = d.textlength(label, font=f)
            if icon: w += d.textlength(icon, font=fi) + 2 * SS
            widths.append(w)
        gap = 7 * SS
        total = sum(widths) + gap * (len(items) - 1)
        cx = x * SS - total / 2
        for (label, col, out, icon), w in zip(items, widths):
            if icon:
                text_outlined(d, (cx, y * SS + 1 * SS), icon, fi, col, out, int(2.2 * SS))
                cx += d.textlength(icon, font=fi) + 2 * SS
            text_outlined(d, (cx, y * SS), label, f, col, out, int((1.0 if col == NAVY else 2.2) * SS))
            cx += d.textlength(label, font=f) + gap
    return big.resize(src.size, Image.LANCZOS)

def tooltip():
    S = 2
    lines = [
        ('Wetlands', GOLD, 'SemiBold', None),
        ('Ready to turn in:', BLUE, 'Regular', None),
        (('30', (255, 210, 0)), 'Cleansing the Eye', None),
        (('31', (255, 210, 0)), 'Plea to the Alliance', None),
        ('In progress:', BLUE, 'Regular', None),
        (('30', (255, 210, 0)), 'Death to the Dragonmaw', ('Elite', ELITE)),
        (('32', (255, 140, 40)), 'Gleaning Our Future', ('Elite', ELITE)),
        (('27', (60, 200, 60)), 'The Day After', ('Dungeon: Gnomeregan', DUNG)),
        ('Click: open this zone\'s map', DIM, 'Regular', None),
    ]
    f = F(14 * S); fb = F(14 * S, 'SemiBold')
    W, lh = 330 * S, 19 * S
    H = len(lines) * lh + 16 * S
    im = Image.new('RGB', (W, H), (16, 24, 40)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, H - 1], outline=BLUE, width=S)
    y = 8 * S
    for ln in lines:
        if isinstance(ln[0], tuple):
            (lv, lc), title, tag = ln
            x = 14 * S
            d.text((x, y), '[' + lv + ']', font=f, fill=lc); x += d.textlength('[' + lv + '] ', font=f)
            d.text((x, y), title, font=f, fill=WHITE); x += d.textlength(title + '  ', font=f)
            if tag: d.text((x, y), tag[0], font=f, fill=tag[1])
        else:
            text, col, w, _ = ln
            d.text((6 * S, y), text, font=F(14 * S, w), fill=col)
        y += lh
    return im.resize((W // S, H // S), Image.LANCZOS)

if __name__ == '__main__':
    names = {'A': 'A  Gold (ready) + Aether blue (open), navy outline',
             'B': 'B  Gold (ready) + navy (open)',
             'C': 'C  As A, with the journal\'s tiny ? and ... before each number'}
    Z = 2
    cw, ch = CROP[2] - CROP[0], CROP[3] - CROP[1]
    tiles = []
    for k in 'ABC':
        m = draw_badges(k).crop(CROP)
        z = m.resize((cw * Z, ch * Z), Image.LANCZOS)
        t = Image.new('RGB', (cw + 20 + cw * Z + 20, ch * Z + 40), BG)
        t.paste(m, (10, 34)); t.paste(z, (cw + 30, 34))
        ImageDraw.Draw(t).text((10, 8), names[k] + '   (actual size, then 2x)', font=F(16, 'SemiBold'), fill=WHITE)
        tiles.append(t)
    tip = tooltip()
    W = tiles[0].width
    H = sum(t.height for t in tiles) + tip.height + 70
    out = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(out)
    y = 0
    for t in tiles: out.paste(t, (0, y)); y += t.height
    d.text((10, y + 12), 'Hover list: level (difficulty color), Elite in purple, Dungeon in blue (with which one)', font=F(16, 'SemiBold'), fill=WHITE)
    out.paste(tip, (10, y + 40))
    out.save(R + 'mock/out_continent_badges.png'); print(out.size)
