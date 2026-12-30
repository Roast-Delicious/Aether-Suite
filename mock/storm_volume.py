# Storm clouds rendered as a lit volume (Dec 30): billowy bodies carved by 3D
# noise, light marched through them, seen from the front. Tiles both ways.
# Writes <out>.npz: a (alpha), l1..l4 (lit from the right/top/left/bottom as
# seen from the map, like mm_cloud_*_l1..4).
# Usage: python3 -I mock/storm_volume.py out.npz [seed]
import sys, math, numpy as np, cv2
W, H, D = 1024, 512, 72
out = sys.argv[1]; seed = int(sys.argv[2]) if len(sys.argv) > 2 else 5
rng = np.random.default_rng(seed)
def noise(s, lo, hi, p):
    # periodic 3D noise with wavelengths lo..hi texels, power falling as p
    n = np.random.default_rng(s).normal(size=(D, H, W)).astype(np.float32)
    F = np.fft.rfftn(n)
    k = np.sqrt(np.fft.fftfreq(D)[:, None, None] ** 2 + np.fft.fftfreq(H)[None, :, None] ** 2 + np.fft.rfftfreq(W)[None, None, :] ** 2)
    g = np.where((k > 1 / hi) & (k < 1 / lo), np.maximum(k, 1e-6) ** -p, 0)
    r = np.fft.irfftn(F * g, s=(D, H, W), axes=(0, 1, 2)).astype(np.float32)
    return r / r.std()
n1, n2 = noise(1 + seed, 9, 110, 2.6), noise(2 + seed, 5, 26, 2.2)
bill = 1 - np.abs(n1) * 0.9                         # round billows with creases between them
z, y, x = np.mgrid[0:D, 0:H, 0:W].astype(np.float32)
body = np.full((D, H, W), -1.0, np.float32)
spots = [(90, 60), (350, 120), (610, 50), (870, 130), (200, 225), (480, 265), (745, 225), (1000, 290), (90, 370), (350, 400), (620, 385), (880, 430)]
for cx, cy in spots:
    cx += rng.uniform(-30, 30); cy += rng.uniform(-18, 18); L = rng.uniform(80, 135)
    for i in range(9):
        u = rng.uniform(-1, 1); r = L * rng.uniform(0.26, 0.46) * (1 - 0.45 * abs(u))
        bx, by, bz = cx + u * L, cy + 8 - r * rng.uniform(0.1, 0.9), D / 2 + rng.uniform(-9, 9)
        dx = (x - bx + W / 2) % W - W / 2; dy = (y - by + H / 2) % H - H / 2
        np.maximum(body, 1 - np.sqrt(dx * dx + dy * dy + ((z - bz) * 1.15) ** 2) / r, out=body)
f = body + 0.22 * bill + 0.045 * n2 - 0.12
def smooth(v, a, b): v = np.clip((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v)
dens = smooth(f, 0.0, 0.55) * 0.15
T = np.exp(-np.concatenate([np.zeros((1, H, W), np.float32), np.cumsum(dens, 0)[:-1]]))  # what the eye still sees at each depth
w = T * (1 - np.exp(-dens)); a = w.sum(0)
res = {'a': a}
front = np.exp(-0.45 * np.cumsum(dens, 0))
for k in range(4):
    ph = k * math.pi / 2; du, dv = -math.cos(ph), math.sin(ph)     # a step toward the light (the map)
    od = np.zeros_like(dens); step = 3
    for i in range(1, 17):
        sx, sy = int(round(du * i * step)), int(round(dv * i * step)); sz = -int(i * step * 0.55)
        s = np.roll(dens, (-sy, -sx), (1, 2))
        if -sz < D: od[-sz:] += s[:D + sz] * step              # light also leans in from the front
    light = 0.80 * np.exp(-0.42 * od) + 0.20 * front
    res['l%d' % (k + 1)] = (w * light).sum(0) / np.maximum(a, 1e-4)
np.savez_compressed(out, **{k: v.astype(np.float32) for k, v in res.items()})
prev = np.full((H, W, 3), 53.0); L_ = res['l2'][..., None]
col = np.array([22, 25, 31]) * (1 - L_) + np.array([150, 158, 170]) * L_
cv2.imwrite(out.replace('.npz', '.png'), (prev * (1 - a[..., None]) + col[..., ::-1] * a[..., None]).clip(0, 255).astype(np.uint8))
print('alpha mean %.3f, lit %.2f..%.2f' % (a.mean(), np.percentile(res['l2'][a > .5], 5), np.percentile(res['l2'][a > .5], 95)))
