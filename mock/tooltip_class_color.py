"""Tooltip: the class line in the class's color (user Dec 9 14:55). Recolors
"Mage" on the user's own screenshot, then shows every class on the tooltip's
navy. Colors are the game's own class colors (what AetherFrames already uses
behind portraits). Usage: python3 tooltip_class_color.py SHOT OUT"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
SHOT, OUT = sys.argv[1:3]
FONT = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-Regular.ttf'
src = Image.open(SHOT).convert('RGB')
BG = np.array((15, 26, 47), float)
CLASSES = [("Warrior", (0.78, 0.61, 0.43)), ("Paladin", (0.96, 0.55, 0.73)), ("Hunter", (0.67, 0.83, 0.45)),
           ("Rogue", (1.00, 0.96, 0.41)), ("Priest", (1.00, 1.00, 1.00)), ("Shaman", (0.00, 0.44, 0.87)),
           ("Mage", (0.25, 0.78, 0.92)), ("Warlock", (0.53, 0.53, 0.93)), ("Druid", (1.00, 0.49, 0.04))]
def tint(img, box, rgb):
    a = np.array(img.crop(box), float)
    lum = a.mean(axis=2)
    k = np.clip((lum - BG.mean()) / (235 - BG.mean()), 0, 1)[..., None]
    col = np.array(rgb, float) * 255
    out = BG * (1 - k) + col * k
    img.paste(Image.fromarray(out.astype('uint8')), box[:2])
TT = (548, 526, 804, 664)
MAGE = (563, 606, 622, 630)
before = src.crop(TT)
after_img = src.copy(); tint(after_img, MAGE, dict(CLASSES)["Mage"]); after = after_img.crop(TT)
BGc, GOLD_T, DIM, SUB = (14, 20, 36), (255, 176, 0), (200, 205, 215), (130, 140, 160)
ft = ImageFont.truetype(FONT.replace('Regular', 'SemiBold'), 22)
fl = ImageFont.truetype(FONT, 17)
w, h = before.size
out = Image.new('RGB', (40 + w + 30 + 2 * w + 20, 70 + 2 * (2 * h + 80) + 420), BGc)
d = ImageDraw.Draw(out)
d.text((20, 18), "Tooltip: class in its color", font=ft, fill=GOLD_T)
y = 70
for title, im in (("Today", before), ("Class color (Mage)", after)):
    d.text((20, y), title, font=fl, fill=DIM)
    d.text((20, y + 26), "actual size", font=fl, fill=SUB); out.paste(im, (20, y + 50))
    d.text((50 + w, y + 26), "2x", font=fl, fill=SUB); out.paste(im.resize((2 * w, 2 * h), Image.LANCZOS), (50 + w, y + 50))
    y += 2 * h + 80
d.text((20, y), "Every class on the tooltip's navy (Alliance and Horde lines below for comparison)", font=fl, fill=DIM)
y += 34
tf = ImageFont.truetype(FONT, 20)
box = Image.new('RGB', (520, 340), tuple(int(v) for v in BG)); bd = ImageDraw.Draw(box)
for i, (name, c) in enumerate(CLASSES):
    x0, y0 = 20 + (i % 3) * 170, 16 + (i // 3) * 40
    bd.text((x0, y0), name, font=tf, fill=tuple(int(v * 255) for v in c))
bd.text((20, 150), "Alliance", font=tf, fill=(77, 166, 255)); bd.text((190, 150), "Horde", font=tf, fill=(255, 64, 64))
bd.text((20, 200), "Close calls: Mage and Shaman are blue like", font=ImageFont.truetype(FONT, 15), fill=(170, 176, 190))
bd.text((20, 220), "Alliance; Rogue is a pale yellow (the game's own).", font=ImageFont.truetype(FONT, 15), fill=(170, 176, 190))
out.paste(box, (20, y))
out.save(OUT); print('ok', out.size)
