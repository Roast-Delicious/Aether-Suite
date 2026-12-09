"""Lead-line colors (option A) on the dark inn minimap and on snow.
The snow terrain is a stand-in (no snow screenshot yet): bright blue-white
with gray-blue shading, rock and pine patches, like Dun Morogh's minimap.
Usage: python3 minimap_leadline_colors.py OUT"""
import sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter


OUT = sys.argv[1]
sys.argv = sys.argv[:1]          # the shared module reads its own arguments
import minimap_leadlines as M
random.seed(7)
C = M.C

# snow stand-in inside the minimap disc
noise = Image.effect_noise((300, 300), 60).filter(ImageFilter.GaussianBlur(6))
snow = Image.merge('RGB', [noise.point(lambda v: 205 + v // 6), noise.point(lambda v: 215 + v // 7),
                           noise.point(lambda v: 228 + v // 10)])
ds = ImageDraw.Draw(snow)
for _ in range(14):                                  # gray-blue drifts, rocks
    x, y, r = random.randint(0, 300), random.randint(0, 300), random.randint(8, 30)
    ds.ellipse((x - r, y - r // 2, x + r, y + r // 2), fill=(165, 178, 195))
for _ in range(25):                                  # pines
    x, y = random.randint(0, 300), random.randint(0, 300)
    ds.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(60, 85, 70))
snow = snow.filter(ImageFilter.GaussianBlur(1.2))
mask = Image.new('L', (300, 300), 0)
ImageDraw.Draw(mask).ellipse((C[0] - 136, C[1] - 136, C[0] + 136, C[1] + 136), fill=255)
snowbg = M.base.copy()
snowbg.paste(snow, (0, 0), mask)

GOLD = (255, 176, 0, 255)
NAVY = (20, 34, 80, 255)
STYLES = [
    ("Plain white line (the first mockup)", dict(line=(235, 235, 235, 200))),
    ("White line with a dark edge (my pick)", dict(line=(245, 245, 245, 255), edge=(0, 0, 0, 200))),
    ("Navy line, gold edge; navy dot, gold ring (your idea)",
     dict(line=NAVY, edge=GOLD, dot=NAVY, dotedge=GOLD)),
    ("Navy line, gold edge; gold dot",
     dict(line=NAVY, edge=GOLD, dot=GOLD, dotedge=(0, 0, 0, 255))),
]
BG, GOLD_T, DIM, SUB = (14, 20, 36), (255, 176, 0), (200, 205, 215), (130, 140, 160)
ft = ImageFont.truetype(M.FONT.replace('Bold', 'SemiBold'), 22)
fl = ImageFont.truetype(M.FONT.replace('Bold', 'Regular'), 17)
RH = 330
out = Image.new('RGB', (1020, 70 + RH * len(STYLES)), BG)
d = ImageDraw.Draw(out)
d.text((20, 18), "Lead lines: dark inn vs. snow (snow is a stand-in)", font=ft, fill=GOLD_T)
y = 70
for title, st in STYLES:
    d.text((20, y), title, font=fl, fill=DIM)
    x = 20
    for bg, label in ((None, "inn"), (snowbg, "snow")):
        one, three = M.render(M.PUSH, True, True, [1] * 6, bg=bg, **st)
        three = three.resize((270, 270))       # 1.8x here so both fit on a phone
        d.text((x, y + 28), "actual", font=fl, fill=SUB)
        out.paste(one.crop((20, 20, 130, 130)), (x, y + 52))
        d.text((x + 125, y + 28), label + ", zoom", font=fl, fill=SUB)
        out.paste(three, (x + 125, y + 52))
        x += 500
    y += RH
out.save(OUT)
print('ok', out.size)
