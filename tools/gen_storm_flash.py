# Lightning inside rain's clouds (user Dec 30 14:55: "a bit of lightning lighting
# up the clouds"). The same 8 clouds as gen_storm_clouds.py, lit by a flash at a
# point inside them: bright and thin near it, dim where cloud's in the way.
#   mm_storm_f<1|2>_<0|1>  two places in each cloud, whole and thinning
#                          (1024 x 256, 4 x 2 cells as in mm_storm_*)
# Usage: python3 -I tools/gen_storm_flash.py [folder]
import sys, numpy as np
src = open('/home/claude/aether-suite/tools/gen_storm_clouds.py').read()
OUT = sys.argv[1] if len(sys.argv) > 1 else None
exec(src[:src.index('\nA = [np.zeros')].replace('\nS = 2 ', '\nS = 1 ').replace('\nS = 2\n', '\nS = 1\n'))
assert S == 1
if OUT: MEDIA = OUT.rstrip('/') + '/'
F_ = [[np.zeros((2 * CHT, 4 * CWD), np.float32) for _ in range(2)] for _ in range(2)]
ex, ey = np.arange(CWD), np.arange(CHT)
win = np.clip(np.minimum(ex, ex[::-1]) / 14, 0, 1)[None, :] * np.clip(np.minimum(ey, ey[::-1]) / 9, 0, 1)[:, None]
for c in range(16):
    j, i = divmod(c, 4); L = rng.uniform(62, 92); balls = []
    for q in range(11):
        u = -0.75 + 1.5 * q / 10 + rng.uniform(-.06, .06); rr = L * rng.uniform(.26, .42) * (1 - .5 * abs(u))
        balls.append((128 + u * L, 74 - rr * rng.uniform(0, .75), D / 2 + rng.uniform(-7, 7), rr))
    if c not in PICK: continue
    B = np.full(x.shape, -1.0, np.float32)
    for bx, by, bz, rr in balls: np.maximum(B, 1 - np.sqrt((x - bx) ** 2 + ((y - by) * 1.1) ** 2 + ((z - bz) * 1.2) ** 2) / rr, out=B)
    n1, n2, n3 = [n[:, j * CHT:(j + 1) * CHT, i * CWD:(i + 1) * CWD] for n in N]
    f0 = B + .22 * (1 - .9 * np.abs(n1)) + .045 * n2 - .12
    whole = smooth(f0, 0, .55) * .15; col = whole.sum(0); mass = np.cumsum(col.sum(0)); mass /= mass[-1]
    jj, ii = divmod(PICK.index(c), 4); cell = (slice(jj * CHT, (jj + 1) * CHT), slice(ii * CWD, (ii + 1) * CWD))
    for k, at in enumerate((.27, .70)):
        sx = int(np.searchsorted(mass, at)); cy_ = np.cumsum(col[:, max(0, sx - 4):sx + 5].sum(1)); sy = int(np.searchsorted(cy_ / cy_[-1], .5)); sz = D * .44
        dx, dy, dz = sx - x, sy - y, sz - z; r_ = np.sqrt(dx * dx + dy * dy + dz * dz)
        for st, (cut, rag, thick) in enumerate(((0, 0, .15), (.20, .16, .085))):
            dens = smooth(f0 - cut + rag * n3, 0, .55) * thick; tau = np.zeros_like(dens); K = 14
            for m in range(K):
                s = (m + .5) / K
                tau += ndimage.map_coordinates(dens, [z + dz * s, y + dy * s, x + dx * s], order=1, mode='constant') / K
            light = np.exp(-.30 * tau * r_) / (1 + (r_ / 26) ** 2)
            cum = np.cumsum(dens, 0); w = np.exp(-.55 * (cum - dens)) * (1 - np.exp(-dens))      # a flash shines out through the front
            F_[k][st][cell] = (w * light).sum(0) * win
for k in range(2):
    top = np.percentile(F_[k][0][F_[k][0] > .01], 99.5)
    for st in range(2): write('mm_storm_f%d_%d' % (k + 1, st), np.clip(F_[k][st] / top, 0, 1) ** .8)
