# Armor display, round 4 (user Dec 2 17:04, reference refs/durability_ref.png:
# a steel knight in a glowing aura, green/gold/orange/red by condition, red
# shards when something's broken, and a hover card). Wanted: animated, the
# weapon type visible (a bow, for the hunter), each armor piece edged in its
# own condition color, legs visible, everything combined.
# Condition: good > 50% (green), worn 26-50 (gold), damaged 1-25 (orange),
# broken 0 (red). The aura takes the worst piece's color.
import math, random, numpy as np, cv2, importlib.util
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = '/home/claude/Aether-Suite/'
FB = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'; FR = R + 'AetherHub/Media/Fonts/FiraSans-Regular.ttf'
spec = importlib.util.spec_from_file_location('d2', R + 'mock/durability2.py'); d2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(d2)
PIECES, DW, DH, piece_mask, bow = d2.PIECES, d2.DW, d2.DH, d2.piece_mask, d2.bow
COND = {'good': (70, 220, 90), 'worn': (255, 176, 0), 'damaged': (255, 110, 25), 'broken': (235, 40, 40)}
RANK = ['good', 'worn', 'damaged', 'broken']
def cond(p): return 'broken' if p <= 0 else 'damaged' if p <= 25 else 'worn' if p <= 50 else 'good'
SLOTS = [('Head', 'head'), ('Shoulders', 'shoulders'), ('Chest', 'chest'), ('Hands', 'hands'), ('Waist', 'waist'),
         ('Legs', 'legs'), ('Feet', 'feet'), ('Bow', 'weapon')]
SAMPLE = {'head': 23, 'shoulders': 0, 'chest': 88, 'hands': 41, 'waist': 92, 'legs': 47, 'feet': 76, 'weapon': 81}
S = 8                                   # render scale (design px -> pixels)
PAD = 14                                # room round the figure for the aura (design px)
CW, CH = DW + 2 * PAD, DH + 2 * PAD
def masks():
    ms = {k: np.pad(piece_mask(v, S), PAD * S) for k, v in PIECES.items()}
    bw = Image.new('L', (DW * S, DH * S), 0); arc, string = bow(S)
    ImageDraw.Draw(bw).line(arc, fill=255, width=int(2.0 * S), joint='curve')
    ms['weapon'] = np.pad(np.asarray(bw, np.float32) / 255, PAD * S)
    st = Image.new('L', (DW * S, DH * S), 0); ImageDraw.Draw(st).line(string, fill=255, width=max(1, int(0.45 * S)))
    return ms, np.pad(np.asarray(st, np.float32) / 255, PAD * S)
MS, STRING = masks()
Hh, Ww = MS['head'].shape
yy, xx = np.mgrid[0:Hh, 0:Ww].astype(np.float32)
ALL = np.clip(sum(MS.values()), 0, 1)
def steel(m):
    # brushed steel: light at the top of each piece, dark at the bottom, a
    # bright edge on the upper left and a soft highlight band
    ys, xs = np.where(m > 0.5)
    if len(ys) == 0: return np.zeros(m.shape + (3,), np.float32)
    y0, y1 = ys.min(), ys.max(); x0, x1 = xs.min(), xs.max()
    v = np.clip((yy - y0) / max(1, y1 - y0), 0, 1); u = np.clip((xx - x0) / max(1, x1 - x0), 0, 1)
    top, bot = np.array([196, 204, 216.]), np.array([70, 76, 90.])
    c = top[None, None] * (1 - v[..., None]) + bot[None, None] * v[..., None]
    band = np.exp(-((u - 0.32) ** 2) / 0.012) * 0.35
    c = c + 60 * band[..., None]
    edge = np.clip(m - np.roll(np.roll(m, int(1.2 * S), 0), int(1.2 * S), 1), 0, 1)
    c = c + 50 * edge[..., None]
    return np.clip(c, 0, 255)
STEEL = {k: steel(m) for k, m in MS.items()}
rnd = random.Random(5)
WISPS = [(rnd.uniform(0, 2 * math.pi), rnd.uniform(0.85, 1.15), rnd.uniform(0.6, 1.4), rnd.uniform(0, 1)) for _ in range(46)]
SHARDS = [(rnd.uniform(0, 2 * math.pi), rnd.uniform(7, 12), rnd.uniform(1.6, 2.8), rnd.uniform(0, 6)) for _ in range(6)]
def render(t, pct):
    conds = {k: cond(v) for k, v in pct.items()}
    worst = max(conds.values(), key=RANK.index)
    A = np.array(COND[worst], np.float32)
    rgb = np.zeros((Hh, Ww, 3), np.float32); al = np.zeros((Hh, Ww), np.float32)
    def over(m, col):
        m = np.clip(m, 0, 1)
        rgb[:] = rgb * (1 - m[..., None]) + np.asarray(col, np.float32) * m[..., None]; al[:] = al * (1 - m) + m
    def add(m, col):
        m = np.clip(m, 0, 1); rgb[:] = rgb + np.asarray(col, np.float32) * m[..., None]; al[:] = np.clip(al + m, 0, 1)
    pulse = 0.85 + 0.15 * math.sin(2 * math.pi * t * 2)
    # aura: a soft glow round the figure in the worst color
    halo = cv2.GaussianBlur(ALL, (0, 0), 6 * S) * 1.6 * pulse
    add(halo * 0.55, A)
    # swirling wisps on an ellipse round the figure, the back half first
    cx, cy = Ww / 2, (PAD + 33) * S
    rx, ry = 25 * S, 34 * S
    wl = Image.new('L', (Ww, Hh), 0); wd = ImageDraw.Draw(wl)
    for a0, rr, sp, ph in WISPS:
        a = a0 + 2 * math.pi * t * (0.5 + 0.25 * sp)
        x, y = cx + rx * rr * math.cos(a), cy + ry * rr * math.sin(a) * 0.9
        ln = (3 + 3 * sp) * S
        tx, ty = -math.sin(a), math.cos(a) * 0.9
        lift = 2.5 * S * (0.5 + 0.5 * math.sin(2 * math.pi * (t * 2 + ph)))
        wd.line([(x, y - lift), (x - tx * ln, y - ty * ln - lift - 1.2 * S)], fill=int(200 + 55 * math.sin(a0 * 3 + t * 6.28)), width=int(1.2 * S))
    wisp = cv2.GaussianBlur(np.asarray(wl, np.float32) / 255, (0, 0), 0.7 * S)
    back = (yy < cy).astype(np.float32)
    add(wisp * back * 0.9, A * 0.8 + 50)
    # the knight: one dark outline, each piece steel with its own condition rim and glow
    k = int(1.2 * S) * 2 + 1
    over(cv2.dilate(np.clip(ALL + STRING, 0, 1), np.ones((k, k), np.uint8)) * 0.95, (8, 12, 20))
    over(STRING * 0.8, (180, 186, 200))
    for part in ['weapon', 'legs', 'feet', 'hands', 'waist', 'chest', 'shoulders', 'head']:
        m = MS[part]; c = np.array(COND[conds[part]], np.float32)
        over(cv2.dilate(m, np.ones((int(0.45 * S) * 2 + 1,) * 2, np.uint8)), (8, 12, 20))
        if part == 'weapon':
            over(m, (150, 110, 60)); rim_m = m
        else:
            over(m, STEEL[part]) if False else None
            rgb[:] = rgb * (1 - m[..., None]) + STEEL[part] * m[..., None]; al[:] = al * (1 - m) + m
            rim_m = np.clip(m - cv2.erode(m, np.ones((int(0.9 * S) * 2 + 1,) * 2, np.uint8)), 0, 1)
        over(rim_m * (0.85 + 0.15 * pulse), c)                       # the piece's own color, on its edge
        g = np.clip(cv2.GaussianBlur(m, (0, 0), 1.6 * S) - m, 0, 1) * 1.3 * pulse
        add(g * (1 - ALL) * 0.8, c)                                  # and a glow just outside it
    # visor slit, chest ridge, belt buckle
    det = Image.new('L', (Ww, Hh), 0); dd = ImageDraw.Draw(det); o = PAD * S
    dd.line([(19.6 * S + o, 8.4 * S + o), (26.4 * S + o, 8.4 * S + o)], fill=255, width=int(1.1 * S))
    dd.line([(23 * S + o, 15 * S + o), (23 * S + o, 29.5 * S + o)], fill=110, width=int(0.6 * S))
    dd.rectangle([(21.8 * S + o, 33.2 * S + o), (24.2 * S + o, 35.2 * S + o)], fill=255)
    over(np.asarray(det, np.float32) / 255, (10, 14, 22))
    # the front half of the wisps
    add(wisp * (1 - back) * 0.9, A * 0.8 + 50)
    # broken: dark shards floating round the broken piece
    for part, cnd in conds.items():
        if cnd != 'broken': continue
        ys, xs = np.where(MS[part] > 0.5); px, py = xs.mean(), ys.mean()
        sl = Image.new('RGBA', (Ww, Hh), (0, 0, 0, 0)); sd = ImageDraw.Draw(sl)
        for a0, dist, size, ph in SHARDS:
            a = a0 + 2 * math.pi * t * 0.25
            x = px + math.cos(a) * dist * S * 1.4; y = py + math.sin(a) * dist * S * 0.8 - 1.5 * S * math.sin(2 * math.pi * t + ph)
            pts = [(x + size * S * math.cos(ph + j * 2.1 + t * 3), y + size * S * 0.8 * math.sin(ph + j * 2.1 + t * 3)) for j in range(3)]
            sd.polygon(pts, fill=(20, 22, 28, 255), outline=COND['broken'] + (255,), width=int(0.5 * S))
        sa = np.asarray(sl, np.float32) / 255
        over(sa[..., 3], sa[..., :3] * 255)
    out = np.concatenate([np.clip(rgb, 0, 255), al[..., None] * 255], axis=2).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')
def card(pct):
    conds = {k: cond(v) for k, v in pct.items()}
    W_, H_ = 230, 214; SS = 3
    im = Image.new('RGBA', (W_ * SS, H_ * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W_ * SS - 1, H_ * SS - 1], 8 * SS, fill=(255, 176, 0, 255))
    d.rounded_rectangle([1.5 * SS, 1.5 * SS, W_ * SS - 1.5 * SS, H_ * SS - 1.5 * SS], 7 * SS, fill=(14, 26, 48, 245))
    fb, fr = ImageFont.truetype(FB, 14 * SS), ImageFont.truetype(FR, 12 * SS)
    d.text((12 * SS, 9 * SS), 'Armor Durability', font=fb, fill=(255, 176, 0, 255))
    avg = round(sum(pct.values()) / len(pct)); low = min((v, n) for n, k_ in SLOTS for k, v in [(k_, pct[k_])] if v > 0)
    lowname = [n for n, k_ in SLOTS if pct[k_] == low[0]][0]
    broken = [n for n, k_ in SLOTS if pct[k_] <= 0]
    y = 30
    for txt in ('Average: %d%%' % avg, 'Lowest: %d%% (%s)' % (low[0], lowname), '%d broken: %s' % (len(broken), ', '.join(broken)) if broken else 'Nothing broken'):
        d.text((12 * SS, y * SS), txt, font=fr, fill=(230, 234, 242, 255)); y += 17
    y += 4
    d.line([(12 * SS, y * SS), ((W_ - 12) * SS, y * SS)], fill=(77, 166, 255, 120), width=SS); y += 6
    for i, (name, k_) in enumerate(SLOTS):
        col = COND[conds[k_]]
        cx = 12 if i < 4 else 120; cy_ = y + (i % 4) * 17
        d.ellipse([cx * SS, (cy_ + 4) * SS, (cx + 8) * SS, (cy_ + 12) * SS], fill=col + (255,))
        d.text(((cx + 13) * SS, cy_ * SS), name, font=fr, fill=(210, 216, 228, 255))
        v = 'broken' if pct[k_] <= 0 else '%d%%' % pct[k_]
        l, tt, r, b = d.textbbox((0, 0), v, font=fr)
        d.text(((cx + 100) * SS - (r - l), cy_ * SS), v, font=fr, fill=col + (255,))
    return im.resize((W_, H_), Image.LANCZOS)
if __name__ == '__main__':
    import importlib
    du = d2.du
    font = ImageFont.truetype(FB, 18); small = ImageFont.truetype(FB, 15)
    states = [('Good', {k: 90 for k in SAMPLE}), ('Worn', dict(SAMPLE, head=45, shoulders=40, legs=47, hands=60)),
              ('Damaged', dict(SAMPLE, shoulders=18)), ('Broken', SAMPLE)]
    CARD = card(SAMPLE)
    frames = []
    for i in range(24):
        t = i / 24
        # top: the four overall states, close up
        tiles = []
        for name, pct in states:
            big = render(t, pct).resize((CW * 3, CH * 3), Image.LANCZOS)
            tl = Image.new('RGBA', (big.width, big.height + 30), (16, 18, 24, 255)); tl.alpha_composite(big, (0, 0))
            ImageDraw.Draw(tl).text((big.width // 2 - 30, big.height + 4), name, font=font, fill=(235, 236, 240, 255))
            tiles.append(tl)
        top = Image.new('RGB', (sum(x.width for x in tiles) + CARD.width + 60, tiles[0].height + 40), (12, 13, 17))
        x = 10
        for tl in tiles: top.paste(tl.convert('RGB'), (x, 30)); x += tl.width + 10
        top.paste(CARD.convert('RGB') if False else Image.alpha_composite(Image.new('RGBA', CARD.size, (12, 13, 17, 255)), CARD).convert('RGB'), (x + 10, 60))
        ImageDraw.Draw(top).text((10, 6), 'Close up: the aura takes the worst piece\'s color; each piece is edged in its own (green good, gold worn, orange damaged, red broken)', font=small, fill=(220, 222, 230))
        # bottom: in game, actual size, left of the pills, with the hover card
        g = du.BASE.copy()
        spr = render(t, SAMPLE).resize((round(CW * 1.25), round(CH * 1.25)), Image.LANCZOS)
        g.alpha_composite(spr, (150 - round(PAD * 1.25), 140 - spr.height + round(PAD * 1.25)))
        gz = g.convert('RGB')
        bottom = Image.new('RGB', (top.width, gz.height + 60), (12, 13, 17))
        bottom.paste(gz, (10, 34))
        z = gz.crop((90, 20, 420, 205)).resize((660, 370), Image.LANCZOS)
        bottom = bottom.resize((top.width, max(bottom.height, z.height + 44)))
        bottom.paste(z, (gz.width + 30, 34))
        ImageDraw.Draw(bottom).text((10, 8), 'In game: actual size, then 2x (hover it for the card above)', font=small, fill=(220, 222, 230))
        sheet = Image.new('RGB', (top.width, top.height + bottom.height), (12, 13, 17))
        sheet.paste(top, (0, 0)); sheet.paste(bottom, (0, top.height))
        frames.append(sheet)
    frames[0].save(R + 'mock/out_durability_aura.gif', save_all=True, append_images=frames[1:], duration=83, loop=0)
    frames[4].save('/tmp/dua.png'); print(frames[0].size)
