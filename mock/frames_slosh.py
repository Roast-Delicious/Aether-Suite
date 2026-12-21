"""Sloshing bars (user Dec 21 16:00): "imagine the container is 3/4 full.
the water is sloshing around inside it left to right, and right to left.
during the fight, when health is lost, the fluid should shake violently and
move left. it's okay if the right side has a sharp, 'glass' border."
The bar's fill is a glass container whose right wall sits at the value;
the liquid fills 3/4 of its height and rocks side to side all the time.
A loss snaps the wall left and kicks the liquid into a violent shake that
settles over about a second and a half; a gain pours in more gently.
Two looks: the neon tank texture in our colors (C) and the drawn tank light (A)."""
import numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/aether-suite/mock')
import frames_crisp as FC, frames_liquid as FL, frames_liquid2 as L2
K, FPS, NFR, BOX = FL.K, FL.FPS, FL.NFR, FL.BOX
FILL = 0.75

def simulate(events):
    """wall position (fast, no overshoot) and the slosh state per frame"""
    out = []
    wall, wv, s, sv = FL.target(events, 0), 0.0, 0.0, 0.0
    shake = 0.0
    for rep in range(2):
        for i in range(NFR):
            t = i / FPS; dt = 1 / FPS / 4
            for _ in range(4):
                tgt = FL.target(events, t)
                wa = 900 * (tgt - wall) - 60 * wv; wv += wa * dt; wall += wv * dt     # critically damped
                drive = 0.22 * np.sin(2 * np.pi * t / 2.6)                          # the idle rocking
                sa = -(2 * np.pi / 0.9) ** 2 * (s - drive) - 1.6 * sv - 40 * wv    # the wall's move kicks it
                sv += sa * dt; s += sv * dt
            for te, ve in events:
                if te > 0 and abs(t - te) < 0.5 / FPS:
                    prev = FL.target(events, te - 0.01)
                    shake = max(shake, 1.0 if ve < prev else 0.35)
            shake *= np.exp(-1 / FPS / 0.55)
            if rep == 1: out.append((wall, s, shake))
    return out

def bar_patch(style, w, h, rev, wall, s, shake, t, kind, seed, tsince, back=None):
    W, H = w * K, h * K
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x = (xx + .5) / K; y = (yy + .5) / K
    if rev: x = w - x
    X = max(wall * w, 0.01)
    u = np.clip(x / X, 0, 1)
    rest = h * (1 - FILL)
    tilt = np.clip(s, -1.2, 1.2) * h * 0.42 * (u - 0.5)            # + : the liquid piles up on the left
    r = np.random.default_rng(int(t * FPS) * 31 + seed)
    ph = r.uniform(0, 2 * np.pi, 3)
    jit = shake * h * (0.22 * np.sin(u * np.pi * 3 + t * 38 + ph[0]) + 0.16 * np.sin(u * np.pi * 5 - t * 51 + ph[1])
                       + 0.10 * np.sin(u * np.pi * 9 + t * 67 + ph[2]))
    surf = np.clip(rest + tilt + jit, 0.6, h - 1.0)
    inside = np.clip((X - x) * K * 0.6, 0, 1)                      # the glass wall: sharp
    liq = inside * np.clip((y - surf) * K * 0.5, 0, 1)
    v = np.clip((y - surf) / (h - surf), 0, 1)
    if style == 'drawn':
        stops = [(0.00, (150, 236, 100)), (0.12, (70, 190, 12)), (0.35, (24, 110, 5)), (0.60, (12, 64, 2)),
                 (0.82, (22, 100, 4)), (0.94, (70, 205, 8)), (1.00, (110, 240, 20))]
        col = np.zeros(v.shape + (3,), np.float32)
        for (a0, c0), (a1, c1) in zip(stops[:-1], stops[1:]):
            m = (v >= a0) & (v <= a1); k = ((v - a0) / (a1 - a0))[..., None]
            col = np.where(m[..., None], np.array(c0) * (1 - k) + np.array(c1) * k, col)
        if kind == 'mp': col = L2.to_blue(col)
    else:
        src = L2.NEON[int(t / 0.1) % len(L2.NEON)]
        bh, bw = src.shape[:2]; sc = bh / h
        uu = (x * sc + t * 12.0) % (2 * bw); uu = np.where(uu > bw, 2 * bw - uu, uu)
        g = L2.FL_bilinear(src, uu, v * (bh - 1))[..., 1:2] / 255.0
        lo, mid, hi = (np.array(c, np.float32) for c in L2.PAL[kind][0])
        g = np.clip((g - 0.40) / 0.58, 0, 1)
        col = np.where(g < 0.5, lo + (mid - lo) * (g * 2), mid + (hi - mid) * (g * 2 - 1))
    col = col + (np.exp(-((y - surf) / 0.45) ** 2) * 80)[..., None]            # the lit surface line
    if shake > 0.05:                                                           # spray off the crests
        spray = (y < surf) & (y > surf - shake * 2.0) & (r.random(y.shape) < 0.02 * shake)
        col = np.where(spray[..., None], col + 120, col); liq = np.maximum(liq, spray * inside * 0.8)
    inner = np.array([26, 32, 36], np.float32)                                  # the container's empty top
    track = np.array([8, 8, 14], np.float32)                                    # the bar past the wall
    if style.startswith('clear'):
        # transparent liquid (user 16:03): what's behind shows through it,
        # tinted; the texture's light rides on top as glints
        if style == 'clear_world':
            bk = np.array(Image.fromarray(back).resize((W, H), Image.BICUBIC)).astype(np.float32) * 0.85
        else:                    # smoked glass: the tube's back wall, a soft band of light and faint streaks
            bk = np.zeros((H, W, 3), np.float32) + np.array([20, 24, 30], np.float32)
            bk += (np.exp(-((y - h * 0.62) / (h * 0.22)) ** 2) * 26)[..., None]
            bk += (8 * np.sin(x * 0.35 + 0.7 * np.sin(x * 0.05)))[..., None] * (y > h * 0.3)[..., None]
        tint = np.array(L2.PAL[kind][0][1], np.float32)
        lumv = col.mean(-1, keepdims=True) / 255.0
        glass_col = bk * (1 - 0.45) + tint * 0.45                               # the liquid's tint
        col = glass_col + (lumv ** 2.2) * 90 + (np.exp(-((y - surf) / 0.45) ** 2) * 60)[..., None]
        out = track * (1 - inside[..., None]) + (bk * 0.9 + 6) * inside[..., None]
        if style == 'clear_world': out = bk * (1 - inside[..., None]) * 0.75 + out * inside[..., None]
    else:
        out = track * (1 - inside[..., None]) + inner * inside[..., None]
    out = out * (1 - liq[..., None]) + col * liq[..., None]
    if tsince < 2.5:
        rr = np.random.default_rng(seed)
        for b in range(10):
            bx = rr.uniform(0.05, 0.95) * X; ph_ = rr.uniform(0, 1)
            by = h - ((tsince * rr.uniform(5, 9) + ph_ * h) % h); rad = rr.uniform(0.7, 1.1)
            ring = np.clip(1 - np.abs(np.hypot(x - bx, y - by) - rad) / 0.35, 0, 1) * (by > surf.mean() + 1) * np.clip(1 - tsince / 2.5, 0, 1)
            out = out + ring[..., None] * 70 * inside[..., None]
    wallline = np.clip(1 - np.abs(x - X + 0.5) / 0.6, 0, 1)                    # the glass wall: a bright edge
    out = out + (wallline * 150)[..., None] + (np.clip(1 - np.abs(x - X + 1.6) / 0.6, 0, 1) * 35)[..., None]
    out = out + (np.exp(-((y - 0.5) / 0.5) ** 2) * 100 + np.exp(-((y - (h - 0.5)) / 0.5) ** 2) * 60)[..., None] * inside[..., None]
    return np.array(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS))

VARIANTS = [('Clear liquid, smoked glass tube', 'clear_smoke'), ('Clear liquid, the world behind the bar (stand-in ground)', 'clear_world')]

if __name__ == '__main__':
    full = FC.load()
    base = np.array(FC.coins(Image.fromarray(FC.clear_text(full)).crop(BOX)))
    sims = [simulate(ev) for _, _, _, ev in FL.SCRIPT]
    h, w = base.shape[:2]
    F = ImageFont.truetype(FC.FIRA % 'SemiBold', 18)
    ZC = (40, 20, 340, 240); Z = 3; zw, zh = (ZC[2] - ZC[0]) * Z, (ZC[3] - ZC[1]) * Z
    ZW, ZH = 2 * (zw + 10) + 10, zh + 40
    RW, RH = w + 20, 2 * (h + 30) + 10
    enc = lambda path, W, H: subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15',
        '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    E1 = enc('/home/claude/v3/slosh_clear_zoom.mp4', ZW, ZH); E2 = enc('/home/claude/v3/slosh_clear_actual.mp4', RW, RH)
    l1 = Image.new('RGB', (ZW, ZH), (20, 20, 24)); d1 = ImageDraw.Draw(l1)
    l2 = Image.new('RGB', (RW, RH), (20, 20, 24)); d2 = ImageDraw.Draw(l2)
    for j, (lab, _s) in enumerate(VARIANTS):
        d1.text((10 + j * (zw + 10), 8), lab + '  (3x)', fill=(240, 220, 150), font=F)
        d2.text((10, 6 + j * (h + 30)), lab + '  (actual size)', fill=(240, 220, 150), font=F)
    l1, l2 = np.array(l1), np.array(l2)
    yy, xx = np.mgrid[0:h, 0:w]
    meds = [np.hypot(xx + BOX[0] + .5 - bx, yy + BOX[1] + .5 - by) < br for bx, by, br in ((892.5, 1083.5, 13.5), (931.5, 1196.5, 10.5))]
    src = full[BOX[1]:BOX[3], BOX[0]:BOX[2]]
    for loop in range(1):
        for i in range(NFR):
            t = i / FPS; c1, c2 = l1.copy(), l2.copy()
            for j, (lab, style) in enumerate(VARIANTS):
                img = base.copy(); items = []
                for bi, (idx, kind, mx, ev) in enumerate(FL.SCRIPT):
                    y0, y1, x0, x1, lt, rt, lx, rx, pct, rev, _c = FC.BARS[idx]
                    wall, s, shake = sims[bi][i]
                    tl = max([te for te, _ in ev if te <= t] or [0]); tsince = t - tl if tl > 0 else 9
                    back = full[y0:y1 + 1, 560:560 + (x1 - x0 + 1)]   # stand-in: clean ground left of the frames
                    img[y0 - BOX[1]:y1 + 1 - BOX[1], x0 - BOX[0]:x1 + 1 - BOX[0]] = bar_patch(style, x1 - x0 + 1, y1 - y0 + 1, rev, wall, s, shake, t, kind, bi * 7 + j, tsince, back)
                    v = FL.target(ev, t); fs = 15 if y1 - y0 > 12 else 14; cy = (y0 + y1 + 1) / 2 - BOX[1]
                    pc, num = '%d%%' % round(v * 100), '%d' % round(v * mx)
                    a, b = (num, pc) if rev else (pc, num)
                    items += [(lx - BOX[0], cy, a, 'lm', fs), (rx - BOX[0], cy, b, 'rm', fs)]
                for m in meds: img[m] = src[m]
                im = Image.fromarray(img).convert('RGBA'); im.alpha_composite(FL.text_layer((w, h), items)); im = np.array(im.convert('RGB'))
                c2[30 + j * (h + 30):30 + j * (h + 30) + h, 10:10 + w] = im
                c1[36:36 + zh, 10 + j * (zw + 10):10 + j * (zw + 10) + zw] = np.array(Image.fromarray(im[ZC[1]:ZC[3], ZC[0]:ZC[2]]).resize((zw, zh), Image.LANCZOS))
            E1.stdin.write(c1.tobytes()); E2.stdin.write(c2.tobytes())
    for E in (E1, E2): E.stdin.close(); E.wait()
