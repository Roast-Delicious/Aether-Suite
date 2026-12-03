# Flame flipbooks (Dec 3 03:17-03:25): the approved mockup's flames
# (mock/out_flames_redder.gif: glow3 mode 'E'), pre-rendered per piece of
# every figure and per weapon, so the game plays back exactly that look.
# Each book: 32 frames (8x4 atlas of 64 px cells, 512x256) of a 4-second loop
# (the noise repeats every Hp/2 rows, scrolled one period per loop, at the
# mockup's speed); white + alpha, tinted gold or red in game; a square crop
# round the piece and the reach of its flames.
#   fb_<figure>_<piece>.tga, fb_w_<weapon>.tga; geometry in AetherSkins_ArmorData.lua
import sys, math, os, pickle, struct
sys.argv = ['x']; sys.path.insert(0, '/home/claude/models')
import numpy as np, cv2
import weapons as W
S, Wp, Hp = W.S, W.Wp, W.Hp
OUT = '/home/claude/Aether-Suite/AetherHub/Media/armor/'
NF, COLS, CELL = 32, 8, 64
P = Hp // 2                                     # the noise's vertical period (one per loop)
def tile_noise(h, w, sigma, seed):
    r = np.random.default_rng(seed).standard_normal((h, w)); F = np.fft.fft2(r)
    ky = np.fft.fftfreq(h)[:, None]; kx = np.fft.fftfreq(w)[None, :]
    F *= np.exp(-(kx ** 2 + ky ** 2) * (2 * math.pi * sigma) ** 2 / 2); n = np.real(np.fft.ifft2(F)); return (n - n.mean()) / n.std()
def k_(px): n = max(1, int(px)); return np.ones((2 * n + 1, 2 * n + 1), np.uint8)
# kinds: 'n' the approved damaged flames; 'b' broken: fuller (user Dec 3 03:42,
# option 2); 'f' the flare when a piece first turns damaged or broken: taller
# and fuller, played once over 2 s (option 3)
KIND = {'n': dict(th=0.44, gain=1.4, reach=1.0), 'b': dict(th=0.36, gain=1.6, reach=1.0), 'f': dict(th=0.26, gain=2.0, reach=1.6)}
def flames(m, n1, n2, kind='n'):
    """the mockup's flame for one piece (glow2/glow3 'E'), as alpha"""
    K = KIND[kind]; th, reach = K['th'], K['reach']
    h, w = m.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dy = (1.75 + 1.65 * n1) * S * reach; dx = 1.2 * n2 * S
    heat = np.clip(0.5 + 0.4 * (0.7 * n1 + 0.3 * n2), 0, 1) ** 1.3
    rb = np.clip(m - cv2.erode(m, k_(0.5 * S)), 0, 1)
    sb = cv2.GaussianBlur(rb, (0, 0), 0.6 * S)
    lk = cv2.remap(sb, xx + dx.astype(np.float32), yy + np.maximum(dy * 0.42, 0).astype(np.float32), cv2.INTER_LINEAR, borderValue=0)
    fl = np.clip(lk * np.clip((heat - th) * 3.0, 0, 1) * K['gain'], 0, 1) * np.clip(cv2.dilate(m, k_(0.5 * S * reach)), 0, 1)
    inner = np.clip(fl * 1.3, 0, 1)
    soft = cv2.GaussianBlur(m, (0, 0), 0.9 * S)
    lick2 = cv2.remap(soft, xx + dx.astype(np.float32), yy + np.maximum(dy * 0.8, 0).astype(np.float32), cv2.INTER_LINEAR, borderValue=0)
    fire2 = np.clip(lick2 * np.clip((heat - th) * 3.2, 0, 1), 0, 1) * np.clip(cv2.dilate(m, k_(1.1 * S * reach)), 0, 1) * (1 - m)
    return np.clip(np.maximum(inner, fire2 * 0.8), 0, 1)
def book(m, n1t, n2t, rect, kind='n'):
    """rect = (x0, y0, side) square crop on the canvas. 'n'/'b': 32 frames of a
    4 s loop (8x4); 'f': 16 frames, the first 2 s, played once (4x4)"""
    x0, y0, side = rect
    nf, cols = (16, 4) if kind == 'f' else (NF, COLS)
    atlas = np.zeros((CELL * nf // cols, CELL * cols, 4), np.float32); atlas[..., :3] = 255
    for k in range(nf):
        s1 = int(round(k / NF * P)); s2 = int(round(2 * k / NF * P)) % P
        n1 = np.roll(n1t, -s1, axis=0)[:m.shape[0]]; n2 = np.roll(n2t, -s2, axis=0)[:m.shape[0]]
        a = flames(m, n1, n2, kind)
        crop = np.zeros((side, side), np.float32)
        sx0, sy0 = max(0, x0), max(0, y0); sx1, sy1 = min(m.shape[1], x0 + side), min(m.shape[0], y0 + side)
        crop[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = a[sy0:sy1, sx0:sx1]
        cell = cv2.resize(crop, (CELL, CELL), interpolation=cv2.INTER_AREA)
        r, c = divmod(k, cols)
        atlas[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL, 3] = np.clip(cell, 0, 1) * 255
    return atlas
def write(name, rgba):
    h, w = rgba.shape[:2]
    with open(OUT + name + '.tga', 'wb') as fh:
        fh.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8))
        fh.write(rgba[::-1][..., [2, 1, 0, 3]].astype(np.uint8).tobytes())
def rect_for(m, padx=1.6 * S, padup=3.2 * S, paddn=1.0 * S):
    ys, xs = np.where(m > 0.3)
    x0, x1, y0, y1 = xs.min() - padx, xs.max() + padx, ys.min() - padup, ys.max() + paddn
    side = int(max(x1 - x0, y1 - y0)); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return int(cx - side / 2), int(cy - side / 2), side
def noise_tiles(h, w):
    """the two flame noises, one period P tall, tiled to cover h x w after any shift"""
    n1p = tile_noise(P, Wp, 3.0 * S / 2, 31); n2p = tile_noise(P, Wp, 1.2 * S / 2, 32)
    reps_y = (h + 2 * P) // P + 1; reps_x = w // Wp + 1
    return np.tile(n1p, (reps_y, reps_x))[:, :w], np.tile(n2p, (reps_y, reps_x))[:, :w]
