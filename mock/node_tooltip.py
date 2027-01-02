# Herb and ore nodes: the skill they need, in the tooltip (user Jan 2 05:32), on his own shot.
# usage: node_tooltip.py <screenshot 2560x1600> <out.png>
import sys, os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.realpath(__file__)) + '/../AetherHub/Media/Fonts/FiraSans-'
k = 2560 / 2419; im = Image.open(sys.argv[1]).convert('RGB'); Z = 3
F = lambda n, b='SemiBold': ImageFont.truetype(H + b + '.ttf', n)
GOLD, NAME, BLUE, WHITE, GRAY = (255, 176, 0), (255, 214, 60), (77, 166, 255), (235, 238, 245), (140, 146, 158)
GREEN, RED = (64, 191, 64), (255, 84, 84)
def tip(lines, mw=0, mh=0):                       # lines: [(text, color, size), ...]
    w = int(max(F(s).getlength(t) for t, c, s in lines)) + 64; h = sum(int(s * 1.32) for t, c, s in lines) + 40; w, h = max(w, mw), max(h, mh)
    p = Image.new('RGBA', (w * 2, h * 2)); d = ImageDraw.Draw(p); d.rounded_rectangle((2, 2, w * 2 - 3, h * 2 - 3), 22, (15, 28, 54, 248), BLUE, 6); p = p.resize((w, h), 1); d = ImageDraw.Draw(p); y = 18
    for t, c, s in lines: d.text((32, y), t, c, F(s)); y += int(s * 1.32)
    return p
A = [('Bruiseweed', NAME, 46), ('Herbalism 100 (you: 155)', GREEN, 34)]
B = A + [('Sometimes gives a skill point', GRAY, 30)]
box = [int(v * k) for v in (2085, 66, 2419, 382)]; mm = im.crop(box); mm = mm.resize((mm.width * Z, mm.height * Z), Image.LANCZOS)
g = 30; W = mm.width * 2 + 3 * g; out = Image.new('RGB', (W, mm.height + 90 + 490), (10, 18, 32)); d = ImageDraw.Draw(out)
for i, (t, L) in enumerate((('A   One line', A), ('B   Plus what it gives you', B))):
    x = g + i * (mm.width + g); d.text((x, 45), t, GOLD, F(40), anchor='lm'); m = mm.copy(); q = tip(L, 468, 164)
    ox, oy = int((2387 - 2085) * k * Z) + 6, int((137 - 66) * k * Z) - 4          # the game's own box: its right edge and top
    m.paste(q, (max(ox - q.width, 0), oy), q); out.paste(m, (x, 90))
y = mm.height + 130; d.text((g, y), 'The color tells you at a glance (shown as A, your Herbalism at 155)', GOLD, F(36), anchor='lm'); y += 45
S = [([('Fadeleaf', NAME, 40), ('Herbalism 160 (you: 155)', RED, 30)], "Red: you can't pick it yet"), ([('Liferoot', NAME, 40), ('Herbalism 150 (you: 155)', (255, 128, 64), 30)], 'Orange: always gives a point'),
     ([('Kingsblood', NAME, 40), ('Herbalism 125 (you: 155)', GOLD, 30)], 'Gold: usually gives a point'), ([('Bruiseweed', NAME, 40), ('Herbalism 100 (you: 155)', GREEN, 30)], 'Green: sometimes'), ([('Mageroyal', NAME, 40), ('Herbalism 50 (you: 155)', GRAY, 30)], 'Gray: no more points')]
for i, (L, n) in enumerate(S):
    q = tip(L); x = g + (i % 3) * ((W - g) // 3); yy = y + (i // 3) * 200; out.paste(q, (x, yy), q); d.text((x + 4, yy + q.height + 24), n, WHITE, F(28, 'Regular'), anchor='lm')
out.save(sys.argv[2])
