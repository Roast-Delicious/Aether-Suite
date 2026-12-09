"""Stack badge looks that don't read as a quest marker (user 08:52: gold ring +
navy + white number looks like the tracker's quest markers). Reuses
minimap_crowds.py's scene. Usage: python3 minimap_badges.py OUTSHOT INSHOT OUT"""
import sys, math
from PIL import Image, ImageDraw, ImageFont
OUTSHOT, INSHOT, OUT = sys.argv[1:4]
sys.argv = [sys.argv[0], OUTSHOT, INSHOT, '/tmp/_unused.png']
import minimap_crowds as M
S, F = M.S, M.FONT
BLUE = (77, 166, 255, 255)

def num(d, x, y, n, size=12, fill=(255, 255, 255)):
    d.text((x, y + S // 2), str(n), font=ImageFont.truetype(F, size * S), fill=fill, anchor='mm',
           stroke_width=S // 2, stroke_fill=(0, 0, 0))

def ring(d, x, y, r, fill, edge, w=1.6):
    d.ellipse((x - r, y - r, x + r, y + r), fill=fill, outline=edge, width=int(w * S))

def b_old(img, x, y, n):
    M.badge(img, x, y, n)

def b_blue(img, x, y, n):            # navy, Aether blue ring
    d = ImageDraw.Draw(img); ring(d, x, y, 10 * S, M.NAVY, BLUE); num(d, x, y, n)

def b_pile(img, x, y, n):            # the top NPC's icon, two rings peeking out behind, count bubble
    d = ImageDraw.Draw(img)
    for k in (2, 1):
        ring(d, x - 3 * k * S, y - 3 * k * S, 10 * S, (14, 18, 30, 255), (190, 196, 210, 255), 1.2)
    M.paste_icon(img, M.STACK[0][0], x, y)
    d = ImageDraw.Draw(img)
    bx, by = x + 8 * S, y + 8 * S
    ring(d, bx, by, 6 * S, (235, 238, 245, 255), (0, 0, 0, 255), 1)
    num(d, bx, by, n, 9, fill=(14, 20, 40))

def b_square(img, x, y, n):          # a rounded square tag, not round: nothing else on the map is square
    d = ImageDraw.Draw(img); r = 9 * S
    d.rounded_rectangle((x - r, y - r, x + r, y + r), radius=3 * S, fill=M.NAVY, outline=BLUE, width=int(1.6 * S))
    num(d, x, y, n)

def frame(fn):
    img = M.big(M.base)
    cx, cy = M.C[0] * S, M.C[1] * S
    M.qmark(img, cx + M.QUEST[0] * S, cy + M.QUEST[1] * S)
    bx, by = cx - 30 * S, cy - 26 * S
    true = [(cx + t[0] * S, cy + t[1] * S) for _, t in M.STACK]
    mx = sum(t[0] for t in true) / 3; my = sum(t[1] for t in true) / 3
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    M.lead(d, (bx, by), (mx, my)); M.dot(d, mx, my)
    img = Image.alpha_composite(img, ov)
    M.arrow(ImageDraw.Draw(img), cx, cy)
    fn(img, bx, by, 3)
    return img.convert('RGB')

# the tracker's own quest marker, for comparison (gold ring, navy, "?")
rows = [("Draft (gold ring): too close to the quest markers", b_old),
        ("1. Aether blue ring, navy, white number", b_blue),
        ("2. A pile: the top NPC's icon, rings behind, count bubble (my pick)", b_pile),
        ("3. Square tag, blue edge (nothing else on the map is square)", b_square)]
BG, GOLD_T, DIM, SUB = (14, 20, 36), (255, 176, 0), (200, 205, 215), (130, 140, 160)
ft = ImageFont.truetype(F.replace('Bold', 'SemiBold'), 22)
fl = ImageFont.truetype(F.replace('Bold', 'Regular'), 17)
V = 60; RH = 6 * V + 80
out = Image.new('RGB', (40 + 2 * V + 20 + 6 * V + 20, 70 + RH * len(rows)), BG)
d = ImageDraw.Draw(out)
d.text((20, 18), "Stack badge: not a quest marker", font=ft, fill=GOLD_T)
y = 70
for title, fn in rows:
    hi = frame(fn)
    box = ((M.C[0] - V - 10) * S, (M.C[1] - V - 10) * S, (M.C[0] + V - 10) * S, (M.C[1] + V - 10) * S)
    hi = hi.crop(box)
    d.text((20, y), title, font=fl, fill=DIM)
    d.text((20, y + 28), "actual size", font=fl, fill=SUB)
    out.paste(hi.resize((2 * V, 2 * V), Image.LANCZOS), (20, y + 52))
    d.text((40 + 2 * V, y + 28), "3x", font=fl, fill=SUB)
    out.paste(hi.resize((6 * V, 6 * V), Image.LANCZOS), (40 + 2 * V, y + 52))
    y += RH
out.save(OUT); print('ok', out.size)
