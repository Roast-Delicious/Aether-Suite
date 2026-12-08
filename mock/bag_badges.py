# Badges for items in special bags (user, Dec 8 16:12: "R only works with a
# reagent bag. Ammo, Arrows, Shards, Herbs, etc?"). Today: a gold R in a navy
# disc for the reagent bag. Options: A letters (my pick), B tiny pictures,
# C a colored corner tag. Each on real icons from mock/ref_bagwins.png, at
# the user's screen size (56 px icons, 16 px badge) and 3x.
import math
from PIL import Image, ImageDraw, ImageFont
import bag_windows as BW
R = '/home/claude/aether-suite/'
FB = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'
GOLD = (255, 176, 0); NAVY = (14, 22, 42); WHITE = (235, 238, 245)
SHOT = BW.SHOT
P, S = 58, 56
def cell(x, y): return SHOT.crop((x, y, x + S, y + S))
# real icons: a soul shard, wool cloth (reagent), the green crystal, a potion, the scroll, a stack
ICONS = {
    'reagent': cell(826 + P * 3, 472),        # Wool Cloth
    'soul': cell(512, 218),                   # Soul Shard
    'ammo': None,                             # (no arrows in his bags: drawn)
    'herb': cell(826 + P * 1, 472 + P * 2),   # green crystal stands in for a herb
    'enchant': cell(826 + P * 2, 472),        # blue dust
    'mining': cell(826 + P * 3, 472 + P),     # a crate stands in for ore
}
def arrow_icon():
    im = Image.new('RGB', (S, S), (40, 34, 30)); d = ImageDraw.Draw(im)
    for k in range(3):
        o = k * 9 - 9
        d.line((10 + o, 46, 42 + o, 14), fill=(170, 130, 80), width=4)
        d.polygon([(42 + o, 14), (34 + o, 16), (40 + o, 22)], fill=(200, 205, 215))
        d.line((10 + o, 46, 6 + o, 42), fill=(220, 220, 220), width=3)
    d.rectangle((0, 0, S - 1, S - 1), outline=(200, 204, 214))
    return im
ICONS['ammo'] = arrow_icon()
KINDS = [('reagent', 'R', 'Reagent bag'), ('soul', 'S', 'Soul bag'), ('ammo', 'A', 'Quiver or ammo pouch'),
         ('herb', 'H', 'Herb bag'), ('enchant', 'E', 'Enchanting bag'), ('mining', 'M', 'Mining bag')]
TAG = {'reagent': (255, 176, 0), 'soul': (170, 90, 230), 'ammo': (200, 140, 70), 'herb': (60, 200, 90), 'enchant': (77, 166, 255), 'mining': (160, 165, 175)}

def disc(d, x, y, r):
    d.ellipse((x - r, y - r, x + r, y + r), fill=GOLD)
    d.ellipse((x - r * 0.8, y - r * 0.8, x + r * 0.8, y + r * 0.8), fill=NAVY)

def glyph(d, kind, x, y, r):
    s = r * 0.62
    if kind == 'reagent':
        d.text((x, y), 'R', font=ImageFont.truetype(FB, int(r * 1.25)), fill=GOLD, anchor='mm')
    elif kind == 'soul':           # a shard: a tall diamond
        d.polygon([(x, y - s * 1.1), (x + s * 0.55, y), (x, y + s * 1.1), (x - s * 0.55, y)], fill=GOLD)
    elif kind == 'ammo':           # an arrow
        d.line((x - s, y + s, x + s * 0.7, y - s * 0.7), fill=GOLD, width=max(2, int(r * 0.22)))
        d.polygon([(x + s, y - s), (x + s * 0.25, y - s * 0.75), (x + s * 0.75, y - s * 0.25)], fill=GOLD)
    elif kind == 'herb':           # a leaf
        d.ellipse((x - s * 0.55, y - s, x + s * 0.55, y + s * 0.9), fill=GOLD)
        d.line((x, y - s * 0.6, x, y + s * 1.1), fill=NAVY, width=max(1, int(r * 0.12)))
    elif kind == 'enchant':        # a rune star
        pts = []
        for k in range(8):
            a = math.pi * k / 4; rr = s * (1.1 if k % 2 == 0 else 0.4)
            pts.append((x + math.sin(a) * rr, y - math.cos(a) * rr))
        d.polygon(pts, fill=GOLD)
    elif kind == 'mining':         # a pick
        d.arc((x - s * 1.1, y - s * 0.9, x + s * 1.1, y + s * 0.9), 200, 340, fill=GOLD, width=max(2, int(r * 0.22)))
        d.line((x, y - s * 0.75, x, y + s * 1.1), fill=GOLD, width=max(2, int(r * 0.2)))

def badge(opt, kind, letter, Z):
    # drawn at 8x and shrunk: a 16 px badge at the user's size
    K = 8; n = 16 * Z * K // Z if False else 16 * K
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c, r = n / 2, n / 2 - 1
    if opt == 'A':
        disc(d, c, c, r)
        d.text((c, c + r * 0.04), letter, font=ImageFont.truetype(FB, int(r * 1.25)), fill=GOLD, anchor='mm')
    elif opt == 'B':
        disc(d, c, c, r); glyph(d, kind, c, c, r)
    return im.resize((16, 16), Image.LANCZOS)

def slot(opt, kind, letter):
    im = ICONS[kind].convert('RGBA').copy()
    if opt in ('A', 'B'):
        im.alpha_composite(badge(opt, kind, letter, 1), (S - 19, 3))
    elif opt == 'C':               # a corner tag in the bag's color, top right
        d = ImageDraw.Draw(im)
        col = TAG[kind]
        d.polygon([(S - 18, 2), (S - 3, 2), (S - 3, 17)], fill=col)
        d.line((S - 18, 2, S - 3, 17), fill=(10, 12, 18), width=1)
    return im

OPTS = [('A', 'A  Letters in today\'s R style: R, S, A, H, E, M (my pick)'),
        ('B', 'B  Tiny pictures in the same disc: R, a shard, an arrow, a leaf, a rune, a pick'),
        ('C', 'C  A corner tag in the bag\'s color (meaning in the hover text and the Legend)')]
if __name__ == '__main__':
    F = lambda s: ImageFont.truetype(FB, s)
    rows = []
    for opt, lab in OPTS:
        row = Image.new('RGB', (len(KINDS) * (S + 70) + 20, S + 60), (13, 17, 28)); d = ImageDraw.Draw(row)
        for i, (k, letter, name) in enumerate(KINDS):
            x = 20 + i * (S + 70)
            row.paste(slot(opt, k, letter).convert('RGB'), (x + 20, 8))
            d.text((x + 20 + S // 2, S + 22), name, font=F(11), fill=(200, 205, 215), anchor='ma')
        rows.append((lab, row))
    W = rows[0][1].width
    out = Image.new('RGB', (W * 1 + 20 + W * 3 // 1 * 0, 10), (24, 26, 32))
    # real size block, then a 3x zoom of the first three slots per option
    real_h = sum(r.height + 34 for _, r in rows) + 40
    zoom = [r.crop((0, 0, 3 * (S + 70) + 20, S + 20)).resize(((3 * (S + 70) + 20) * 3, (S + 20) * 3), Image.LANCZOS) for _, r in rows]
    zh = sum(z.height + 34 for z in zoom)
    out = Image.new('RGB', (max(W, zoom[0].width) + 40, real_h + zh + 40), (24, 26, 32)); d = ImageDraw.Draw(out)
    d.text((20, 12), 'Your screen size', font=F(18), fill=(225, 228, 236))
    y = 40
    for lab, row in rows:
        d.text((20, y), lab, font=F(16), fill=GOLD if 'pick' in lab else (225, 228, 236)); out.paste(row, (20, y + 24)); y += row.height + 34
    d.text((20, y + 6), '3x', font=F(18), fill=(225, 228, 236)); y += 36
    for (lab, _), z in zip(rows, zoom):
        d.text((20, y), lab.split('  ')[0], font=F(16), fill=GOLD if 'pick' in lab else (225, 228, 236)); out.paste(z, (20, y + 24)); y += z.height + 34
    out.save(R + 'mock/out_bag_badges.png'); print(out.size)
