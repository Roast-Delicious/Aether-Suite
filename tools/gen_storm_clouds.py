# Rain's clouds round the minimap (user Dec 30 07:06 "b3 it is. go ahead"; the
# approved mock is mock/storm_clouds_v3.py, its shapes mock/storm_sprites.py).
# 8 separate clouds, 4 x 2 cells, each in 3 stages as it comes apart (0 whole,
# 1 thinning, 2 wisps). They're lit volumes: light marched through each one
# from the right, top, left, and bottom. The same clouds as the mock, at twice
# its detail. Writes:
#   mm_storm_<stage>       its shape (2048 x 512; stage 2 is 1024 x 256)
#   mm_storm_<stage>_r, _l   its silver underside, lit from the lower right or left (half that size)
#   mm_storm_<0|1>_n1..4     the light it catches from a flash beside it (a quarter)
#   mm_cloud_face (512, +-1.6 radii): outside the map's face, not over the
#                 labels under it. Its edge carries on outward (CLAMP), so
#                 clouds may reach as far as they like.
# Needs scipy, and ~3 GB of memory for half a minute. Then compress ONLY these files (compress_tga.py on a
# copy in a folder of their own: run plainly it re-saves every raw TGA we have).
import math, struct, numpy as np, cv2
from scipy import ndimage
MEDIA = '/home/claude/aether-suite/AetherHub/Media/'
def write(n, alpha):
    a = np.full(alpha.shape + (4,), 255, np.uint8); a[..., 3] = np.clip(np.round(alpha * 255), 0, 255)
    h, w = alpha.shape
    with open(MEDIA + n + '.tga', 'wb') as fh:
        fh.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8)); fh.write(a[::-1][..., [2, 1, 0, 3]].tobytes())
def smooth(v, a, b): v = np.clip((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v)
W, H, D, CWD, CHT = 1024, 512, 64, 256, 128          # the mock's volume; everything below is at S times that
S = 2
PICK = (0, 2, 3, 5, 8, 10, 13, 15)                   # the mock's 16 clouds: these 8, and each mirrored in game
def noise(s, lo, hi, p):
    n = np.random.default_rng(s).normal(size=(D, H, W)).astype(np.float32); F = np.fft.rfftn(n)
    k = np.sqrt(np.fft.fftfreq(D)[:, None, None] ** 2 + np.fft.fftfreq(H)[None, :, None] ** 2 + np.fft.rfftfreq(W)[None, None, :] ** 2)
    r = np.fft.irfftn(F * np.where((k > 1 / hi) & (k < 1 / lo), np.maximum(k, 1e-6) ** -p, 0), s=(D, H, W), axes=(0, 1, 2)).astype(np.float32)
    return r / r.std()
N = [noise(6, 8, 90, 2.5), noise(7, 5, 26, 2.2), noise(8, 10, 60, 2.4)]
rng = np.random.default_rng(21)
z, y, x = (np.mgrid[0:D * S, 0:CHT * S, 0:CWD * S].astype(np.float32) + 0.5) / S - 0.5
def shift(a, dz, dy, dx):                            # a moved, with nothing coming in from the far side
    out = np.zeros_like(a); s = [slice(max(0, -d), a.shape[i] - max(0, d)) for i, d in enumerate((dz, dy, dx))]
    t = [slice(max(0, d), a.shape[i] - max(0, -d)) for i, d in enumerate((dz, dy, dx))]
    out[tuple(t)] = a[tuple(s)]; return out
A = [np.zeros((2 * CHT * S, 4 * CWD * S), np.float32) for _ in range(3)]
LT = [[np.zeros_like(A[0]) for _ in range(4)] for _ in range(3)]
ex, ey = np.arange(CWD * S), np.arange(CHT * S)
win = np.clip(np.minimum(ex, ex[::-1]) / (14 * S), 0, 1)[None, :] * np.clip(np.minimum(ey, ey[::-1]) / (9 * S), 0, 1)[:, None]
for c in range(16):
    j, i = divmod(c, 4); L = rng.uniform(62, 92); B = None
    balls = []
    for q in range(11):
        u = -0.75 + 1.5 * q / 10 + rng.uniform(-.06, .06); rr = L * rng.uniform(.26, .42) * (1 - .5 * abs(u))
        balls.append((128 + u * L, 74 - rr * rng.uniform(0, .75), D / 2 + rng.uniform(-7, 7), rr))
    if c not in PICK: continue
    B = np.full(x.shape, -1.0, np.float32)
    for bx, by, bz, rr in balls:
        np.maximum(B, 1 - np.sqrt((x - bx) ** 2 + ((y - by) * 1.1) ** 2 + ((z - bz) * 1.2) ** 2) / rr, out=B)
    n1, n2, n3 = [ndimage.zoom(n[:, j * CHT:(j + 1) * CHT, i * CWD:(i + 1) * CWD], S, order=3, mode='nearest', grid_mode=True) for n in N]
    # finer grain than the mock's grid could hold
    g = ndimage.gaussian_filter(np.random.default_rng(90 + c).normal(size=x.shape).astype(np.float32), 1.6); g /= g.std()
    f0 = B + .22 * (1 - .9 * np.abs(n1)) + .045 * n2 + .022 * g - .12
    jj, ii = divmod(PICK.index(c), 4); cell = (slice(jj * CHT * S, (jj + 1) * CHT * S), slice(ii * CWD * S, (ii + 1) * CWD * S))
    for st, (cut, rag, thick) in enumerate(((0, 0, .15), (.20, .16, .085), (.34, .30, .045))):
        dens = smooth(f0 - cut + rag * n3, 0, .55) * thick / S
        cum = np.cumsum(dens, 0); w = np.exp(-(cum - dens)) * (1 - np.exp(-dens)); a = w.sum(0); front = np.exp(-.45 * cum)
        A[st][cell] = a * win
        for k in range(4):
            ph = k * math.pi / 2; du, dv = -math.cos(ph), math.sin(ph); od = np.zeros_like(dens)
            for m in range(1, 11):
                s = m * 5
                od += shift(dens, int(s * .55) * S, -int(round(dv * s)) * S, -int(round(du * s)) * S) * 5 * S
            LT[st][k][cell] = (w * (.8 * np.exp(-.42 * od) + .2 * front)).sum(0) * win
half = lambda a: cv2.resize(a, (a.shape[1] // 2, a.shape[0] // 2), interpolation=cv2.INTER_AREA)
ext = [0, 0]
for st in range(3):
    red = half if st == 2 else (lambda a: a)
    write('mm_storm_%d' % st, red(A[st]))
    # Dec 30 16:28 (mock/storm_lightning.py "deep", the picture he picked): a silver underside, lit from
    # the lower right (_r) or lower left (_l), its middle tones sunk so the crown stays dark. (Lit from
    # above, tried: most of the cloud goes pale, "uniformly gray" again.)
    l = [half(red(q)) for q in LT[st]]; W_ = .55 / (math.pi / 2)
    # (LT's k is where the cloud is from the light: 0 right of it, so lit from the left; 1 above it, so lit from below; ...)
    for n, k in (('r', 2), ('l', 0)): write('mm_storm_%d_%s' % (st, n), np.clip((l[1] * (1 - W_) + l[k] * W_) * 1.12, 0, 1) ** 2.6)
    # what a cloud right of, above, left of, below (1-4) a flash catches of it; soft, so small
    if st < 2:
        for k in range(4): write('mm_storm_%d_n%d' % (st, k + 1), half(l[k]))
    for n in range(8):
        jj, ii = divmod(n, 4); q = A[st][jj * CHT * S:(jj + 1) * CHT * S, ii * CWD * S:(ii + 1) * CWD * S] > 0.012
        xs, ys = np.where(q.any(0))[0], np.where(q.any(1))[0]
        ext[0] = max(ext[0], abs(xs[0] / (CWD * S) - .5), abs(xs[-1] / (CWD * S) - .5)); ext[1] = max(ext[1], abs(ys[0] / (CHT * S) - .5), abs(ys[-1] / (CHT * S) - .5))
print('a cloud reaches at most %.3f of its cell sideways, %.3f up/down' % tuple(ext))
# outside the map's face, not over the labels (as mm_cloud_out in gen_sky_art2.py, without its reach)
M, MS, MPX, RCR = 1024, 1.6, 147.7, 409.5 / 399.3
yy, xx = np.mgrid[0:M, 0:M] + 0.5; X = (xx - M / 2) / (M / 2) * MS; Y = (M / 2 - yy) / (M / 2) * MS
out = np.clip((np.hypot(X, Y) - (1 - 0.5 / MPX)) / (1.5 / MPX), 0, 1)
out *= 1 - smooth(-Y, RCR + 0.02, RCR + 0.05) * (1 - smooth(np.abs(X), 0.43, 0.47))
write('mm_cloud_face', half(out.astype(np.float32)))
