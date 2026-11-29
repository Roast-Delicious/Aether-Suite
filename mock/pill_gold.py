# Minimap zone pill: "Western Strand" in flat Aether gold vs a darker gold
# that matches the ring's metal (user, Nov 29 15:34: "side by side").
# Drawn on the user's own screenshot; only the gold text pixels change.
import colorsys, sys
from PIL import Image, ImageDraw, ImageFont
SRC = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads/01121919-image.png'
FONT = '/home/claude/brand/AetherHub/Media/Fonts/FiraSans-%s.ttf'
base = Image.open(SRC).convert('RGB')
TEXT = (125, 405, 226, 431)            # "Western Strand" inside the pill

def recolor(im, k):
    im = im.copy(); px = im.load()
    for x in range(TEXT[0], TEXT[2]):
        for y in range(TEXT[1], TEXT[3]):
            r, g, b = px[x, y]
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if 0.08 < h < 0.17 and s > 0.35 and v > 0.25:
                px[x, y] = (round(r * k), round(g * k), round(b * k))
    return im

opts = [('A  now: flat Aether gold', 1.0), ('B  between', 0.93), ('C  ring gold (85%)', 0.855)]
tiles = [(name, recolor(base, k)) for name, k in opts]
W, H = base.size
f = ImageFont.truetype(FONT % 'SemiBold', 15)
sheet = Image.new('RGB', (W * 3 + 40, H + 36), (24, 24, 28))
for i, (name, t) in enumerate(tiles):
    sheet.paste(t, (10 + i * (W + 10), 30))
    ImageDraw.Draw(sheet).text((10 + i * (W + 10), 6), name, font=f, fill=(230, 230, 230))
sheet.save('/home/claude/mock/out_pill_gold.png')
# 3x zoom on the pill and the ring just above it
crop = (70, 300, 300, 439)
cw, ch = (crop[2] - crop[0]) * 3, (crop[3] - crop[1]) * 3
z = Image.new('RGB', (cw, (ch + 30) * 3 + 10), (24, 24, 28))
for i, (name, t) in enumerate(tiles):
    z.paste(t.crop(crop).resize((cw, ch), Image.LANCZOS), (0, 28 + i * (ch + 30)))
    ImageDraw.Draw(z).text((6, 6 + i * (ch + 30)), name + '  (3x)', font=f, fill=(230, 230, 230))
z.save('/home/claude/mock/out_pill_gold_zoom.png')
print('ok')
