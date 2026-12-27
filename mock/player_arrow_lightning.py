# The player arrow: solid black, its outline made of lightning that swings
# between green and blue (user Dec 27 06:14: the fire one is "clashing and it
# doesn't look high def"). Real strikes since his storm clip (06:24): each
# starts with a flash at the tip, races down both sides in fine jagged lines
# that split and rejoin, flickers, and dies. All our own drawing.
# python3 player_arrow_lightning.py <a Ratchet shot> <out dir>
import sys, os, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
shot, out = sys.argv[1:3]; N, FPS, tau = 80, 20, 2 * math.pi
OUT = np.array([(.50, 0), (-.44, .35), (-.22, 0), (-.44, -.35)])                 # along, across; the tip leads
GREEN, BLUE = np.array([40, 255, 130.]), np.array([60, 150, 255.])
TIP, RC, NO, LC = OUT; STRIKE = 20                                               # a new strike every second; each lives 1.35 s
def frac(a, b, amp, g, lv=6, hug=False):                                                    # a jagged line by halving: big bends, then small ones
    p = np.array([a, b], float)
    for z in range(lv):
        if hug: amp = (.012, .024, .055, .085, .11, .11)[z]                       # an outline bolt: no big bends, lots of small ones
        m = (p[1:] + p[:-1]) / 2; d = np.diff(p, axis=0); m += np.stack([d[:, 1], -d[:, 0]], 1) * g.normal(0, amp, (len(m), 1)).clip(-2 * amp, 2 * amp)
        q = np.empty((len(p) + len(m), 2)); q[::2] = p; q[1::2] = m; p = q
    return p
def strike(n):                                                                   # strands: points, when each starts and ends (0-1), weight
    g = np.random.default_rng(100 + n); o = []
    for c, sg in ((RC, 1), (LC, -1)):
        c = np.array(c); main = np.vstack([frac(TIP, c, 0, g, 6, True), frac(c, NO, 0, g, 5, True)[1:]]); o.append((main, 0, 1, 1.0)); k = 65
        for _ in range(3):                                                       # leaves the main bolt and comes back
            i = int(g.integers(2, 36)); j = min(i + int(g.integers(14, 28)), k - 1); mid = (main[i] + main[j]) / 2 + np.array([0, sg]) * g.uniform(-.045, .07)
            o.append((np.vstack([frac(main[i], mid, .13, g, 4), frac(mid, main[j], .13, g, 4)[1:]]), i / 97, j / 97, g.uniform(.35, .6)))
        for _ in range(4):                                                       # twigs that reach out and back, and end in the air
            i = int(g.integers(8, 62)); ln = g.uniform(.10, .24); an = g.uniform(.5, 1.15); e = main[i] + ln * np.array([-math.cos(an), sg * math.sin(an)]); t = frac(main[i], e, .13, g, 5)
            o.append((t, i / 97, min(1, i / 97 + ln * 1.3), g.uniform(.35, .65)))
            if g.random() < .7: z = t[16]; o.append((frac(z, z + ln * .5 * np.array([-math.cos(an - .7), sg * math.sin(an - .7)]), .13, g, 4), i / 97 + ln * .6, min(1, i / 97 + ln * 1.3), .3))
    return o
STR = [strike(n) for n in range(N // STRIKE)]
def life(age):                                                                   # how far it has run, and how bright it is
    if age < 0 or age >= 27: return 0, 0
    fl = 1 - .45 * (math.sin(age * 2.4) * math.sin(age * 5.1 + 1) > .35)
    return min(1, (age + 1) / 4), (1.0 if age < 5 else .82) * fl * (1 if age < 15 else max(0, 1 - (age - 15) / 12))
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
    # color: the whole outline swings green to blue and back, and the swing travels tail to tip
    yy, xx = np.mgrid[0:Z, 0:Z].astype(np.float32); al = ((xx - Z / 2) * fw[0] + (yy - Z / 2) * fw[1]) / L
    s = .5 + .5 * np.sin(tau * t * 2 - 1.1 * al); s = (s * s * (3 - 2 * s))[..., None]; col = GREEN * (1 - s) + BLUE * s
    glow, core = np.zeros((Z, Z), np.float32), np.zeros((Z, Z), np.float32)
    white = np.zeros((Z, Z), np.float32); flash = 0
    def bolt(pts, wd, br, wh):                                                   # thick at the start, thin at the end
        nonlocal core, glow, white
        m = np.zeros((Z, Z), np.uint8); h = np.zeros((Z, Z), np.uint8); n = len(pts); q = sub(pts); st = max(4, n // 6)
        for i in range(0, n - 1, st):
            th = wd * (1 - .5 * i / n) * L * w; cv2.polylines(m, [q[i:i + st + 1]], False, 255, max(1, round(th)), cv2.LINE_AA, 4); cv2.polylines(h, [q[i:i + st + 1]], False, 255, max(1, round(th * .45)), cv2.LINE_AA, 4)
        m = m.astype(np.float32) / 255 * br; core = np.maximum(core, m); glow += m; white = np.maximum(white, h.astype(np.float32) / 255 * br * wh)
    q = sub(OUT); m = np.zeros((Z, Z), np.uint8); cv2.polylines(m, [q], True, 255, max(1, round(L * .008 * w)), cv2.LINE_AA, 4); m = m.astype(np.float32) / 255 * .38; core = np.maximum(core, m); glow += m * .7   # a dim edge, so the shape never goes out
    for n, strands in enumerate(STR):
        for age in {(f - n * STRIKE) % N}:
            run, br = life(age)
            if br <= 0: continue
            flash = max(flash, br * (1.0 if age < 4 else .45))
            for pts, a0, a1, wt in strands:
                k = (run - a0) / max(a1 - a0, .02)
                if k <= 0: continue
                bolt(pts[:max(2, int(len(pts) * min(1, k)))], .021 * (.35 + .65 * wt), br * (.45 + .55 * wt), wt ** .5)
    tp = to(np.array([TIP]))[0]; dd = np.hypot(xx - tp[0], yy - tp[1]) / L; flick = 1
    glow += (flash * np.exp(-(dd / .035) ** 2) * 1.2).astype(np.float32); white = np.maximum(white, (flash * np.exp(-(dd / .022) ** 2)).astype(np.float32)); core = np.maximum(core, white)
    lo = lambda x, sg: cv2.resize(cv2.GaussianBlur(cv2.resize(x, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), max(sg / 4, .3)), (Z, Z), interpolation=cv2.INTER_LINEAR)
    G = lo(glow, L * .06) * 1.9 + lo(glow, L * .012) * .8
    ins = np.zeros((Z, Z), np.uint8); cv2.fillPoly(ins, [sub(OUT * .9 + np.array([-.012, 0]))], 255, cv2.LINE_AA, 4); G = G * (1 - .72 * lo(ins.astype(np.float32) / 255, L * .015))   # the center stays black
    ga = np.clip(G * flick * .8, 0, .85)[..., None]; c = c * (1 - ga) + col * ga; a = a + (1 - a) * ga
    core = core[..., None]; hot = (np.clip(white / np.maximum(core[..., 0], .01), 0, 1) * .94)[..., None]; c = c * (1 - core) + (col * (1 - hot) + 255 * hot) * core; a = a + (1 - a) * core
    r = cv2.resize(np.dstack([c, a]), (size, size), interpolation=cv2.INTER_AREA); return r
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
