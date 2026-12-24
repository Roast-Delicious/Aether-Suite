# A Warlock's clouds that can't be taken for a Mage's (user, Dec 24 13:36: "the
# warlock color is a bit subdued ... confirm whether I'm looking at a warlock
# or mage"). His own target portrait, its clouds recolored with the addon's own
# formula (TintGlow). python3 warlock_clouds.py <screenshot> <out.png>
import sys, os, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
F = os.path.dirname(os.path.realpath(__file__)) + '/../AetherHub/Media/Fonts/FiraSans-%s.ttf'
m = cv2.imread(sys.argv[1]).astype(np.float32); k = m.shape[1] / 2419
def ramp(v, up=1):                      # AetherFrames TintGlow: dark and bright end of the clouds, RGB 0-1
    v = np.array(v, np.float32); s = min(1, .86 * up / max(1, v.max() * .98 + .165)); return np.minimum(1, (v * .24 + .025) * up), np.minimum(1, (v * .98 + .165) * s)
cx, cy, r = 1532 * k, 1138 * k, 58 * k; x0, y0 = int(cx - r), int(cy - r); n = int(2 * r)
P = m[y0:y0 + n, x0:x0 + n].copy(); yy, xx = np.mgrid[:n, :n]
rr = np.hypot(xx - (cx - x0) + .5, yy - (cy - y0) + .5) / k
lo, hi = ramp((.53, .53, .93)); lo, hi = lo[::-1] * 255, hi[::-1] * 255; d = hi - lo
t = ((P - lo) @ d) / (d @ d); res = np.linalg.norm(P - (lo + t[..., None] * d), axis=2)
bg = ((res < 17) & (rr < 42.5)).astype(np.uint8); cnt, lab, st, _ = cv2.connectedComponentsWithStats(bg, connectivity=4)
bg = np.isin(lab, [i for i in range(1, cnt) if st[i, 4] > 60]).astype(np.uint8); A = cv2.GaussianBlur(bg.astype(np.float32), (0, 0), .6)[..., None]
def paint(v, up=1, top=None):
    a, b = ramp(v, up); b = np.array(top, np.float32) if top else b; a, b = a[::-1] * 255, b[::-1] * 255
    return np.clip(P * (1 - A) + (a + t[..., None] * (b - a)) * A, 0, 255)
O = [('Today', paint((.53, .53, .93))), ('W1  Same color, brighter', paint((.53, .53, .93), 1.4)), ('W2  Violet', paint((.56, .34, 1), 1.15)), ('W3  Deep purple', paint((.66, .25, .95), 1.1)), ('W4  Violet, fel green', paint((.50, .24, .85), 1.2, (.45, .92, .30)))]
C = [('Mage', paint((.25, .78, .92))), ('Shaman', paint((0, .44, .87), 1.6)), ('You and your pet', paint((.30, .65, 1))), ('Paladin', paint((.96, .55, .73)))]
Z = 260; W = 20 + 5 * (Z + 16); S = Image.new('RGB', (W, 900), (22, 25, 31)); dr = ImageDraw.Draw(S); f = lambda s, w='Regular': ImageFont.truetype(F % w, s)
def pic(a, s): return Image.fromarray(a[..., ::-1].astype(np.uint8)).resize((s, s), Image.LANCZOS)
dr.text((20, 12), 'Warlock', font=f(26, 'SemiBold'), fill=(240, 240, 240)); dr.text((20, 356), 'What it has to stand apart from', font=f(26, 'SemiBold'), fill=(240, 240, 240))
for y, L in ((50, O), (394, C)):
    for i, (nm, a) in enumerate(L): S.paste(pic(a, Z), (20 + i * (Z + 16), y)); dr.text((20 + i * (Z + 16), y + Z + 6), nm, font=f(20), fill=(205, 205, 210))
dr.text((20, 700), 'Actual size, each Warlock beside the Mage', font=f(26, 'SemiBold'), fill=(240, 240, 240))
for i, (nm, a) in enumerate(O): x = 20 + i * (Z + 16); S.paste(pic(a, n), (x, 744)); S.paste(pic(C[0][1], n), (x + n + 2, 744)); dr.text((x, 744 + n + 4), nm.split('  ')[0] + ' | Mage', font=f(16), fill=(170, 170, 175))
S.save(sys.argv[2])
lab = lambda v: cv2.cvtColor(np.float32([[v]]), cv2.COLOR_BGR2LAB)[0, 0]
mid = lambda a: lab((a[bg > 0].mean(0)) / 255)
for nm, a in O: print(nm, 'Mage %.0f  Shaman %.0f  you %.0f  Paladin %.0f' % tuple(np.linalg.norm(mid(a) - mid(c)) for _, c in C))
print('fit', float(res[bg > 0].mean()))
