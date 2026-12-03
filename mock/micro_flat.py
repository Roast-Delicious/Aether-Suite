# Flat micro menu buttons (user Dec 3 10:21: "with the exception of my face,
# what about these?"), same look as the flat bag art: navy tile, blue edge,
# gold glyph. Portrait button and Blizzard's notification pips stay.
import math
from PIL import Image, ImageDraw, ImageFont
FD = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-'
def F(n, w='Regular'): return ImageFont.truetype(FD + w + '.ttf', n)

NAVY = (19, 40, 74); BLUE = (77, 166, 255); GOLD = (255, 176, 0)
WHITE = (240, 244, 250); SILVER = (200, 210, 225); DIM = (150, 165, 190); BG = (14, 18, 26)
RED = (225, 60, 50); GREEN = (34, 230, 80); WOOD = (165, 110, 65)
SS = 8

def rot(cx, cy, a, pts):
    c, s = math.cos(a), math.sin(a)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]

def glyph(d, kind, cx, cy, r, P):
    """P: palette dict: main, a1 (accent), a2, cut (navy cut-outs)."""
    M, A1, A2, K = P['main'], P['a1'], P['a2'], NAVY
    if kind == 'prof':      # crossed hammer and pick
        for sgn in (-1, 1):
            a = math.radians(45 * sgn)
            d.polygon(rot(cx, cy, a, [(-r * .09, -r * .55), (r * .09, -r * .55), (r * .09, r * .95), (-r * .09, r * .95)]), fill=A2)
        d.polygon(rot(cx, cy, math.radians(-45), [(-r * .38, -r * .95), (r * .38, -r * .95), (r * .38, -r * .5), (-r * .38, -r * .5)]), fill=A1)
        d.polygon(rot(cx, cy, math.radians(45), [(-r * .85, -r * .55), (-r * .35, -r * .9), (0, -r * .98), (r * .35, -r * .9),
                  (r * .85, -r * .55), (r * .3, -r * .7), (0, -r * .74), (-r * .3, -r * .7)]), fill=A1)
    elif kind == 'book':    # open spellbook, ribbon bookmark
        for sg in (-1, 1):
            d.polygon([(cx + sg * r * .06, cy - r * .55), (cx + sg * r * .98, cy - r * .8), (cx + sg * r * .98, cy + r * .55), (cx + sg * r * .06, cy + r * .8)], fill=M)
            for k in range(3):
                y0 = cy - r * .4 + k * r * .32
                d.line([cx + sg * r * .25, y0, cx + sg * r * .8, y0 - r * .1], fill=K, width=max(1, int(r * .08)))
        d.polygon([(cx - r * .12, cy + r * .7), (cx + r * .12, cy + r * .7), (cx + r * .12, cy + r * 1.05), (cx, cy + r * .9), (cx - r * .12, cy + r * 1.05)], fill=A1)
    elif kind == 'talents': # bullseye with an arrow
        for i, rr in enumerate((.9, .66, .42, .18)):
            d.ellipse([cx - r * rr, cy - r * rr, cx + r * rr, cy + r * rr], fill=(M if i % 2 == 0 else A2))
        # arrow stuck in the center: tip at the bullseye, fletching out at the top left
        d.line([cx - r * .95, cy - r * .95, cx, cy], fill=K, width=max(2, int(r * .2)))
        d.line([cx - r * .95, cy - r * .95, cx - r * .1, cy - r * .1], fill=A1, width=max(2, int(r * .09)))
        d.polygon([(cx, cy), (cx - r * .36, cy - r * .16), (cx - r * .16, cy - r * .36)], fill=A1)
        for o in (0, .18):
            d.polygon([(cx - r * (.95 - o), cy - r * (.95 - o)), (cx - r * (.95 - o) - r * .26, cy - r * (.95 - o) + r * .02),
                       (cx - r * (.8 - o), cy - r * (.8 - o))], fill=A1)
            d.polygon([(cx - r * (.95 - o), cy - r * (.95 - o)), (cx - r * (.95 - o) + r * .02, cy - r * (.95 - o) - r * .26),
                       (cx - r * (.8 - o), cy - r * (.8 - o))], fill=A1)
    elif kind == 'achieve': # shield with a star
        d.polygon([(cx - r * .8, cy - r * .85), (cx + r * .8, cy - r * .85), (cx + r * .8, cy), (cx, cy + r * .95), (cx - r * .8, cy)], fill=M)
        pts = []
        for i in range(10):
            a = math.pi / 5 * i - math.pi / 2; rr = r * (.45 if i % 2 == 0 else .19)
            pts.append((cx + math.cos(a) * rr, cy - r * .05 + math.sin(a) * rr))
        d.polygon(pts, fill=A1)
    elif kind == 'quest':   # exclamation mark
        d.polygon([(cx - r * .3, cy - r * .95), (cx + r * .3, cy - r * .95), (cx + r * .14, cy + r * .4), (cx - r * .14, cy + r * .4)], fill=M)
        d.ellipse([cx - r * .22, cy + r * .58, cx + r * .22, cy + r * 1.0], fill=M)
    elif kind == 'guild':   # banner with a notched tail
        d.polygon([(cx - r * .6, cy - r * .95), (cx + r * .6, cy - r * .95), (cx + r * .6, cy + r * .95), (cx, cy + r * .5), (cx - r * .6, cy + r * .95)], fill=M)
        d.polygon([(cx, cy - r * .55), (cx + r * .3, cy - r * .2), (cx, cy + r * .15), (cx - r * .3, cy - r * .2)], fill=A1)
    elif kind == 'lfg':     # eye
        d.ellipse([cx - r * .95, cy - r * .55, cx + r * .95, cy + r * .55], fill=M)
        d.ellipse([cx - r * .42, cy - r * .42, cx + r * .42, cy + r * .42], fill=A1)
        d.ellipse([cx - r * .1, cy - r * .32, cx + r * .1, cy + r * .32], fill=K)
    elif kind == 'collect': # horseshoe
        w = r * .34
        d.arc([cx - r * .85, cy - r * .9, cx + r * .85, cy + r * .7], 150, 390, fill=M, width=int(w))
        for s in (-1, 1):
            d.rectangle([cx + s * r * .68 - w * .5, cy + r * .2, cx + s * r * .68 + w * .5, cy + r * .85], fill=M)
        for a in (195, 240, 300, 345):
            x = cx + math.cos(math.radians(a)) * r * .68; y = cy - r * .1 + math.sin(math.radians(a)) * r * .68
            d.ellipse([x - r * .06, y - r * .06, x + r * .06, y + r * .06], fill=K)
    elif kind == 'menu':    # gear
        for i in range(8):
            a = math.pi / 4 * i
            d.polygon(rot(cx, cy, a, [(-r * .17, -r * .95), (r * .17, -r * .95), (r * .2, -r * .6), (-r * .2, -r * .6)]), fill=M)
        d.ellipse([cx - r * .7, cy - r * .7, cx + r * .7, cy + r * .7], fill=M)
        d.ellipse([cx - r * .3, cy - r * .3, cx + r * .3, cy + r * .3], fill=A1 if A1 != M else K)
    elif kind == 'help':    # question mark
        d.text((cx, cy + r * .05), '?', font=F(int(r * 2.3), 'Black'), fill=M, anchor='mm')

PALETTES = {
    'A': {k: dict(main=GOLD, a1=GOLD, a2=NAVY) for k in ['prof', 'book', 'talents', 'achieve', 'quest', 'guild', 'lfg', 'collect', 'menu', 'help']},
    'B': {'prof': dict(main=GOLD, a1=SILVER, a2=WOOD), 'book': dict(main=GOLD, a1=SILVER, a2=BLUE),
          'talents': dict(main=GOLD, a1=SILVER, a2=RED), 'achieve': dict(main=GOLD, a1=SILVER, a2=NAVY),
          'quest': dict(main=GOLD, a1=GOLD, a2=NAVY), 'guild': dict(main=GOLD, a1=BLUE, a2=NAVY),
          'lfg': dict(main=GOLD, a1=GREEN, a2=NAVY), 'collect': dict(main=SILVER, a1=GOLD, a2=NAVY),
          'menu': dict(main=GOLD, a1=BLUE, a2=NAVY), 'help': dict(main=GOLD, a1=GOLD, a2=NAVY)},
    'C': {k: dict(main=WHITE, a1=GOLD, a2=NAVY) for k in ['prof', 'book', 'talents', 'achieve', 'quest', 'guild', 'lfg', 'collect', 'menu', 'help']},
}
# A: in A the prof/book accents need to read: gold heads on navy-cut handles
PALETTES['A']['prof'] = dict(main=GOLD, a1=GOLD, a2=GOLD)
PALETTES['A']['book'] = dict(main=GOLD, a1=GOLD, a2=NAVY)
PALETTES['A']['achieve'] = dict(main=GOLD, a1=NAVY, a2=NAVY)
PALETTES['A']['talents'] = dict(main=GOLD, a1=GOLD, a2=NAVY)
PALETTES['C']['talents'] = dict(main=WHITE, a1=GOLD, a2=NAVY)
PALETTES['C']['prof'] = dict(main=WHITE, a1=WHITE, a2=GOLD)

def button(kind, w, h, style):
    W, H = w * SS, h * SS
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W - 1, H - 1], 3 * SS, fill=NAVY + (255,), outline=BLUE + (255,), width=SS)
    glyph(d, kind, W / 2, H / 2, min(W, H) * .36, PALETTES[style][kind])
    return im.resize((w, h), Image.LANCZOS)

ORDER = ['prof', 'book', 'talents', 'achieve', 'quest', 'guild', 'lfg', 'collect', 'menu', 'help']
NAMES = ['Professions', 'Spellbook', 'Talents', 'Achievements', 'Quest Log', 'Guild', 'Group Finder', 'Collections', 'Game Menu', 'Help']
XS = [56, 92, 129, 165, 202, 239, 275, 312, 349, 385]

def portrait(src, w, h):
    # the user's own portrait, inside the same navy tile + blue edge
    W, H = w * SS, h * SS
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W - 1, H - 1], 3 * SS, fill=NAVY + (255,))
    face = src.crop((25, 23, 49, 58)).resize((W - 4 * SS, H - 4 * SS), Image.LANCZOS)
    m = Image.new('L', face.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, face.size[0] - 1, face.size[1] - 1], 2 * SS, fill=255)
    im.paste(face, (2 * SS, 2 * SS), m)
    d.rounded_rectangle([0, 0, W - 1, H - 1], 3 * SS, outline=BLUE + (255,), width=SS)
    return im.resize((w, h), Image.LANCZOS)

if __name__ == '__main__':
    src = Image.open('/mnt/user-data/uploads/76f61afa-image.png').convert('RGBA')
    pips = [src.crop((176, 10, 190, 26)), src.crop((358, 10, 372, 26))]
    def bar(style):
        b = src.copy()
        for x, k in zip(XS, ORDER): b.alpha_composite(button(k, 33, 44, style), (x, 18))
        b.alpha_composite(pips[0], (176, 10)); b.alpha_composite(pips[1], (358, 10))
        return b
    names = {'A': 'A  All gold (recommended): matches the bag art',
             'B': 'B  Gold with accents: silver tools, red target, green eye, blue banner gem',
             'C': 'C  White glyphs, gold details'}
    Z = 3; w, h = src.size
    W = 20 + w * Z + 20
    rows = [('Now', src)] + [(names[s], bar(s)) for s in 'ABC']
    out = Image.new('RGBA', (W, 60 + len(rows) * (h + 20 + h * Z + 60) + 160), BG + (255,)); d = ImageDraw.Draw(out)
    d.text((20, 12), 'Flat micro menu: actual size, then 3x (portrait and notification pips kept)', font=F(22, 'SemiBold'), fill=GOLD)
    y = 56
    for name, b in rows:
        d.text((20, y), name, font=F(19, 'SemiBold'), fill=WHITE)
        out.alpha_composite(b, (20, y + 32))
        out.alpha_composite(b.resize((w * Z, h * Z), Image.LANCZOS), (20, y + 32 + h + 12))
        y += 32 + h + 12 + h * Z + 30
    for i, n in enumerate(NAMES):
        d.text((20 + (XS[i] + 16) * Z, y), n, font=F(13), fill=DIM, anchor='ma')
    out = out.crop((0, 0, W, y + 40))
    out.convert('RGB').save('out_micro_flat.png'); print(out.size)
