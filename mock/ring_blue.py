# Minimap ring in blue instead of gold (user, Nov 29 15:36: "another mockup,
# please? Make the ring blue"). Drawn on the user's screenshot: the ring's
# own shading is kept, only its color changes.
import colorsys, sys, math
from PIL import Image, ImageDraw, ImageFont
SRC = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads/01121919-image.png'
FONT = '/home/claude/brand/AetherHub/Media/Fonts/FiraSans-%s.ttf'
base = Image.open(SRC).convert('RGB')
W, H = base.size
CX, CY = 186, 185                        # ring center (fitted)
CHEV = [(166, 0, 202, 32), (168, 350, 200, 372), (0, 168, 32, 210), (334, 168, 367, 210)]
SKIP = [(100, 395, 290, 439)]   # the pills
DISCS = [(290, 80, 21), (209, 321, 10)]   # the sun icon, the tracking star (keep their own gold)

def inside(x, y, boxes): return any(b[0] <= x < b[2] and b[1] <= y < b[3] for b in boxes)

def recolor(lo, hi, chevrons):
    """lo/hi: the color for the ring's darkest and brightest gold."""
    im = base.copy(); px = im.load()
    for y in range(H):
        for x in range(W):
            if inside(x, y, SKIP): continue
            if any(math.hypot(x - a, y - b) <= r for a, b, r in DISCS): continue
            d = math.hypot(x - CX, y - CY)
            inbox = inside(x, y, CHEV)
            ch = inbox and d > 157
            if not ch and not (145 <= d <= (157 if inbox else 163)): continue
            if ch and not chevrons: continue
            r, g, b = px[x, y]
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if not (0.07 < h < 0.16 and s > (0.25 if ch or d > 148 else 0.6) and v > 0.15): continue
            t = min(1, v / 0.98)                     # shading: 0 dark .. 1 highlight
            t = t ** 1.15
            c = [lo[i] + (hi[i] - lo[i]) * t for i in range(3)]
            # the gold's own whitish shine stays whitish
            w = max(0, (1 - s) - 0.25) * 1.6
            c = [c[i] + (255 - c[i]) * min(1, w) for i in range(3)]
            px[x, y] = tuple(round(min(255, max(0, v_))) for v_ in c)
    return im

BLUE = ((14, 40, 96), (110, 190, 255))       # Aether blue metal
NAVY = ((8, 16, 40), (60, 130, 230))         # deep navy, blue shine
opts = [('A  now: gold', base),
        ('B  blue ring, gold chevrons', recolor(*BLUE, False)),
        ('C  blue ring and chevrons', recolor(*BLUE, True)),
        ('D  navy ring, gold chevrons', recolor(*NAVY, False))]
f = ImageFont.truetype(FONT % 'SemiBold', 15)
sheet = Image.new('RGB', (W * 2 + 30, (H + 34) * 2 + 10), (24, 24, 28))
for i, (name, t) in enumerate(opts):
    x, y = 10 + (i % 2) * (W + 10), 30 + (i // 2) * (H + 34)
    sheet.paste(t, (x, y))
    ImageDraw.Draw(sheet).text((x, y - 24), name, font=f, fill=(230, 230, 230))
sheet.save('/home/claude/mock/out_ring_blue.png')
crop = (186, 30, 367, 380)
cw, ch = (crop[2] - crop[0]) * 2, (crop[3] - crop[1]) * 2
z = Image.new('RGB', (cw * 2 + 30, (ch + 30) * 2 + 10), (24, 24, 28))
for i, (name, t) in enumerate(opts):
    x, y = 10 + (i % 2) * (cw + 10), 28 + (i // 2) * (ch + 30)
    z.paste(t.crop(crop).resize((cw, ch), Image.LANCZOS), (x, y))
    ImageDraw.Draw(z).text((x, y - 22), name + '  (2x)', font=f, fill=(230, 230, 230))
z.save('/home/claude/mock/out_ring_blue_zoom.png')
print('ok')
