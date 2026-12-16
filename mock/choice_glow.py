# Marking the chosen button now that every button letters in gold (user Dec 15
# 17:04: "what if the text glowed on select?"). The Hub's mist choice
# (Drifting / Still / Off), at 3x: as shipped (lit), text glow + lit, text glow only.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
K = 3
FD = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-'
F = ImageFont.truetype(FD + 'SemiBold.ttf', int(12.6 * K))
CAP = ImageFont.truetype(FD + 'SemiBold.ttf', 26)
GOLD = (255, 176, 0); NAVY = (18, 43, 82); EDGE = (77, 166, 255); BG = (11, 13, 18)
def button(sel, lit, glow):
    w, h = 84 * K, 22 * K
    im = Image.new('RGBA', (w + 40, h + 40), BG + (255,))
    d = ImageDraw.Draw(im)
    x0, y0 = 20, 20
    fill = NAVY
    if lit: fill = tuple(min(255, int(c + (a - c) * 0.3)) for c, a in zip(NAVY, EDGE))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=5 * K // 2, fill=fill, outline=EDGE, width=K)
    return im, (x0 + w / 2, y0 + h / 2)
def label(im, c, s, glow):
    if glow:
        g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.text(c, s, font=F, anchor='mm', fill=(255, 200, 60, 255), stroke_width=2 * K, stroke_fill=(255, 190, 40, 255))
        g = g.filter(ImageFilter.GaussianBlur(3.2 * K))
        a = np.array(g).astype(np.float32); a[..., 3] *= 1.6; g = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        im.alpha_composite(g)
    d = ImageDraw.Draw(im)
    d.text((c[0] + K, c[1] + K), s, font=F, anchor='mm', fill=(0, 0, 0, 200))
    d.text(c, s, font=F, anchor='mm', fill=(255, 226, 140) if glow else GOLD)
    return im
rows = []
for title, lit, glow in (("Now: the chosen one is lit", True, False), ("A: its text glows, and it's lit", True, True), ("B: its text glows, no light", False, True)):
    tiles = []
    for name in ("Drifting", "Still", "Off"):
        sel = name == "Drifting"
        im, c = button(sel, lit and sel, glow and sel)
        tiles.append(label(im, c, name, glow and sel))
    row = Image.new('RGBA', (sum(t.width for t in tiles), tiles[0].height + 44), BG + (255,))
    ImageDraw.Draw(row).text((20, 10), title, font=CAP, fill=GOLD)
    x = 0
    for t in tiles: row.alpha_composite(t, (x, 44)); x += t.width
    rows.append(row)
out = Image.new('RGBA', (rows[0].width, sum(r.height for r in rows)), BG + (255,))
y = 0
for r in rows: out.alpha_composite(r, (0, y)); y += r.height
out.convert('RGB').save('/home/claude/mk/choice_glow.png'); print(out.size)
