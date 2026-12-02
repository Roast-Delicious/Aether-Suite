# Minimap weather (user Dec 2 08:29-08:31: C_Weather.GetCurrentWeather() works
# in Forever, rain type=1 at 0.92). Day look from mock/dawn_dusk.py, then:
# A rain: the glow cools to steel blue, drops run down both sides of the ring;
# B snow: frosty white glow, flakes drifting down through it;
# C sandstorm: dusty amber glow, grains streaming sideways.
# A small cloud/flake/dust badge joins the sun on its button. Strength follows
# the intensity (shown here heavy).
import math, random, numpy as np, importlib.util
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = '/home/claude/Aether-Suite/'
spec = importlib.util.spec_from_file_location('dd', R + 'mock/dawn_dusk.py'); dd = importlib.util.module_from_spec(spec); spec.loader.exec_module(dd)
FB = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'
CX, CY, RO = dd.CX, dd.CY, dd.RO
SUNX, SUNY = 329, 116
def base(col, t):
    # the day look, re-tinted (dd.state at "Day" gives gold; swap the color)
    img = dd.bg.copy()
    sh = np.roll(dd.N1, -int(t * dd.H * 2), axis=0)[:dd.H]
    heat = np.clip(0.5 + 0.35 * sh, 0, 1) ** 1.5
    g = np.exp(-dd.o / 9.0) * (dd.rr >= RO) * (0.5 + 0.7 * heat) * 0.85
    img = img + np.array(col)[None, None] * g[..., None]
    img[dd.ring] = np.clip(np.array(col)[None] * np.clip(dd.ringL[dd.ring], 0.55, 1.1)[:, None], 0, 255)
    img = img * (1 - dd.keep[..., None]) + dd.src * dd.keep[..., None]
    reg = img[SUNY - 23:SUNY + 23, SUNX - 23:SUNX + 23]
    img[SUNY - 23:SUNY + 23, SUNX - 23:SUNX + 23] = reg * (1 - dd.disc) + dd.SUN * dd.disc
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')
rnd = random.Random(7)
DROPS = [(rnd.uniform(-1, 1), rnd.uniform(0, 1), rnd.uniform(0.7, 1.3)) for _ in range(36)]
FLAKES = [(rnd.uniform(0, 2 * math.pi), rnd.uniform(2, 26), rnd.uniform(0, 1), rnd.uniform(0.6, 1.4)) for _ in range(46)]
GRAINS = [(rnd.uniform(0, 2 * math.pi), rnd.uniform(1, 24), rnd.uniform(0, 1), rnd.uniform(0.7, 1.5)) for _ in range(70)]
SS = 4
def layer():
    return Image.new('RGBA', (dd.W * SS, dd.H * SS), (0, 0, 0, 0))
def rain(t):
    L = layer(); d = ImageDraw.Draw(L)
    for side, ph, sp in DROPS:
        # each drop slides from near the top down one side of the ring
        u = (t * sp * 2 + ph) % 1.0
        ang = math.pi / 2 - (math.pi * 0.42 + u * math.pi * 0.55) * (1 if side > 0 else -1)
        ang = -math.pi / 2 + (0.12 + u * 0.85) * math.pi * (1 if side > 0 else -1) * 0.5 * 2 / 2
        a = -math.pi / 2 + (0.1 + 0.85 * u) * math.pi * (1 if side > 0 else -1)
        r = RO + 1.5 + 2.0 * abs(side)
        x, y = CX + r * math.cos(a), CY + r * math.sin(a)
        tx, ty = -math.sin(a) * (1 if side > 0 else -1), math.cos(a) * (1 if side > 0 else -1)
        ln = 9 + 6 * sp
        al = int(255 * min(1, 1.6 * math.sin(math.pi * u)))
        d.line([((x - tx * ln) * SS, (y - ty * ln) * SS), (x * SS, y * SS)], fill=(225, 240, 255, al), width=int(2.0 * SS))
        d.ellipse([(x - 1.9) * SS, (y - 1.9) * SS, (x + 1.9) * SS, (y + 1.9) * SS], fill=(245, 250, 255, al))
    return L.resize((dd.W, dd.H), Image.LANCZOS)
def snow(t):
    L = layer(); d = ImageDraw.Draw(L)
    for a0, off, ph, sp in FLAKES:
        u = (t * sp + ph) % 1.0
        x = CX + (RO + off) * math.cos(a0) + 3 * math.sin(2 * math.pi * (u * 2 + ph))
        y = CY + (RO + off) * math.sin(a0) - 14 + 28 * u
        r = 0.9 + 0.8 * sp; al = int(240 * math.sin(math.pi * u))
        d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=(250, 252, 255, al))
    return L.resize((dd.W, dd.H), Image.LANCZOS)
def sand(t):
    L = layer(); d = ImageDraw.Draw(L)
    for a0, off, ph, sp in GRAINS:
        u = (t * sp * 2 + ph) % 1.0
        x = CX + (RO + off) * math.cos(a0) - 20 + 40 * u
        y = CY + (RO + off) * math.sin(a0) + 3 * math.sin(2 * math.pi * u)
        al = int(220 * math.sin(math.pi * u))
        d.line([((x - 3) * SS, y * SS), (x * SS, y * SS)], fill=(240, 205, 150, al), width=int(1.1 * SS))
    return L.resize((dd.W, dd.H), Image.LANCZOS)
def badge(kind):
    L = layer(); d = ImageDraw.Draw(L)
    bx, by = SUNX + 15, SUNY + 15
    if kind == 'rain':
        for cx, cy, r in ((-6, 1, 7), (2, -4, 8.5), (9, 2, 6.5)):
            d.ellipse([(bx + cx - r) * SS, (by + cy - r) * SS, (bx + cx + r) * SS, (by + cy + r) * SS], fill=(10, 20, 42, 255))
        for cx, cy, r in ((-6, 1, 5.6), (2, -4, 7), (9, 2, 5)):
            d.ellipse([(bx + cx - r) * SS, (by + cy - r) * SS, (bx + cx + r) * SS, (by + cy + r) * SS], fill=(200, 222, 245, 255))
    elif kind == 'snow':
        d.ellipse([(bx - 11) * SS, (by - 11) * SS, (bx + 11) * SS, (by + 11) * SS], fill=(10, 20, 42, 255))
        for k in range(3):
            a = k * math.pi / 3
            d.line([((bx - 8 * math.cos(a)) * SS, (by - 8 * math.sin(a)) * SS), ((bx + 8 * math.cos(a)) * SS, (by + 8 * math.sin(a)) * SS)], fill=(240, 248, 255, 255), width=int(2.0 * SS))
    else:
        d.ellipse([(bx - 11) * SS, (by - 11) * SS, (bx + 11) * SS, (by + 11) * SS], fill=(10, 20, 42, 255))
        for k, yy_ in enumerate((-4.5, 0, 4.5)):
            d.line([((bx - 8 + 1.5 * k) * SS, (by + yy_) * SS), ((bx + 8 - 1.5 * k) * SS, (by + yy_) * SS)], fill=(240, 200, 140, 255), width=int(2.0 * SS))
    return L.resize((dd.W, dd.H), Image.LANCZOS)

# A2 (user 08:33): rain falling below the minimap: drops gather on the ring's
# lower edge and fall away underneath it, behind the pills
FALL = [(rnd.uniform(0.22, 0.78) * math.pi, rnd.uniform(0, 1), rnd.uniform(0.8, 1.3), rnd.uniform(60, 120)) for _ in range(44)]
import cv2
_s = dd.src
_pill = ((_s[..., 2] > 40) & (_s[..., 0] < 45) & (_s[..., 1] < 70)) | ((_s[..., 0] > 170) & (_s[..., 1] > 110) & (_s[..., 2] < 100)) \
    | ((_s[..., 1] > 170) & (_s[..., 0] < 120)) | ((_s[..., 0] > 200) & (_s[..., 1] > 200) & (_s[..., 2] > 200))
_pill &= (dd.yy > 385)
PILLS = cv2.dilate(cv2.morphologyEx(_pill.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), np.ones((2, 2), np.uint8)).astype(np.float32)
MASK = np.maximum(np.where(dd.yy > 385, 0, dd.keep), PILLS)
KEEP = None
def rain_below(t):
    global KEEP
    L = layer(); d = ImageDraw.Draw(L)
    for a, ph, sp, depth in FALL:
        u = (t * sp * 2 + ph) % 1.0
        x0, y0 = CX + (RO + 1) * math.cos(a), CY + (RO + 1) * math.sin(a)
        if u < 0.18:      # a drop gathering on the ring
            r = 0.8 + 6 * u; al = int(255 * u / 0.18)
            d.ellipse([(x0 - r * 0.6) * SS, (y0 - r * 0.3) * SS, (x0 + r * 0.6) * SS, (y0 + r * 0.9) * SS], fill=(230, 242, 255, al))
        else:             # falling, stretching, fading
            v = (u - 0.18) / 0.82
            y = y0 + depth * v * v * 1.6 + 6 * v; ln = 6 + 10 * v
            al = int(240 * (1 - v) ** 0.7)
            d.line([(x0 * SS, (y - ln) * SS), (x0 * SS, y * SS)], fill=(225, 240, 255, al), width=int(1.9 * SS))
    lay = np.asarray(L.resize((dd.W, dd.H), Image.LANCZOS)).astype(np.float32)
    lay[..., 3] *= (1 - MASK)               # behind the pills and buttons
    return Image.fromarray(lay.astype(np.uint8))
def rain2(t):
    a = rain(t); a.alpha_composite(rain_below(t)); return a
BADGES = {k: badge(k) for k in ('rain', 'snow', 'sand')}
OPTS = [('A', 'Rain, falling below the minimap', (120, 172, 232), rain2, 'rain'),
        ('B', 'Snow', (225, 238, 255), snow, 'snow'),
        ('C', 'Sandstorm', (225, 160, 80), sand, 'sand')]
if __name__ == '__main__':
    font = ImageFont.truetype(FB, 17)
    frames = []
    N = 24
    for i in range(N):
        t = i / N; tiles = []
        for k, lab, col, fx, b in OPTS:
            im = base(col, t)
            im.alpha_composite(fx(t)); im.alpha_composite(BADGES[b])
            c = im.convert('RGB').crop((40, 0, 405, 470))
            tl = Image.new('RGB', (c.width + 20, c.height + 40), (20, 22, 28)); tl.paste(c, (10, 36))
            ImageDraw.Draw(tl).text((12, 8), k + '  ' + lab, font=font, fill=(240, 240, 245)); tiles.append(tl)
        sh = Image.new('RGB', (sum(x.width for x in tiles) + 20, tiles[0].height), (10, 10, 12)); x = 0
        for x_ in tiles: sh.paste(x_, (x, 0)); x += x_.width + 10
        frames.append(sh)
    frames[0].save(R + 'mock/out_weather2.gif', save_all=True, append_images=frames[1:], duration=90, loop=0)
    frames[6].save('/tmp/wx.png'); print(frames[0].size)
