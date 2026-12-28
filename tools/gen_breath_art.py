# The breath bubble's art (AetherSkins 1.30.0; user Dec 28 03:15 "I love C!",
# mock/breath_bar.py). All our own drawing. White with alpha unless noted, so
# the addon tints it: pale blue, blood red when the air is low.
#   br_glow, br_back, br_mask    the soft halo, the dark inside, the round mask
#   br_glass, br_shine           the rim and lower crescent; the white highlight
#   br_water (in color)          dark water; its top edge is the wave
#   br_wave                      the bright surface line and light under it (same wave)
#   br_bubble                    one small bubble
#   br_tube_*                    fatigue and Feign Death: a rounded bar
# br_water and br_wave tile sideways: one tile is 4 radii wide, 2.2 tall, the
# still surface 0.1 down. Run from tools/: python3 gen_breath_art.py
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
    save('br_back', ins * .42); save('br_mask', 1 - ss(.985 - aa, .985 + aa, d))
    dd = np.maximum(d, .01); light = .55 + .45 * np.clip((-X * .5 - Y * .85) / dd, -1, 1); fres = np.clip(d, 0, 1) ** 5
    arc = np.exp(-((d - .80) / .07) ** 2) * ss(.72, .97, (X * .55 + Y * .83) / dd)
    save('br_glass', ins * (.05 * (1 - d * .5) + fres * (.25 + .75 * light) + arc * .55))
    save('br_shine', ins * .95 * np.exp(-(((X + .40) * .83 - (Y + .46) * .55) ** 2 / .035 + ((X + .40) * .55 + (Y + .46) * .83) ** 2 / .009)))
def water():
    X, Y = grid(512, 256, 0, 4, -.1, 2.1); k = 2 * np.pi / 4
    dep = Y - (.036 * np.sin(3 * k * X) + .020 * np.sin(5 * k * X + 1.1)); aa = .009; wat = ss(-aa, aa, dep)
    col = np.array([.020, .090, .170])[None, None] * (1.5 - .5 * np.clip(dep, 0, 2))[..., None]
    save('br_water', wat * .92, col)
    n = noise(512, 256, 8, 4, 5); w = noise(512, 256, 6, 3, 9); n = cv2.remap(n.astype(np.float32), ((np.arange(512)[None] + w * 60)).astype(np.float32), ((np.arange(256)[:, None] + w * 40)).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    q = np.clip(dep, 0, 9); save('br_wave', np.exp(-(dep / .022) ** 2) * .85 + wat * (np.exp(-q / .12) * .22 + np.exp(-((n - .5) / .05) ** 2) * .13 * np.exp(-q * 1.3)))
def bubble():                                        # drawn 3 to 20 px wide, so it's soft and bold
    X, Y = grid(32, 32, -1.3, 1.3, -1.3, 1.3); d = np.hypot(X, Y); dd = np.maximum(d, .01); ins = 1 - ss(.92, 1.12, d)
    rim = np.exp(-((d - .84) / .17) ** 2) * (.45 + .4 * np.clip((-X * .5 - Y * .85) / dd, -1, 1)); sp = np.exp(-((X + .34) ** 2 + (Y + .38) ** 2) / .045)
    save('br_bubble', ins * (.10 + rim + sp * .85))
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
if __name__ == '__main__': orb(); water(); bubble(); tube()
