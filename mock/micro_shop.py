# Shop glyph for the "W" button (Forever's HelpMicroButton opens the Shop; user Dec 3 11:56).
import math
from PIL import Image, ImageDraw
import micro_flat as MF
G, K = MF.GOLD, MF.NAVY

def shop(d, kind, cx, cy, r):
    if kind == 'cart':
        d.line([cx - r * .98, cy - r * .75, cx - r * .7, cy - r * .75], fill=G, width=int(r * .16))
        d.polygon([(cx - r * .72, cy - r * .55), (cx + r * .95, cy - r * .55), (cx + r * .7, cy + r * .35), (cx - r * .5, cy + r * .35)], fill=G)
        for k in range(3):
            x = cx - r * .3 + k * r * .38
            d.line([x, cy - r * .45, x - r * .05, cy + r * .25], fill=K, width=int(r * .09))
        for x in (cx - r * .35, cx + r * .5):
            d.ellipse([x - r * .17, cy + r * .55, x + r * .17, cy + r * .89], fill=G)
    elif kind == 'coins':
        for i, (dx, dy) in enumerate(((-.35, .45), (.35, .45), (0, -.05))):
            for j in range(3 - (i == 2)):
                y = cy + dy * r - j * r * .2
                d.ellipse([cx + dx * r - r * .45, y - r * .18, cx + dx * r + r * .45, y + r * .18], fill=G, outline=K, width=int(r * .07))
    elif kind == 'tag':
        pts = [(cx - r * .9, cy - r * .2), (cx - r * .2, cy - r * .9), (cx + r * .85, cy - r * .9), (cx + r * .85, cy + r * .15), (cx + r * .15, cy + r * .85)]
        d.polygon(pts, fill=G)
        d.ellipse([cx + r * .35, cy - r * .62, cx + r * .62, cy - r * .35], fill=K)
        d.text((cx, cy + r * .02), '$', font=MF.F(int(r * 1.0), 'Black'), fill=K, anchor='mm')
    elif kind == 'gift':
        d.rectangle([cx - r * .85, cy - r * .2, cx + r * .85, cy + r * .9], fill=G)
        d.rectangle([cx - r * .95, cy - r * .5, cx + r * .95, cy - r * .12], fill=G)
        d.rectangle([cx - r * .12, cy - r * .5, cx + r * .12, cy + r * .9], fill=K)
        d.line([cx - r * .95, cy - r * .12 + r * .04, cx + r * .95, cy - r * .12 + r * .04], fill=K, width=int(r * .08))
        d.ellipse([cx - r * .6, cy - r * .95, cx - r * .05, cy - r * .5], outline=G, width=int(r * .14))
        d.ellipse([cx + r * .05, cy - r * .95, cx + r * .6, cy - r * .5], outline=G, width=int(r * .14))

def button(kind, w=33, h=44):
    SS = MF.SS; W, H = w * SS, h * SS
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W - 1, H - 1], 3 * SS, fill=K + (255,), outline=MF.BLUE + (255,), width=SS)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shop(ImageDraw.Draw(lay), kind, W / 2, H / 2, min(W, H) * .36)
    bb = lay.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox()
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); o.paste(lay, (round(W / 2 - (bb[0] + bb[2]) / 2), round(H / 2 - (bb[1] + bb[3]) / 2)))
    im.alpha_composite(o)
    return im.resize((w, h), Image.LANCZOS)

if __name__ == '__main__':
    src = Image.open('/mnt/user-data/uploads/76f61afa-image.png').convert('RGBA')
    MX = [round(20 + i * 36.5) for i in range(11)]
    order = ['prof', 'book', 'talents', 'achieve', 'quest', 'guild', 'lfg', 'collect', 'SHOP', 'menu']
    opts = [('cart', 'A  Shopping cart (recommended)'), ('coins', 'B  Coin stacks'), ('tag', 'C  Price tag'), ('gift', 'D  Gift box')]
    Z = 3; w, h = src.size
    out = Image.new('RGBA', (20 + w * Z + 20, 60 + len(opts) * (34 + h * Z + 30)), MF.BG + (255,)); d = ImageDraw.Draw(out)
    d.text((20, 12), 'Shop glyph for the "W" button (game menu keeps the gear), 3x', font=MF.F(22, 'SemiBold'), fill=G)
    y = 56
    for kind, name in opts:
        b = src.copy()
        b.alpha_composite(MF.portrait(src, 33, 44), (MX[0], 18))
        for x, k in zip(MX[1:], order):
            b.alpha_composite(button(kind) if k == 'SHOP' else MF.button(k, 33, 44, 'A'), (x, 18))
        b.alpha_composite(src.crop((176, 10, 190, 26)), (MX[4] + 9, 10)); b.alpha_composite(src.crop((358, 10, 372, 26)), (MX[9] + 9, 10))
        d.text((20, y), name, font=MF.F(19, 'SemiBold'), fill=MF.WHITE)
        out.alpha_composite(b.resize((w * Z, h * Z), Image.LANCZOS), (20, y + 32))
        y += 32 + h * Z + 30
    out.crop((0, 0, out.width, y)).convert('RGB').save('out_micro_shop.png'); print('ok')
