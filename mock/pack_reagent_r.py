# Pack: gold "R" on reagent-bag items (user, Nov 30 07:51). Built on the
# user's 07:51 screenshot (1.59 px per UI unit). Which items are marked is
# only for the mockup.
from PIL import Image, ImageDraw, ImageFont
SRC = '/mnt/user-data/uploads/b97ccda1-image.png'
FONT = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-Bold.ttf'
GOLD, NAVY, INK = (255, 176, 0), (10, 16, 30), (0, 0, 0)
XS = [25 + round(i * 58.4) for i in range(10)]   # icon left edges
ROWS = [589, 648]                                 # icon top edges
SIZE = 55
MARK = [(0, 7), (0, 8), (1, 1), (1, 4), (1, 5)]   # (row, col)

def text_c(d, cx, cy, s, f, fill, stroke=0, sfill=None):
    d.text((cx, cy), s, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=sfill)

def opt_a(d, x, y):   # bare gold R, dark outline
    f = ImageFont.truetype(FONT, 17)
    text_c(d, x + SIZE - 9, y + 11, "R", f, GOLD, 2, INK)
def opt_b(d, x, y):   # R in a small navy disc, gold ring
    r = 9; cx, cy = x + SIZE - 11, y + 11
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=NAVY, outline=GOLD, width=1)
    text_c(d, cx, cy + 1, "R", ImageFont.truetype(FONT, 13), GOLD)
def opt_c(d, x, y):   # R on a navy corner chip, flush with the icon border
    w = 17; x1, y1 = x + SIZE - 2, y + 2
    d.rectangle((x1 - w, y1, x1, y1 + w), fill=NAVY, outline=GOLD, width=1)
    text_c(d, x1 - w / 2, y1 + w / 2 + 1, "R", ImageFont.truetype(FONT, 13), GOLD)
def opt_d(d, x, y):   # smaller, subtler R with a soft shadow
    f = ImageFont.truetype(FONT, 13)
    text_c(d, x + SIZE - 8, y + 10, "R", f, GOLD, 1, INK)

OPTS = [("A  Gold R, dark outline", opt_a), ("B  Gold R in a small dark disc", opt_b),
        ("C  Gold R on a dark corner chip", opt_c), ("D  Smaller gold R", opt_d)]

base = Image.open(SRC).convert('RGB')
def marked(fn):
    im = base.copy(); d = ImageDraw.Draw(im)
    for r, c in MARK: fn(d, XS[c], ROWS[r])
    return im

lab = ImageFont.truetype(FONT, 20); small = ImageFont.truetype(FONT, 15)
crop = (14, 560, 622, 708)      # the Trade goods section
cw, ch = crop[2] - crop[0], crop[3] - crop[1]
zx = (XS[6] - 4, ROWS[0] - 4, XS[9] + SIZE + 4, ROWS[0] + SIZE + 4)   # 4 icons, zoomed
Z = 3
zw, zh = (zx[2] - zx[0]) * Z, (zx[3] - zx[1]) * Z
sheet = Image.new('RGB', (cw + zw + 60, len(OPTS) * (max(ch, zh) + 50) + 60), (24, 26, 32))
sd = ImageDraw.Draw(sheet)
sd.text((20, 14), "Reagent-bag mark: actual size (left), 3x zoom (right)", font=lab, fill=(230, 232, 238))
y = 54
for name, fn in OPTS:
    im = marked(fn)
    sd.text((20, y), name, font=lab, fill=GOLD if name.startswith("A") else (230, 232, 238))
    sheet.paste(im.crop(crop), (20, y + 32))
    sheet.paste(im.crop(zx).resize((zw, zh), Image.NEAREST), (cw + 40, y + 32))
    y += max(ch, zh) + 50
sheet.save('/home/claude/aether-suite/mock/out_pack_reagent_r_options.png')
for name, fn in OPTS:
    marked(fn).save('/home/claude/aether-suite/mock/out_pack_reagent_r_%s.png' % name[0])
