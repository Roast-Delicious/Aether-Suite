"""Water options for the threat ring (user Dec 21 14:15: "I really don't
like the water", "widen the ring just a bit"). Painted on the user's
14:13 screenshot. Ring from RIN*R to R; gold line at the inner edge;
level badge and class medallion restored on top."""
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
SRC = '/home/claude/wv/f4.png'
CX, CY, R = 843.5, 1083.0, 47.0
K = 4                                  # render at 4x, shown downsampled
rng = np.random.default_rng(7)

def pnoise(h, w, scale_u, scale_v, seed, power=2.0):
    """periodic-in-u filtered noise (FFT), sizes in strip pixels"""
    r = np.random.default_rng(seed)
    n = r.standard_normal((h, w))
    fu = np.fft.fftfreq(w)[None, :] * scale_u
    fv = np.fft.fftfreq(h)[:, None] * scale_v
    f = np.sqrt(fu**2 + fv**2) + 1e-6
    spec = np.fft.fft2(n) * np.exp(-(f * 1.0)**power)
    out = np.real(np.fft.ifft2(spec))
    return (out - out.mean()) / (out.std() + 1e-9)

def strip(style, W, H, t=0.0):
    """returns RGB float strip H x W (v: 0 inner .. 1 outer)"""
    v = np.linspace(0, 1, H)[:, None] * np.ones((1, W))
    u = np.linspace(0, 1, W, endpoint=False)[None, :] * np.ones((H, 1))
    HH = H * 6                          # periodic in v too, then crop
    def N(su, sv, seed, p=2.0):
        return pnoise(HH, W, su, sv, seed, p)[:H]
    if style == 'deep':                 # A: deep pool, soft caustics
        w1 = N(W/9, HH/9, 1); w2 = N(W/9, HH/9, 2)
        base = N(W/60, HH/40, 3)
        # caustic: ridges of warped noise, broad and soft
        c = N(W/22, HH/22, 4)
        c = 1 - np.abs(np.tanh(c * 1.1))
        c = np.clip((c - 0.55) / 0.45, 0, 1) ** 2.2
        deep = np.array([0.03, 0.12, 0.30]); mid = np.array([0.08, 0.32, 0.62])
        col = deep + (mid - deep) * np.clip(0.55 + 0.18 * base, 0, 1)[..., None]
        col = col + c[..., None] * np.array([0.30, 0.48, 0.55]) * 1.1
        shade = 0.82 + 0.18 * np.sin(np.pi * v)    # rounded tube
        return col * shade[..., None]
    if style == 'stream':               # B: current flowing round the ring
        n1 = N(W/90, HH/7, 11); n2 = N(W/45, HH/12, 12); n3 = N(W/20, HH/18, 13)
        h = n1 * 0.6 + n2 * 0.3 + n3 * 0.15
        streak = np.clip(h * 0.5 + 0.5, 0, 1)
        hi = np.clip((n2 - 0.9) / 1.2, 0, 1) ** 1.5
        a = np.array([0.04, 0.17, 0.38]); b = np.array([0.15, 0.45, 0.78])
        col = a + (b - a) * streak[..., None]
        col += hi[..., None] * np.array([0.35, 0.45, 0.45]) * 0.6
        shade = 0.78 + 0.22 * np.sin(np.pi * v)
        return col * shade[..., None]
    if style == 'moonwell':             # C: glowing Aether moonwell water
        base = N(W/40, HH/30, 21); c = N(W/18, HH/18, 22)
        cc = np.clip((1 - np.abs(np.tanh(c))) - 0.5, 0, 1) * 2
        a = np.array([0.02, 0.20, 0.40]); b = np.array([0.20, 0.62, 0.95])
        glow = np.clip(0.45 + 0.2 * base + 0.25 * np.sin(np.pi * v), 0, 1)
        col = a + (b - a) * glow[..., None]
        col += (cc ** 2)[..., None] * np.array([0.25, 0.35, 0.30]) * 0.6
        sp = rng.random((H, W)) > 0.9965
        col[sp] = col[sp] * 0.4 + np.array([0.85, 0.95, 1.0]) * 0.6
        return col
    if style == 'ripple':               # D: real surface, lit from top-left
        hgt = N(W/30, HH/26, 31) * 0.7 + N(W/12, HH/12, 32) * 0.3
        gy, gx = np.gradient(hgt)
        return hgt, gx, gy              # lit in annulus space (needs angle)
    if style == 'glass':                # E: clear shallow water over stone
        stone = N(W/14, HH/14, 41)
        stone = np.clip(0.5 + 0.25 * stone, 0, 1)
        c = N(W/26, HH/26, 42); cc = np.clip((1 - np.abs(np.tanh(c))) - 0.5, 0, 1) * 2
        bed = np.array([0.10, 0.22, 0.30]) * (0.7 + 0.6 * stone)[..., None]
        tint = np.array([0.10, 0.40, 0.70])
        col = bed * 0.45 + tint * 0.55
        col += (cc ** 2.0)[..., None] * np.array([0.40, 0.50, 0.50]) * 1.0
        return col * (0.85 + 0.15 * np.sin(np.pi * v))[..., None]

def paint(style, rin):
    base = Image.open(SRC).convert('RGB')
    x0, y0, x1, y1 = 780, 1020, 920, 1150
    crop = base.crop((x0, y0, x1, y1))
    big = np.array(crop.resize(((x1-x0)*K, (y1-y0)*K), Image.BICUBIC)).astype(np.float32) / 255
    Hh, Ww = big.shape[:2]
    yy, xx = np.mgrid[0:Hh, 0:Ww].astype(np.float32)
    cx, cy = (CX - x0) * K, (CY - y0) * K
    dx, dy = xx + .5 - cx, yy + .5 - cy
    r = np.hypot(dx, dy) / (R * K); th = (np.arctan2(dy, dx) / (2*np.pi)) % 1
    W = int(2*np.pi*R*K); H = max(8, int((1 - rin) * R * K))
    s = strip(style, W, H)
    vv = np.clip((r - rin) / (1 - rin), 0, 0.9999); ui = (th * W).astype(int) % W
    vi = (vv * (H - 1))
    v0 = vi.astype(int); v1 = np.minimum(v0 + 1, H - 1); fv = (vi - v0)[..., None]
    if style == 'ripple':
        hgt, gx, gy = s
        def samp(a): return a[v0, ui] * (1 - fv[..., 0]) + a[v1, ui] * fv[..., 0]
        h, ga, gr = samp(hgt), samp(gx), samp(gy)
        ang = th * 2 * np.pi
        # tangent/radial gradient to screen space normal
        nx = -(gr * np.cos(ang) - ga * np.sin(ang)) * 3.0
        ny = -(gr * np.sin(ang) + ga * np.cos(ang)) * 3.0
        # rounded tube normal
        tube = (vv - 0.5) * 1.6
        nx += tube * np.cos(ang); ny += tube * np.sin(ang)
        nz = np.ones_like(nx); L = np.sqrt(nx**2 + ny**2 + nz**2)
        nx, ny, nz = nx/L, ny/L, nz/L
        ld = np.array([-0.45, -0.55, 0.70]); ld /= np.linalg.norm(ld)
        diff = np.clip(nx*ld[0] + ny*ld[1] + nz*ld[2], 0, 1)
        hx, hy, hz = ld[0], ld[1], ld[2] + 1; hl = np.sqrt(hx*hx + hy*hy + hz*hz)
        spec = np.clip((nx*hx + ny*hy + nz*hz) / hl, 0, 1) ** 60
        deep = np.array([0.03, 0.14, 0.34]); sh = np.array([0.12, 0.42, 0.75])
        col = deep + (sh - deep) * (0.35 + 0.65 * diff)[..., None]
        col += (0.10 * np.clip(h, 0, None))[..., None] * np.array([0.1, 0.2, 0.25])
        col += spec[..., None] * 0.85
    else:
        col = s[v0, ui] * (1 - fv) + s[v1, ui] * fv
    # antialiased annulus mask, thin dark outer lip
    aa = 1.0 / (R * K)
    m = np.clip((r - rin) / aa + .5, 0, 1) * np.clip((1 - r) / aa + .5, 0, 1)
    lip = np.clip(1 - (1 - r) / (0.035), 0, 1) * m
    col = col * (1 - 0.45 * lip[..., None])
    out = big * (1 - m[..., None]) + np.clip(col, 0, 1) * m[..., None]
    # gold line on the inner edge
    gw = 0.022
    g = np.clip(1 - np.abs(r - rin) / gw, 0, 1) ** 0.7
    gold = np.array([1.0, 0.70, 0.08])
    out = out * (1 - g[..., None]) + gold * g[..., None]
    # restore the level badge and class medallion (they sit over the ring)
    orig = big
    for (bx, by, br) in ((843.5, 1129.5, 12.5), (891.5, 1083.0, 12.5)):
        bm = np.hypot(xx + .5 - (bx - x0) * K, yy + .5 - (by - y0) * K) / K
        bm = np.clip((br - bm) * 2 + .5, 0, 1)[..., None]
        out = out * (1 - bm) + orig * bm
    hi = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))
    lo = hi.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    real = base.copy(); real.paste(lo, (x0, y0))
    return real, lo

if __name__ == '__main__':
    styles = [('A', 'deep', 'Deep pool'), ('B', 'stream', 'Flowing current'),
              ('C', 'moonwell', 'Moonwell glow'), ('D', 'ripple', 'Lit ripples (3D)'),
              ('E', 'glass', 'Clear shallows')]
    RIN = 0.80
    try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
    except Exception: F = ImageFont.load_default()
    tiles = []
    cur = Image.open(SRC).convert('RGB').crop((780, 1020, 920, 1150))
    tiles.append(('Now', 'current (0.85, electric)', cur))
    for k, st, name in styles:
        real, lo = paint(st, RIN)
        tiles.append((k, name, lo))
        if k == 'A': real.save('/home/claude/wv/real_A.png')
    Z = 3; tw, th_ = 140 * Z, 130 * Z
    board = Image.new('RGB', (tw * 3 + 40, (th_ + 40) * 2 + 10), (24, 24, 28))
    d = ImageDraw.Draw(board)
    for i, (k, name, im) in enumerate(tiles):
        x = 10 + (i % 3) * (tw + 10); y = 10 + (i // 3) * (th_ + 40)
        board.paste(im.resize((tw, th_), Image.LANCZOS), (x, y + 32))
        board.paste(im, (x + tw - 142, y + 32 + th_ - 132))      # real size inset
        d.text((x, y + 4), f'{k}  {name}', fill=(240, 220, 150), font=F)
    board.save('/home/claude/wv/water_board.png')
    # width comparison with the pick
    pick = sys.argv[1] if len(sys.argv) > 1 else 'ripple'
    row = Image.new('RGB', (tw * 3 + 40, th_ + 52), (24, 24, 28)); d = ImageDraw.Draw(row)
    for i, rin in enumerate((0.85, 0.80, 0.76)):
        _, lo = paint(pick, rin)
        x = 10 + i * (tw + 10)
        row.paste(lo.resize((tw, th_), Image.LANCZOS), (x, 42))
        row.paste(lo, (x + tw - 142, 42 + th_ - 132))
        d.text((x, 10), f'ring {round((1-rin)*R,1)} px  (inner {rin})' + ('  now' if rin == .85 else ''), fill=(240, 220, 150), font=F)
    row.save('/home/claude/wv/width_board.png')
