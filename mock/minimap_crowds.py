"""Minimap zoomed all the way out in the Darkshire inn: what to do when
several NPC icons stack on your arrow and a quest "?". Built on the user's
screenshots (Dec 9 08:43-08:44).
Usage: python3 minimap_crowds.py OUT_ZOOMEDOUT_SHOT ZOOMEDIN_SHOT OUT"""
import sys, math
from PIL import Image, ImageDraw, ImageFont

OUTSHOT, INSHOT, OUT = sys.argv[1:4]
FONT = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-Bold.ttf'
S = 4
GOLD = (255, 176, 0, 255)
NAVY = (20, 34, 80, 255)
QYEL = (255, 209, 0)

shot = Image.open(OUTSHOT).convert('RGB')
zin = Image.open(INSHOT).convert('RGB')
C = (215, 238)                          # minimap center (you)
QUEST = (6, -5)                         # Smitts' "?" (offset from you, 1x px)

def cut(img, cx, cy, r=10):
    im = img.crop((cx - r, cy - r, cx + r, cy + r)).resize((2 * r * S, 2 * r * S), Image.LANCZOS)
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).ellipse((0, 0, im.size[0] - 1, im.size[1] - 1), fill=255)
    return im, m

# the stacked inn NPCs (real icons from the zoomed-in shot), true spots ~on you
STACK = [(cut(zin, 290, 231), (5, -4)), (cut(zin, 251, 266), (2, 3)),
         (cut(zin, 256, 197), (-2, -6))]
NAMES = ["Tavernkeep Smitts", "Innkeeper Trelayne", "Barkeep Hann"]

# base: the real zoomed-out minimap with the pile at the center cleared
base = shot.copy()
ImageDraw.Draw(base).rectangle((C[0] - 11, C[1] - 50, C[0] + 22, C[1] + 9), fill=(0, 0, 0))

def big(img):
    return img.resize((img.width * S, img.height * S), Image.LANCZOS).convert('RGBA')

def arrow(d, cx, cy, k=S):
    pts = [(cx, cy - 9 * k), (cx + 6 * k, cy + 7 * k), (cx, cy + 3 * k), (cx - 6 * k, cy + 7 * k)]
    d.polygon(pts, fill=(200, 200, 205), outline=(20, 20, 20))

def qmark(img, x, y):
    f = ImageFont.truetype(FONT, 15 * S)
    ImageDraw.Draw(img).text((x, y), '?', font=f, fill=QYEL, anchor='mm', stroke_width=S, stroke_fill=(0, 0, 0))

def lead(d, a, b, r_icon=10.5):
    (ax, ay), (bx, by) = a, b
    ang = math.atan2(by - ay, bx - ax)
    sx, sy = ax + math.cos(ang) * r_icon * S, ay + math.sin(ang) * r_icon * S
    d.line((sx, sy, bx, by), fill=GOLD, width=3 * S)
    d.line((sx, sy, bx, by), fill=NAVY, width=S)

def dot(d, x, y):
    d.ellipse((x - 1.8 * S, y - 1.8 * S, x + 1.8 * S, y + 1.8 * S), fill=GOLD, outline=(0, 0, 0, 255), width=S // 2)

def paste_icon(img, ic, x, y, scale=1.0, alpha=1.0):
    im, m = ic
    if scale != 1:
        size = (int(im.width * scale), int(im.height * scale))
        im, m = im.resize(size, Image.LANCZOS), m.resize(size, Image.LANCZOS)
    if alpha < 1:
        m = m.point(lambda v: int(v * alpha))
    img.paste(im, (int(x - im.width / 2), int(y - im.height / 2)), m)

def badge(img, x, y, n):
    d = ImageDraw.Draw(img)
    r = 10 * S
    d.ellipse((x - r, y - r, x + r, y + r), fill=NAVY, outline=GOLD, width=int(1.6 * S))
    f = ImageFont.truetype(FONT, 12 * S)
    d.text((x, y + S // 2), str(n), font=f, fill=(255, 255, 255), anchor='mm')

def frame(kind):
    img = big(base)
    cx, cy = C[0] * S, C[1] * S
    qx, qy = cx + QUEST[0] * S, cy + QUEST[1] * S
    true = [(cx + t[0] * S, cy + t[1] * S) for _, t in STACK]
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    if kind == 'today':
        return big(shot).convert('RGB')
    qmark(img, qx, qy)
    if kind == 'A':                       # one badge, one line
        bx, by = cx - 30 * S, cy - 26 * S
        mx = sum(t[0] for t in true) / 3; my = sum(t[1] for t in true) / 3
        lead(d, (bx, by), (mx, my)); dot(d, mx, my)
        img = Image.alpha_composite(img, ov)
        arrow(ImageDraw.Draw(img), cx, cy)
        badge(img, bx, by, len(STACK))
    elif kind == 'Ahover':
        bx, by = cx - 30 * S, cy - 26 * S
        mx = sum(t[0] for t in true) / 3; my = sum(t[1] for t in true) / 3
        lead(d, (bx, by), (mx, my)); dot(d, mx, my)
        img = Image.alpha_composite(img, ov)
        arrow(ImageDraw.Draw(img), cx, cy)
        badge(img, bx, by, len(STACK))
        dt = ImageDraw.Draw(img)
        f = ImageFont.truetype(FONT.replace('Bold', 'Regular'), 10 * S)
        fh = ImageFont.truetype(FONT, 10 * S)
        tx, ty = bx + 13 * S, by - 34 * S
        dt.rounded_rectangle((tx, ty, tx + 112 * S, ty + 58 * S), radius=3 * S, fill=(14, 22, 48, 245),
                             outline=(77, 166, 255, 255), width=S)
        dt.text((tx + 6 * S, ty + 4 * S), "3 here", font=fh, fill=GOLD)
        for i, n in enumerate(NAMES):
            dt.text((tx + 6 * S, ty + (17 + 13 * i) * S), n, font=f, fill=(235, 235, 235))
    elif kind == 'B':                     # fan, one line each
        spots = [(cx + 30 * S * math.cos(a), cy + 30 * S * math.sin(a))
                 for a in (math.radians(-150), math.radians(-30), math.radians(150))]
        for (sx, sy), t in zip(spots, true):
            lead(d, (sx, sy), t)
        for t in true:
            dot(d, *t)
        img = Image.alpha_composite(img, ov)
        arrow(ImageDraw.Draw(img), cx, cy)
        for (ic, _), (sx, sy) in zip(STACK, spots):
            paste_icon(img, ic, sx, sy)
    elif kind == 'C':                     # smaller icons, still on their spots
        arrow(ImageDraw.Draw(img), cx, cy)
        for (ic, _), (tx, ty) in zip(STACK, true):
            paste_icon(img, ic, tx, ty, scale=0.55)
    elif kind == 'D':                     # hidden when zoomed out and on top of you
        arrow(ImageDraw.Draw(img), cx, cy)
    return img.convert('RGB')

rows = [
    ("Today: the pile hides your arrow and the \"?\"", 'today'),
    ("A. One badge with a count, one lead line (my pick)", 'A'),
    ("A, mouse over the badge", 'Ahover'),
    ("B. Fan out, a line for each", 'B'),
    ("C. Smaller icons when zoomed out", 'C'),
    ("D. Hide icons on top of you when zoomed out", 'D'),
]
BG, GOLD_T, DIM, SUB = (14, 20, 36), (255, 176, 0), (200, 205, 215), (130, 140, 160)
ft = ImageFont.truetype(FONT.replace('Bold', 'SemiBold'), 22)
fl = ImageFont.truetype(FONT.replace('Bold', 'Regular'), 17)
VIEW = 70                                  # half-size of the view, 1x px
RH = 3 * 2 * VIEW + 80
out = Image.new('RGB', (40 + 2 * VIEW + 20 + 3 * 2 * VIEW + 20, 70 + RH * len(rows)), BG)
d = ImageDraw.Draw(out)
d.text((20, 18), "Minimap zoomed out: icons piled on you", font=ft, fill=GOLD_T)
y = 70
for title, kind in rows:
    hi = frame(kind)
    ox = C[0] - VIEW + (32 if kind == 'Ahover' else 0)
    box = (ox * S, (C[1] - VIEW) * S, (ox + 2 * VIEW) * S, (C[1] + VIEW) * S)
    hi = hi.crop(box)
    one = hi.resize((2 * VIEW, 2 * VIEW), Image.LANCZOS)
    three = hi.resize((6 * VIEW, 6 * VIEW), Image.LANCZOS)
    d.text((20, y), title, font=fl, fill=DIM)
    d.text((20, y + 28), "actual size", font=fl, fill=SUB)
    out.paste(one, (20, y + 52))
    d.text((40 + 2 * VIEW, y + 28), "3x", font=fl, fill=SUB)
    out.paste(three, (40 + 2 * VIEW, y + 52))
    y += RH
out.save(OUT)
print('ok', out.size)
