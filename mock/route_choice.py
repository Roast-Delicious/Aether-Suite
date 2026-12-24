# Risk a zone above your level, or go the long way round (user, Dec 24 08:50:
# "ledger should give the user a choice"). Three ways to ask, drawn over the
# user's own directions window (07:39 clip). The trip is real: Loch Modan to
# Lakeshire at level 25, no flight points (19, 13, and 11 min, from Ledger).
# python3 route_choice.py <crop.png: the clip at 16 s, [1060:1430, 1570:2190]> <out.png>
import sys, os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.realpath(__file__)); F = HERE + '/../AetherHub/Media/Fonts/FiraSans-%s.ttf'
Z = 2; B = Image.open(sys.argv[1]).convert('RGB'); B = B.resize((B.width * Z, B.height * Z), Image.LANCZOS)
f = lambda n, w='Regular': ImageFont.truetype(F % w, int(n * Z)); T, TB, H = f(16.2), f(16.2, 'SemiBold'), f(17.5, 'SemiBold')
GOLD, WHITE, GRAY, DIM, RED, BLUE, BG = (255, 176, 0), (255, 255, 255), (186, 186, 186), (150, 156, 171), (255, 115, 77), (77, 166, 255), (12, 14, 22)
X0, X1, Y0, Y1 = 26, 588, 30, 292                              # inside the window, native px
def mix(c, a, b=BG): return tuple(int(x * a + y * (1 - a)) for x, y in zip(c, b))
class W:
    def __init__(s): s.im = B.copy(); s.d = ImageDraw.Draw(s.im); s.box(X0, Y0, X1, Y1, BG)
    def box(s, a, b, c, e, fill, edge=None): s.d.rectangle([a * Z, b * Z, c * Z, e * Z], fill=fill, outline=edge, width=Z + 1 if edge else 0)
    def t(s, x, y, txt, c=GRAY, ft=None): s.d.text((x * Z, y * Z), txt, font=ft or T, fill=c)
    def tab(s, i, n, on, name, time, warn=None):
        w = (X1 - X0 - 4 - 10 * (n - 1)) / n; x = X0 + 2 + i * (w + 10); hh = 62 if n == 3 else 44
        s.box(x, 35, x + w, 35 + hh, mix((18, 43, 82), .95) if on else mix((8, 23, 48), .95), mix(BLUE, .9 if on else .43))
        s.t(x + 10, 39, name, WHITE if on else DIM); s.t(x + 10, 57, time, GRAY if on else DIM)
        if warn: s.t(x + 10, 75, warn[0], warn[1] if on else mix(warn[1], .75))
        if on: s.box(x + 8, 35 + hh - 4, x + w - 8, 35 + hh - 2, GOLD)
    def steps(s, y, L):
        for i, l in enumerate(L):
            if i == 0: s.t(31, y, '>', GOLD)
            for k in l: s.t(49, y, k, GOLD if i == 0 else GRAY); y += 18
            y += 1.6
        return y
    def btn(s, x, y, w, txt, edge=BLUE): s.box(x, y, x + w, y + 26, (20, 40, 78), mix(edge, .8)); tw = s.d.textlength(txt, font=TB) / Z; s.t(x + (w - tw) / 2, y + 2, txt, GOLD, TB)
    def end(s): s.btn(470, 262, 113, 'End Trip', (170, 70, 80))
    def head(s): s.box(24, 0, 540, 24, (24, 46, 84)); s.t(30, -1, 'To Quest: The Lost Tools (Redridge Mountains)', GOLD, H)
RISK = [['Loch Modan: head southeast to Badlands (48, 73),', 'coming in at 48, 6 (mobs 36-45)'], ['Badlands: head south to Riverglades, coming in at 32, 30', '(mobs 36-44)'], ['Riverglades: head southwest to Redridge Mountains']]
SAFE = [['Loch Modan: head west to Dun Morogh (16, 59)'], ['Dun Morogh: head west to Ironforge (53, 35)'], ['Take the tram to Stormwind'], ['Stormwind City: head south to Elwynn Forest (75, 93)'], ['Elwynn Forest: head east to Redridge Mountains (94, 72)']]
RISKW = ('mobs 36-45', RED)
def a(on):
    w = W(); w.head(); w.tab(0, 3, on == 0, 'Play it safe', 'about 19 min', ('6 min longer', GRAY)); w.tab(1, 3, on == 1, 'Risk it', 'about 13 min', RISKW); w.tab(2, 3, False, 'Hearthstone', 'about 11 min', ('a safe way', GRAY))
    w.steps(108, RISK if on else SAFE); w.t(31, 236, '1,840 yards ' + ('southeast' if on else 'west'), WHITE); w.end(); return w.im
def b():
    w = W(); w.head(); w.t(31, 36, 'The short way goes past mobs above your level (25).', WHITE)
    for y, n, t1, t2, c, bt in ((66, 'Risk it', 'about 13 min', 'through Badlands and Riverglades, mobs 36-45', RED, 'Risk It'), (140, 'Play it safe', 'about 19 min', 'by the Deeprun Tram and Elwynn Forest', GRAY, 'Go Around')):
        w.box(28, y, 584, y + 64, mix((8, 23, 48), .95), mix(BLUE, .43)); w.t(40, y + 9, n + ',  ' + t1, WHITE, TB); w.t(40, y + 32, t2, c); w.btn(452, y + 19, 120, bt)
    w.t(31, 216, 'You can switch later in this window.', DIM); w.end(); return w.im
def c():
    w = W(); w.head(); w.tab(0, 2, True, 'Walk and fly', 'about 19 min'); w.tab(1, 2, False, 'Hearthstone', 'about 11 min')
    w.box(32, 92, 46, 106, (8, 23, 48), mix(BLUE, .8)); w.d.line([(35 * Z, 99 * Z), (38 * Z, 103 * Z), (44 * Z, 94 * Z)], fill=GOLD, width=5)
    w.t(54, 88, 'Go around mobs above my level', WHITE); w.t(290, 88, '(6 min longer)', DIM); w.steps(118, SAFE); w.t(31, 236, '1,840 yards west', WHITE); w.end(); return w.im
P = [('A  Tabs: the safe way is picked first', a(0)), ("A  ... after clicking Risk it", a(1)), ('B  Asks once, before the trip', b()), ('C  One checkbox', c())]
w, h = P[0][1].size; h = int(312 * Z); S = Image.new('RGB', (2 * w + 60, 2 * (h + 70) + 20 + 370), (16, 20, 24)); d = ImageDraw.Draw(S)
for i, (n, im) in enumerate(P):
    x, y = 20 + i % 2 * (w + 20), 12 + i // 2 * (h + 70); d.text((x, y), n, font=ImageFont.truetype(F % 'SemiBold', 38), fill=(240, 240, 240)); S.paste(im.crop((0, 0, w, h)), (x, y + 54))
y = 2 * (h + 70) + 12; d.text((20, y), 'Actual size:  A,  B,  C', font=ImageFont.truetype(F % 'SemiBold', 28), fill=(200, 200, 200))
for i, k in enumerate((1, 2, 3)): S.paste(P[k][1].crop((0, 0, w, h)).resize((w // Z, h // Z), Image.LANCZOS), (20 + i * (w // Z + 40), y + 42))
S.save(sys.argv[2])
