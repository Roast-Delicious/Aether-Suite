# Rare mark: gold sparkles heaviest at the bottom of the ring, thinning out
# up both sides until the lowest wing feather (38 degrees above level).
# User, Dec 1 06:10 (06:07 all around was "too much").
import math, random
src = open('rare_options2.py').read()
exec(src[:src.index("def scene2(")])

def golddust(im, seed=7):
    C, R = TARGET['c'], TARGET['r']; rnd = random.Random(seed)
    L = layer(im)
    TOP = 38                                               # the lowest wing feather
    span = 90 + TOP                                        # bottom (270) up to 38 / 142 degrees
    placed = 0
    while placed < 58:
        off = rnd.uniform(-span, span)                     # degrees from the bottom
        if rnd.random() > (1 - abs(off) / span) ** 1.8: continue   # thinner as it rises
        a = 270 + off
        if abs(off) < 17: continue                         # leave the level bubble clear
        placed += 1
        ar = math.radians(a); dist = R + rnd.uniform(3, 13)
        x, y = C[0] + math.cos(ar) * dist, C[1] - math.sin(ar) * dist
        r = rnd.choice((0.8, 1.0, 1.2, 1.5, 1.9)); al = rnd.randint(160, 255)
        g = Image.new('RGBA', L.size, (0, 0, 0, 0))
        if r >= 1.1:
            ImageDraw.Draw(g).ellipse(((x - r * 2.2) * SS, (y - r * 2.2) * SS, (x + r * 2.2) * SS, (y + r * 2.2) * SS), fill=GOLD + (al // 2,))
            L = Image.alpha_composite(L, g.filter(ImageFilter.GaussianBlur(r * SS * 1.3)))
        d = ImageDraw.Draw(L)
        d.ellipse(((x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS), fill=(255, 200, 70, al))
    return done(im, L)

def scene3(elite, diff='green', seed=7):
    im = clean.copy()
    im = golddust(im, seed)                       # behind the wings
    if elite: im = wings(im, TARGET, GOLD, centre=GOLD)
    im = ring(im, TARGET, DIFF[diff], width=3.2, navy=True)
    lvl = {'green': '19', 'orange': '26', 'red': '28'}[diff]
    return badge(im, TARGET, DIFF[diff], lvl + ('+' if elite else ''))

def P(im, t, s): return titled(im.resize((shot.size[0] * 2, shot.size[1] * 2), Image.LANCZOS), t, s, (1400, 200, 1830, 600))
grid([P(scene3(False), 'Rare', 'Heaviest at the bottom, thinning upward'),
      P(scene3(True), 'Rare elite', 'Sparkles fade out where the wings begin'),
      P(scene3(False, 'red', 11), 'Rare, red level', 'The dust stays gold whatever the ring'),
      P(scene3(True, 'orange', 3), 'Rare elite, orange level', 'Specks would drift and twinkle')], 4, 'out_rare_goldfade.png')
full = scene3(False).crop((40, 100, 943, 390))
out = Image.new('RGBA', (full.size[0], full.size[1] + 36), (8, 12, 22, 255)); out.alpha_composite(full, (0, 36))
ImageDraw.Draw(out).text((12, 6), 'Actual size: rare target', font=ImageFont.truetype(FS, 22), fill=GOLD)
out.save('out_rare_goldfade_actual.png')
print('ok')
