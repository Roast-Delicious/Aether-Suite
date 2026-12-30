# 16 separate storm clouds (4 x 4 cells of 256 x 128), each in 3 stages as it
# comes apart (0 whole, 1 thinning, 2 wisps), lit from 4 sides. A lit volume,
# like storm_volume.py, but one cloud per cell, so each can live its own life
# in game (user Dec 30 05:29: "the circle of cloud visibility can be clearly
# seen. we should mask it by having clouds fade into view then dissipate").
# Usage: python3 -I mock/storm_sprites.py out.npz
import sys, math, numpy as np, cv2
W, H, D, CWD, CHT = 1024, 512, 64, 256, 128
rng = np.random.default_rng(21)
def noise(s, lo, hi, p):
    n = np.random.default_rng(s).normal(size=(D, H, W)).astype(np.float32); F = np.fft.rfftn(n)
    k = np.sqrt(np.fft.fftfreq(D)[:, None, None] ** 2 + np.fft.fftfreq(H)[None, :, None] ** 2 + np.fft.rfftfreq(W)[None, None, :] ** 2)
    r = np.fft.irfftn(F * np.where((k > 1 / hi) & (k < 1 / lo), np.maximum(k, 1e-6) ** -p, 0), s=(D, H, W), axes=(0, 1, 2)).astype(np.float32)
    return r / r.std()
n1, n2, n3 = noise(6, 8, 90, 2.5), noise(7, 5, 26, 2.2), noise(8, 10, 60, 2.4)
z, y, x = np.mgrid[0:D, 0:CHT, 0:CWD].astype(np.float32)
body = np.full((D, H, W), -1.0, np.float32)
for c in range(16):
    j, i = divmod(c, 4); B = np.full((D, CHT, CWD), -1.0, np.float32); L = rng.uniform(62, 92)
    for q in range(11):
        u = -0.75 + 1.5 * q / 10 + rng.uniform(-.06, .06); rr = L * rng.uniform(.26, .42) * (1 - .5 * abs(u))
        bx, by, bz = 128 + u * L, 74 - rr * rng.uniform(0, .75), D / 2 + rng.uniform(-7, 7)
        np.maximum(B, 1 - np.sqrt((x - bx) ** 2 + ((y - by) * 1.1) ** 2 + ((z - bz) * 1.2) ** 2) / rr, out=B)
    body[:, j * CHT:(j + 1) * CHT, i * CWD:(i + 1) * CWD] = B
ex = np.minimum(np.arange(W) % CWD, CWD - 1 - np.arange(W) % CWD); ey = np.minimum(np.arange(H) % CHT, CHT - 1 - np.arange(H) % CHT)
win = np.clip(ex / 14, 0, 1)[None, :] * np.clip(ey / 9, 0, 1)[:, None]
def smooth(v, a, b): v = np.clip((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v)
f0 = body + .22 * (1 - .9 * np.abs(n1)) + .045 * n2 - .12
res = {}
for st, (cut, rag, thick) in enumerate(((0, 0, .15), (.20, .16, .085), (.34, .30, .045))):
    dens = smooth(f0 - cut + rag * n3, 0, .55) * thick
    w = np.exp(-np.concatenate([np.zeros((1, H, W), np.float32), np.cumsum(dens, 0)[:-1]])) * (1 - np.exp(-dens)); a = w.sum(0)
    front = np.exp(-.45 * np.cumsum(dens, 0)); res['a%d' % st] = (a * win).astype(np.float32)
    for k in range(4):
        ph = k * math.pi / 2; du, dv = -math.cos(ph), math.sin(ph); od = np.zeros_like(dens)
        for i in range(1, 11):
            s = i * 5; sz = int(s * .55)
            if sz < D: od[sz:] += np.roll(dens, (-int(round(dv * s)), -int(round(du * s))), (1, 2))[:D - sz] * 5
        res['l%d_%d' % (st, k + 1)] = ((w * (.8 * np.exp(-.42 * od) + .2 * front)).sum(0) / np.maximum(a, 1e-4)).astype(np.float32)
np.savez_compressed(sys.argv[1], **res)
P = []
for st in range(3):
    a, l = res['a%d' % st][..., None], res['l%d_2' % st][..., None]
    P.append(np.full((H, W, 3), 53.) * (1 - a) + (np.array([38, 32, 29]) * (1 - l) + np.array([172, 161, 153]) * l) * a)
cv2.imwrite(sys.argv[1].replace('.npz', '.png'), np.vstack(P).clip(0, 255).astype(np.uint8))
