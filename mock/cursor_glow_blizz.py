# Cursor option D (soft glow) around the game's own gauntlet pointer, on the
# user's photo (Dec 1 03:38). The glow sits under the pointer.
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC = sys.argv[1]
GOLD, BLUE = (255, 176, 0), (77, 166, 255)
photo = Image.open(SRC).convert('RGBA')
box = (250, 760, 1010, 1520)                         # around the gauntlet
base = photo.crop(box)
HOT = (575 - box[0], 1078 - box[1])                  # fingertip = where it clicks
HAND = (650 - box[0], 1140 - box[1])                 # middle of the hand
# the gauntlet itself, cut out (bright, low-saturation pixels near it) to put back on top
cut = photo.crop(box); px = cut.load(); m = Image.new('L', cut.size, 0); mp = m.load()
for y in range(260, 460):
    for x in range(300, 500):
        r, g, b, a = px[x, y]
        if min(r, g, b) > 150 and max(r, g, b) - min(r, g, b) < 70: mp[x, y] = 255
m = m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
hand = cut.copy(); hand.putalpha(m)
def glow(im, c, r, col, a):
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=col + (a,))
    return Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(r / 2.2)))
def opt(center, big, gold_core=True):
    im = base.copy()
    im = glow(im, center, big, (120, 190, 255), 200)   # a lighter blue: the ground here is blue already
    if gold_core: im = glow(im, center, big * 0.38, GOLD, 220)
    return Image.alpha_composite(im, hand)
OPTS = [('Today', base),
        ('D1  At the fingertip', opt(HOT, 150)),
        ('D2  Under the hand', opt(HAND, 170)),
        ('D3  Blue only', opt(HAND, 170, False))]
f = ImageFont.truetype('../AetherHub/Media/Fonts/FiraSans-SemiBold.ttf', 34)
W, H = base.size; S = 0.6
w, h = int(W * S), int(H * S)
sheet = Image.new('RGB', (w * 2, (h + 56) * 2), (14, 16, 22)); d = ImageDraw.Draw(sheet)
for i, (n, im) in enumerate(OPTS):
    x, y = (i % 2) * w, (i // 2) * (h + 56)
    sheet.paste(im.resize((w, h), Image.LANCZOS).convert('RGB'), (x, y + 56)); d.text((x + 14, y + 10), n, font=f, fill=GOLD)
sheet.save('out_cursor_D_blizz.png')
print('ok')
