# Armor display, round 8 (user Dec 2 17:29: "your armor pieces do not match on
# both sides... the figure looks almost hunched over... make sure each of the
# pieces of armor tracked by Blizzard shows up"). The body is now the clean
# side of the traced reference figure (the side away from the quiver) mirrored,
# so both sides match and the shoulders sit level; the bow and quiver are laid
# back on from the trace. Pieces follow Blizzard's 11 durability slots
# (INVENTORY_ALERT_STATUS_SLOTS): Head, Shoulders, Chest, Waist, Legs, Feet,
# Wrists, Hands, Weapon (main hand), Shield (off hand), Ranged.
import math, inspect, numpy as np, cv2, importlib.util
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/Aether-Suite/'
spec = importlib.util.spec_from_file_location('d4', R + 'mock/durability4.py'); d4 = importlib.util.module_from_spec(spec); spec.loader.exec_module(d4)
S, PAD, Wp, Hp, COND, cond = d4.S, d4.PAD, d4.Wp, d4.Hp, d4.COND, d4.cond
V, AX = 1.5, 186                       # trace-view coords (360x760) -> mask (540x1140); body centre line
M0 = np.asarray(Image.open(R + 'refs/durability_ref3_mask.png')) > 127
H0, W0 = M0.shape
yy0, xx0 = np.mgrid[0:H0, 0:W0]; XV, YV = xx0 / V, yy0 / V
XF = AX + np.abs(XV - AX)               # folded: both sides share one set of piece shapes
def poly(pts, fold=False):
    im = Image.new('L', (W0, H0), 0); ImageDraw.Draw(im).polygon([(x * V, y * V) for x, y in pts], fill=255)
    m = np.asarray(im) > 0
    return (m | m[:, ::-1][:, :] if False else m)
def fpoly(pts):                          # a shape on the right half, mirrored to the left
    m = poly(pts); mir = np.zeros_like(m); src = np.arange(W0); dst = np.round(2 * AX * V - src).astype(int)
    ok = (dst >= 0) & (dst < W0); mir[:, dst[ok]] = m[:, src[ok]]; return m | mir
# body: the right half (no quiver) without the bow's top limb, mirrored
bowtop = poly([(244, 0), (320, 0), (320, 146), (246, 146)]) | poly([(240, 0), (262, 0), (262, 120), (240, 120)])
half = M0 & (XV >= AX) & ~bowtop
mir = np.zeros_like(half); src = np.arange(W0); dst = np.round(2 * AX * V - src).astype(int); ok = (dst >= 0) & (dst < W0)
mir[:, dst[ok]] = half[:, src[ok]]
BODY = half | mir
BODY = cv2.morphologyEx(BODY.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) > 0
SPIKES = fpoly([(250, 156), (306, 126), (290, 164)]) | fpoly([(298, 196), (338, 214), (300, 222)])
BODY = BODY | SPIKES
# the bow (from the trace: top limb over the right shoulder, bottom limb by the left leg) and the quiver
def bow_mask():
    # a clean recurve slung across the back, as in the reference: top limb up
    # past the right shoulder, bottom limb out by the left leg; the string runs tip to tip
    im = Image.new('L', (W0, H0), 0); d = ImageDraw.Draw(im)
    P0, C, P1 = np.array([286., 16.]), np.array([262., 336.]), np.array([40., 612.])
    pts = [((1 - u) ** 2 * P0 + 2 * (1 - u) * u * C + u * u * P1, u) for u in np.linspace(0, 1, 160)]
    for (x, y), u in pts:
        r = (3.0 + 5.2 * math.sin(math.pi * u) ** 0.6) * V
        d.ellipse([x * V - r, y * V - r, x * V + r, y * V + r], fill=255)
    d.line([(286 * V, 16 * V), (276 * V, 24 * V)], fill=255, width=int(4 * V))      # recurve tips
    d.line([(40 * V, 612 * V), (50 * V, 620 * V)], fill=255, width=int(4 * V))
    d.line([(P0[0] * V, P0[1] * V), (P1[0] * V, P1[1] * V)], fill=255, width=max(1, int(1.1 * V)))
    return np.asarray(im) > 0
RANGED = bow_mask() & ~BODY
def quiver_mask():
    # slung behind the left shoulder: a slanted tube and a few fletched arrows above it
    im = Image.new('L', (W0, H0), 0); d = ImageDraw.Draw(im)
    tube = [(84, 104), (106, 92), (150, 176), (128, 188)]
    d.polygon([(x * V, y * V) for x, y in tube], fill=255)
    for bx, by, tx, ty in ((96, 120, 58, 52), (104, 116, 76, 42), (112, 114, 96, 40)):
        d.line([(bx * V, by * V), (tx * V, ty * V)], fill=255, width=int(5 * V))
        ang = math.atan2(ty - by, tx - bx); nx, ny = -math.sin(ang) * 1.5, math.cos(ang) * 1.5
        d.polygon([((tx + nx * 5) * V, (ty + ny * 5) * V), ((tx - nx * 5) * V, (ty - ny * 5) * V),
                   ((tx - (tx - bx) * 0.35) * V, (ty - (ty - by) * 0.35) * V)], fill=255)
    return np.asarray(im) > 0
QUIVER = quiver_mask() & ~BODY
# melee: main hand sword held point-down in the right hand, off hand dagger reverse-grip along the left forearm
MAIN = poly([(306, 402), (313, 402), (314, 452), (307, 452)]) | poly([(294, 452), (326, 448), (327, 455), (295, 459)]) \
     | poly([(301, 458), (320, 455), (337, 596), (331, 618), (320, 604)])
OFF = poly([(62, 404), (70, 402), (73, 428), (65, 430)]) | poly([(44, 404), (74, 396), (76, 402), (46, 410)]) \
    | poly([(48, 403), (63, 399), (42, 318), (32, 310), (31, 326)])
# body pieces (right-half shapes, mirrored); later ones win
REG = [('chest', fpoly([(186, 160), (258, 160), (258, 322), (186, 322)])),
       ('waist', fpoly([(186, 318), (254, 318), (256, 372), (186, 372)])),
       ('legs', fpoly([(186, 372), (276, 372), (290, 656), (186, 656)])),
       ('feet', fpoly([(186, 652), (330, 652), (330, 760), (186, 760)])),
       ('arms', fpoly([(238, 246), (345, 246), (345, 302), (250, 302)])),
       ('wrists', fpoly([(250, 298), (350, 298), (350, 374), (254, 374)])),
       ('hands', fpoly([(274, 370), (350, 370), (350, 470), (276, 470)])),
       ('shoulders', fpoly([(222, 138), (322, 132), (334, 254), (248, 258), (228, 206)])),
       ('head', (((XV - AX) / 46) ** 2 + ((YV - 118) / 74) ** 2) <= 1)]
lab = np.zeros((H0, W0), np.int32)
for i, (n, m) in enumerate(REG): lab[m & BODY] = i + 1
for _ in range(80):                       # stray bits of the body take their nearest piece
    if not (BODY & (lab == 0)).any(): break
    g = cv2.dilate(lab.astype(np.float32), np.ones((3, 3), np.uint8)).astype(np.int32)
    lab = np.where(BODY & (lab == 0), g, lab)
ys, xs = np.where(BODY | QUIVER | RANGED | MAIN | OFF); y0, y1 = ys.min(), ys.max()
sc = 70 * S / (y1 - y0); ox = Wp / 2 - AX * V * sc; oy = PAD * S - y0 * sc
A = np.float32([[sc, 0, ox], [0, sc, oy]])
def place(a):
    m = cv2.warpAffine(a.astype(np.float32), A, (Wp, Hp), flags=cv2.INTER_LINEAR)
    m = cv2.GaussianBlur(m, (0, 0), 0.25 * S); return np.clip((m - 0.5) * 4 + 0.5, 0, 1)
MS = {n: place(lab == i + 1) for i, (n, _) in enumerate(REG)}
EXTRA = np.clip(MS.pop('arms') + place(QUIVER), 0, 1)
MS['ranged'] = place(RANGED); MS['mainhand'] = place(MAIN); MS['offhand'] = place(OFF)
ALL = np.clip(place(BODY | RANGED | QUIVER | MAIN | OFF), 0, 1)
P_ORDER = ['ranged', 'legs', 'feet', 'waist', 'chest', 'wrists', 'hands', 'shoulders', 'head', 'mainhand', 'offhand']
d4.MS, d4.ALL, d4.EXTRA, d4.STR, d4.P_ORDER = MS, ALL, EXTRA, np.zeros((Hp, Wp), np.float32), P_ORDER
fx = (AX * V * sc + ox) / S - PAD; fy = (150 * V * sc + oy) / S - PAD
src = inspect.getsource(d4.render)
src = src.replace("['weapon', 'legs', 'feet', 'hands', 'waist', 'chest', 'shoulders', 'head']", 'P_ORDER')
src = src.replace('for ex in (21.3, 24.7):', 'for ex in (%.2f, %.2f):' % (fx - 1.6, fx + 1.6)).replace('8.3', '%.2f' % fy)
src = src.replace("cols.append(COND[conds[part]])", "cols.append((92, 100, 116) if conds[part] == 'good' else COND[conds[part]])")
src = src.replace('ys, xs = np.where(MS[part] > 0.5); px, py = xs.mean(), ys.mean()',
                  'ys, xs = np.where(MS[part] > 0.5); k_ = xs > xs.mean() if (xs.max() - xs.min()) > 16 * S else xs >= 0; px, py = xs[k_].mean(), ys[k_].mean()')
src = src.replace('math.cos(a) * dist * S * 1.5', 'math.cos(a) * dist * S * 0.4').replace('math.sin(a) * dist * S * 0.7', 'math.sin(a) * dist * S * 0.55')
src = src.replace('x = (23 + sx * 17', 'x = (%.2f + sx * 17' % fx)
exec(src, d4.__dict__); render = d4.render
SLOTS = [('Head', 'head'), ('Shoulders', 'shoulders'), ('Chest', 'chest'), ('Wrists', 'wrists'), ('Hands', 'hands'), ('Waist', 'waist'),
         ('Legs', 'legs'), ('Feet', 'feet'), ('Main hand', 'mainhand'), ('Off hand', 'offhand'), ('Ranged', 'ranged')]
def card(pct):
    conds = {k: cond(v) for k, v in pct.items()}; W_, H_, SS = 272, 190, 3
    im = Image.new('RGBA', (W_ * SS, H_ * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W_ * SS - 1, H_ * SS - 1], 8 * SS, fill=(255, 176, 0, 255))
    d.rounded_rectangle([1.5 * SS, 1.5 * SS, W_ * SS - 1.5 * SS, H_ * SS - 1.5 * SS], 7 * SS, fill=(14, 26, 48, 245))
    fb, fr = ImageFont.truetype(d4.FB, 14 * SS), ImageFont.truetype(d4.FR, 12 * SS)
    d.text((12 * SS, 9 * SS), 'Armor', font=fb, fill=(255, 176, 0, 255))
    avg = round(sum(pct.values()) / len(pct)); broken = [n for n, k_ in SLOTS if pct[k_] <= 0]
    tag = 'Average %d%%  ·  %s' % (avg, ('%d broken' % len(broken)) if broken else 'nothing broken')
    l, tt, r, b = d.textbbox((0, 0), tag, font=fr); d.text(((W_ - 12) * SS - (r - l), 11 * SS), tag, font=fr, fill=(200, 206, 220, 255))
    d.line([(12 * SS, 32 * SS), ((W_ - 12) * SS, 32 * SS)], fill=(77, 166, 255, 110), width=SS)
    for i, (name, k_) in enumerate(SLOTS):
        col = COND[conds[k_]]; cx = 12 if i < 6 else 140; cy_ = 40 + (i % 6) * 19
        d.ellipse([cx * SS, (cy_ + 4) * SS, (cx + 8) * SS, (cy_ + 12) * SS], fill=col + (255,))
        d.text(((cx + 13) * SS, cy_ * SS), name, font=fr, fill=(210, 216, 228, 255))
        v = 'broken' if pct[k_] <= 0 else '%d%%' % pct[k_]
        l, tt, r, b = d.textbbox((0, 0), v, font=fr); d.text(((cx + 116) * SS - (r - l), cy_ * SS), v, font=fr, fill=col + (255,))
    d.text((12 * SS, 160 * SS), 'Repair at any blacksmith or armor vendor.', font=ImageFont.truetype(d4.FR, 11 * SS), fill=(150, 160, 180, 255))
    return im.crop((0, 0, W_ * SS, 182 * SS)).resize((W_, 182), Image.LANCZOS)
if __name__ == '__main__':
    du, CW, CH = d4.du, d4.CW, d4.CH
    font = ImageFont.truetype(d4.FB, 17); small = ImageFont.truetype(d4.FB, 15)
    ok = {k: 90 for _, k in SLOTS}
    states = [('Normal', ok), ('Worn wrists', dict(ok, wrists=40)), ('Damaged boots', dict(ok, feet=15)), ('Damaged bow', dict(ok, ranged=12)),
              ('Broken gloves', dict(ok, hands=0)), ('Broken sword', dict(ok, mainhand=0)),
              ('Several pieces', dict(ok, feet=15, ranged=12, hands=0, legs=40, offhand=20))]
    SAMPLE = states[-1][1]; CARD = card(SAMPLE); frames = []
    refn = Image.open(R + 'refs/durability_ref3.png').convert('RGB').crop((50, 130, 230, 510))
    for i in range(24):
        t = i / 24; tiles = []
        for name, pct in states:
            big = render(t, pct).crop((PAD * S - 40, 4 * S, Wp - PAD * S + 40, Hp - 6 * S)).resize((246, 330), Image.LANCZOS)
            tl = Image.new('RGBA', (big.width, big.height + 28), (16, 18, 24, 255)); tl.alpha_composite(big, (0, 0))
            _d = ImageDraw.Draw(tl); _w = _d.textlength(name, font=font); _d.text((big.width / 2 - _w / 2, big.height + 4), name, font=font, fill=(235, 236, 240, 255))
            tiles.append(tl)
        rr = refn.resize((round(refn.width * 330 / refn.height), 330), Image.LANCZOS)
        top = Image.new('RGB', (rr.width + 20 + sum(x.width + 8 for x in tiles) + 10, tiles[0].height + 40), (12, 13, 17))
        top.paste(rr, (10, 30)); x = rr.width + 20
        for tl in tiles: top.paste(tl.convert('RGB'), (x, 30)); x += tl.width + 8
        ImageDraw.Draw(top).text((10, 6), 'Your reference, then the figure close up. Fine pieces stay dark; worn glow gold, damaged burn orange, broken burn red.', font=small, fill=(220, 222, 230))
        g = du.BASE.copy()
        spr = render(t, SAMPLE).resize((round(CW * 1.2), round(CH * 1.2)), Image.LANCZOS)
        g.alpha_composite(spr, (154 - round(PAD * 1.2), 140 - spr.height + round(PAD * 1.2)))
        gz = g.convert('RGB'); z = gz.crop((90, 0, 420, 205)).resize((660, 410), Image.LANCZOS)
        bottom = Image.new('RGB', (top.width, max(gz.height, z.height) + 44), (12, 13, 17))
        bottom.paste(gz, (10, 34)); bottom.paste(z, (gz.width + 30, 34))
        bottom.paste(Image.alpha_composite(Image.new('RGBA', CARD.size, (12, 13, 17, 255)), CARD).convert('RGB'), (gz.width + z.width + 60, 60))
        ImageDraw.Draw(bottom).text((10, 8), 'In game: actual size, then 2x, and the hover card for "Several pieces".', font=small, fill=(220, 222, 230))
        sheet = Image.new('RGB', (top.width, top.height + bottom.height), (12, 13, 17))
        sheet.paste(top, (0, 0)); sheet.paste(bottom, (0, top.height)); frames.append(sheet)
    frames[0].save(R + 'mock/out_durability_slots.gif', save_all=True, append_images=frames[1:], duration=83, loop=0)
    frames[4].save('/tmp/d6.png'); print(frames[0].size)
