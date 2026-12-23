# Marks instead of numbers, on small shields everywhere (user Dec 23 05:36:
# "Blank, small shield for no quests. green question mark for in progress.
# standard question mark for available quests"), on their windowed-map shot.
#   A  as asked   B  "!" pick up, green "?" in progress, gold "?" hand in
#   C  as B, only the most useful mark
#   python3 mock/zone_marks12.py <windowed shot> <full-map shot> <out.png>
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import quest_shield8 as S
from zone_axes6 import FONT
U = S.U; M = os.path.join(H, '..', 'AetherHub', 'Media')
shot = Image.open(sys.argv[1]).convert('RGB'); full = Image.open(sys.argv[2]).convert('RGB'); k = shot.width / 2419
AU, GR = (255, 176, 0), (40, 215, 85)
# x, y (2419-wide view), flag, ready, in progress, to pick up
Q = [(505, 450, 'green', 0, 0, 2), (467, 497, 'gray', 0, 1, 7), (546, 500, 'green', 1, 5, 1), (553, 571, 'gray', 1, 2, 0), (513, 606, 'city', 0, 0, 3), (475, 622, 'gray', 0, 1, 0),
     (565, 670, 'gold', 0, 0, 5), (443, 712, 'city', 1, 0, 3), (481, 764, 'gray', 0, 1, 0), (586, 763, 'gold', 0, 0, 6), (502, 849, 'green', 1, 4, 9)]
P = [(537, 415, 'red'), (598, 407, 'red'), (578, 467, 'red'), (507, 672, 'red'), (531, 700, 'red'), (598, 695, 'gold'), (531, 773, 'red'), (555, 800, 'red')]
# a clean map: the full-screen shot's, shields painted out, scaled onto the windowed one
FP = [(1066, 406), (1031, 531), (1316, 873), (1124, 1095), (1276, 1107), (1036, 1184), (1217, 431), (1378, 411), (1323, 536), (1199, 960), (1217, 1029), (1238, 1192), (1288, 1251), (1373, 1034)]
FQ = [(1149, 505), (1144, 580), (1272, 620), (1260, 752), (1185, 831), (1145, 874), (1312, 945), (1060, 1057), (1143, 1180), (1318, 1166), (1170, 1341)]
a = np.asarray(full); m = np.zeros(a.shape[:2], np.uint8)
def mask(m, x, y, z, up=66):
    al = S.fit(Image.open(os.path.join(M, 'zm_shield_a_gray.tga')).convert('RGBA').crop((0, 0, 148, 168)), round(148 * z), round(168 * z))
    o = cv2.dilate(cv2.copyMakeBorder((np.asarray(al)[..., 3] > 8).astype(np.uint8) * 255, 6, 6, 6, 6, cv2.BORDER_CONSTANT), np.ones((9, 9), np.uint8))
    x0, y0 = round(x * k - 74 * z) - 6, round(y * k - up * z) - 6; m[y0:y0 + o.shape[0], x0:x0 + o.shape[1]] |= o
kk = 30 / 73 * U
for x, y in FQ: mask(m, x, y, kk, 72)
for x, y in FP: cv2.circle(m, (round(x * k), round(y * k)), 31, 255, -1)
m[round(738 * k):round(774 * k), round(1105 * k):round(1318 * k)] = 255      # ("Screen Captured")
cf = cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA)
sb = [round(v * k) for v in (30, 270, 1005, 915)]; w = np.asarray(shot)[sb[1]:sb[3], sb[0]:sb[2]]
orb = cv2.SIFT_create(6000); g = lambda i: cv2.cvtColor(i, cv2.COLOR_RGB2GRAY)
half = cv2.resize(cf, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
k1, d1 = orb.detectAndCompute(g(half), None); k2, d2 = orb.detectAndCompute(g(w), None)
mt = [p for p, q in cv2.BFMatcher().knnMatch(d1, d2, k=2) if p.distance < .7 * q.distance]
A, inl = cv2.estimateAffinePartial2D(np.float32([k1[p.queryIdx].pt for p in mt]), np.float32([k2[p.trainIdx].pt for p in mt]), ransacReprojThreshold=2)
print('matches', len(mt), int(inl.sum()), A.round(3).tolist())
wm = np.zeros(np.asarray(shot).shape[:2], np.uint8)
for x, y, *_ in Q: mask(wm, x, y, kk, 72)
for x, y, *_ in P: mask(wm, x, y, kk * .62, 66)
warp = cv2.warpAffine(half, A, (w.shape[1], w.shape[0]), flags=cv2.INTER_AREA)
base = np.asarray(shot).copy(); r = base[sb[1]:sb[3], sb[0]:sb[2]]; al = (cv2.GaussianBlur(cv2.dilate(wm, np.ones((9, 9), np.uint8)), (9, 9), 0)[sb[1]:sb[3], sb[0]:sb[2]] / 255.)[..., None]
r[:] = (warp * al + r * (1 - al)).astype(np.uint8); base = Image.fromarray(base).convert('RGBA')
Z = 4                                                    # drawn large, scaled down once
def glyphs(x, y, z, marks):                              # the marks, centered on the shield's face
    s = z * 73 * Z; n = len(marks); f = ImageFont.truetype(FONT, round(s * (.72 if n == 1 else .50 if n == 2 else .40)))
    L = Image.new('RGBA', (round(150 * z) * Z, round(120 * z) * Z)); d = ImageDraw.Draw(L); st = round(s * .035)
    ws = [d.textlength(t, font=f) for t, _ in marks]; gap = s * .0; cx = L.width / 2 - (sum(ws) + gap * (n - 1)) / 2; cy = L.height / 2
    for (t, c), ww in zip(marks, ws):
        b = d.textbbox((0, 0), t, font=f); d.text((cx, cy - (b[1] + b[3]) / 2), t, font=f, fill=c, stroke_width=st, stroke_fill=(6, 10, 24)); cx += ww + gap
    return L.resize((L.width // Z, L.height // Z), Image.LANCZOS)
def marks(kind, r, p, v):
    if kind == 'A': return [('?', c) for c, on in ((GR, r or p), (AU, v)) if on]
    o = [t for t, on in ((('?', AU), r), (('?', GR), p), (('!', AU), v)) if on]
    return o if kind == 'B' else ([('?', AU)] if r else [('!', AU)] if v else o)[:1]
def put(kind):
    p = base.copy(); z = kk * .62
    for x, y, c, *q in sorted([t + (0, 0, 0) for t in P] + Q, key=lambda t: t[1]):
        im = S.fit(Image.open(os.path.join(M, 'zm_shield_a_%s.tga' % c)).convert('RGBA').crop((0, 0, 148, 168)), round(148 * z), round(168 * z))
        X, Y = round(x * k - 74 * z), round(y * k - 70 * z); p.alpha_composite(im, (X, Y)); mk = marks(kind, *q)
        if mk: g = glyphs(x, y, z, mk); p.alpha_composite(g, (round(X + 74 * z - g.width / 2), round(Y + 64 * z - g.height / 2)))
    return p.convert('RGB')
box = [round(v * k) for v in (385, 370, 700, 910)]; bw, bh = box[2] - box[0], box[3] - box[1]; G = 18; X2 = 2
f = ImageFont.truetype(FONT, 34); I = Image.new('RGB', (4 * bw * X2 + 5 * G, bh * X2 + 76), (11, 14, 22)); d = ImageDraw.Draw(I)
im = [("Now", shot)] + [(t, put(t[0])) for t in ("A  Your idea", "B  Mine: ! and ?", "C  Mine, one mark only")]
for i, (t, p) in enumerate(im):
    x = G + i * (bw * X2 + G); d.text((x, 16), t, font=f, fill=AU); I.paste(p.crop(box).resize((bw * X2, bh * X2), Image.LANCZOS), (x, 64))
I.save(sys.argv[3])
mp = [round(v * k) for v in (25, 255, 1015, 920)]
for t, p in im[1:]: p.crop(mp).save(sys.argv[3].replace('.png', '_%s.png' % t[0]))
