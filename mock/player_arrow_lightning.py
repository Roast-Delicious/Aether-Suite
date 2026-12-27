# The player arrow: solid black, its outline one bolt of lightning that
# circles the edge, light green at its head and cooling to blue behind it
# (06:29: "the light should cycle around the outline ... with the traveling
# tip of the lightning green as the lighter color"). The edge itself is dark;
# the bolt's tail lights most of it and the last part slips into darkness (07:02). Replaces the fire
# looks (06:14: "clashing and it doesn't look high def"). All our own drawing.
# python3 player_arrow_lightning.py <a Ratchet shot> <out dir>
import sys, os, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
shot, out = sys.argv[1:3]; N, FPS, tau = 52, 20, 2 * math.pi
OUT = np.array([(.50, 0), (-.44, .35), (-.22, 0), (-.44, -.35)])                 # along, across; the tip leads
HEAD, MIDC, TAIL = np.array([170, 255, 190.]), np.array([40, 240, 130.]), np.array([66, 150, 255.])   # light green, green, blue
TIP, RC, NO, LC = OUT; LAPS = 2; LAP = N // LAPS                                  # once around every 1.3 seconds
def frac(a, b, amp, g, lv=6, hug=False):                                         # a jagged line by halving: big bends, then small ones
    p = np.array([a, b], float)
    for z in range(lv):
        if hug: amp = (.012, .024, .055, .085, .11, .11)[z]                      # an outline bolt: no big bends, lots of small ones
        m = (p[1:] + p[:-1]) / 2; d = np.diff(p, axis=0); m += np.stack([d[:, 1], -d[:, 0]], 1) * g.normal(0, amp, (len(m), 1)).clip(-2 * amp, 2 * amp)
        q = np.empty((len(p) + len(m), 2)); q[::2] = p; q[1::2] = m; p = q
    return p
def lap(n):                                                                      # one trip around: the bolt, each point's place (0-1), and its forks
    g = np.random.default_rng(40 + n); P = np.vstack([OUT, OUT[:1]]); L_ = np.hypot(*np.diff(P, axis=0).T); C = np.r_[0, np.cumsum(L_)] / L_.sum(); pts, pos = [], []
    for k in range(4):
        q = frac(P[k], P[k + 1], 0, g, 6, True); pts.append(q[:-1]); pos.append(np.linspace(C[k], C[k + 1], len(q))[:-1])
    pts, pos = np.vstack(pts + [OUT[:1]]), np.r_[np.concatenate(pos), 1.0]; forks = []
    for _ in range(26):
        j = int(g.integers(3, len(pts) - 4)); dr = pts[j + 3] - pts[j - 3]; dr /= np.hypot(*dr) + 1e-6; out_ = np.array([dr[1], -dr[0]]) * (1 if np.dot([dr[1], -dr[0]], pts[j] - np.array([-.12, 0])) > 0 else -1)
        ln = g.uniform(.07, .20); e = pts[j] + ln * (dr * g.uniform(.2, .9) + out_ * g.uniform(.5, 1)); q = frac(pts[j], e, .13, g, 4); forks.append((q, pos[j]))
        if g.random() < .5: z = q[8]; forks.append((frac(z, z + ln * .5 * (dr * g.uniform(-.2, .5) + out_), .13, g, 3), pos[j] + .008))
    for _ in range(7):                                                            # strands that leave the bolt and rejoin it
        j = int(g.integers(2, len(pts) - 34)); k = j + int(g.integers(14, 30)); m = (pts[j] + pts[k]) / 2 + g.uniform(-.05, .05, 2); forks.append((np.vstack([frac(pts[j], m, .13, g, 4), frac(m, pts[k], .13, g, 4)[1:]]), (pos[j] + pos[k]) / 2))
    return pts, pos, forks
LAPN = [lap(n) for n in range(LAPS)]
def tint(age):                                                                   # behind the head: light green, green, then blue
    return HEAD + (MIDC - HEAD) * min(1, age / .05) if age < .05 else MIDC + (TAIL - MIDC) * min(1, (age - .05) / .34)
DARK = .78                                                                       # the tail lights this much of the edge; the rest is dark
def bright(age):                                                                 # bright at the head, sinking away to nothing at the tail's end
    k = max(0, 1 - age / DARK); k = k * k * (3 - 2 * k); return (.80 * k ** .75 + .20 * math.exp(-age / .08)) if k else 0
def arrow(size, length, bearing, f, w=1.0):
    """RGBA float (premultiplied), size x size, the arrow 'length' px long, drawn at 3x."""
    A = 3 if size < 500 else 2; Z = size * A; L = length * A; b = math.radians(bearing); fw = np.array([math.sin(b), -math.cos(b)]); sd = np.array([math.cos(b), math.sin(b)])
    to = lambda q: Z / 2 + (q[:, :1] * fw + q[:, 1:] * sd) * L; sub = lambda q: np.int32(np.round(to(q) * 16))
    t = f / N; c = np.zeros((Z, Z, 3), np.float32); a = np.zeros((Z, Z, 1), np.float32)
    def mask(fn, blur=0):
        m = np.zeros((Z, Z), np.uint8); fn(m); m = m.astype(np.float32) / 255; return (cv2.GaussianBlur(m, (0, 0), blur) if blur else m)[..., None]
    def put(m, col): nonlocal c, a; c = c * (1 - m) + np.float32(col) * m; a = a + (1 - a) * m
    put(mask(lambda m: cv2.polylines(m, [sub(OUT)], True, 255, int(L * .13), cv2.LINE_AA, 4), L * .02) * .75, (2, 4, 8))
    put(mask(lambda m: cv2.fillPoly(m, [sub(OUT)], 255, cv2.LINE_AA, 4)), (5, 6, 10))
    put(mask(lambda m: cv2.fillPoly(m, [sub(np.array([(.44, 0), (-.36, .27), (-.21, 0)]))], 255, cv2.LINE_AA, 4)), (20, 24, 33))   # one quiet facet
    put(mask(lambda m: cv2.polylines(m, [sub(OUT)], True, 255, max(1, round(L * .0064 * w)), cv2.LINE_AA, 4)), (30, 35, 48))     # the unlit edge: dark steel
    hd, n = (f % LAP) / LAP, f // LAP % LAPS; E, H, G2 = (np.zeros((Z, Z, 3), np.uint8) for _ in range(3)); jit = np.random.default_rng(f)
    def seg(im_, q, col, th): cv2.polylines(im_, [q], False, tuple(float(v) for v in col), max(1, round(th * L * w)), cv2.LINE_AA, 4)
    segs = []
    for which, off in ((n, 0), ((n - 1) % LAPS, 1)):                              # in front of the head, last trip's bolt is still fading
        pts, pos, forks = LAPN[which]; q = sub(pts)
        for i in range(0, len(pts) - 1, 4):
            age = hd - pos[i] + off
            if 0 <= age < DARK: segs.append((age, q[i:min(i + 5, max(i + 2, int(np.searchsorted(pos, hd)) + 1)) if off == 0 else i + 5]))
        for z, at in forks:
            age = hd - at + off
            if 0 <= age < .20: v = (1 - age / .20) ** .8 * jit.uniform(.55, 1); G = sub(z); seg(G2, G, tint(age) * v * .8, .005); (seg(H, G, np.ones(3) * 255 * v * .5, .003) if age < .06 else None)
    for age, q in sorted(segs, key=lambda z: -z[0]):
        fl = 1 if age < .1 else jit.uniform(.86, 1); seg(E, q, tint(age) * bright(age) * fl, .0072 + .0064 * math.exp(-age / .12)); hot = math.exp(-(age / .16) ** 2) + .5 * bright(age) ** 1.5; seg(H, q, np.ones(3) * 255 * min(1, hot), .0046 * (.5 + .5 * bright(age)))
    E = np.maximum(E, G2).astype(np.float32); H = H.astype(np.float32); k = int(np.argmin(np.abs(LAPN[n][1] - hd))); hp = to(LAPN[n][0][k:k + 1])[0]
    yy, xx = np.mgrid[0:Z, 0:Z].astype(np.float32); dd = np.hypot(xx - hp[0], yy - hp[1]) / L                         # the head: a bright spark
    E = np.maximum(E, np.exp(-(dd / .026) ** 2)[..., None] * HEAD.astype(np.float32)); H = np.maximum(H, np.exp(-(dd / .014) ** 2)[..., None] * 255)
    def lo(x, sg): return cv2.resize(cv2.GaussianBlur(cv2.resize(x, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), max(sg / 4, .3)), (Z, Z), interpolation=cv2.INTER_LINEAR)
    ins = np.zeros((Z, Z), np.uint8); cv2.fillPoly(ins, [sub(OUT * .9 + np.array([-.012, 0]))], 255, cv2.LINE_AA, 4)
    G = (lo(E, L * .055) * 2.1 + lo(E, L * .014) * 1.0) * (1 - .70 * lo(ins.astype(np.float32) / 255, L * .015))[..., None]      # the center stays black
    def add(c, a, e): e = np.minimum(e, 255); m = e.max(-1, keepdims=True) / 255; return c * (1 - m) + e, a + (1 - a) * m
    c, a = add(c, a, G * .85); c, a = add(c, a, E); white = H.max(-1, keepdims=True) / 255 * .92; c = c * (1 - white) + np.array([238, 255, 244.], np.float32) * white; a = np.maximum(a, white)
    return cv2.resize(np.dstack([c, a]).astype(np.float32), (size, size), interpolation=cv2.INTER_AREA)
im = Image.open(shot).convert('RGB'); K = im.size[0] / 2419; cx, cy, rr = 2239.5 * K, 222 * K, round(27 * K); x0, y0 = round(cx) - rr, round(cy) - rr
nat = np.asarray(im.crop((x0, y0, x0 + 2 * rr, y0 + 2 * rr)), np.float32); S = 6; MW = nat.shape[0] * S
mini = np.asarray(Image.fromarray(nat.astype(np.uint8)).resize((MW, MW), Image.LANCZOS), np.float32); U = 1.41 * K
FT = lambda s: ImageFont.truetype('/home/claude/brand/AetherHub/Media/Fonts/FiraSans-Bold.ttf', s); B = 560; g = 20; top = 60
yb = np.linspace(0, 1, B)[:, None, None]; bg = np.broadcast_to(np.array([20, 26, 42]) * (1 - yb) + np.array([44, 54, 76]) * yb, (B, B, 3))
comp = lambda r, b: Image.fromarray(np.clip(r[..., :3] + b * (1 - r[..., 3:]), 0, 255).astype(np.uint8))
def centered(r, b):
    b = b.copy(); s = r.shape[0]; ox, oy = round((cx - x0) * b.shape[0] / nat.shape[0] - s / 2), round((cy - y0) * b.shape[0] / nat.shape[0] - s / 2)
    X0, Y0 = max(ox, 0), max(oy, 0); X1, Y1 = min(ox + s, b.shape[1]), min(oy + s, b.shape[0]); q = r[Y0 - oy:Y1 - oy, X0 - ox:X1 - ox]; b[Y0:Y1, X0:X1] = q[..., :3] + b[Y0:Y1, X0:X1] * (1 - q[..., 3:]); return Image.fromarray(np.clip(b, 0, 255).astype(np.uint8))
os.makedirs(out + '/fr', exist_ok=True); WW, HH = B + MW + g * 3, B + top + g
for f in range(N):
    sh = Image.new('RGB', (WW, HH), (19, 40, 74)); d = ImageDraw.Draw(sh); x = B + g * 2
    # premultiply: arrow() blends onto black, so its color is already weighted
    sh.paste(comp(arrow(B, 400, 0, f), bg), (g, top)); L = 17 * U
    sh.paste(centered(arrow(round(L * S * 1.7), L * S, 205, f), mini), (x, top)); real = centered(arrow(round(L * 1.7) * 2 // 2, L, 205, f, 2.1), nat)
    d.text((g, 12), 'Up close', font=FT(32), fill=(255, 176, 0)); d.text((x, 12), 'On your minimap', font=FT(32), fill=(255, 176, 0)); y = top + MW + 44
    d.text((x, top + MW + 8), 'Real size, then doubled', font=FT(22), fill='white'); sh.paste(real, (x, y)); sh.paste(real.resize((real.width * 2,) * 2, Image.LANCZOS), (x + real.width + 16, y)); sh.save(f'{out}/fr/{f:03d}.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', out + '/fr/%03d.png', '-vf', 'split[a][b];[a]palettegen=stats_mode=full[p];[b][p]paletteuse=dither=sierra2_4a', '-loop', '0', out + '/player-arrow-lightning.gif'], check=True)
s = Image.new('RGB', (WW, HH * 2)); [s.paste(Image.open(f'{out}/fr/{f:03d}.png'), (0, i * HH)) for i, f in enumerate((10, 31))]; s.save(out + '/lit.png')
