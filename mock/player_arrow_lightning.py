# The player arrow: solid black, its outline made of lightning that swings
# between green and blue (user Dec 27 06:14: the fire one is "clashing and it
# doesn't look high def"). All our own drawing.
# python3 player_arrow_lightning.py <a Ratchet shot> <out dir>
import sys, os, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
shot, out = sys.argv[1:3]; N, FPS, tau = 80, 20, 2 * math.pi
OUT = np.array([(.50, 0), (-.44, .35), (-.22, 0), (-.44, -.35)])                 # along, across; the tip leads
GREEN, BLUE = np.array([40, 255, 130.]), np.array([60, 150, 255.])
rng = np.random.default_rng(11)
def path(n):                                                                    # points evenly along the outline, with normals
    P = np.vstack([OUT, OUT[:1]]); d = np.hypot(*np.diff(P, axis=0).T); c = np.r_[0, np.cumsum(d)]; s = np.linspace(0, c[-1], n, endpoint=False)
    p = np.stack([np.interp(s, c, P[:, i]) for i in (0, 1)], 1); i = np.clip(np.searchsorted(c, s, 'right') - 1, 0, 3); t = np.diff(P, axis=0)[i] / d[i][:, None]
    near = np.min(np.abs((s[:, None] - c[None])), 1) / c[-1]; return p, np.stack([t[:, 1], -t[:, 0]], 1), near
P0, NRM, NEAR = path(150); BOLT = [rng.uniform(-1, 1, (N // 2, 150)) for _ in range(3)]
def jag(k, f):                                                                   # a new bolt every 2 frames, rough at several scales
    r = BOLT[k][f // 2 % (N // 2)]; o = np.zeros(150)
    for step, amp in ((25, .75), (10, .75), (5, .6), (3, .42)):
        o += amp * np.interp(np.arange(150), np.r_[np.arange(0, 150, step), 150], np.r_[r[:150:step], r[0]])
    return o * np.clip(NEAR * 14, .12, 1)                                        # tight at the corners, so the shape stays sharp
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
    flick = .82 + .18 * math.sin(tau * t * 9) * math.sin(tau * t * 5 + 1)
    for k, (amp, wd, br) in enumerate(((.017, .024, 1), (.036, .010, .75), (.055, .007, .5))):
        q = sub(P0 + NRM * (jag(k, f) * amp)[:, None]); m = np.zeros((Z, Z), np.uint8); cv2.polylines(m, [q], True, 255, max(1, round(L * wd * w)), cv2.LINE_AA, 4)
        m = m.astype(np.float32) / 255; core = np.maximum(core, m * br); glow += m * br
        if k == 0: h = np.zeros((Z, Z), np.uint8); cv2.polylines(h, [q], True, 255, max(1, round(L * .010 * w)), cv2.LINE_AA, 4); white = h.astype(np.float32) / 255
    # forks that jump off the outline
    for j in range(3):
        g = np.random.default_rng(f // 3 % (N // 3) * 7 + j); i = g.integers(0, 150); z = [P0[i]]; h = NRM[i] * .055
        for _ in range(4): z.append(z[-1] + h * g.uniform(.6, 1.2) + g.uniform(-.045, .045, 2))
        m = np.zeros((Z, Z), np.uint8); cv2.polylines(m, [sub(np.array(z))], False, 255, max(1, round(L * .008)), cv2.LINE_AA, 4); m = m.astype(np.float32) / 255; core = np.maximum(core, m * .7); glow += m * .7
    lo = lambda x, sg: cv2.resize(cv2.GaussianBlur(cv2.resize(x, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), max(sg / 4, .3)), (Z, Z), interpolation=cv2.INTER_LINEAR)
    G = lo(glow, L * .05) * 2.0 + lo(glow, L * .014) * .9
    ins = np.zeros((Z, Z), np.uint8); cv2.fillPoly(ins, [sub(OUT * .9 + np.array([-.012, 0]))], 255, cv2.LINE_AA, 4); G = G * (1 - .72 * lo(ins.astype(np.float32) / 255, L * .015))   # the center stays black
    ga = np.clip(G * flick * .8, 0, .85)[..., None]; c = c * (1 - ga) + col * ga; a = a + (1 - a) * ga
    core = core[..., None]; hot = (white * .92)[..., None]; c = c * (1 - core) + (col * (1 - hot) + 255 * hot) * core; a = a + (1 - a) * core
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
