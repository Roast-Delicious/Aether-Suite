# The same gate from many smaller stones, and a bit larger on the map (user,
# Dec 25 05:28: "increase the number of stones used in its construction";
# "it reads a bit small on the world map"). N1 thin wedges, stacked legs; N2 two
# rings; N3 rubble, no two alike.   python3 gate_masonry.py <map.png> <out dir>
import os, sys
A = sys.argv[:]; HERE0 = os.path.dirname(os.path.realpath(__file__))
SRC = open(HERE0 + '/../tools/gen_gate_art.py').read().split("if __name__ ==")[0]
__file__ = os.path.realpath(HERE0 + '/../tools/gen_gate_art.py'); sys.argv = [__file__, '/tmp']; exec(SRC)
i, j = SRC.index("    key = np.abs(X) < 1.9"), SRC.index("    rg = np.random.default_rng(7)")
B0 = SRC[SRC.index("def blocks(kind):"):SRC.index("def iron():")]; B0 = B0.replace(SRC[i:j], "    key, kd, ids, d, side, out = lay(X, Y, up, r, ang)\n").replace("prop[i][k])(ids)", "prop[i][k])(ids)")
B0 = B0.replace("j % 4 == 2", "(j * 5) % 7 == 2").replace("np.array(st['odd'])", "np.array(st['odd']) * (.88 + .24 * ((j * 13) % 5) / 4)")
_i = B0.index("    if kind == 4:"); _j = B0.index("    ink = np.clip("); B0 = B0[:_i] + B0[_j:]                    # the heart goes on last, so no joint cuts it
_k = B0.index("; a = np.dstack([np.clip(col, 0, 1)"); B0 = B0[:_k] + "\n    ux, uy = (hx - HEART[0]) / .62, -(hy - HEART[1]) / .62; he = np.clip(-((ux ** 2 + uy ** 2 - 1) ** 3 - ux ** 2 * uy ** 3) * 300, 0, 1)[..., None]; col = col * (1 - he) + np.array((.10, .08, .90)) * he * (.75 + .35 * lit[..., None])\n    " + B0[_k + 2:]
HEART = (25.15, 23.95)
STYLE[4].update(gap=.20, bev=.48, rough=1.15); WOB = noise(1, 7, .13) + noise(2, 3, .06); WOB2 = noise(3, 7, .13) + noise(4, 3, .06)
def keystone(X, Y, w, lo, hi): h = w + (CY - Y - 7) * .11; kd = np.minimum(np.minimum(h - np.abs(X), CY - lo - Y), Y - (CY - hi)); return kd > 0, kd
def wedge(X, Y, up, r, ang, n, aK, off=0):                 # n wedges a side: number, distance to the nearest joint
    fa = np.clip(ang / aK, 0, 1) * n + off; ia = np.floor(fa); return ia.astype(int), np.minimum(fa - ia, ia + 1 - fa) * aK / n * r
def rows(Y, h): f_ = (Y - CY) / h; q = np.floor(f_); return q.astype(int), np.minimum(f_ - q, q + 1 - f_) * h
def fin(X, d, ids, side, key, kd): return key, kd, np.where(key, 1, ids + np.where(X > 0, 500, 0)), np.where(key, kd, d), side
def lay1(X, Y, up, r, ang):
    side = np.minimum(r - RIN, ROUT - r); ia, da = wedge(X, Y, up, r, ang, 8, math.pi / 2 - .12); q, dy = rows(Y, 1.98); cut = np.where(q % 2 == 0, RIN + 2.1, RIN + 3.9); dx = np.abs(r - cut)
    d = np.where(up, np.minimum(da, side), np.minimum(np.minimum(dy, dx), side)); ids = np.where(up, 10 + ia, 40 + q * 2 + (r > cut)); key, kd = keystone(X, Y, 1.35, RIN - .5, ROUT + 1.2); return *fin(X, d, ids, side, key, kd), ROUT
def lay2(X, Y, up, r, ang):
    mid = RIN + 2.75; side = np.minimum(r - RIN, ROUT - r); o = r > mid; aK = math.pi / 2 - .12; i1, d1 = wedge(X, Y, up, r, ang, 8, aK); i2, d2 = wedge(X, Y, up, r, ang, 9, aK, .5); da = np.where(o, d2, d1); ia = np.where(o, 20 + i2, i1); q, dy = rows(Y, 1.98); q2, dy2 = rows(Y + .99, 1.98)
    d = np.minimum(np.minimum(np.where(up, da, np.where(o, dy2, dy)), np.abs(r - mid)), side); ids = np.where(up, 10 + ia, np.where(o, 80 + q2, 60 + q)); key, kd = keystone(X, Y, 1.35, RIN - .5, ROUT + 1.2); return *fin(X, d, ids, side, key, kd), ROUT
def lay3(X, Y, up, r, ang):
    from scipy.spatial import cKDTree
    side = np.minimum(r - RIN, ROUT - r); rm = 9.95; u = np.where(up, (math.pi / 2 - ang) * rm, math.pi / 2 * rm + Y - CY); s = np.where(X > 0, 1, -1); rg = np.random.default_rng(12); S = []
    n = 28; step = 2 * (math.pi / 2 * rm + FOOT - CY) / n
    for k in range(n + 1):
        for c in range(3): S.append(((k - n / 2 + .5 * (c % 2)) * step + rg.normal(0, .26), RIN + 1.0 + c * 1.95 + rg.normal(0, .22)))
    S = np.array(S); P_ = np.stack([(u * s).ravel(), r.ravel()], 1); dd, ii = cKDTree(S).query(P_, 2, workers=-1); a, b = S[ii[:, 0]], S[ii[:, 1]]; e = ((dd[:, 1] ** 2 - dd[:, 0] ** 2) / (2 * np.maximum(np.hypot(*(a - b).T), .1))).reshape(X.shape)
    ids = ii[:, 0].reshape(X.shape) + 10; k0 = np.zeros(X.shape, bool); return k0, np.full(X.shape, 9.), ids, np.minimum(e, side), side, ROUT
FR = {0: FRONT}
for n_, l_ in ((1, lay1), (2, lay2), (3, lay3)): lay = l_; exec(B0); FR[n_] = build(4)
from PIL import Image, ImageDraw, ImageFont
f = lambda s, w='Regular': ImageFont.truetype(HERE0 + '/../AetherHub/Media/Fonts/FiraSans-%s.ttf' % w, s); pil = lambda a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)[..., ::-1])
def look(k, t=1.0):
    global FRONT, SHADE
    FRONT = FR[k]; SHADE = cv2.GaussianBlur(cv2.dilate(FRONT[..., 3], np.ones((5, 5))), (0, 0), 7) * .8 * EDGE; return gate(t, True).astype(np.float32)
def on(b, g, n, x, y): s = cv2.resize(g, (n, n), interpolation=cv2.INTER_AREA if n < R else cv2.INTER_CUBIC); r = b[y:y + n, x:x + n]; r[:] = r * (1 - s[..., 3:] / 255) + s[..., :3]; return b
if __name__ != 'x' and len(A) > 2:
    M = cv2.imread(A[1]); GX, GY = 1391, 966; mk = np.zeros(M.shape[:2], np.uint8); cv2.rectangle(mk, (GX - 19, GY - 20), (GX + 19, GY + 18), 255, -1); land = cv2.inpaint(M, mk, 6, cv2.INPAINT_TELEA).astype(np.float32); w = 420
    im = Image.new('RGB', (20 + 4 * (w + 16) + 4, 850), (22, 25, 31)); d = ImageDraw.Draw(im); d.text((20, 12), 'More stones: zoomed in, and actual size on your map (the new ones 25% larger)', font=f(28, 'Medium'), fill=(255, 176, 0))
    for q, (n, t) in enumerate((('Now', 'about 15 stones'), ('N1', 'thin wedges on top, stacked legs'), ('N2', 'two rings of stones all the way round'), ('N3', 'rubble, no two stones alike'))):
        x = 20 + q * (w + 16); g = look(q); b = np.zeros((w, w, 3), np.float32); b[:] = (92, 168, 160); im.paste(pil(on(b, g, 400, 10, 10)), (x, 60)); m = land.copy(); z = 35 if q == 0 else 44; on(m, g, z, GX - z // 2, GY - z // 2); im.paste(pil(m[GY - 130:GY + 110, GX - w // 2:GX + w // 2]), (x, 60 + w + 12)); d.text((x, 760), n, font=f(28, 'Medium'), fill=(255, 255, 255)); d.text((x, 798), t, font=f(21), fill=(200, 204, 212))
    im.save(A[2] + '/gate_masonry.png')
