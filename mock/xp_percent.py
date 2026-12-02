# XP bar: replace the top chevron with a small gold percentage (user Dec 1 15:45).
# Drawn on the user's screenshot (refs/xp_percent_src.png), 1x and 3x.
import numpy as np, cv2, sys
from PIL import Image, ImageDraw, ImageFont
SRC = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/Aether-Suite/refs/xp_percent_src.png'
OUT = '/home/claude/Aether-Suite/mock/'
FONT = '/home/claude/Aether-Suite/AetherHub/Media/Fonts/FiraSans-Bold.ttf'
GOLD = (255, 176, 0); NAVY = (14, 26, 46); DARK = (6, 8, 12)
src = Image.open(SRC).convert('RGB')
a = np.array(src)
# cover the top chevron with the background just left of it (no bar colors bleed in)
a[290:305, 890:913] = a[290:305, 860:883]
clean = Image.fromarray(a).convert('RGBA')
MX, TOP = 901.5, 305          # mark x, bar's top edge
SS = 8
def text_layer(txt, size, cx, bottom, pill=False, tick=False):
    W, H = src.size
    lay = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = ImageFont.truetype(FONT, size * SS)
    l, t, r, b = d.textbbox((0, 0), txt, font=f)
    tw, th = r - l, b - t
    x = cx * SS - tw / 2 - l; y = bottom * SS - th - t
    if pill:
        px, py = 4 * SS, 2 * SS
        box = [cx * SS - tw / 2 - px, bottom * SS - th - py, cx * SS + tw / 2 + px, bottom * SS + py]
        d.rounded_rectangle(box, (box[3] - box[1]) / 2, fill=GOLD + (255,))
        e = SS
        d.rounded_rectangle([box[0] + e, box[1] + e, box[2] - e, box[3] - e], (box[3] - box[1]) / 2 - e, fill=NAVY + (255,))
        d.text((x, y), txt, font=f, fill=GOLD + (255,))
    else:
        d.text((x, y), txt, font=f, fill=GOLD + (255,), stroke_width=int(1.2 * SS), stroke_fill=DARK + (255,))
    if tick:
        d.rectangle([cx * SS - SS * 0.5 - SS, (bottom + 1) * SS - SS, cx * SS + SS * 0.5 + SS, TOP * SS + SS], fill=DARK + (255,))
        d.rectangle([cx * SS - SS * 0.5, (bottom + 1) * SS, cx * SS + SS * 0.5, TOP * SS], fill=GOLD + (255,))
    return lay.resize(src.size, Image.LANCZOS)
opts = [
    ('A', 'Plain gold "34%"', dict(txt='34%', size=10, bottom=302)),
    ('B', 'Navy pill, gold edge', dict(txt='34%', size=9, bottom=300, pill=True)),
    ('C', 'Gold "34%" + a short gold tick down to the mark', dict(txt='34%', size=10, bottom=297, tick=True)),
    ('D', 'One decimal "34.1%"', dict(txt='34.1%', size=10, bottom=302)),
]
crop = (560, 262, 1010, 342)
tiles = []
for k, lab, kw in opts:
    im = Image.alpha_composite(clean, text_layer(cx=MX, **kw)).convert('RGB')
    im.save(OUT + 'out_xp_pct_%s_full.png' % k)
    c = im.crop(crop)
    z = c.resize((c.width * 3, c.height * 3), Image.LANCZOS)
    tile = Image.new('RGB', (z.width, c.height + z.height + 40), (20, 22, 28))
    tile.paste(c, (0, 30)); tile.paste(z, (0, c.height + 40))
    ImageDraw.Draw(tile).text((8, 6), '%s  %s   (actual size, then 3x)' % (k, lab), font=ImageFont.truetype(FONT, 18), fill=(230, 230, 235))
    tiles.append(tile)
sheet = Image.new('RGB', (tiles[0].width, sum(t.height for t in tiles) + 10 * len(tiles)), (10, 10, 12))
y = 0
for t in tiles: sheet.paste(t, (0, y)); y += t.height + 10
sheet.save(OUT + 'out_xp_percent.png'); print(sheet.size)
