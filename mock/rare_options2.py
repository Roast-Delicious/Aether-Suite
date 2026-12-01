# Rare marks, round 2 (user, Dec 1 06:01: likes the idea behind B, "sparkles",
# not the look). Three other takes on "rare = it catches the light":
# E glint sweep (a bright gleam travels around the ring now and then),
# F stardust (fine silver specks drifting around the top of the ring),
# G one shine glint (a single bright star of light on the ring's edge).
import math, random
from PIL import ImageFilter
src = open('elite_frames2.py').read()
exec(src[:src.index("V = [('normal'")])

def glow_dot(L, x, y, r, a):
    g = Image.new('RGBA', L.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.ellipse(((x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS), fill=(255, 255, 255, a))
    return Image.alpha_composite(L, g.filter(ImageFilter.GaussianBlur(r * SS * 0.6)))

def glint(im, ang, size):     # G: one bright star of light: long cross rays, short diagonals, soft glow
    C, R = TARGET['c'], TARGET['r']; a = math.radians(ang)
    x, y = C[0] + math.cos(a) * R, C[1] - math.sin(a) * R
    L = layer(im); L = glow_dot(L, x, y, size * 0.55, 200); d = ImageDraw.Draw(L)
    for rot, length, w in ((0, size, 1.6), (90, size, 1.6), (45, size * 0.45, 1.1), (135, size * 0.45, 1.1)):
        r = math.radians(rot)
        for sgn in (1, -1):
            ex, ey = x + sgn * math.cos(r) * length, y - sgn * math.sin(r) * length
            nx, ny = -math.sin(r) * w, -math.cos(r) * w
            d.polygon([((x + nx) * SS, (y + ny) * SS), (ex * SS, ey * SS), ((x - nx) * SS, (y - ny) * SS)], fill=(255, 255, 255, 240))
    d.ellipse(((x - 2) * SS, (y - 2) * SS, (x + 2) * SS, (y + 2) * SS), fill=(255, 255, 255, 255))
    return done(im, L)

def stardust(im):             # F: fine silver specks around the top of the ring
    C, R = TARGET['c'], TARGET['r']; rnd = random.Random(7)
    L = layer(im)
    for _ in range(26):
        a = math.radians(rnd.uniform(15, 165)); dist = R + rnd.uniform(4, 15)
        x, y = C[0] + math.cos(a) * dist, C[1] - math.sin(a) * dist
        r = rnd.choice((0.7, 0.9, 1.1, 1.5)); al = rnd.randint(120, 255)
        if r >= 1.1: L = glow_dot(L, x, y, r * 2.2, al // 2)
        d = ImageDraw.Draw(L); d.ellipse(((x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS), fill=(232, 238, 248, al))
    return done(im, L)

def sweep(im, ang):           # E: a gleam on the ring itself, fading along its tail
    C, R = TARGET['c'], TARGET['r']; cx, cy, r = C[0] * SS, C[1] * SS, R * SS
    L = layer(im); d = ImageDraw.Draw(L)
    for i in range(30):                                   # tail: 30 degrees behind the head
        t = i / 29; a0 = -(ang - 30 + i)                  # PIL angles go clockwise
        d.arc((cx - r, cy - r, cx + r, cy + r), a0 - 1, a0 + 1, fill=(255, 255, 255, int(40 + 215 * t)), width=int(3.4 * SS))
    a = math.radians(ang); L = glow_dot(L, C[0] + math.cos(a) * R, C[1] - math.sin(a) * R, 6, 210)
    return done(im, L)

def scene2(mark, elite, arg=None):
    im = clean.copy()
    if elite: im = wings(im, TARGET, GOLD, centre=GOLD)
    if mark == 'F': im = stardust(im)
    im = ring(im, TARGET, DIFF['green'], width=3.2, navy=True)
    if mark == 'G': im = glint(glint(im, 42, 13), 128, 7)
    if mark == 'E': im = sweep(im, arg)
    return badge(im, TARGET, DIFF['green'], '19+' if elite else '19')

def P(im, t, s): return titled(im.resize((shot.size[0] * 2, shot.size[1] * 2), Image.LANCZOS), t, s, (1400, 200, 1830, 560))
row1 = [P(scene2('G', False), 'G  One shine glint', 'Rare (it would flash now and then)'),
        P(scene2('G', True), 'G  One shine glint', 'Rare elite: + gold wings'),
        P(scene2('F', False), 'F  Stardust', 'Rare (specks drift and twinkle)'),
        P(scene2('F', True), 'F  Stardust', 'Rare elite: + gold wings')]
row2 = [P(scene2('E', False, 150), 'E  Glint sweep, 1', 'Rare: a gleam runs round the ring'),
        P(scene2('E', False, 60), 'E  Glint sweep, 2', '... every few seconds'),
        P(scene2('E', False, -40), 'E  Glint sweep, 3', '... then the plain ring again'),
        P(scene2('E', True, 60), 'E  Glint sweep', 'Rare elite: + gold wings')]
grid(row1 + row2, 4, 'out_rare_marks2.png')
print('ok')
