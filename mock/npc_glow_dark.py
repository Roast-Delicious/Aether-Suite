# The trainer glow again (user Dec 29 09:36: "i see the glow but it's very
# faint"). In the game it's the same mid blue as the rings of stacked icons,
# and thin. On his own screenshot, with the real art.
# Then (09:50) "how about something a bit darker. most maps are pretty bright":
# deep blues and a violet, also over a dimmed map to see them on a dark one.
# usage: npc_glow_dark.py <screenshot 2560x1600> <out.png>
import sys, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.realpath(__file__)) + '/../AetherHub/Media/'
im = np.asarray(Image.open(sys.argv[1]).convert('RGB'), np.float32) / 255; K = 2560 / 2419; D = 18.8
art = lambda n: np.asarray(Image.open(H + n + '.tga').convert('RGBA'), np.float32)[..., 3] / 255
GLOW, RING = art('wp_glow'), art('wp_ring')
P = [((385, 470), [(530,170),(560,230),(545,205),(268,295),(370,370),(345,335),(330,420),(300,370),(315,395),(370,468),(375,540),(455,490),(625,362)], [(605,268),(415,412),(500,538)], [(578,405),(440,565)]),
     ((360, 700), [(1240-1020,210),(1255-1020,228),(1275-1020,245),(1290-1020,370),(1310-1020,385),(1330-1020,400),(1440-1020,195),(1470-1020,312)], [(1320-1020,292),(1370-1020,450)], [(1478-1020,245)])]
COL = {1: (.04, .24, .85), 2: (.02, .10, .48), 3: (.36, .06, .72)}
def draw(kind, p, z=5, dim=1):
    (x0, y0), icons, counts, mine = p; x0, y0 = int(x0 * K), int(y0 * K); w, h = 180, 137; src = im[y0:y0 + h, x0:x0 + w]
    c = np.clip(cv2.resize(src, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC), 0, 1); keep = c.copy(); c = c * dim; f = lambda q: (q[0] * w / 1020, q[1] * h / 780)
    yy, xx = np.mgrid[0:h * z, 0:w * z].astype(np.float32); xx, yy = (xx + .5) / z, (yy + .5) / z
    def lay(tex, q, size, col, a):
        k = tex.shape[0]; m = cv2.remap(tex, ((xx - q[0]) / size + .5) * k - .5, ((yy - q[1]) / size + .5) * k - .5, cv2.INTER_LINEAR, borderValue=0) * a
        c[:] = c + (np.float32(col) - c) * m[..., None]
    def back(q, r): m = np.clip((r - np.hypot(xx - q[0], yy - q[1])) * z, 0, 1)[..., None]; c[:] = keep * m + c * (1 - m)
    if kind or dim < 1:
        M = [f(q) for q in mine]
        for q in M if kind else ():
            lay(GLOW, q, 3.7 * D, COL[kind], 1)
        for q in icons: back(f(q), D / 2 + .3)
        for q in M: back(q, D / 2 + .2)
        for q in counts: back(f(q), 7.6)
    return (np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)
F = lambda n: ImageFont.truetype(H + 'Fonts/FiraSans-SemiBold.ttf', n); rows = []
for k, name in enumerate(('Installed now', 'D  Royal blue', 'E  Navy', 'F  Deep violet')):
    big = np.hstack([draw(k, p, 4) for p in P] + [draw(k, P[0], 4, .38)]); act = np.vstack([draw(k, p, 1) for p in P]); act = np.pad(act, ((0, big.shape[0] - act.shape[0]), (20, 0), (0, 0)))
    row = np.hstack([big, act]); lab = Image.new('RGB', (row.shape[1], 38), (10, 18, 32)); d = ImageDraw.Draw(lab); d.text((12, 19), name, (255, 176, 0) if k else (170, 176, 190), F(22), anchor='lm'); d.text((row.shape[1] - 180, 19), 'actual size', (150, 190, 230), F(17), anchor='lm')
    d.text((1452, 19), 'if the map were dark', (150, 190, 230), F(17), anchor='lm')
    rows += [np.asarray(lab), row]
Image.fromarray(np.vstack(rows)).save(sys.argv[2])
