# Storm clouds behind the 3D portraits, tinted like today's glow (user, Dec
# 24 06:54-06:56: "I would like to maintain the class colors, so tinting is a
# great idea. For the flat, let's have a static version"). The models are cut
# out of the user's own clips by color. The flat portraits are stand-ins made
# from those models: no clip of a real one at hand.
# python3 portrait_clouds.py <dir with a*.png b*.png (750x250 crops)> <out>
import sys, os, glob, cv2, numpy as np
D, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True); FPS = 30
A = [cv2.imread(p).astype(np.float32) for p in sorted(glob.glob(D + '/a*.png'))]
B = [cv2.imread(p).astype(np.float32) for p in sorted(glob.glob(D + '/b*.png'))]; N = min(len(A), len(B))
BLUE, DIFF = (.3, .65, 1), dict(red=(1, .13, .13), orange=(1, .5, .13), gold=(1, .69, 0), green=(.25, .75, .25), gray=(.55, .55, .55))
WARLOCK = (.53, .53, .93)
def fbm(seed, W, H, base=3):
    r = np.random.default_rng(seed); o = np.zeros((H, W), np.float32)
    for g, a in ((base, 1), (base * 2, .55), (base * 4, .3), (base * 8, .15)):
        n = r.random((g + 3, g * W // H)).astype(np.float32); n = np.hstack([n] * 3); o += a * cv2.resize(n, (W * 3, H * (g + 3) // g), interpolation=cv2.INTER_CUBIC)[:H, W:W * 2]
    o -= o.min(); return o / o.max()
Q = 320; C1, C2 = fbm(3, Q * 2, Q), fbm(8, Q * 2, Q)
yy, xx = np.mgrid[:Q, :Q]; rr = np.hypot((xx + .5) / Q * 2 - 1, (yy + .5) / Q * 2 - 1)
def clouds(tint, t):                                        # a square Q across, BGR
    c = np.roll(C1, -int(t * 16), 1)[:, :Q] * .6 + np.roll(C2, -int(t * 30), 1)[:, :Q] * .4; c = np.clip((c - .27) * 1.95, 0, 1)
    v = np.array(tint[::-1], np.float32); lo, hi = v * 78 + np.array((12, 8, 6)), v * 250 + 42
    im = lo * (1 - c[..., None]) + hi * c[..., None]; g = np.clip(1 - rr / 1.05, 0, 1)[..., None] ** 1.3
    return np.clip(im * (.80 + .50 * g), 0, 255) * (1 - .55 * np.clip(rr, 0, 1) ** 3)[..., None]
class Cut:                                                  # a model and its backdrop, from a run of frames
    def __init__(s, frames, cx, cy, r, tint):
        s.f, s.c, s.r = frames, (cx, cy), r; h = int(r + 3); s.h = h; s.x0, s.y0 = int(cx) - h, int(cy) - h
        st = np.stack([f[s.y0:s.y0 + 2 * h, s.x0:s.x0 + 2 * h] for f in frames[:N:4]]); y, x = np.mgrid[:2 * h, :2 * h]
        s.d = np.hypot(x + s.x0 - cx, y + s.y0 - cy); v = np.array(tint[::-1]); v = v / np.linalg.norm(v)
        ok = ((st @ v) / (np.linalg.norm(st, axis=3) + 1) > .955) & (s.d < r - 1)[None]
        u, w = (x - h) / h, (y - h) / h; T = np.stack([u ** a * w ** b for a in range(7) for b in range(7 - a)], 2).astype(np.float64)
        TT = np.broadcast_to(T, st.shape[:3] + T.shape[2:])                 # a smooth backdrop, fitted to what isn't model
        for tol in (26, 15, 10, 8, 8):
            co = np.linalg.lstsq(TT[ok], st[ok].astype(np.float64), rcond=None)[0]; s.bg = (T @ co).astype(np.float32)
            ok = (np.linalg.norm(st - s.bg, axis=3) < tol) & (s.d < r - 1)[None]
    def get(s, i):                                          # patch, its cover (1 = model), the circle
        p = s.f[i % N][s.y0:s.y0 + 2 * s.h, s.x0:s.x0 + 2 * s.h]; k = np.clip((np.linalg.norm(p - s.bg, axis=2) - 9) / 26, 0, 1)
        return p, (k * k * (3 - 2 * k))[..., None], np.clip(s.r - s.d + .5, 0, 1)[..., None]
    def over(s, i, back, z=1):
        p, a, m = s.get(i); n = 2 * s.h * z; b = cv2.resize(back, (n, n), interpolation=cv2.INTER_AREA)
        if z > 1: p, a, m = [cv2.resize(q, (n, n), interpolation=cv2.INTER_CUBIC) for q in (p, a, m)]; a, m = np.clip(a, 0, 1)[..., None], np.clip(m, 0, 1)[..., None]
        k = np.clip(1 - (1 - a) * m, 0, 1); return p * k + b * (1 - k)
ME, CROC = Cut(A, 64.5, 94, 37.5, BLUE), Cut(A, 679, 94, 37.5, DIFF['orange']); JO = Cut(A, 118.5, 206.5, 27, BLUE)
def flat(cut, tint, soft):                                  # stand-in for the game's flat picture: the model on black
    p, a, m = cut.get(30); n = 180; p, a = [cv2.resize(q, (n, n), interpolation=cv2.INTER_CUBIC) for q in (p, a)]; a = np.clip(a, 0, 1)[..., None]
    y, x = np.mgrid[:n, :n]; r = np.hypot(x - n / 2, y - n / 2) / (n / 2) * cut.h / cut.r; pic = p * a + 9 * (1 - a)
    hexa = cv2.resize(cut.get(30)[2], (n, n))[..., None] < .5
    if soft: k = np.clip((.98 - r) / .52, 0, 1); k = (k * k * (3 - 2 * k))[..., None]; pic = pic * k + cv2.resize(clouds(tint, 3), (n, n)) * (1 - k)
    return np.where(hexa, cv2.resize(cut.get(30)[0], (n, n), interpolation=cv2.INTER_CUBIC), pic)
def put(sheet, im, x, y): sheet[y:y + im.shape[0], x:x + im.shape[1]] = np.clip(im, 0, 255)
def text(s, t, x, y, k=.7, c=240, w=2): cv2.putText(s, t, (x, y), cv2.FONT_HERSHEY_SIMPLEX, k, (c, c, c), w, cv2.LINE_AA)
FL = [("Yours, today", flat(ME, BLUE, 0)), ("Static clouds", flat(ME, BLUE, 1)), ("Enemy, today", flat(CROC, DIFF['orange'], 0)), ("Static clouds", flat(CROC, DIFF['orange'], 1))]
for i in range(N):
    t = i / FPS; S = np.full((1130, 1200, 3), (24, 20, 16), np.uint8); now = A[i].copy()
    new = now.copy(); cb, co = clouds(BLUE, t), clouds(DIFF['orange'], t + 5)
    for cut, b in ((ME, cb), (CROC, co)): new[cut.y0:cut.y0 + 2 * cut.h, cut.x0:cut.x0 + 2 * cut.h] = cut.over(i, b)
    j = JO.over(i, clouds(BLUE, t + 9)); new[JO.y0:JO.y0 + 2 * JO.h, JO.x0:JO.x0 + 2 * JO.h] = j
    text(S, "Today", 20, 34); put(S, now, 20, 48); text(S, "Storm clouds", 20, 334); put(S, new, 20, 348)
    z = 3; put(S, cv2.resize(now[94 - 40:94 + 40, 24:104], None, fx=2.4, fy=2.4, interpolation=cv2.INTER_CUBIC), 790, 76); put(S, cv2.resize(now[54:134, 639:719], None, fx=2.4, fy=2.4, interpolation=cv2.INTER_CUBIC), 990, 76)
    put(S, ME.over(i, cb, z)[24:216, 24:216], 790, 376); put(S, CROC.over(i, co, z)[24:216, 24:216], 990, 376)
    text(S, "The colors still mean the same", 20, 642)
    for k, (nm, cut, c) in enumerate((("Gray", CROC, DIFF['gray']), ("Green", CROC, DIFF['green']), ("Gold", CROC, DIFF['gold']), ("Orange", CROC, DIFF['orange']), ("Red", CROC, DIFF['red']), ("Class (Warlock)", ME, WARLOCK))):
        put(S, cv2.resize(cut.over(i, clouds(c, t + k * 4), z), (180, 180), interpolation=cv2.INTER_AREA), 20 + k * 196, 658); text(S, nm, 24 + k * 196, 858, .5, 190, 1)
    text(S, "Flat portraits (stand-ins)", 20, 902)
    for k, (nm, im) in enumerate(FL): put(S, im, 20 + k * 196, 918); text(S, nm, 24 + k * 196, 1116, .5, 190, 1)
    cv2.imwrite('%s/f%04d.jpg' % (OUT, i), S, [cv2.IMWRITE_JPEG_QUALITY, 96])
