# Continent-map quest shield (user Dec 4 10:12, their sketch): the minimap's
# heater shield (gold rim, flat) split in three: top-left blue with a GOLD
# number = done (ready to turn in), top-right gold with a BLUE number = in
# progress, bottom blue with a WHITE number = available to pick up.
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
FD = R + 'AetherHub/Media/Fonts/FiraSans-'
def F(n, w='Regular'): return ImageFont.truetype(FD + w + '.ttf', n)
GOLD = (255, 176, 0); ABLUE = (77, 166, 255); DEEP = (38, 112, 200); NAVY = (19, 40, 74)
WHITE = (245, 248, 252); BG = (14, 18, 26); DIM = (150, 156, 171)
SRC = Image.open('/mnt/user-data/uploads/b4afbbc1-image.png').convert('RGB')
CROP = (380, 140, 800, 700)
ZONES = [((535, 350), (2, 1, 4)), ((672, 272), (0, 3, 2)), ((632, 490), (2, 3, 5)),
         ((505, 585), (1, 0, 6)), ((612, 640), (0, 2, 0))]

def shield_pts(Wp, Hp, inset):
    i = inset; mid = Hp * 0.42
    pts = [(i, i), (Wp - i, i), (Wp - i, mid)]
    for k in range(1, 21):
        u = k / 20
        pts.append((Wp - i - (Wp / 2 - i) * (u ** 1.6), mid + (Hp - i * 1.4 - mid) * (1 - (1 - u) ** 2)))
    pts += [(Wp - p[0], p[1]) for p in reversed(pts[2:-1])] + [(i, mid)]
    return pts

def quest_shield(h, counts, blue=ABLUE, numcol=None, right=None, shadow=False):
    """h: shield height in px; counts: (done, progress, available)."""
    S = 8; w = round(h * 25 / 30)
    Wp, Hp = w * S, h * S
    rim = max(1.4, h / 15) * S
    im = Image.new('RGBA', (Wp, Hp), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon(shield_pts(Wp, Hp, 0), fill=GOLD + (255,))
    inner = Image.new('L', (Wp, Hp), 0); ImageDraw.Draw(inner).polygon(shield_pts(Wp, Hp, rim), fill=255)
    cx, cy = Wp / 2, Hp * 0.50                 # where the three panels meet
    panels = Image.new('RGBA', (Wp, Hp), (0, 0, 0, 0)); pd = ImageDraw.Draw(panels)
    pd.polygon([(0, 0), (cx, 0), (cx, cy), (0, cy + Wp * 0.28)], fill=blue + (255,))          # top-left: done
    pd.polygon([(cx, 0), (Wp, 0), (Wp, cy + Wp * 0.28), (cx, cy)], fill=(right or GOLD) + (255,))   # top-right: in progress
    pd.polygon([(0, cy + Wp * 0.28), (cx, cy), (Wp, cy + Wp * 0.28), (Wp, Hp), (0, Hp)], fill=blue + (255,))  # bottom: available
    # thin gold seams between the panels
    sw = max(1, int(rim * 0.45))
    pd.line([(cx, 0), (cx, cy)], fill=GOLD, width=sw)
    pd.line([(0, cy + Wp * 0.28), (cx, cy), (Wp, cy + Wp * 0.28)], fill=GOLD, width=sw)
    im.paste(panels, (0, 0), inner)
    done, prog, avail = counts
    f = F(int(Hp * 0.36), 'Bold')
    def num(n, x, y, col):
        if n <= 0: return
        t = str(n) if n < 10 else '9+'
        if shadow:   # 18:14 user: a drop shadow under the numbers
            sh = Image.new('RGBA', (Wp, Hp), (0, 0, 0, 0))
            ImageDraw.Draw(sh).text((x + Hp * 0.022, y + Hp * 0.03), t, font=f, fill=(8, 18, 40, 200), anchor='mm')
            from PIL import ImageFilter
            sh = sh.filter(ImageFilter.GaussianBlur(Hp * 0.012))
            im.alpha_composite(sh)
        ImageDraw.Draw(im).text((x, y), t, font=f, fill=col, anchor='mm')
    num(done, Wp * 0.27, Hp * 0.27, GOLD)
    num(prog, Wp * 0.73, Hp * 0.27, numcol or NAVY)
    num(avail, Wp * 0.5, Hp * 0.73, WHITE)
    return im.resize((w, h), Image.LANCZOS)

def on_map(h, blue, numcol=None, right=None, shadow=False):
    img = SRC.copy().convert('RGBA')
    for (x, y), c in ZONES:
        s = quest_shield(h, c, blue, numcol, right, shadow)
        img.alpha_composite(s, (x - s.width // 2, y - s.height // 2))
    return img.convert('RGB')

if __name__ == '__main__':
    DEEPNUM = (20, 64, 160)
    opts = [('A', 'All panels Aether blue, in-progress number deep blue, shadows', ABLUE, DEEPNUM, 30),
            ('B', 'All panels Aether blue, in-progress number navy, shadows', ABLUE, NAVY, 30),
            ('C', 'As B, a size bigger', ABLUE, NAVY, 38)]
    cw, ch = CROP[2] - CROP[0], CROP[3] - CROP[1]
    tiles = []
    for k, lab, blue, nc, h in opts:
        m = on_map(h, blue, nc, blue, True).crop(CROP)
        t = Image.new('RGB', (cw * 2 + 40 + 230, ch + 50), BG); d = ImageDraw.Draw(t)
        d.text((10, 8), k + '  ' + lab + '  (%d px tall)' % h, font=F(17, 'SemiBold'), fill=WHITE)
        t.paste(m, (10, 44))
        z = m.crop((90, 150, 300, 410)).resize((420, 520), Image.LANCZOS)    # 2x of the middle
        t.paste(z.crop((0, 0, 420, ch)), (cw + 20, 44))
        big = quest_shield(h * 6, (2, 3, 5), blue, nc, blue, True)
        bb = Image.new('RGB', big.size, BG); bb.paste(big, (0, 0), big)
        t.paste(bb.resize((big.width * 200 // big.height, 200), Image.LANCZOS), (cw * 2 + 20 - 410 + 430, 60))
        tiles.append(t)
    key = Image.new('RGB', (tiles[0].width, 40), BG)
    ImageDraw.Draw(key).text((10, 10), 'All panels Aether blue. Gold number (top left) = done   ·   dark blue / navy (top right) = in progress   ·   white (bottom) = available.  Zero = empty panel.',
                             font=F(15), fill=DIM)
    H = sum(t.height for t in tiles) + key.height
    out = Image.new('RGB', (tiles[0].width, H), BG); y = 0
    out.paste(key, (0, 0)); y = key.height
    for t in tiles: out.paste(t, (0, y)); y += t.height
    out.save(R + 'mock/out_quest_shield2.png'); print(out.size)
