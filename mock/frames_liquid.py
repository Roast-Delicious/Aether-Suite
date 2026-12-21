"""Liquid bars (user Dec 21 15:37: a GIF of water sloshing in a glass tank;
15:38 "try with the teal, and with our color"). Health and mana as liquid in
glass tubes: a hit drops the level and the front sloshes (leans, overshoots,
a wave runs along the surface), a heal pours in. Slight idle sway always.
2 x 2: teal / our green, subtle / bigger wave + bubbles. On the 15:17 clip's
frame, with the crisp type and coin badges of mock/frames_crisp.py (B)."""
import numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/home/claude/aether-suite/mock')
import frames_crisp as FC
K, FPS, LOOP = 4, 30, 8.0
NFR = int(FPS * LOOP)
BOX = FC.BOX
# per bar: (index into FC.BARS, kind, max value, events [(t, value)])
SCRIPT = [(0, 'hp', 1840, [(0, 1.00), (1.0, 0.72), (4.0, 0.90), (6.5, 1.00)]),
          (1, 'mp', 1370, [(0, 0.78), (2.0, 0.60), (5.5, 0.78)]),
          (2, 'hp', 744,  [(0, 0.45), (1.6, 0.30), (3.2, 0.18), (7.0, 0.45)]),
          (3, 'mp', 0,    [(0, 0.0)]),
          (4, 'hp', 1790, [(0, 0.98), (2.5, 0.80), (6.0, 0.98)]),
          (5, 'hp', 1790, [(0, 0.98), (2.5, 0.80), (6.0, 0.98)])]
COLORS = {'green': {'hp': ((120, 222, 128), (28, 118, 44))},
          'teal':  {'hp': ((96, 232, 200), (8, 120, 104))}}
MANA = ((104, 170, 246), (20, 74, 168))
GLASS = np.array([12, 14, 22], np.float32)

def target(events, t):
    v = events[0][1]
    for te, ve in events:
        if t >= te: v = ve
    return v

def simulate(events, k, c):
    """front position and velocity per frame (spring, run twice to settle the loop)"""
    p, v = target(events, 0), 0.0; out = []
    for rep in range(2):
        for i in range(NFR):
            t = i / FPS; dt = 1 / FPS
            for _ in range(4):
                a = k * (target(events, t) - p) - c * v
                v += a * dt / 4; p += v * dt / 4
            if rep == 1: out.append((p, v))
    return out

def bar_patch(w, h, rev, p, vel, t, colors, big, seed, tsince):
    W, H = w * K, h * K
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x = (xx + .5) / K; y = (yy + .5) / K                     # bar pixels
    if rev: x = w - x
    amp = (2.2 if big else 1.0)
    lean = np.clip(vel * (9 if big else 5), -4, 4)          # the front leans as it moves
    slosh = np.exp(-tsince * (1.2 if big else 2.0)) * amp
    idle = 0.35 * np.sin(t * 2.1 + x * 0.09)
    surf = h * 0.16 + idle + slosh * 1.2 * np.sin(x * (0.16 if big else 0.22) - t * 7.5) * np.exp(-((x - p * w) / (w * 0.45))**2)
    front = p * w + lean * (y / h - 0.5) * 2 + slosh * 1.6 * np.sin(y * 0.9 + t * 9)
    liquid = (x < front) & (y > surf)
    edge_soft = np.clip((front - x) * K * 0.5, 0, 1) * np.clip((y - surf) * K * 0.5, 0, 1)
    top, bot = np.array(colors[0], np.float32), np.array(colors[1], np.float32)
    depth = np.clip((y - surf) / (h - surf + 1e-3), 0, 1)
    col = top + (bot - top) * depth[..., None]
    meniscus = np.exp(-((y - surf) / 0.55)**2) * (x < front)
    col = col + meniscus[..., None] * 70
    out = GLASS[None, None] * (1 - edge_soft[..., None]) + col * edge_soft[..., None]
    if big and tsince < 3.0:                                 # bubbles rising after a change
        r = np.random.default_rng(seed)
        for b in range(10):
            bx = r.uniform(0.05, 1.0) * p * w; ph = r.uniform(0, 1)
            by = h - ((tsince * r.uniform(5, 9) + ph * h) % h)
            rad = r.uniform(0.7, 1.2)
            d = np.hypot(x - bx, y - by)
            ring = np.clip(1 - np.abs(d - rad) / 0.35, 0, 1) * (by > surf + 1) * (bx < p * w) * np.clip(1 - tsince / 3, 0, 1)
            out = out + ring[..., None] * 90
    # glass: a highlight just under the top, a soft shade along the bottom
    out = out + (np.exp(-((y - 1.2) / 0.6)**2) * 55)[..., None]
    out = out * (1 - 0.25 * np.clip((y - (h - 2)) / 2, 0, 1))[..., None]
    out = np.clip(out, 0, 255)
    return np.array(Image.fromarray(out.astype(np.uint8)).resize((w, h), Image.LANCZOS))

def text_layer(size, items):
    """items: (x, y, text, anchor) in box coords; crisp white, soft shadow"""
    big = Image.new('RGBA', (size[0] * K, size[1] * K), (0, 0, 0, 0))
    sh = Image.new('RGBA', big.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); dt = ImageDraw.Draw(big)
    for x, y, s, anchor, fs in items:
        F = ImageFont.truetype(FC.FIRA % 'SemiBold', fs * K)
        ds.text((x * K, y * K + K), s, font=F, fill=(0, 0, 0, 230), anchor=anchor, stroke_width=K // 2, stroke_fill=(0, 0, 0, 230))
        dt.text((x * K, y * K), s, font=F, fill=(255, 255, 255, 255), anchor=anchor)
    sh = sh.filter(ImageFilter.GaussianBlur(K * 0.6)); sh.alpha_composite(big)
    return sh.resize(size, Image.LANCZOS)

VARIANTS = [('Teal, subtle', 'teal', False), ('Teal, bigger wave + bubbles', 'teal', True),
            ('Our green, subtle', 'green', False), ('Our green, bigger wave + bubbles', 'green', True)]

if __name__ == '__main__':
    full = FC.load()
    base = FC.coins(Image.fromarray(FC.clear_text(full)).crop(BOX))
    base = np.array(base)
    sims = {big: [simulate(ev, 40 if big else 70, 4.5 if big else 10) for _, _, _, ev in SCRIPT] for big in (False, True)}
    w, h = base.shape[1], base.shape[0]
    F = ImageFont.truetype(FC.FIRA % 'SemiBold', 18)
    GW = 2; TW, TH = w + 10, h + 30
    OW, OH = GW * TW + 10, 2 * TH + 10
    ZC = (40, 20, 340, 240); Z = 2
    zw, zh = (ZC[2] - ZC[0]) * Z, (ZC[3] - ZC[1]) * Z
    ZW, ZH = 2 * (zw + 10) + 10, 2 * (zh + 30) + 10
    enc = lambda path, W, H: subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15',
        '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    E1 = enc('/home/claude/v3/liquid_actual.mp4', OW, OH); E2 = enc('/home/claude/v3/liquid_zoom.mp4', ZW, ZH)
    lab1 = Image.new('RGB', (OW, OH), (20, 20, 24)); d1 = ImageDraw.Draw(lab1)
    lab2 = Image.new('RGB', (ZW, ZH), (20, 20, 24)); d2 = ImageDraw.Draw(lab2)
    for j, (lab, *_r) in enumerate(VARIANTS):
        d1.text((10 + (j % 2) * TW, 6 + (j // 2) * TH), lab + '  (actual size)', fill=(240, 220, 150), font=F)
        d2.text((10 + (j % 2) * (zw + 10), 6 + (j // 2) * (zh + 30)), lab + '  (2x)', fill=(240, 220, 150), font=F)
    lab1, lab2 = np.array(lab1), np.array(lab2)
    for loop in range(2):
        for i in range(NFR):
            t = i / FPS
            c1, c2 = lab1.copy(), lab2.copy()
            for j, (lab, cname, big) in enumerate(VARIANTS):
                img = base.copy(); items = []
                for bi, (idx, kind, mx, ev) in enumerate(SCRIPT):
                    y0, y1, x0, x1, lt, rt, lx, rx, pct, rev, _c = FC.BARS[idx]
                    p, vel = sims[big][bi][i]
                    tl = max([te for te, _ in ev if te <= t] or [0])
                    tsince = t - tl if tl > 0 else 9
                    cols = MANA if kind == 'mp' else COLORS[cname]['hp']
                    img[y0 - BOX[1]:y1 + 1 - BOX[1], x0 - BOX[0]:x1 + 1 - BOX[0]] = bar_patch(x1 - x0 + 1, y1 - y0 + 1, rev, p, vel, t, cols, big, bi * 7 + j, tsince)
                    v = target(ev, t); fs = 15 if y1 - y0 > 12 else 14; cy = (y0 + y1 + 1) / 2 - BOX[1]
                    pc, num = '%d%%' % round(v * 100), '%d' % round(v * mx)
                    a, b = (num, pc) if rev else (pc, num)
                    items += [(lx - BOX[0], cy, a, 'lm', fs), (rx - BOX[0], cy, b, 'rm', fs)]
                for bx, by, br in ((892.5, 1083.5, 13.5), (931.5, 1196.5, 10.5)):   # medallions over the bars
                    yy, xx = np.mgrid[0:h, 0:w]
                    m = np.hypot(xx + BOX[0] + .5 - bx, yy + BOX[1] + .5 - by) < br
                    img[m] = full[BOX[1]:BOX[3], BOX[0]:BOX[2]][m]
                tl_ = text_layer((w, h), items)
                im = Image.fromarray(img).convert('RGBA'); im.alpha_composite(tl_); im = np.array(im.convert('RGB'))
                x = 10 + (j % 2) * TW; y = 30 + (j // 2) * TH
                c1[y:y + h, x:x + w] = im
                z = np.array(Image.fromarray(im[ZC[1]:ZC[3], ZC[0]:ZC[2]]).resize((zw, zh), Image.LANCZOS))
                x = 10 + (j % 2) * (zw + 10); y = 30 + (j // 2) * (zh + 30)
                c2[y:y + zh, x:x + zw] = z
            E1.stdin.write(c1.tobytes()); E2.stdin.write(c2.tobytes())
    for E in (E1, E2): E.stdin.close(); E.wait()
