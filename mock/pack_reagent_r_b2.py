# Pack reagent-bag R, option B revised (user 07:55): R centered, navy-blue
# disc, gold ring. Two navy shades to compare. Built on the 07:51 screenshot.
from PIL import Image, ImageDraw, ImageFont
exec(open('pack_reagent_r.py').read().split("def text_c")[0])
def centered_r(d, cx, cy, size):
    f = ImageFont.truetype(FONT, size)
    l, t, r, b = d.textbbox((0, 0), "R", font=f)       # the glyph's own box
    d.text((cx - (l + r) / 2, cy - (t + b) / 2), "R", font=f, fill=GOLD)
def disc(fill):
    def fn(d, x, y):
        rad = 9.5; cx, cy = x + SIZE - 12, y + 12
        d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=fill, outline=GOLD, width=1)
        centered_r(d, cx, cy, 13)
    return fn
OPTS = [("B1  Navy blue (deep)", disc((18, 36, 82))), ("B2  Navy blue (brighter)", disc((28, 58, 128)))]
base = Image.open(SRC).convert('RGB')
lab = ImageFont.truetype(FONT, 20)
crop = (14, 560, 622, 708); cw, ch = crop[2] - crop[0], crop[3] - crop[1]
zx = (XS[6] - 4, ROWS[0] - 4, XS[9] + SIZE + 4, ROWS[0] + SIZE + 4); Z = 3
zw, zh = (zx[2] - zx[0]) * Z, (zx[3] - zx[1]) * Z
sheet = Image.new('RGB', (cw + zw + 60, len(OPTS) * (max(ch, zh) + 50) + 60), (24, 26, 32))
sd = ImageDraw.Draw(sheet)
sd.text((20, 14), "Option B, revised: actual size (left), 3x zoom (right)", font=lab, fill=(230, 232, 238))
y = 54
for name, fn in OPTS:
    im = base.copy(); d = ImageDraw.Draw(im)
    for r, c in MARK: fn(d, XS[c], ROWS[r])
    sd.text((20, y), name, font=lab, fill=(230, 232, 238))
    sheet.paste(im.crop(crop), (20, y + 32))
    sheet.paste(im.crop(zx).resize((zw, zh), Image.NEAREST), (cw + 40, y + 32))
    y += max(ch, zh) + 50
    im.save('out_pack_reagent_r_%s.png' % name.split()[0])
sheet.save('out_pack_reagent_r_b2.png')
