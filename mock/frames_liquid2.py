"""Liquid bars, round 2 (user 15:46: "I like the idea, but the textures are
meh", and a reference: glowing green liquid in a dark glass tank). Same
motion as round 1's bigger wave + bubbles; only the look changes.
  last round (flat bands) | A tank light, drawn after the reference
  (bright surface line, dark middle, glowing floor, silver glass edges)
  | B the reference itself, sampled (liquid body and empty glass)."""
import numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/aether-suite/mock')
import frames_crisp as FC, frames_liquid as FL
K, FPS, NFR, BOX = FL.K, FL.FPS, FL.NFR, FL.BOX
REF = np.array(Image.open('/mnt/user-data/uploads/2983bbf7-image.png').convert('RGB')).astype(np.float32)
BODY = REF[556:792, 560:1330]          # surface line .. glowing floor, with bubbles
EMPTY = REF[250:470, 300:1330]          # the dark glass above the liquid
# round 2b (user 15:48: "definitely not that color, but that's a better
# texture"): the neon tank GIF's liquid, bottom-lit, recolored to ours
_G = Image.open('/mnt/user-data/uploads/d60e81ec-image.gif'); NEON = []
for _k in range(_G.n_frames):
    _G.seek(_k); NEON.append(np.array(_G.convert('RGB')).astype(np.float32)[94:206, 50:330])
PAL = {'hp': [((18, 70, 26), (57, 173, 71), (165, 240, 150)), ((10, 48, 18), (40, 140, 55), (130, 225, 120))],
       'mp': [((12, 40, 110), (35, 113, 205), (150, 200, 255)), ((8, 28, 84), (26, 90, 180), (120, 175, 250))]}

def to_blue(c):
    g = c[..., 1:2]
    return np.concatenate([c[..., 0:1] * 0.35 + g * 0.10, g * 0.55, g * 1.05], -1)

def bar_patch(style, w, h, rev, p, vel, t, kind, seed, tsince):
    if style == 'flat':
        cols = FL.MANA if kind == 'mp' else FL.COLORS['green']['hp']
        return FL.bar_patch(w, h, rev, p, vel, t, cols, True, seed, tsince)
    W, H = w * K, h * K
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x = (xx + .5) / K; y = (yy + .5) / K
    if rev: x = w - x
    lean = np.clip(vel * 9, -4, 4)
    slosh = np.exp(-tsince * 1.2) * 2.2
    idle = 0.35 * np.sin(t * 2.1 + x * 0.09)
    surf = h * 0.14 + idle + slosh * 1.2 * np.sin(x * 0.16 - t * 7.5) * np.exp(-((x - p * w) / (w * 0.45))**2)
    front = p * w + lean * (y / h - 0.5) * 2 + slosh * 1.6 * np.sin(y * 0.9 + t * 9)
    inside = np.clip((front - x) * K * 0.5, 0, 1) * np.clip((y - surf) * K * 0.5, 0, 1)
    v = np.clip((y - surf) / (h - surf), 0, 1)           # 0 at the surface .. 1 at the floor
    if style == 'drawn':
        # the reference's light, top to bottom: bright line, falling to a deep middle, glowing floor
        stops = [(0.00, (150, 236, 100)), (0.10, (70, 190, 12)), (0.30, (24, 110, 5)), (0.55, (12, 64, 2)),
                 (0.80, (22, 100, 4)), (0.93, (70, 205, 8)), (1.00, (110, 240, 20))]
        col = np.zeros(v.shape + (3,), np.float32)
        for (a0, c0), (a1, c1) in zip(stops[:-1], stops[1:]):
            m = (v >= a0) & (v <= a1); k = ((v - a0) / (a1 - a0))[..., None]
            col = np.where(m[..., None], np.array(c0) * (1 - k) + np.array(c1) * k, col)
        col += (np.exp(-((x - front + 0.6) / 0.6)**2) * 60)[..., None] * (y > surf)[..., None]   # bright front edge
        glass = np.array([30, 36, 38], np.float32) + 10 * np.sin(x * 0.05 + 1.3)[..., None]
    else:
        # the neon tank's liquid: its rows map surface..floor, at its own
        # aspect, mirrored along the bar (no seams), animated by its frames
        src = NEON[int(t / 0.1) % len(NEON)]
        bh, bw = src.shape[:2]; sc = bh / h
        u = (x * sc + t * 12.0) % (2 * bw); u = np.where(u > bw, 2 * bw - u, u)
        g = FL_bilinear(src, u, v * (bh - 1))[..., 1:2] / 255.0      # its light, from the green channel
        lo, mid, hi = (np.array(c, np.float32) for c in PAL[kind][1 if style == 'neon_deep' else 0])
        g = np.clip((g - 0.40) / 0.58, 0, 1)
        col = np.where(g < 0.5, lo + (mid - lo) * (g * 2), mid + (hi - mid) * (g * 2 - 1))
        glass = np.array([30, 36, 38], np.float32) + 10 * np.sin(x * 0.05 + 1.3)[..., None]
        if kind == 'mp': kind = 'done'
    if kind == 'mp': col = to_blue(col)
    out = glass * (1 - inside[..., None]) + col * inside[..., None]
    if tsince < 3.0:
        r = np.random.default_rng(seed)
        for b in range(10):
            bx = r.uniform(0.05, 1.0) * p * w; ph = r.uniform(0, 1)
            by = h - ((tsince * r.uniform(5, 9) + ph * h) % h); rad = r.uniform(0.7, 1.2)
            ring = np.clip(1 - np.abs(np.hypot(x - bx, y - by) - rad) / 0.35, 0, 1) * (by > surf + 1) * (bx < p * w) * np.clip(1 - tsince / 3, 0, 1)
            out = out + ring[..., None] * 80
    # silver glass edges, top and bottom, and a soft reflection along the top
    out = out + (np.exp(-((y - 0.5) / 0.5)**2) * 110 + np.exp(-((y - (h - 0.5)) / 0.5)**2) * 70)[..., None]
    out = out + (np.exp(-((y - 2.0) / 0.7)**2) * 28)[..., None]
    out = np.clip(out, 0, 255)
    return np.array(Image.fromarray(out.astype(np.uint8)).resize((w, h), Image.LANCZOS))

def FL_bilinear(img, x, y):
    h, w = img.shape[:2]
    x = np.clip(x, 0, w - 1.001); y = np.clip(y, 0, h - 1.001)
    x0 = x.astype(int); y0 = y.astype(int); fx = (x - x0)[..., None]; fy = (y - y0)[..., None]
    return ((img[y0, x0] * (1 - fx) + img[y0, x0 + 1] * fx) * (1 - fy) + (img[y0 + 1, x0] * (1 - fx) + img[y0 + 1, x0 + 1] * fx) * fy)

VARIANTS = [('A  tank light, drawn after your dark tank', 'drawn'), ('C  neon tank texture, our green', 'neon'), ('D  neon tank texture, deeper', 'neon_deep')]

if __name__ == '__main__':
    full = FC.load()
    base = np.array(FC.coins(Image.fromarray(FC.clear_text(full)).crop(BOX)))
    sims = [FL.simulate(ev, 40, 4.5) for _, _, _, ev in FL.SCRIPT]
    h, w = base.shape[:2]
    F = ImageFont.truetype(FC.FIRA % 'SemiBold', 18)
    ZC = (40, 20, 340, 240); Z = 2; zw, zh = (ZC[2] - ZC[0]) * Z, (ZC[3] - ZC[1]) * Z
    ZW, ZH = 3 * (zw + 10) + 10, zh + 40
    RW, RH = w + 20, 3 * (h + 30) + 10
    enc = lambda path, W, H: subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15',
        '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    E1 = enc('/home/claude/v3/liquid3_zoom.mp4', ZW, ZH); E2 = enc('/home/claude/v3/liquid3_actual.mp4', RW, RH)
    l1 = Image.new('RGB', (ZW, ZH), (20, 20, 24)); d1 = ImageDraw.Draw(l1)
    l2 = Image.new('RGB', (RW, RH), (20, 20, 24)); d2 = ImageDraw.Draw(l2)
    for j, (lab, _s) in enumerate(VARIANTS):
        d1.text((10 + j * (zw + 10), 8), lab + '  (2x)', fill=(240, 220, 150), font=F)
        d2.text((10, 6 + j * (h + 30)), lab + '  (actual size)', fill=(240, 220, 150), font=F)
    l1, l2 = np.array(l1), np.array(l2)
    yy, xx = np.mgrid[0:h, 0:w]
    meds = [np.hypot(xx + BOX[0] + .5 - bx, yy + BOX[1] + .5 - by) < br for bx, by, br in ((892.5, 1083.5, 13.5), (931.5, 1196.5, 10.5))]
    src = full[BOX[1]:BOX[3], BOX[0]:BOX[2]]
    for i in range(NFR):
        t = i / FPS; c1, c2 = l1.copy(), l2.copy()
        for j, (lab, style) in enumerate(VARIANTS):
            img = base.copy(); items = []
            for bi, (idx, kind, mx, ev) in enumerate(FL.SCRIPT):
                y0, y1, x0, x1, lt, rt, lx, rx, pct, rev, _c = FC.BARS[idx]
                p, vel = sims[bi][i]
                tl = max([te for te, _ in ev if te <= t] or [0]); tsince = t - tl if tl > 0 else 9
                img[y0 - BOX[1]:y1 + 1 - BOX[1], x0 - BOX[0]:x1 + 1 - BOX[0]] = bar_patch(style, x1 - x0 + 1, y1 - y0 + 1, rev, p, vel, t, kind, bi * 7 + j, tsince)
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
