"""Color play for the pile badge and its lead line (user 08:53 "mess around
with the colors some more"). Usage: python3 minimap_badge_colors.py OUTSHOT INSHOT OUT"""
import sys
from PIL import Image, ImageDraw, ImageFont
OUTSHOT, INSHOT, OUT = sys.argv[1:4]
sys.argv = [sys.argv[0], OUTSHOT, INSHOT, '/tmp/_unused.png']
import minimap_crowds as M
S, F = M.S, M.FONT
NAVY, GOLD = M.NAVY, M.GOLD
BLUE = (77, 166, 255, 255)
SILVER = (190, 196, 210, 255)
WHITE = (240, 242, 248, 255)
BLACK = (0, 0, 0, 255)
DARK = (14, 18, 30, 255)

def num(d, x, y, n, size, fill):
    d.text((x, y + S // 2), str(n), font=ImageFont.truetype(F, size * S), fill=fill, anchor='mm')

def ring(d, x, y, r, fill, edge, w):
    d.ellipse((x - r, y - r, x + r, y + r), fill=fill, outline=edge, width=max(1, int(w * S)))

def pile(img, x, y, n, rings, bfill, bedge, btext):
    d = ImageDraw.Draw(img)
    for k in (2, 1):
        ring(d, x - 3 * k * S, y - 3 * k * S, 10 * S, DARK, rings, 1.2)
    M.paste_icon(img, M.STACK[0][0], x, y)
    d = ImageDraw.Draw(img)
    bx, by = x + 8 * S, y + 8 * S
    ring(d, bx, by, 6 * S, bfill, bedge, 1)
    num(d, bx, by, n, 9, btext)

def lead(d, a, b, core, edge):
    (ax, ay), (bx, by) = a, b
    import math
    ang = math.atan2(by - ay, bx - ax)
    sx, sy = ax + math.cos(ang) * 10.5 * S, ay + math.sin(ang) * 10.5 * S
    d.line((sx, sy, bx, by), fill=edge, width=3 * S)
    d.line((sx, sy, bx, by), fill=core, width=S)

def dot(d, x, y, fill, edge):
    d.ellipse((x - 1.8 * S, y - 1.8 * S, x + 1.8 * S, y + 1.8 * S), fill=fill, outline=edge, width=S // 2)

def frame(st, bg):
    img = M.big(bg)
    cx, cy = M.C[0] * S, M.C[1] * S
    M.qmark(img, cx + M.QUEST[0] * S, cy + M.QUEST[1] * S)
    bx, by = cx - 30 * S, cy - 26 * S
    true = [(cx + t[0] * S, cy + t[1] * S) for _, t in M.STACK]
    mx = sum(t[0] for t in true) / 3; my = sum(t[1] for t in true) / 3
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    lead(d, (bx, by), (mx, my), st['core'], st['edge']); dot(d, mx, my, st['dot'], st['dotedge'])
    img = Image.alpha_composite(img, ov)
    M.arrow(ImageDraw.Draw(img), cx, cy)
    pile(img, bx, by, 3, st['rings'], st['bfill'], st['bedge'], st['btext'])
    return img.convert('RGB')

STYLES = [
    ("1. Today's pick: silver rings, white bubble; navy/gold line, gold dot",
     dict(rings=SILVER, bfill=WHITE, bedge=BLACK, btext=NAVY, core=NAVY, edge=GOLD, dot=GOLD, dotedge=BLACK)),
    ("2. Blue bubble; navy/gold line, gold dot",
     dict(rings=SILVER, bfill=BLUE, bedge=BLACK, btext=WHITE, core=NAVY, edge=GOLD, dot=GOLD, dotedge=BLACK)),
    ("3. All blue: blue rings, navy bubble; navy/blue line, blue dot",
     dict(rings=BLUE, bfill=NAVY, bedge=BLUE, btext=WHITE, core=NAVY, edge=BLUE, dot=BLUE, dotedge=BLACK)),
    ("4. All silver: silver rings, navy bubble; navy/silver line, white dot",
     dict(rings=SILVER, bfill=NAVY, bedge=SILVER, btext=WHITE, core=NAVY, edge=SILVER, dot=WHITE, dotedge=BLACK)),
    ("5. Blue rings, white bubble; white/dark line, white dot",
     dict(rings=BLUE, bfill=WHITE, bedge=BLACK, btext=NAVY, core=WHITE, edge=(0, 0, 0, 210), dot=WHITE, dotedge=BLACK)),
    ("6. Silver rings, blue bubble; navy/blue line, white dot",
     dict(rings=SILVER, bfill=BLUE, bedge=BLACK, btext=WHITE, core=NAVY, edge=BLUE, dot=WHITE, dotedge=BLACK)),
]
# snow stand-in, same as minimap_leadline_colors.py
import random
from PIL import ImageFilter
random.seed(7)
noise = Image.effect_noise(M.base.size, 60).filter(ImageFilter.GaussianBlur(6))
snow = Image.merge('RGB', [noise.point(lambda v: 205 + v // 6), noise.point(lambda v: 215 + v // 7),
                           noise.point(lambda v: 228 + v // 10)])
ds = ImageDraw.Draw(snow)
for _ in range(30):
    x, y, r = random.randint(0, snow.width), random.randint(0, snow.height), random.randint(8, 30)
    ds.ellipse((x - r, y - r // 2, x + r, y + r // 2), fill=(165, 178, 195))
for _ in range(50):
    x, y = random.randint(0, snow.width), random.randint(0, snow.height)
    ds.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(60, 85, 70))
snow = snow.filter(ImageFilter.GaussianBlur(1.2))
mask = Image.new('L', M.base.size, 0)
ImageDraw.Draw(mask).ellipse((M.C[0] - 140, M.C[1] - 140, M.C[0] + 140, M.C[1] + 140), fill=255)
snowbg = M.base.copy(); snowbg.paste(snow, (0, 0), mask)
# put the real icons back on snow (they were on black)
BG, GOLD_T, DIM, SUB = (14, 20, 36), (255, 176, 0), (200, 205, 215), (130, 140, 160)
ft = ImageFont.truetype(F.replace('Bold', 'SemiBold'), 22)
fl = ImageFont.truetype(F.replace('Bold', 'Regular'), 16)
V = 45; Z = 4                                  # view half-size (1x px), zoom
RH = 2 * V * Z + 70
out = Image.new('RGB', (20 + 2 * V + 10 + 2 * V * Z + 30 + 2 * V * Z + 20, 70 + RH * len(STYLES)), BG)
d = ImageDraw.Draw(out)
d.text((20, 18), "Pile badge + lead line colors (inn | snow stand-in)", font=ft, fill=GOLD_T)
y = 70
for title, st in STYLES:
    d.text((20, y), title, font=fl, fill=DIM)
    x = 20
    for bg, tag in ((M.base, "inn"), (snowbg, "snow")):
        hi = frame(st, bg)
        box = ((M.C[0] - 22 - V) * S, (M.C[1] - 14 - V) * S, (M.C[0] - 22 + V) * S, (M.C[1] - 14 + V) * S)
        hi = hi.crop(box)
        if tag == "inn":
            d.text((x, y + 26), "actual", font=fl, fill=SUB)
            out.paste(hi.resize((2 * V, 2 * V), Image.LANCZOS), (x, y + 48)); x += 2 * V + 10
        d.text((x, y + 26), tag + " " + str(Z) + "x", font=fl, fill=SUB)
        out.paste(hi.resize((2 * V * Z, 2 * V * Z), Image.LANCZOS), (x, y + 48)); x += 2 * V * Z + 30
    y += RH
out.save(OUT); print('ok', out.size)
