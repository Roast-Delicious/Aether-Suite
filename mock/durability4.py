# Armor display, round 5 (user Dec 2 17:04-17:06, references
# refs/durability_ref.png and refs/durability_ref2.png: "too much detail, but
# the visuals are cool"). The reference's low-profile silhouette style: a dark
# hooded hunter with a bow and quiver, each piece rim-lit in its own
# condition color, wrapped in rising fire in the worst piece's color (like the
# minimap's heat), eyes glowing under the hood, dark shards round a broken
# piece. Condition: good > 50 green, worn 26-50 gold, damaged 1-25 orange,
# broken 0 red. Hover: a short card.
import math, random, numpy as np, cv2, importlib.util
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/Aether-Suite/'
FB = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'; FR = R + 'AetherHub/Media/Fonts/FiraSans-Regular.ttf'
spec = importlib.util.spec_from_file_location('d3', R + 'mock/durability3.py'); d3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(d3)
fs, du = d3.d2.fs, d3.d2.du
COND, RANK, cond, SAMPLE = d3.COND, d3.RANK, d3.cond, d3.SAMPLE
DW, DH, S, PAD = 46, 70, 8, 14
def ell(cx, cy, rx, ry, n=28): return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]
PIECES = {
    'head': [[(23, 0.6), (26.2, 3.2), (28, 7.5), (27.6, 11.4), (25.8, 13.6), (20.2, 13.6), (18.4, 11.4), (18, 7.5), (19.8, 3.2)]],
    'shoulders': [[(11.2, 17.6), (12.6, 13.6), (17.6, 12.8), (19.2, 15), (17.4, 18.6)], [(34.8, 17.6), (33.4, 13.6), (28.4, 12.8), (26.8, 15), (28.6, 18.6)]],
    'chest': [[(18.2, 14), (27.8, 14), (29.4, 18.4), (28.4, 26), (26.6, 31.4), (19.4, 31.4), (17.6, 26), (16.6, 18.4)]],
    'hands': [ell(13.5, 31, 2.4, 3.0), ell(32.5, 31, 2.4, 3.0)],
    'waist': [[(19.2, 31.8), (26.8, 31.8), (27.2, 35), (23, 35.8), (18.8, 35)],
              [(18.2, 35), (22.4, 35.8), (21.6, 43.5), (17.4, 42.2)], [(23.6, 35.8), (27.8, 35), (28.6, 42.2), (24.4, 43.5)]],
    'legs': [[(19, 36.4), (22.6, 37), (22.2, 46), (21.6, 55), (18.9, 55), (18.6, 46)],
             [(23.4, 37), (27, 36.4), (27.4, 46), (27.1, 55), (24.4, 55), (23.8, 46)]],
    'feet': [[(18.6, 55.6), (21.9, 55.6), (22.1, 60.4), (16.4, 60.8), (16.7, 58.6)],
             [(24.1, 55.6), (27.4, 55.6), (29.3, 58.6), (29.6, 60.8), (23.9, 60.4)]],
}
def bow_line(Sc):
    pts = [(33.6 + 4.4 * math.sin(math.pi * u), 11 + 40 * u) for u in [i / 40 for i in range(41)]]
    return [((x + PAD) * Sc, (y + PAD) * Sc) for x, y in pts], [((33.6 + PAD) * Sc, (11 + PAD) * Sc), ((33.6 + PAD) * Sc, (51 + PAD) * Sc)]
QUIVER = [(9.6, 7.2), (12.6, 5.6), (18.4, 15.6), (15.4, 17.4)]
CW, CH = DW + 2 * PAD, DH + 2 * PAD
Wp, Hp = CW * S, CH * S
def mask_of(polys, lines=None, width=0):
    im = Image.new('L', (Wp, Hp), 0); d = ImageDraw.Draw(im)
    for p in polys or []: d.polygon([((x + PAD) * S, (y + PAD) * S) for x, y in p], fill=255)
    if lines: d.line(lines, fill=255, width=width, joint='curve')
    a = cv2.GaussianBlur(np.asarray(im, np.float32) / 255, (0, 0), 0.5 * S)
    return np.clip((a - 0.5) * 6 + 0.5, 0, 1)
MS = {k: mask_of(v) for k, v in PIECES.items()}
arc, string = bow_line(S)
MS['weapon'] = mask_of(None, arc, int(1.8 * S))
# not slots of their own: the forearms (under the gauntlets) and the quiver
EXTRA = np.clip(mask_of([[(12, 18.2), (16, 18.8), (15, 28.4), (12.2, 28.8), (11.2, 23)],
                         [(30, 18.8), (34, 18.2), (34.8, 23), (33.8, 28.8), (31, 28.4)], QUIVER]), 0, 1)
STR = np.zeros((Hp, Wp), np.float32)
_si = Image.new('L', (Wp, Hp), 0); ImageDraw.Draw(_si).line(string, fill=255, width=max(1, int(0.4 * S))); STR = np.asarray(_si, np.float32) / 255
ALL0 = np.clip(sum(MS.values()) + EXTRA, 0, 1)
# one solid silhouette: the small gaps between pieces closed up
ALL = cv2.morphologyEx(ALL0, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(1.6 * S) * 2 + 1,) * 2))
ALL = np.maximum(ALL, ALL0)
yy, xx = np.mgrid[0:Hp, 0:Wp].astype(np.float32)
N1 = fs.tile_noise(Hp * 2, Wp, 3.0 * S / 2, 31); N2 = fs.tile_noise(Hp * 2, Wp, 1.2 * S / 2, 32)
rnd = random.Random(9)
EMBERS = [(rnd.uniform(-1, 1), rnd.uniform(0, 1), rnd.uniform(0.6, 1.4)) for _ in range(16)]
SHARDS = [(rnd.uniform(0, 2 * math.pi), rnd.uniform(6, 10), rnd.uniform(1.2, 2.0), rnd.uniform(0, 6)) for _ in range(5)]
def render(t, pct):
    conds = {k: cond(v) for k, v in pct.items()}
    worst = max(conds.values(), key=RANK.index)
    A = np.array(COND[worst], np.float32); Apale = 0.55 * A + 0.45 * 255
    rgb = np.zeros((Hp, Wp, 3), np.float32); al = np.zeros((Hp, Wp), np.float32)
    def over(m, col):
        m = np.clip(m, 0, 1); rgb[:] = rgb * (1 - m[..., None]) + np.asarray(col, np.float32) * m[..., None]; al[:] = al * (1 - m) + m
    def add(m, col):
        m = np.clip(m, 0, 1); rgb[:] = rgb + np.asarray(col, np.float32) * m[..., None]; al[:] = np.clip(al + m * 0.85, 0, 1)
    # each pixel near the figure takes its nearest piece's color, so the fire
    # and glow round the helm burn the helm's color, and so on
    dist = []; cols = []
    for part in ['weapon', 'legs', 'feet', 'hands', 'waist', 'chest', 'shoulders', 'head']:
        dmap = cv2.distanceTransform((MS[part] < 0.5).astype(np.uint8), cv2.DIST_L2, 5)
        dist.append(dmap); cols.append(COND[conds[part]])
    near = np.argmin(np.stack(dist), axis=0)
    FIELD = np.array(cols, np.float32)[near]
    # round 6 (user 17:11, refs/durability_ref3.png "only the damaged pieces
    # stand out"): fine pieces stay dark, worn ones glow softly, damaged and
    # broken ones burn
    LIGHT = {'good': 0.0, 'worn': 0.45, 'damaged': 1.0, 'broken': 1.0}
    parts_order = ['weapon', 'legs', 'feet', 'hands', 'waist', 'chest', 'shoulders', 'head']
    WT = np.array([LIGHT[conds[p_]] for p_ in parts_order], np.float32)[near]
    # only near the lit piece (the field fades a few px out from it)
    dmin = np.min(np.stack(dist), axis=0)
    WT = WT * np.clip(1 - dmin / (7 * S), 0, 1)
    o1 = int(t * Hp * 2) % (Hp * 2); o2 = int(2 * t * Hp * 2) % (Hp * 2)
    n1 = np.roll(N1, -o1, axis=0)[:Hp]; n2 = np.roll(N2, -o2, axis=0)[:Hp]
    # fire round the whole figure: the outline pulled upward through rising noise
    soft = cv2.GaussianBlur(ALL, (0, 0), 1.2 * S)
    dy = (3.2 + 3.0 * n1) * S; dx = 1.2 * n2 * S
    lick = cv2.remap(soft, xx + dx.astype(np.float32), yy + np.maximum(dy, 0).astype(np.float32), cv2.INTER_LINEAR, borderValue=0)
    heat = np.clip(0.5 + 0.4 * (0.7 * n1 + 0.3 * n2), 0, 1) ** 1.3
    fire = np.clip(lick * (0.35 + 0.75 * heat) - ALL * 0.2, 0, 1)
    glow = cv2.GaussianBlur(ALL, (0, 0), 4 * S) * (1.4 + 0.25 * math.sin(2 * math.pi * 2 * t))
    # each lit piece's own fire: its outline pulled up through the noise
    lit = np.zeros((Hp, Wp), np.float32)
    for k_, part in enumerate(parts_order):
        if LIGHT[conds[part]] > 0: lit = np.maximum(lit, MS[part] * LIGHT[conds[part]])
    soft2 = cv2.GaussianBlur(lit, (0, 0), 0.9 * S)
    lick2 = cv2.remap(soft2, xx + dx.astype(np.float32), yy + np.maximum(dy * 0.8, 0).astype(np.float32), cv2.INTER_LINEAR, borderValue=0)
    fire2 = np.clip(lick2 * (0.4 + 0.8 * heat), 0, 1)
    add(cv2.GaussianBlur(lit, (0, 0), 2.5 * S) * 0.9 * (0.85 + 0.15 * math.sin(2 * math.pi * 2 * t)), FIELD)
    add(np.clip(fire2 * 1.6, 0, 1), FIELD * (1 - heat[..., None] * 0.3) + (0.55 * FIELD + 0.45 * 255) * heat[..., None] * 0.3)
    # the figure: near-black, a faint cool light from above
    body = np.array([16, 18, 24.]) + 22 * np.clip(1 - (yy / Hp), 0, 1)[..., None] * np.array([0.6, 0.7, 1.0])
    over(ALL * 0.97, (12, 14, 18))
    rgb[:] = rgb * (1 - ALL[..., None]) + body * ALL[..., None]
    over(STR * 0.7, (150, 140, 120))
    pulse = 0.85 + 0.15 * math.sin(2 * math.pi * 2 * t)
    for part in ['weapon', 'legs', 'feet', 'hands', 'waist', 'chest', 'shoulders', 'head']:
        m = MS[part]; c = np.array(COND[conds[part]], np.float32)
        # a hairline of dark between pieces, so each one's rim reads
        rgb[:] = rgb * (1 - m[..., None]) + body * m[..., None]; al[:] = al * (1 - m) + m
        rim = np.clip(m - cv2.erode(m, np.ones((int(0.35 * S) * 2 + 1,) * 2, np.uint8)), 0, 1)
        over(rim * 0.35, (58, 64, 76))             # a faint steel seam between pieces
    # the silhouette's outer edge, lit in each piece's color
    edge = np.clip(ALL - cv2.erode(ALL, np.ones((int(0.5 * S) * 2 + 1,) * 2, np.uint8)), 0, 1)
    STEELC = np.array([92, 100, 116.], np.float32)
    over(edge * 0.9, STEELC[None, None] * (1 - WT[..., None]) + FIELD * WT[..., None])
    # a lit piece's own surface glows a little, with a bright rim
    for part in parts_order:
        w_ = LIGHT[conds[part]]
        if w_ <= 0: continue
        m = MS[part]; c = np.array(COND[conds[part]], np.float32)
        over(m * 0.28 * w_ * pulse, c * 0.6)
        rim = np.clip(m - cv2.erode(m, np.ones((int(0.45 * S) * 2 + 1,) * 2, np.uint8)), 0, 1)
        over(rim * w_ * pulse, 0.7 * c + 0.3 * 255)
    # eyes under the hood
    ey = Image.new('L', (Wp, Hp), 0); ed = ImageDraw.Draw(ey)
    for ex in (21.3, 24.7):
        ed.ellipse([((ex - 0.9) + PAD) * S, ((8.3 - 0.5) + PAD) * S, ((ex + 0.9) + PAD) * S, ((8.3 + 0.5) + PAD) * S], fill=255)
    em = cv2.GaussianBlur(np.asarray(ey, np.float32) / 255, (0, 0), 0.35 * S)
    over(em * 0.6, (40, 44, 52))      # just a hint of the hood's dark face
    # embers rising off the figure
    el = Image.new('L', (Wp, Hp), 0); edd = ImageDraw.Draw(el)
    for sx, ph, sp in EMBERS:
        u = (t * sp + ph) % 1
        x = (23 + sx * 17 + 2 * math.sin(2 * math.pi * (u * 2 + ph)) + PAD) * S; y = (58 - 60 * u + PAD) * S
        r = 0.5 * S
        edd.ellipse([x - r, y - r, x + r, y + r], fill=int(255 * math.sin(math.pi * u)))
    add(np.asarray(el, np.float32) / 255 * (WT > 0.3), FIELD * 0.6 + 100)   # embers only off lit pieces
    # broken: dark shards round the broken piece
    for part, cnd in conds.items():
        if cnd != 'broken': continue
        ys, xs = np.where(MS[part] > 0.5); px, py = xs.mean(), ys.mean()
        sl = Image.new('RGBA', (Wp, Hp), (0, 0, 0, 0)); sd = ImageDraw.Draw(sl)
        for a0, dist, size, ph in SHARDS:
            a = a0 + 2 * math.pi * t * 0.25
            x = px + math.cos(a) * dist * S * 1.5; y = py + math.sin(a) * dist * S * 0.7 - 1.2 * S * math.sin(2 * math.pi * t + ph)
            pts = [(x + size * S * math.cos(ph + j * 2.1 + t * 3), y + size * S * 0.8 * math.sin(ph + j * 2.1 + t * 3)) for j in range(3)]
            sd.polygon(pts, fill=(18, 18, 22, 255), outline=COND['broken'] + (255,), width=int(0.45 * S))
        sa = np.asarray(sl, np.float32) / 255; over(sa[..., 3], sa[..., :3] * 255)
    out = np.concatenate([np.clip(rgb, 0, 255), al[..., None] * 255], axis=2).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')
SLOTS = d3.SLOTS
def card(pct):
    conds = {k: cond(v) for k, v in pct.items()}
    W_, H_ = 272, 196; SS = 3
    im = Image.new('RGBA', (W_ * SS, H_ * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W_ * SS - 1, H_ * SS - 1], 8 * SS, fill=(255, 176, 0, 255))
    d.rounded_rectangle([1.5 * SS, 1.5 * SS, W_ * SS - 1.5 * SS, H_ * SS - 1.5 * SS], 7 * SS, fill=(14, 26, 48, 245))
    fb, fr = ImageFont.truetype(FB, 14 * SS), ImageFont.truetype(FR, 12 * SS)
    d.text((12 * SS, 9 * SS), 'Armor', font=fb, fill=(255, 176, 0, 255))
    avg = round(sum(pct.values()) / len(pct))
    broken = [n for n, k_ in SLOTS if pct[k_] <= 0]
    tag = ('%d broken' % len(broken)) if broken else 'nothing broken'
    l, tt, r, b = d.textbbox((0, 0), 'Average %d%%  ·  %s' % (avg, tag), font=fr)
    d.text(((W_ - 12) * SS - (r - l), 11 * SS), 'Average %d%%  ·  %s' % (avg, tag), font=fr, fill=(200, 206, 220, 255))
    d.line([(12 * SS, 32 * SS), ((W_ - 12) * SS, 32 * SS)], fill=(77, 166, 255, 110), width=SS)
    for i, (name, k_) in enumerate(SLOTS):
        col = COND[conds[k_]]
        cx = 12 if i < 4 else 140; cy_ = 40 + (i % 4) * 19
        d.ellipse([cx * SS, (cy_ + 4) * SS, (cx + 8) * SS, (cy_ + 12) * SS], fill=col + (255,))
        d.text(((cx + 13) * SS, cy_ * SS), name, font=fr, fill=(210, 216, 228, 255))
        v = 'broken' if pct[k_] <= 0 else '%d%%' % pct[k_]
        l, tt, r, b = d.textbbox((0, 0), v, font=fr)
        d.text(((cx + 116) * SS - (r - l), cy_ * SS), v, font=fr, fill=col + (255,))
    d.text((12 * SS, 124 * SS), 'Repair at any blacksmith or armor vendor.', font=ImageFont.truetype(FR, 11 * SS), fill=(150, 160, 180, 255))
    return im.resize((W_, H_ - 50), Image.LANCZOS) if False else im.crop((0, 0, W_ * SS, 146 * SS)).resize((W_, 146), Image.LANCZOS)
if __name__ == '__main__':
    font = ImageFont.truetype(FB, 18); small = ImageFont.truetype(FB, 15)
    ok = {k: 90 for k in SAMPLE}
    states = [('Normal', ok), ('Damaged boots', dict(ok, feet=15)), ('Damaged bow', dict(ok, weapon=12)),
              ('Broken gloves', dict(ok, hands=0)), ('Several pieces', dict(ok, feet=15, weapon=12, hands=0, legs=40))]
    SAMPLE = dict(ok, feet=15, weapon=12, hands=0, legs=40)
    CARD = card(SAMPLE)
    frames = []
    for i in range(24):
        t = i / 24
        tiles = []
        for name, pct in states:
            big = render(t, pct).resize((CW * 3, CH * 3), Image.LANCZOS)
            tl = Image.new('RGBA', (big.width, big.height + 30), (16, 18, 24, 255)); tl.alpha_composite(big, (0, 0))
            _d = ImageDraw.Draw(tl); _w = _d.textlength(name, font=font); _d.text((big.width / 2 - _w / 2, big.height + 4), name, font=font, fill=(235, 236, 240, 255))
            tiles.append(tl)
        top = Image.new('RGB', (sum(x.width for x in tiles) + CARD.width + 60, tiles[0].height + 40), (12, 13, 17))
        x = 10
        for tl in tiles: top.paste(tl.convert('RGB'), (x, 30)); x += tl.width + 10
        top.paste(Image.alpha_composite(Image.new('RGBA', CARD.size, (12, 13, 17, 255)), CARD).convert('RGB'), (x + 10, 60))
        ImageDraw.Draw(top).text((10, 6), 'Close up (3x). Fine pieces stay dark; worn ones glow gold, damaged burn orange, broken burn red.', font=small, fill=(220, 222, 230))
        g = du.BASE.copy()
        spr = render(t, SAMPLE).resize((round(CW * 1.2), round(CH * 1.2)), Image.LANCZOS)
        g.alpha_composite(spr, (154 - round(PAD * 1.2), 140 - spr.height + round(PAD * 1.2)))
        gz = g.convert('RGB')
        z = gz.crop((90, 0, 420, 205)).resize((660, 410), Image.LANCZOS)
        bottom = Image.new('RGB', (top.width, max(gz.height, z.height) + 44), (12, 13, 17))
        bottom.paste(gz, (10, 34)); bottom.paste(z, (gz.width + 30, 34))
        ImageDraw.Draw(bottom).text((10, 8), 'In game: actual size, then 2x. Hover it for the card above.', font=small, fill=(220, 222, 230))
        sheet = Image.new('RGB', (top.width, top.height + bottom.height), (12, 13, 17))
        sheet.paste(top, (0, 0)); sheet.paste(bottom, (0, top.height)); frames.append(sheet)
    frames[0].save(R + 'mock/out_durability_silhouette.gif', save_all=True, append_images=frames[1:], duration=83, loop=0)
    frames[4].save('/tmp/dus.png'); print(frames[0].size)
