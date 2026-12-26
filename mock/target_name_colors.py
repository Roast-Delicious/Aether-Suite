# The name on Aether's target frame: now (red = hostile), the over-the-head
# colors, or red with a small gem in that color (user, Dec 26 03:41: "can you
# show a mockup of current vs proposed?").
# python3 target_name_colors.py <Dec 25 19:24 screenshot> <out dir>
import sys, os, re, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.realpath(__file__)) + '/../'; F = lambda s, w='Regular': ImageFont.truetype(H + 'AetherHub/Media/Fonts/FiraSans-%s.ttf' % w, s)
C = {k: tuple(round(float(x) * 255) for x in v.split(',')) for k, v in re.findall(r'^    (quest|named|rare) += \{ ([\d., ]+) \}', open(H + 'AetherMarks/AetherMarks.lua').read(), re.M)}
RED = (255, 107, 107); S = Image.open(sys.argv[1]).convert('RGB'); X0, Y0 = 1310, 1145; base = S.crop((X0, Y0, X0 + 380, Y0 + 135))
a = np.array(base); a[24:44, 155:240] = a[24:44, 65:150]; base = Image.fromarray(a); Q = 4     # the old name off
def frame(name, col, gem=None):
    L = Image.new('RGBA', (380 * Q, 135 * Q)); d = ImageDraw.Draw(L); f = F(17 * Q, 'Bold'); xr, yb = 231 * Q, 40 * Q; w = d.textlength(name, font=f); g = None
    if gem: cx, cy, r = xr - w - 11 * Q, yb - 6 * Q, 5.5 * Q; g = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
    d.text((xr, yb), name, font=f, fill=(0, 0, 0, 255), anchor='rs', stroke_width=5)
    if g: d.polygon(g, fill=(0, 0, 0, 255), outline=(0, 0, 0, 255), width=2)
    L = L.filter(ImageFilter.GaussianBlur(2)); d = ImageDraw.Draw(L); d.text((xr, yb), name, font=f, fill=col + (255,), anchor='rs')
    if g: r -= Q; d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=gem + (255,)); d.polygon([(cx, cy - r), (cx, cy), (cx - r, cy)], fill=tuple(int(v + (255 - v) * .5) for v in gem) + (255,))
    o = base.convert('RGBA'); o.alpha_composite(L.resize((380, 135), Image.LANCZOS)); return o.convert('RGB')
rows = [("Urs'anah", 'named', 'One-of-a-kind quest mob'), ('Ursera Scavenger', 'quest', 'Quest mob you still need'), ('Any rare mob', 'rare', 'Rare')]; Z = 1.35; W, HH = int(380 * Z), int(135 * Z)
im = Image.new('RGB', (30 + 3 * (W + 16), 96 + 3 * (HH + 44) + 190), (22, 25, 31)); d = ImageDraw.Draw(im)
heads = [('Now', 'red: hostile'), ('Match the name over its head', 'purple, blue, or orange'), ('Red, with a small gem', 'hostile and quest or rare, both')]
for i, (h, s) in enumerate(heads): x = 22 + i * (W + 16); d.text((x, 14), h, font=F(27, 'Medium'), fill=(255, 176, 0)); d.text((x, 50), s, font=F(20), fill=(200, 204, 212))
for r, (n, k, t) in enumerate(rows):
    y = 88 + r * (HH + 44); d.text((22, y), t, font=F(20, 'Medium'), fill=(255, 255, 255))
    for i, v in enumerate((frame(n, RED), frame(n, C[k]), frame(n, RED, C[k]))): im.paste(v.resize((W, HH), Image.LANCZOS), (22 + i * (W + 16), y + 28))
y = 88 + 3 * (HH + 44); d.text((22, y), 'Actual size', font=F(20, 'Medium'), fill=(255, 255, 255))
for i, v in enumerate((frame(rows[0][0], RED), frame(rows[0][0], C['named']), frame(rows[0][0], RED, C['named']))): im.paste(v, (22 + i * (W + 16), y + 28))
im.save(sys.argv[2] + '/target_name_colors.png'); print(C)
