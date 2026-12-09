"""Pile count size (user 09:32: "the count bubbles are too tiny to read").
Draws bigger count bubbles on the user's own screenshot.
Usage: python3 pile_count.py SHOT OUT"""
import sys
from PIL import Image, ImageDraw, ImageFont
SHOT, OUT = sys.argv[1:3]
FONT = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-Bold.ttf'
src = Image.open(SHOT).convert('RGB')
PX, S = 1.5, 4                          # px per UI unit on the user's screen; supersampling
BLUE, NAVY = (77, 166, 255), (20, 34, 80)
BOX = (2290, 160, 2470, 300)            # the piles in the 09:31 screenshot
PILES = [(2429, 202, 3), (2451, 264, 3), (2372, 290, 2)]   # today's count bubbles (centers), count
def bubble(img, cx, cy, n, size, font, outline):
    d = ImageDraw.Draw(img)
    bx, by = cx, cy
    r = size / 2 * PX * S
    d.ellipse((bx - r, by - r, bx + r, by + r), fill=BLUE)
    r2 = r - 0.8 * PX * S
    d.ellipse((bx - r2, by - r2, bx + r2, by + r2), fill=NAVY)
    d.text((bx, by + S / 2), str(n), font=ImageFont.truetype(FONT, int(font * PX * S)), fill=(255, 255, 255),
           anchor='mm', stroke_width=int(outline * S), stroke_fill=(0, 0, 0))
def frame(size, font, outline):
    base = src.crop(BOX)
    big = base.resize((base.width * S, base.height * S), Image.LANCZOS)
    # cover today's bubbles with the pile's own dark backing, then draw the new one
    d = ImageDraw.Draw(big)
    for cx, cy, n in PILES:
        x, y = (cx - BOX[0]) * S, (cy - BOX[1]) * S
        r = 4.3 * PX * S
        d.ellipse((x - r, y - r, x + r, y + r), fill=(8, 10, 16))
    for cx, cy, n in PILES:
        bubble(big, (cx - BOX[0]) * S, (cy - BOX[1]) * S, n, size, font, outline)
    return big.resize(base.size, Image.LANCZOS), big.resize((base.width * 3, base.height * 3), Image.LANCZOS)
rows = [("Installed: bubble 7.6, number 5.6", None),
        ("A. bubble 9, number 7", (9, 7, 0)),
        ("B. bubble 10.5, number 8.5 (my pick)", (10.5, 8.5, 0)),
        ("C. bubble 12, number 10", (12, 10, 0))]
BG, GOLD_T, DIM, SUB = (14, 20, 36), (255, 176, 0), (200, 205, 215), (130, 140, 160)
ft = ImageFont.truetype(FONT.replace('Bold', 'SemiBold'), 22)
fl = ImageFont.truetype(FONT.replace('Bold', 'Regular'), 17)
w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
RH = 3 * h + 80
out = Image.new('RGB', (20 + w + 20 + 3 * w + 20, 70 + RH * len(rows)), BG)
d = ImageDraw.Draw(out)
d.text((20, 18), "Pile count: bigger numbers", font=ft, fill=GOLD_T)
y = 70
for title, opt in rows:
    if opt:
        one, three = frame(*opt)
    else:
        one = src.crop(BOX); three = one.resize((3 * w, 3 * h), Image.LANCZOS)
    d.text((20, y), title, font=fl, fill=DIM)
    d.text((20, y + 28), "actual size", font=fl, fill=SUB); out.paste(one, (20, y + 52))
    d.text((40 + w, y + 28), "3x", font=fl, fill=SUB); out.paste(three, (40 + w, y + 52))
    y += RH
out.save(OUT); print('ok', out.size)
