# Rare mark: a crown at noon (user, Dec 1 06:13). On rare elites the crown
# takes the upright feather's place between the gold wings. Gold and silver.
src = open('rare_options2.py').read()
exec(src[:src.index("def scene2(")])

def crown(im, col, dark):
    C, R = TARGET['c'], TARGET['r']
    x, base = C[0], C[1] - R + 2.5                     # seated on the ring
    w, h = 15, 17
    L = layer(im); d = ImageDraw.Draw(L)
    pts = [(x - w, base), (x - w, base - h * 0.62), (x - w * 0.5, base - h * 0.32), (x, base - h),
           (x + w * 0.5, base - h * 0.32), (x + w, base - h * 0.62), (x + w, base)]
    S = lambda p: [(px * SS, py * SS) for px, py in p]
    d.polygon(S(pts), fill=NAVY + (255,), outline=NAVY + (255,), width=int(3.2 * SS))
    for tx, ty in ((x - w, base - h * 0.62), (x, base - h), (x + w, base - h * 0.62)):     # ball tips
        r = 2.6; d.ellipse(((tx - r - 1.2) * SS, (ty - r - 1.2) * SS, (tx + r + 1.2) * SS, (ty + r + 1.2) * SS), fill=NAVY + (255,))
    d.polygon(S(pts), fill=col + (255,))
    d.rectangle(((x - w) * SS, (base - 4) * SS, (x + w) * SS, base * SS), fill=dark + (255,))   # band
    for tx, ty in ((x - w, base - h * 0.62), (x, base - h), (x + w, base - h * 0.62)):
        r = 2.6; d.ellipse(((tx - r) * SS, (ty - r) * SS, (tx + r) * SS, (ty + r) * SS), fill=col + (255,))
    d.ellipse(((x - 1.8) * SS, (base - 3.8) * SS, (x + 1.8) * SS, (base - 0.2) * SS), fill=(225, 38, 38, 255))   # jewel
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
