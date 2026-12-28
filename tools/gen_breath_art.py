# The breath bubble's art (AetherSkins 1.30.0; user Dec 28 03:15 "I love C!",
# mock/breath_bar.py). All our own drawing. White with alpha unless noted, so
# the addon tints it: pale blue, blood red when the air is low.
#   br_glow, br_mask             the soft halo, the round mask
#   br_glass, br_shine           the rim and lower crescent; the white highlight
#   br_deep, br_light, br_rays, br_sun   the way up (1.31.0, mock/breath_lookup.py L1)
#   br_blobs (in color)          4 lumpy air bubbles, and the same 4 out of focus
#   br_blobs_s (in color)        the 4 small, for the far ones
#   br_mist (in color)           a cloud of tiny ones
#   br_skull                     8 frames, the jaw closed to open (mock/skull3d.c)
#   br_eyes (in color)           its eyes on fire
#   br_ring, br_seg              the dark ring round the rim; one lit piece of it
#   br_tube_*                    fatigue and Feign Death: a rounded bar
# Run from tools/: python3 gen_breath_art.py
import os, sys, numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from gen_skins_art import write_rgba
M = os.path.join(HERE, '..', 'AetherHub', 'Media')
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def save(n, a, rgb=None):
    a = np.clip(a, 0, 1).astype(np.float64); rgb = np.ones(a.shape + (3,)) if rgb is None else np.clip(rgb, 0, 1)
    write_rgba(os.path.join(M, n + '.tga'), Image.fromarray((np.dstack([rgb, a]) * 255 + .5).astype(np.uint8), 'RGBA'))
def grid(w, h, x0, x1, y0, y1): X, Y = np.meshgrid((np.arange(w) + .5) / w * (x1 - x0) + x0, (np.arange(h) + .5) / h * (y1 - y0) + y0); return X, Y
def noise(w, h, sx, sy, seed):                       # tiles both ways
    r = np.random.default_rng(seed); out = np.zeros((h, w))
    for o, k in ((1, 1), (2, .5), (4, .25)):
        g = np.pad(r.random((sy * o, sx * o)), 2, mode='wrap'); b = cv2.resize(g, None, fx=w / (sx * o), fy=h / (sy * o), interpolation=cv2.INTER_CUBIC)
        py, px = int(2 * h / (sy * o)), int(2 * w / (sx * o)); out += k * b[py:py + h, px:px + w]
    return (out - out.min()) / (out.max() - out.min())
SPAN = 1.4                                           # the orb's square art reaches 1.4 radii
def orb():
    X, Y = grid(256, 256, -SPAN, SPAN, -SPAN, SPAN); d = np.hypot(X, Y); aa = 1.2 * SPAN / 128; ins = 1 - ss(1 - aa, 1 + aa, d)
    save('br_glow', (np.exp(-((d - 1) / .15) ** 2) * (d > 1) + ins * .0) * .30 * ss(SPAN, 1.2, d))
    save('br_mask', 1 - ss(.985 - aa, .985 + aa, d))
    dd = np.maximum(d, .01); light = .55 + .45 * np.clip((-X * .5 - Y * .85) / dd, -1, 1); fres = np.clip(d, 0, 1) ** 5
    arc = np.exp(-((d - .80) / .07) ** 2) * ss(.72, .97, (X * .55 + Y * .83) / dd)
    save('br_glass', ins * (.05 * (1 - d * .5) + fres * (.25 + .75 * light) + arc * .55))
    save('br_shine', ins * .95 * np.exp(-(((X + .40) * .83 - (Y + .46) * .55) ** 2 / .035 + ((X + .40) * .55 + (Y + .46) * .83) ** 2 / .009)))
def way_up():
    X, Y = grid(256, 256, -SPAN, SPAN, -SPAN, SPAN); d = np.hypot(X, Y)
    save('br_deep', 1 - ss(.99, 1.02, d), np.repeat((1 - .55 * np.clip(d, 0, 1) ** 5)[..., None], 3, 2))
    X, Y = grid(256, 256, -2.6, 2.6, -2.6, 2.6); d = np.hypot(X, Y); n = noise(256, 256, 5, 5, 3); edge = ss(2.6, 2.1, d)       # drawn 2.6 widths of the light to a side
    save('br_light', np.exp(-np.clip(d + (n - .5) * .16, 0, 9) ** 1.5) * edge)
    X, Y = grid(256, 256, -1.6, 1.6, -1.6, 1.6); d = np.hypot(X, Y); th = np.arctan2(Y, X)
    save('br_rays', (.5 + .5 * np.sin(th * 9 + 2.2 * np.sin(th * 4))) ** 1.5 * np.exp(-d / .5) * ss(1.6, 1.2, d) * .5)
    X, Y = grid(256, 256, -4, 4, -4, 4); d = np.hypot(X, Y) + (n - .5) * .22                                                      # 1: the sun's own radius
    save('br_sun', np.clip(1 / (1 + np.exp(np.clip((d - 1) * 8, -50, 50))) + np.exp(-(d / 1.9) ** 2) * .5, 0, 1) * ss(4, 3.4, d))
def blob(seed, n):                                   # one air bubble from below: lumpy, dark rim, lit on the sun's side
    q = np.random.default_rng(seed); y, x = np.mgrid[0:n, 0:n] / n * 2.5 - 1.25 + 1.25 / n; th = np.arctan2(y, x); sq = q.uniform(.72, .98); a = q.uniform(0, 3.14)
    u, v = x * np.cos(a) + y * np.sin(a), (-x * np.sin(a) + y * np.cos(a)) / sq; rad = 1 + sum(q.uniform(-.07, .07) * np.cos(k * th + q.uniform(0, 6.3)) for k in (2, 3, 5))
    d = np.hypot(u, v) / rad; ins = 1 / (1 + np.exp(np.clip((d - 1) * 28, -50, 50))); h = np.sqrt(np.clip(1 - d * d, 0, 1)); m = np.clip(d, 0, 1) / np.maximum(np.hypot(x, y), .01); toward = -x * m * .55 - y * m * .83
    rim = np.exp(-((d - .93) / .10) ** 2); lit = np.clip(toward, 0, 1) ** 2 * np.exp(-((d - .72) / .20) ** 2); back = np.clip(-toward, 0, 1) ** 2.5 * np.exp(-((d - .78) / .12) ** 2); sp = np.exp(-(((x + .36) ** 2 + (y + .44) ** 2) / .022))
    lum = np.clip(.36 + .20 * h - .34 * rim + .75 * lit + .5 * back + sp, 0, 1); col = np.stack([lum ** 1.7 * .9, .12 + lum * .86, .26 + lum * .80], -1)
    return np.dstack([np.clip(col, 0, 1), ins * np.clip(.30 + .55 * rim + .7 * lit + .5 * back + sp, 0, .96)])
def small(a, n):                                     # shrunk with the see-through parts weighed in, so no dark edges
    p = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]); p = cv2.resize(p, (n, n), interpolation=cv2.INTER_AREA); return np.dstack([p[..., :3] / np.maximum(p[..., 3:], 1e-4), p[..., 3]])
def blobs():
    big = [blob(s, 256) for s in (0, 1, 3, 4)]
    def soft(a): p = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]); p = cv2.GaussianBlur(p, (0, 0), 14, borderType=cv2.BORDER_CONSTANT); return np.dstack([p[..., :3] / np.maximum(p[..., 3:], 1e-4), p[..., 3]])
    A = np.vstack([np.hstack([small(b, 64) for b in big]), np.hstack([small(soft(b), 64) for b in big])]); save('br_blobs', A[..., 3], A[..., :3])
    A = np.hstack([small(b, 16) for b in big]); save('br_blobs_s', A[..., 3], A[..., :3])
    q = np.random.default_rng(12); n = 512; A = np.zeros((n, n, 4))                                   # premultiplied
    for _ in range(170):
        r_, t_ = q.random() ** .62 * .9, q.uniform(0, 6.283); z = int(q.uniform(11, 27)); b = small(big[q.integers(4)], z); x, y = int(n / 2 * (1 + r_ * np.cos(t_)) - z / 2), int(n / 2 * (1 + r_ * np.sin(t_)) - z / 2)
        if x < 0 or y < 0 or x + z > n or y + z > n: continue
        s_ = A[y:y + z, x:x + z]; a = b[..., 3:] * (1 - .5 * r_); s_ *= 1 - a; s_ += np.dstack([b[..., :3], np.ones((z, z))]) * a
    A = np.dstack([A[..., :3] / np.maximum(A[..., 3:], 1e-4), A[..., 3]]); A = small(A, 128); save('br_mist', A[..., 3], A[..., :3])
def skull():
    import subprocess, tempfile
    with tempfile.TemporaryDirectory() as t:
        exe = os.path.join(t, 's'); subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', os.path.join(HERE, '..', 'mock', 'skull3d.c'), '-o', exe, '-lm'])
        def render(jaw, eyes): f = os.path.join(t, 'r'); subprocess.check_call([exe, f] + [str(v) for v in (768, jaw, 2, 0, eyes, 0, 0, 0)]); return np.fromfile(f, np.uint8).reshape(768, 768, 4)[130:680, 109:659] / 255.
        F = [render(.15 + .75 * i / 7, 0) for i in range(8)]; fire = render(.15, 3)
    def bone(a): l = np.clip((a[..., :3] @ [.3, .59, .11]) ** 1.25 * 1.15, 0, 1); return small(np.dstack([l, l, l, a[..., 3]]), 128)
    A = np.vstack([np.hstack([bone(a) for a in F[:4]]), np.hstack([bone(a) for a in F[4:]])]); save('br_skull', A[..., 3], A[..., :3])
    e = cv2.resize(np.clip(fire[..., :3] - F[0][..., :3], 0, 1) * [1.5, 1.2, 1.1], (128, 128), interpolation=cv2.INTER_AREA); m = np.clip(e.max(2), 0, 1); save('br_eyes', m, e / np.maximum(e.max(2), 1e-4)[..., None])
def ring():
    X, Y = grid(256, 256, -SPAN, SPAN, -SPAN, SPAN); save('br_ring', np.exp(-((np.hypot(X, Y) - 1.065) / .028) ** 4) * .75, np.broadcast_to([.02, .05, .09], (256, 256, 3)))
    X, Y = grid(64, 64, -6, 6, -6, 6); save('br_seg', np.exp(-(Y / .82) ** 4) * (1 - ss(2.12, 2.42, np.abs(X))))                  # UI units; 48 of them go round
TW, TH, HW, HH = 230.0, 28.75, 106.0, 8.5            # the tube's art and the tube, in UI units
def tube():
    X, Y = grid(1024, 128, -TW / 2, TW / 2, -TH / 2, TH / 2); d = np.hypot(np.maximum(np.abs(X) - (HW - HH), 0), Y) - HH; aa = .16
    ins = 1 - ss(-aa, aa, d); save('br_tube_back', np.maximum(ins * .93, np.exp(-np.maximum(d, 0) / 2.2) * .5 * ss(5.5, 3, d)), np.where(ins[..., None] > .02, [.018, .045, .085], [0, .01, .02]))
    save('br_tube_mask', 1 - ss(-aa, aa, d + 1.5)); save('br_tube_line', np.exp(-((d + .55) / .5) ** 2) * 1.1)
    save('br_tube_shine', (1 - ss(-aa, aa, d + 1.5)) * np.exp(-((Y / HH + .62) / .13) ** 2) * .16)
    n = noise(512, 64, 7, 1, 11); w = noise(512, 64, 5, 1, 12); n = cv2.remap(n.astype(np.float32), ((np.arange(512)[None] + w * 50)).astype(np.float32), ((np.arange(64)[:, None] + w * 20)).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    v = grid(512, 64, 0, 1, -1, 1)[1]; g = np.clip((.55 + .5 * n - .3 * v ** 2 * (v > 0) - .1 * v) * .95 + .35 * np.exp(-((n - .5) / .055) ** 2), 0, 1); save('br_tube_fill', np.full(g.shape, .95), np.repeat(g[..., None], 3, 2))
    X, Y = grid(512, 128, -(2 * HW + 8), 8, -34, 34); e = 1.0 * np.sin(Y * 2 * np.pi * 5 / 68) + .5 * np.sin(Y * 2 * np.pi * 11 / 68 + 1) - X
    save('br_tube_edgemask', ss(-.4, .4, e)); save('br_tube_edge', np.exp(-(e / .75) ** 2) * .75 + np.exp(-np.maximum(e, 0) / 5) * .28 * (e > 0))
if __name__ == '__main__': orb(); way_up(); blobs(); skull(); ring(); tube()
