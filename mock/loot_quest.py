# Loot window: make quest items stand out (user, Nov 29 08:42, screenshot of
# Goretusk Liver + Chunk of Boar Meat). Options drawn on the user's own
# screenshot at actual size, plus a 2x zoom of each.
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads/e7af665a-image.png'
OUT = '/home/claude/mock/'
FONT = '/home/claude/brand/AetherHub/Media/Fonts/FiraSans-%s.ttf'
GOLD = (255, 176, 0)
BLUE = (138, 207, 240)          # AetherMarks quest blue (0.54, 0.81, 0.94)
NAVY = (14, 28, 64)

base = Image.open(SRC).convert('RGB')
ROW = (167, 300, 469, 368)       # row 1 (Goretusk Liver) outer edge
ICON = (174, 305, 231, 362)
QBOX = (403, 302, 467, 317)      # "Common" label and its dark box


def label(d, text, color):
    d.rectangle(QBOX, fill=(11, 12, 15))
    f = ImageFont.truetype(FONT % 'Regular', 12)
    w = d.textlength(text, font=f)
    d.text((QBOX[2] - 5 - w, QBOX[1] + 0), text, font=f, fill=color)


def edge(im, color, glow=True):
    if glow:
        g = Image.new('RGBA', im.size, (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        gd.rounded_rectangle(ROW, radius=5, outline=color + (150,), width=4)
        g = g.filter(ImageFilter.GaussianBlur(3))
        im.paste(g, (0, 0), g)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(ROW, radius=5, outline=color, width=2)


def badge(im):
    d = ImageDraw.Draw(im)
    cx, cy, r = ICON[2] - 2, ICON[1] + 3, 9
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=NAVY, outline=BLUE, width=2)
    f = ImageFont.truetype(FONT % 'Bold', 13)
    w = d.textlength('!', font=f)
    d.text((cx - w / 2, cy - 8), '!', font=f, fill=(255, 255, 255))


def opt(n):
    im = base.copy()
    d = ImageDraw.Draw(im)
    if n == 'A':   # gold edge + "Quest Item" in gold
        edge(im, GOLD); label(ImageDraw.Draw(im), 'Quest Item', GOLD)
    elif n == 'B':  # quest blue edge + glow + "Quest Item" in blue
        edge(im, BLUE); label(ImageDraw.Draw(im), 'Quest Item', BLUE)
    elif n == 'C':  # "!" badge on the icon + blue label, edge unchanged
        badge(im); label(d, 'Quest Item', BLUE)
    elif n == 'D':  # B + C
        edge(im, BLUE); badge(im); label(ImageDraw.Draw(im), 'Quest Item', BLUE)
    return im.crop((150, 230, 490, 470))


names = {'A': 'A  gold edge', 'B': 'B  quest-blue edge (pick)', 'C': 'C  "!" badge', 'D': 'D  blue edge + "!"'}
tiles = [(k, opt(k)) for k in 'ABCD']
W, H = tiles[0][1].size
f = ImageFont.truetype(FONT % 'SemiBold', 15)
sheet = Image.new('RGB', (W * 2 + 30, (H + 30) * 2 + 10), (24, 24, 28))
for i, (k, t) in enumerate(tiles):
    x, y = (i % 2) * (W + 10) + 10, (i // 2) * (H + 30) + 28
    sheet.paste(t, (x, y))
    ImageDraw.Draw(sheet).text((x, y - 22), names[k], font=f, fill=(230, 230, 230))
sheet.save(OUT + 'out_loot_quest.png')
z = Image.new('RGB', (W * 4 + 30, H * 2 + 40), (24, 24, 28))
for i, (k, t) in enumerate([tiles[1], tiles[3]]):
    z.paste(t.resize((W * 2, H * 2), Image.LANCZOS), (10 + i * (W * 2 + 10), 34))
    ImageDraw.Draw(z).text((10 + i * (W * 2 + 10), 8), names[k[0]] + '  (2x)', font=f, fill=(230, 230, 230))
z.save(OUT + 'out_loot_quest_zoom.png')
print('ok')
