# Armor display, round 7 (user Dec 2: "can you at least replicate the stance,
# outline?"). The figure's outline is traced straight from the "Normal" figure
# in refs/durability_ref3.png (edge trace, refs/durability_ref3_mask.png), then
# split into slot pieces; rendering is round 6's (durability4): fine pieces
# stay dark with a steel edge, worn glow gold, damaged burn orange, broken red.
import math, inspect, numpy as np, cv2, importlib.util
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/Aether-Suite/'
spec = importlib.util.spec_from_file_location('d4', R + 'mock/durability4.py'); d4 = importlib.util.module_from_spec(spec); spec.loader.exec_module(d4)
S, PAD, Wp, Hp = d4.S, d4.PAD, d4.Wp, d4.Hp
M0 = np.asarray(Image.open(R + 'refs/durability_ref3_mask.png'), np.float32) / 255     # 540x1140, 1.5x the 360x760 trace view
REF = np.asarray(Image.open(R + 'refs/durability_ref3.png').convert('L'))[130:510, 50:230]
REF = cv2.resize(REF, (540, 1140), interpolation=cv2.INTER_CUBIC).astype(np.float32)
ys, xs = np.where(M0 > 0.5); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
sc = 70 * S / (y1 - y0)                                  # figure 70 design units tall
ox = Wp / 2 - (x0 + x1) / 2 * sc; oy = PAD * S - y0 * sc
A = np.float32([[sc, 0, ox], [0, sc, oy]])
def place(a): return cv2.warpAffine(a, A, (Wp, Hp), flags=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR)
V = 1.5   # trace-view coords to mask coords
def poly(pts):
    im = Image.new('L', (540, 1140), 0); ImageDraw.Draw(im).polygon([(x * V, y * V) for x, y in pts], fill=255); return np.asarray(im) > 0
def ellm(cx, cy, rx, ry):
    yy, xx = np.mgrid[0:1140, 0:540]; return ((xx / V - cx) / rx) ** 2 + ((yy / V - cy) / ry) ** 2 <= 1
# region labels, later ones win
L = np.zeros((1140, 540), np.int8)
REG = [('chest', [poly([(118, 175), (262, 175), (262, 330), (118, 330)])]),
       ('waist', [poly([(112, 318), (268, 318), (272, 470), (180, 505), (108, 470)])]),
       ('legs', [poly([(98, 470), (280, 470), (284, 662), (96, 662)])]),
       ('feet', [poly([(60, 656), (320, 656), (320, 760), (60, 760)])]),
       ('arms', [poly([(20, 238), (122, 238), (118, 372), (20, 380)]), poly([(254, 238), (340, 238), (340, 378), (258, 372)])]),
       ('shoulders', [poly([(45, 140), (152, 158), (138, 252), (50, 252)]), poly([(225, 148), (318, 138), (325, 252), (240, 252)])]),
       ('hands', [poly([(15, 372), (96, 366), (98, 456), (15, 456)]), poly([(266, 370), (340, 370), (340, 462), (264, 462)])]),
       ('head', [ellm(185, 120, 47, 74)]),
       ('quiver', [poly([(48, 88), (142, 82), (147, 146), (96, 172), (52, 166)])]),
       ('weapon', [poly([(244, 12), (308, 12), (308, 172), (270, 176), (246, 122)]), poly([(32, 458), (104, 458), (100, 628), (32, 628)])])]
NAMES = [n for n, _ in REG]
for i, (n, ms) in enumerate(REG):
    for m in ms: L[m] = i + 1
inside = M0 > 0.5
# unlabelled bits of the figure take their nearest labelled piece
lab = np.where(inside, L, 0).astype(np.int32)
for _ in range(60):
    if not (inside & (lab == 0)).any(): break
    grown = cv2.dilate(lab.astype(np.float32), np.ones((3, 3), np.uint8)).astype(np.int32)
    lab = np.where(inside & (lab == 0), grown, lab)
MS = {}
for i, n in enumerate(NAMES):
    m = place(((lab == i + 1) & inside).astype(np.float32))
    MS[n] = np.clip((m - 0.5) * 4 + 0.5, 0, 1)
ALL = np.clip(place(M0), 0, 1); ALL = np.clip((ALL - 0.5) * 4 + 0.5, 0, 1)
EXTRA = np.clip(MS.pop('arms') + MS.pop('quiver'), 0, 1)
# faint trim: the reference's lit edges, kept as hairlines on the dark fill
edges = cv2.Canny(REF.astype(np.uint8), 60, 140).astype(np.float32) / 255 * (M0 > 0.5)
TRIM = np.clip(place(cv2.GaussianBlur(edges, (0, 0), 0.8)) * 1.6, 0, 1) * cv2.erode(ALL, np.ones((5, 5), np.uint8))
d4.MS, d4.ALL, d4.EXTRA, d4.STR = MS, ALL, EXTRA, TRIM * 0.35   # STR is drawn as a light hairline layer
# eyes: the hood's face in the traced figure
fx = ((185 * V) * sc + ox) / S - PAD; fy = ((150 * V) * sc + oy) / S - PAD
src = inspect.getsource(d4.render).replace('for ex in (21.3, 24.7):', 'for ex in (%.2f, %.2f):' % (fx - 1.6, fx + 1.6)).replace('8.3', '%.2f' % fy).replace("cols.append(COND[conds[part]])", "cols.append((92, 100, 116) if conds[part] == 'good' else COND[conds[part]])")
src = src.replace('ys, xs = np.where(MS[part] > 0.5); px, py = xs.mean(), ys.mean()', 'ys, xs = np.where(MS[part] > 0.5); k_ = xs > xs.mean() if (xs.max() - xs.min()) > 30 * S else xs >= 0; px, py = xs[k_].mean(), ys[k_].mean()')
src = src.replace('math.cos(a) * dist * S * 1.5', 'math.cos(a) * dist * S * 0.4').replace('math.sin(a) * dist * S * 0.7', 'math.sin(a) * dist * S * 0.55')
exec(src, d4.__dict__); render = d4.render
if __name__ == '__main__':
    COND, cond, card, du = d4.COND, d4.cond, d4.card, d4.du
    CW, CH = d4.CW, d4.CH
    font = ImageFont.truetype(d4.FB, 18); small = ImageFont.truetype(d4.FB, 15)
    ok = {k: 90 for k in d4.SAMPLE}
    states = [('Normal', ok), ('Damaged boots', dict(ok, feet=15)), ('Damaged bow', dict(ok, weapon=12)),
              ('Broken gloves', dict(ok, hands=0)), ('Several pieces', dict(ok, feet=15, weapon=12, hands=0, legs=40))]
    SAMPLE = dict(ok, feet=15, weapon=12, hands=0, legs=40)
    CARD = card(SAMPLE); frames = []
    refn = Image.open(R + 'refs/durability_ref3.png').convert('RGB').crop((50, 130, 230, 510))
    for i in range(24):
        t = i / 24; tiles = []
        for name, pct in states:
            big = render(t, pct).resize((CW * 3, CH * 3), Image.LANCZOS)
            tl = Image.new('RGBA', (big.width, big.height + 30), (16, 18, 24, 255)); tl.alpha_composite(big, (0, 0))
            _d = ImageDraw.Draw(tl); _w = _d.textlength(name, font=font); _d.text((big.width / 2 - _w / 2, big.height + 4), name, font=font, fill=(235, 236, 240, 255))
            tiles.append(tl)
        rr = refn.resize((round(refn.width * tiles[0].height / refn.height * 0.92), round(tiles[0].height * 0.92)), Image.LANCZOS)
        top = Image.new('RGB', (rr.width + 20 + sum(x.width for x in tiles) + 10 * len(tiles) + CARD.width + 30, tiles[0].height + 40), (12, 13, 17))
        top.paste(rr, (10, 30)); x = rr.width + 30
        for tl in tiles: top.paste(tl.convert('RGB'), (x, 30)); x += tl.width + 10
        top.paste(Image.alpha_composite(Image.new('RGBA', CARD.size, (12, 13, 17, 255)), CARD).convert('RGB'), (x + 10, 60))
        ImageDraw.Draw(top).text((10, 6), 'Your reference, then the traced outline (3x). Fine pieces stay dark; worn glow gold, damaged burn orange, broken burn red.', font=small, fill=(220, 222, 230))
        g = du.BASE.copy()
        spr = render(t, SAMPLE).resize((round(CW * 1.2), round(CH * 1.2)), Image.LANCZOS)
        g.alpha_composite(spr, (154 - round(PAD * 1.2), 140 - spr.height + round(PAD * 1.2)))
        gz = g.convert('RGB'); z = gz.crop((90, 0, 420, 205)).resize((660, 410), Image.LANCZOS)
        bottom = Image.new('RGB', (top.width, max(gz.height, z.height) + 44), (12, 13, 17))
        bottom.paste(gz, (10, 34)); bottom.paste(z, (gz.width + 30, 34))
        ImageDraw.Draw(bottom).text((10, 8), 'In game: actual size, then 2x. Hover it for the card above.', font=small, fill=(220, 222, 230))
        sheet = Image.new('RGB', (top.width, top.height + bottom.height), (12, 13, 17))
        sheet.paste(top, (0, 0)); sheet.paste(bottom, (0, top.height)); frames.append(sheet)
    frames[0].save(R + 'mock/out_durability_traced.gif', save_all=True, append_images=frames[1:], duration=83, loop=0)
    frames[4].save('/tmp/dt.png'); print(frames[0].size)
