# Rare mark: a crown at noon (user, Dec 1 06:13). On rare elites the crown
# takes the upright feather's place between the gold wings. Gold and silver.
import math
src = open('rare_options2.py').read()
exec(src[:src.index("def scene2(")])

def crown(im, col, dark):
    # Dec 1 06:15: no jewel, and the crown's bottom follows the ring's curve
    C, R = TARGET['c'], TARGET['r']
    x, w, h = C[0], 15, 17
    Rb = R + 0.5                                           # the bottom edge sits on the ring
    def arc_y(px, lift=0): return C[1] - math.sqrt(max(Rb ** 2 - (px - C[0]) ** 2, 0)) - lift
    xs = [x - w + 2 * w * i / 30 for i in range(31)]
    bottom = [(px, arc_y(px)) for px in xs]                # left to right along the ring
    tips = [(x - w, h * 0.62), (x - w * 0.5, h * 0.32), (x, h), (x + w * 0.5, h * 0.32), (x + w, h * 0.62)]
    top = [(px, arc_y(px, lift)) for px, lift in tips]     # points measured up from the curve
    outline = bottom[::-1] + top                           # right-to-left bottom, then the points left-to-right
    outline = [bottom[0]] + top + bottom[::-1][:-1]
    band_top = [(px, arc_y(px, 4)) for px in xs]
    S = lambda p: [(px * SS, py * SS) for px, py in p]
    L = layer(im); d = ImageDraw.Draw(L)
    d.polygon(S(outline), fill=NAVY + (255,), outline=NAVY + (255,), width=int(3.2 * SS))
    balls = [top[0], top[2], top[4]]
    for tx, ty in balls:
        r = 2.6; d.ellipse(((tx - r - 1.2) * SS, (ty - r - 1.2) * SS, (tx + r + 1.2) * SS, (ty + r + 1.2) * SS), fill=NAVY + (255,))
    d.polygon(S(outline), fill=col + (255,))
    d.polygon(S(bottom + band_top[::-1]), fill=dark + (255,))            # curved band
    for tx, ty in balls:
        r = 2.6; d.ellipse(((tx - r) * SS, (ty - r) * SS, (tx + r) * SS, (ty + r) * SS), fill=col + (255,))
    return done(im, L)

GOLD_D, SIL, SIL_D = (196, 128, 0), (214, 222, 236), (140, 150, 168)
def scene4(elite, col, dark, diff='green'):
    im = clean.copy()
    if elite: im = wings(im, TARGET, GOLD)                 # side wings only: the crown is the centre piece
    im = ring(im, TARGET, DIFF[diff], width=3.2, navy=True)
    im = crown(im, col, dark)
    lvl = {'green': '19', 'orange': '26', 'red': '28'}[diff]
    return badge(im, TARGET, DIFF[diff], lvl + ('+' if elite else ''))

def P(im, t, s): return titled(im.resize((shot.size[0] * 2, shot.size[1] * 2), Image.LANCZOS), t, s, (1400, 180, 1830, 560))
grid([P(scene4(False, GOLD, GOLD_D), 'Rare: gold crown', 'Crown on top of the ring'),
      P(scene4(True, GOLD, GOLD_D), 'Rare elite: gold crown', 'Crown between the gold wings'),
      P(scene4(False, SIL, SIL_D), 'Rare: silver crown', 'Stands apart from the gold wings'),
      P(scene4(True, SIL, SIL_D, 'orange'), 'Rare elite: silver crown', 'On an orange-level mob')], 4, 'out_rare_crown.png')
full = scene4(False, GOLD, GOLD_D).crop((40, 100, 943, 390))
out = Image.new('RGBA', (full.size[0], full.size[1] + 36), (8, 12, 22, 255)); out.alpha_composite(full, (0, 36))
ImageDraw.Draw(out).text((12, 6), 'Actual size: rare target, gold crown', font=ImageFont.truetype(FS, 22), fill=GOLD)
out.save('out_rare_crown_actual.png')
print('ok')
