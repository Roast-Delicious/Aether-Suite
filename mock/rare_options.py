# Rares get their own mark, not wings (user, Dec 1 06:00: "wings for elites
# and rare elites, but what can we do that's more unique?"). Four ideas, each
# as a plain rare and as a rare elite (gold wings + the rare mark). Builds on
# elite_frames2.py (no chevrons, ring in the level color).
import math
src = open('elite_frames2.py').read()
exec(src[:src.index("V = [('normal'")])
SIL, SIL_D = (214, 222, 236), (120, 132, 150)

def star4(d, x, y, r, col, rot=0):
    pts = []
    for i in range(8):
        a = math.radians(rot + i * 45); rr = r if i % 2 == 0 else r * 0.32
        pts.append(((x + math.cos(a) * rr) * SS, (y - math.sin(a) * rr) * SS))
    d.polygon(pts, fill=col + (255,))

def gem(im):          # A: a faceted silver gem at noon
    L = layer(im); d = ImageDraw.Draw(L); C, R = TARGET['c'], TARGET['r']
    x, y = C[0], C[1] - R - 4; w, h = 11, 15
    outer = [(x, y - h), (x + w, y - h * 0.25), (x, y + h * 0.65), (x - w, y - h * 0.25)]
    d.polygon([(px * SS, py * SS) for px, py in outer], fill=NAVY + (255,), outline=NAVY + (255,), width=int(3 * SS))
    k = 0.78; inner = [(x + (px - x) * k, y - h * 0.12 + (py - y + h * 0.12) * k) for px, py in outer]
    d.polygon([(px * SS, py * SS) for px, py in inner], fill=SIL + (255,))
    top = [inner[0], inner[1], (x, y - h * 0.12), inner[3]]               # lighter top facets
    d.polygon([(px * SS, py * SS) for px, py in [inner[0], inner[1], (x, y - h * 0.12)]], fill=(250, 252, 255, 255))
    d.polygon([(px * SS, py * SS) for px, py in [inner[2], inner[3], (x, y - h * 0.12)]], fill=SIL_D + (255,))
    return done(im, L)

def sparkles(im):     # B: four-point silver sparkles around the ring (they'd twinkle in game)
    L = layer(im); d = ImageDraw.Draw(L); C, R = TARGET['c'], TARGET['r']
    for ang, r in ((120, 8), (60, 6), (35, 4.5), (150, 5)):
        a = math.radians(ang); x, y = C[0] + math.cos(a) * (R + 8), C[1] - math.sin(a) * (R + 8)
        star4(d, x, y, r + 2, NAVY); star4(d, x, y, r, SIL)
    return done(im, L)

def halo(im):         # C: a second thin silver ring around the first, with a gap
    L = layer(im); d = ImageDraw.Draw(L); C, R = TARGET['c'], TARGET['r'] + 6
    cx, cy, r = C[0] * SS, C[1] * SS, R * SS
    d.ellipse((cx - r - 1.5 * SS, cy - r - 1.5 * SS, cx + r + 1.5 * SS, cy + r + 1.5 * SS), outline=NAVY + (255,), width=int(4.5 * SS))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=SIL + (255,), width=int(1.8 * SS))
    return done(im, L)

def arcs(im):         # D: silver arc segments circling the ring (slowly turning in game)
    L = layer(im); d = ImageDraw.Draw(L); C, R = TARGET['c'], TARGET['r'] + 6
    cx, cy, r = C[0] * SS, C[1] * SS, R * SS
    for start in (20, 110, 200, 290):
        box = (cx - r, cy - r, cx + r, cy + r)
        d.arc(box, start, start + 45, fill=NAVY + (255,), width=int(5 * SS))
        d.arc(box, start + 2, start + 43, fill=SIL + (255,), width=int(2.4 * SS))
    return done(im, L)

def rare_scene(mark, elite):
    im = clean.copy()
    if elite: im = wings(im, TARGET, GOLD, centre=GOLD)
    if mark is not gem: im = mark(im)
    im = ring(im, TARGET, DIFF['green'], width=3.2, navy=True)
    if mark is gem: im = gem(im)
    return badge(im, TARGET, DIFF['green'], '19+' if elite else '19')

OPTS = [(gem, 'A  Silver gem at noon'), (sparkles, 'B  Silver sparkles'), (halo, 'C  Silver halo ring'), (arcs, 'D  Turning silver arcs')]
panels = []
for elite in (False, True):
    for m, t in OPTS:
        im = rare_scene(m, elite).resize((shot.size[0] * 2, shot.size[1] * 2), Image.LANCZOS)
        panels.append(titled(im, t, 'Rare elite: + gold wings' if elite else 'Rare', (1400, 200, 1830, 560)))
grid(panels, 4, 'out_rare_marks.png')
print('ok')
