# Window buttons (maximize / minimize / close) with Aether-gold glyphs
# (user, Nov 30 13:25). Recolors the white glyphs on the user's spellbook
# screenshot; B also turns the blue box edge gold.
from PIL import Image, ImageDraw, ImageFont
import numpy as np
SRC = '/mnt/user-data/uploads/66f59f0b-image.png'
FONT = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-Bold.ttf'
GOLD = np.array([255, 176, 0], float)
BOXES = [(810, 50, 843, 82), (851, 50, 886, 82)]          # maximize, close
base = Image.open(SRC).convert('RGB')
def recolor(edges):
    a = np.asarray(base).astype(float).copy()
    for x0, y0, x1, y1 in BOXES:
        p = a[y0:y1, x0:x1]
        lum = p.mean(axis=2); sat = p.max(axis=2) - p.min(axis=2)
        white = (lum > 120) & (sat < 60)                    # the glyph (and its soft edge)
        k = np.clip((lum - 40) / 215, 0, 1)[..., None]
        p[white] = (GOLD * k + p * (1 - k))[white]
        if edges:
            blue = (p[..., 2] > 150) & (p[..., 0] < 140) & ~white
            kb = np.clip((p[..., 2] - 40) / 215, 0, 1)[..., None]
            p[blue] = (GOLD * kb)[blue]
        a[y0:y1, x0:x1] = p
    return Image.fromarray(a.astype(np.uint8))
opts = [("Now", base), ("A  Gold glyphs, blue box edge", recolor(False)), ("B  Gold glyphs and gold box edge", recolor(True))]
crop = (600, 30, 900, 100); Z = 3
cw, ch = (crop[2] - crop[0]) * Z, (crop[3] - crop[1]) * Z
lab = ImageFont.truetype(FONT, 22)
sheet = Image.new('RGB', (cw + 40, len(opts) * (ch + 44) + 20), (24, 26, 32))
d = ImageDraw.Draw(sheet); y = 14
for name, im in opts:
    d.text((20, y), name, font=lab, fill=(230, 232, 238))
    sheet.paste(im.crop(crop).resize((cw, ch), Image.LANCZOS), (20, y + 30)); y += ch + 44
sheet.save('out_winbtn_gold.png')
opts[1][1].save('out_winbtn_gold_A.png')
print("ok")
