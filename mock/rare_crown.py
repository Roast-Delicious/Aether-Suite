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
    if JEWEL:   # Dec 1 06:18: a navy jewel in the middle of the band
        jx, jy = x, arc_y(x, 2.4); r = 2.9
        d.ellipse(((jx - r - 1.1) * SS, (jy - r - 1.1) * SS, (jx + r + 1.1) * SS, (jy + r + 1.1) * SS), fill=NAVY + (255,))
        d.ellipse(((jx - r) * SS, (jy - r) * SS, (jx + r) * SS, (jy + r) * SS), fill=(30, 58, 104, 255))
        d.ellipse(((jx - r * 0.55) * SS, (jy - r * 0.75) * SS, (jx + r * 0.05) * SS, (jy - r * 0.15) * SS), fill=(110, 160, 225, 255))   # glint
    return done(im, L)

JEWEL = False

# Dec 1 06:16: flat art, navy and gold (like the waypoint star: navy disc,
# gold ring). A: navy crown with a gold outline and gold ball tips.
# B: gold crown with a navy band and navy edge.
def crown_flat(im, style):
    C, R = TARGET['c'], TARGET['r']
    x, w, h = C[0], 15, 17
    Rb = R + 0.5
    def arc_y(px, lift=0): return C[1] - math.sqrt(max(Rb ** 2 - (px - C[0]) ** 2, 0)) - lift
    xs = [x - w + 2 * w * i / 30 for i in range(31)]
    bottom = [(px, arc_y(px)) for px in xs]
    tips = [(x - w, h * 0.62), (x - w * 0.5, h * 0.32), (x, h), (x + w * 0.5, h * 0.32), (x + w, h * 0.62)]
    top = [(px, arc_y(px, lift)) for px, lift in tips]
    outline = [bottom[0]] + top + bottom[::-1][:-1]
    band_top = [(px, arc_y(px, 4.5)) for px in xs]
    band_lo = [(px, arc_y(px, 2.2)) for px in xs]           # B's band sits above the ring's own edge
    band_hi = [(px, arc_y(px, 6.2)) for px in xs]
    S = lambda p: [(px * SS, py * SS) for px, py in p]
    L = layer(im); d = ImageDraw.Draw(L)
    balls = [top[0], top[2], top[4]]
    if style == 'A':
        body, edge, band = NAVY, GOLD, GOLD
    else:
        body, edge, band = GOLD, NAVY, NAVY
    # edge first (wider), then the body inset
    d.polygon(S(outline), fill=edge + (255,), outline=edge + (255,), width=int(3.4 * SS))
    for tx, ty in balls:
        r = 3.0; d.ellipse(((tx - r - 1.4) * SS, (ty - r - 1.4) * SS, (tx + r + 1.4) * SS, (ty + r + 1.4) * SS), fill=edge + (255,))
    cx = sum(px for px, _ in outline) / len(outline); cy = sum(py for _, py in outline) / len(outline)
    inset = [(cx + (px - cx) * 0.84, cy + (py - cy) * 0.80) for px, py in outline]    # body inside the edge
    d.polygon(S(inset if style == 'A' else outline), fill=body + (255,))
    if style == 'A':
        d.line(S([(px, arc_y(px, 5.5)) for px in xs[3:-3]]), fill=band + (255,), width=int(1.6 * SS))   # gold band line
        for tx, ty in balls:
            r = 2.4; d.ellipse(((tx - r) * SS, (ty - r) * SS, (tx + r) * SS, (ty + r) * SS), fill=GOLD + (255,))
    else:
        d.polygon(S(band_lo + band_hi[::-1]), fill=band + (255,))            # navy band
        for tx, ty in balls:
            r = 2.4; d.ellipse(((tx - r) * SS, (ty - r) * SS, (tx + r) * SS, (ty + r) * SS), fill=GOLD + (255,))
    return done(im, L)

def scene5(elite, style, diff='green'):
    im = clean.copy()
    if elite: im = wings(im, TARGET, GOLD)
    im = ring(im, TARGET, DIFF[diff], width=3.2, navy=True)
    im = crown_flat(im, style)
    lvl = {'green': '19', 'orange': '26', 'red': '28'}[diff]
    return badge(im, TARGET, DIFF[diff], lvl + ('+' if elite else ''))

def P(im, t, s): return titled(im.resize((shot.size[0] * 2, shot.size[1] * 2), Image.LANCZOS), t, s, (1400, 180, 1830, 560))
grid([P(scene5(False, 'A'), 'A  Navy crown, gold edge', 'Rare'),
      P(scene5(True, 'A'), 'A  Navy crown, gold edge', 'Rare elite: between the gold wings'),
      P(scene5(False, 'B'), 'B  Gold crown, navy band', 'Rare'),
      P(scene5(True, 'B', 'orange'), 'B  Gold crown, navy band', 'Rare elite, orange level')], 4, 'out_rare_crown_flat.png')
full = scene5(False, 'A').crop((40, 100, 943, 390))
out = Image.new('RGBA', (full.size[0], full.size[1] + 36), (8, 12, 22, 255)); out.alpha_composite(full, (0, 36))
ImageDraw.Draw(out).text((12, 6), 'Actual size: rare target, navy crown with gold edge', font=ImageFont.truetype(FS, 22), fill=GOLD)
out.save('out_rare_crown_flat_actual.png')
print('ok')

# Dec 1 06:18: the curved gold crown (06:15) with a navy jewel
JEWEL = True
GOLD_D = (196, 128, 0)
def scene6(elite, diff='green'):
    im = clean.copy()
    if elite: im = wings(im, TARGET, GOLD)
    im = ring(im, TARGET, DIFF[diff], width=3.2, navy=True)
    im = crown(im, GOLD, GOLD_D)
    lvl = {'green': '19', 'orange': '26', 'red': '28'}[diff]
    return badge(im, TARGET, DIFF[diff], lvl + ('+' if elite else ''))
grid([P(scene6(False), 'Rare', 'Gold crown, navy jewel'),
      P(scene6(True), 'Rare elite', 'Crown between the gold wings'),
      P(scene6(False, 'red'), 'Rare, red level', ''),
      P(scene6(True, 'orange'), 'Rare elite, orange level', '')], 4, 'out_rare_crown_jewel.png')
full = scene6(False).crop((40, 100, 943, 390))
out = Image.new('RGBA', (full.size[0], full.size[1] + 36), (8, 12, 22, 255)); out.alpha_composite(full, (0, 36))
ImageDraw.Draw(out).text((12, 6), 'Actual size: rare target, gold crown with jewel', font=ImageFont.truetype(FS, 22), fill=GOLD)
out.save('out_rare_crown_jewel_actual.png')
print('ok2')
