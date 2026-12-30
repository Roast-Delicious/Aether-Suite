# Lightning inside rain's clouds (user Dec 30 14:55: "a bit of lightning lighting
# up the clouds"). The same 8 clouds as gen_storm_clouds.py, lit by a flash at a
# point inside them: bright and thin near it, dim where cloud's in the way.
#   mm_storm_f<1|2>_<0|1>  two places in each cloud, whole and thinning
#                          (1024 x 256, 4 x 2 cells as in mm_storm_*)
#   mm_storm_bolts         8 forked bolts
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
def rgba(n, v, scale):                                        # v: h x w x 3, light to add; drawn as color x alpha
    v = np.clip(v / scale, 0, 1); a = v.max(2); o = np.zeros(v.shape[:2] + (4,), np.uint8)
    o[..., :3] = np.round(v / np.maximum(a, 1e-4)[..., None] * 255); o[..., 3] = np.round(a * 255); h, w = a.shape
    with open(MEDIA + n + '.tga', 'wb') as fh:
        fh.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8)); fh.write(o[::-1][..., [2, 1, 0, 3]].tobytes())
ICE = np.array([.62, .78, 1.0])
for k in range(2):
    top = np.percentile(F_[k][0][F_[k][0] > .01], 99.5)
    for st in range(2):
        a = (np.clip(F_[k][st] / top, 0, 1) ** .8)[..., None]
        rgba('mm_storm_f%d_%d' % (k + 1, st), a * .95 * ICE + a ** 3 * .7, 1.65)       # the game adds it twice, for the 1.65
# The bolts (the player arrow's style: big bends, then small ones, with forks): 4 x 2 cells,
# a map radius each. 0-4 strike down from (.5, .12); 5-7 go up and out from (.22, .72), to the right.
def bolt(seed, a, b, wob=.16):
    g = np.random.default_rng(seed)
    def frac(a, b, amp, lv):
        p = np.array([a, b], float)
        for z in range(lv):
            m = (p[1:] + p[:-1]) / 2; d = np.diff(p, axis=0); m += np.stack([d[:, 1], -d[:, 0]], 1) * g.normal(0, amp, (len(m), 1)).clip(-2 * amp, 2 * amp)
            q = np.empty((len(p) + len(m), 2)); q[::2] = p; q[1::2] = m; p = q
        return p
    a, b = np.array(a, float), np.array(b, float); main = frac(a, b, wob, 6); out = [(main, 1.0)]; L_ = np.hypot(*(b - a))
    for _ in range(5):
        j = int(g.integers(8, 50)); dr = main[j + 6] - main[j - 6]; an = math.atan2(dr[1], dr[0]) + g.choice([-1, 1]) * g.uniform(.4, 1.0); ln = L_ * g.uniform(.15, .38)
        out.append((frac(main[j], main[j] + ln * np.array([math.cos(an), math.sin(an)]), .16, 4), .5))
    return out
C_, SS_ = 256, 4; sheet = np.zeros((2 * C_, 4 * C_, 4), np.uint8); PX = C_ / 136.0         # a map radius was 136 px on the mock
fade = np.clip(np.minimum(np.arange(C_), np.arange(C_)[::-1]) / 12, 0, 1); fade = fade[None] * fade[:, None]
for n in range(8):
    seed = 70 + n
    for t_ in range(40):                                      # one that stays inside its cell
        g = np.random.default_rng(seed); P_ = bolt(seed, (.5, .12), (.5 + g.uniform(-.07, .07), .12 + g.uniform(.62, .74))) if n < 5 else bolt(seed, (.22, .72), (.22 + g.uniform(.40, .50), .72 - g.uniform(.26, .36)))
        q = np.vstack([p for p, _ in P_])
        if q.min() > .07 and q.max() < .93: break
        seed += 100
    m = np.zeros((C_ * SS_, C_ * SS_), np.uint8)
    for p, w in P_: cv2.polylines(m, [np.int32(np.round(p * C_ * SS_ * 16))], False, int(255 * (.45 + .55 * w)), max(1, round((1.5 if w == 1 else .8) * .8 * PX * SS_)), cv2.LINE_AA, 4)
    core = cv2.resize(m, (C_, C_), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; bl = lambda s_: cv2.GaussianBlur(core, (0, 0), s_ * PX)
    d = np.clip(bl(6) * 2.2, 0, .6)[..., None]; c_ = np.clip(core * 1.5, 0, 1)[..., None]
    al = 1 - (1 - d) * (1 - c_)                               # night blue round it, light on that, the white core: as one picture
    col = (d * np.array([.10, .16, .32]) + bl(5)[..., None] * 1.6 * np.array([.35, .60, 1]) + bl(1.6)[..., None] * .9 * ICE) * (1 - c_) + c_ * np.array([.93, .97, 1])
    al = np.maximum(al, np.clip(col.max(2, keepdims=True), 0, 1)); y0, x0 = n // 4 * C_, n % 4 * C_
    sheet[y0:y0 + C_, x0:x0 + C_, :3] = np.round(np.clip(col / np.maximum(al, 1e-4), 0, 1) * 255); sheet[y0:y0 + C_, x0:x0 + C_, 3] = np.round(al[..., 0] * fade * 255)
with open(MEDIA + 'mm_storm_bolts.tga', 'wb') as fh:
    fh.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, 4 * C_, 2 * C_, 32, 8)); fh.write(sheet[::-1][..., [2, 1, 0, 3]].tobytes())
