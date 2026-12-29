# See-through trainer glow (user Dec 29 11:42: "the glow is a bit much. can it
# be transparent?"), on a frame of his clip (Durotar). The solid glow is taken
# off the frame first, and the map under it filled in, so it's a bit blurry there.
# usage: npc_glow_soft.py <frame 2304x1440 at 8.5 s> <out.png>
import sys, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.realpath(__file__)) + '/../AetherHub/Media/'
im = np.asarray(Image.open(sys.argv[1]).convert('RGB'), np.float32) / 255; T = np.asarray(Image.open(H + 'wp_glow.tga').convert('RGBA'), np.float32)[..., 3] / 255
D, S = 16.2, 120; COL = np.float32((.06, .22, .84)); V = 7.156
# crop origin, glowing (x, y, strength in the clip), other icons, counts (as seen in a 7.156x zoom)
P = [((480, 460), [(458, 303, 1), (472, 400, 1)], [(210,185),(230,200),(250,225),(183,265),(290,283),(355,265),(500,295),(520,310),(515,325),(540,320)], [(565,388,50),(262,418,86)]),
     ((360, 640), [(394, 272, .62)], [(300,205),(315,215),(330,230),(455,170),(320,310),(330,330),(350,350)], [(410,392,50)]),
     ((490, 670), [(336, 335, 1), (255, 642, .72)], [(350,175),(365,190),(390,220),(375,250),(395,385),(400,390),(430,425),(170,650)], [(440,270,50),(470,480,50),(25,628,90)])]
def halo(p, D=D):
    out = []; yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) + .5
    for x, y, a in p[1]:
        k = T.shape[0]; s = 3.7 * D; out.append(cv2.remap(T, ((xx - x / V) / s + .5) * k - .5, ((yy - y / V) / s + .5) * k - .5, cv2.INTER_LINEAR, borderValue=0))
    return out
def clean(p):
    (x0, y0) = p[0]; src = im[y0:y0 + S, x0:x0 + S]; hs = halo(p); left = np.ones((S, S), np.float32)
    for h, q in zip(hs, p[1]): left *= 1 - h * q[2]
    keep = np.zeros((S, S), np.uint8)
    for x, y in [q[:2] for q in p[1]] + p[2]: cv2.circle(keep, (int(x / V * 16), int(y / V * 16)), int(9.0 * 16), 1, -1, shift=4)
    for x, y, r in p[3]: cv2.circle(keep, (int(x / V * 16), int(y / V * 16)), int((r / V + .8) * 16), 1, -1, shift=4)
    bg = (src - (1 - left[..., None]) * COL) / np.maximum(left, .3)[..., None]; bg = np.clip(bg, 0, 1)
    bad = ((left < .5) | (keep > 0)).astype(np.uint8) * (left < .97); good = src.copy(); m = (left < .97) & (bad == 0); good[m] = bg[m]
    fill = cv2.inpaint((good * 255).astype(np.uint8), bad.astype(np.uint8), 4, cv2.INPAINT_TELEA).astype(np.float32) / 255
    return src, fill, keep[..., None], hs
def draw(p, a, one):
    src, bg, keep, hs = clean(p)
    if a is None: return src
    c = bg.copy(); tot = np.ones((S, S), np.float32)
    if one: tot = 1 - np.max(hs, 0) * a
    else:
        for h in hs: tot *= 1 - h * a
    c = c * tot[..., None] + (1 - tot[..., None]) * np.float32((.04, .24, .85)); return np.where(keep > 0, src, c)
up = lambda a, z: (np.clip(cv2.resize(a, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC), 0, 1) * 255 + .5).astype(np.uint8)
F = lambda n: ImageFont.truetype(H + 'Fonts/FiraSans-SemiBold.ttf', n); rows = []
for n, a in (('Installed now', None), ('G  60% strength', .6), ('H  45% strength', .45), ('I  30% strength', .3)):
    c = [draw(p, a, True) for p in P]; row = np.hstack([up(q, 5) for q in c]); act = np.vstack([up(q, 1) for q in c])
    act = np.pad(act, ((0, row.shape[0] - act.shape[0]), (20, 60), (0, 0))); row = np.hstack([row, act]); lab = Image.new('RGB', (row.shape[1], 38), (10, 18, 32)); d = ImageDraw.Draw(lab)
    d.text((12, 19), n, (255, 176, 0) if a else (170, 176, 190), F(22), anchor='lm'); d.text((1822, 19), 'actual size', (150, 190, 230), F(17), anchor='lm'); rows += [np.asarray(lab), row]
Image.fromarray(np.vstack(rows)).save(sys.argv[2])
