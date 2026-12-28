# The breath bubble with bubbles streaming up out of it and a skull that
# slowly fades in behind them (user Dec 28 11:01). The game's own br_*.tga art
# and AetherSkins_Breath.lua's layout; the skull is mock/skull3d.c, no bones.
#   S1 a drowned ghost: water-colored, no eyes. S2 its eyes catch fire at the
#   end. S3 S2, and the jaw drops in the last seconds; the time sits lower.
# usage: breath_skull.py <frame.png 2304x1440, bubble at 1152,148> <out dir> [gif]
import sys, os, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H_ = os.path.dirname(os.path.realpath(__file__)); MED = H_ + '/../AetherHub/Media/'; SRC, OUT = sys.argv[1:3]
R, SPAN = 31, 1.4; Z = int(os.environ.get('BZ', 4)); U = 1440 / 1066 * Z; W, H = int(118 * U), int(150 * U); CX, CY = W / 2, H * .66
full = np.asarray(Image.open(SRC).convert('RGB')).astype(np.uint8); OX, OY = 1152, 148                # the bubble's middle on his screen
g = full.copy(); g[78:218, 1082:1222] = full[78:218, 1262:1402]                                        # his bubble out: the water beside it
m = np.zeros(full.shape[:2], np.float32); cv2.circle(m, (OX, OY), 58, 1, -1); m = cv2.GaussianBlur(m, (0, 0), 6)[..., None]; clean = (full * (1 - m) + g * m).astype(np.uint8)
clean = cv2.copyMakeBorder(clean, 60, 0, 0, 0, cv2.BORDER_REFLECT); OY += 60
def bg():
    w, h = W / Z, H / Z; x, y = int(OX - CX / Z), int(OY - CY / Z); return cv2.resize(clean[y:y + int(h), x:x + int(w)], (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
BG = bg(); T = {}
def tex(n):
    if n not in T: T[n] = np.asarray(Image.open(MED + n + '.tga').convert('RGBA'), np.float32) / 255
    return T[n]
def quad(t, cx, cy, w, h, tc=(0, 1, 0, 1), tiled=False):                                              # center in units from the bubble's middle, y up
    th, tw = t.shape[:2]; X = ((np.arange(W) + .5 - CX) / U - cx) / w + .5; Y = ((np.arange(H) + .5 - CY) / U + cy) / h + .5; iu, iv = (X >= 0) & (X < 1), (Y >= 0) & (Y < 1)
    if not iu.any() or not iv.any(): return None
    a, b = np.where(iu)[0][[0, -1]], np.where(iv)[0][[0, -1]]; X, Y = X[a[0]:a[1] + 1], Y[b[0]:b[1] + 1]
    mx, my = np.meshgrid(((tc[0] + (tc[1] - tc[0]) * X) * tw - .5).astype(np.float32), ((tc[2] + (tc[3] - tc[2]) * Y) * th - .5).astype(np.float32))
    return (slice(b[0], b[1] + 1), slice(a[0], a[1] + 1)), cv2.remap(t, mx % tw if tiled else mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
MASK = np.zeros((H, W), np.float32); s_, q_ = quad(tex('br_mask'), 0, 0, 2 * R * SPAN, 2 * R * SPAN); MASK[s_] = q_[..., 3]
def put(c, t, cx, cy, w, h, col=(1, 1, 1), a=1, add=False, mask=None, **k):
    q = quad(t, cx, cy, w, h, **k)
    if q is None or a <= 0: return
    s, p = q; al = p[..., 3:] * a
    if mask is not None: al = al * mask[s][..., None]
    rgb = p[..., :3] * np.float32(col); c[s] += rgb * al if add else (rgb - c[s]) * al
mix = lambda a, b, k: [p + (q - p) * k for p, q in zip(a, b)]
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
def skull(jaw, eyes):
    N, exe = 768, '/tmp/sk/s'; os.makedirs('/tmp/sk', exist_ok=True)
    if not os.path.exists(exe): subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', H_ + '/skull3d.c', '-o', exe, '-lm'])
    raw = '/tmp/sk/m%s%s.raw' % (jaw, eyes)
    if not os.path.exists(raw): subprocess.check_call([exe, raw] + [str(v) for v in (N, jaw, 2, 0, eyes, 0, 0, 0)])
    return cv2.resize(np.fromfile(raw, np.uint8).reshape(N, N, 4)[130:680, 109:659], (384, 384), interpolation=cv2.INTER_AREA).astype(np.float32) / 255      # 275 px a half
SHUT, FIRE = skull(.15, 0), skull(.15, 3); JAWS = [(skull(j, 0), skull(j, 3)) for j in (.15, .4, .65, .9)]
def drowned(t): l = t[..., :3] @ np.float32([.3, .59, .11]); return np.dstack([np.clip(l ** 1.25 * 1.15, 0, 1)] * 3 + [t[..., 3]])
FIREMAP = lambda f, s: np.dstack([np.clip(f[..., :3] - s[..., :3], 0, 1), f[..., 3]])                 # only what the eyes add
AIR, BLOOD, BACK, BACKL = (.5, .86, 1), (1, .34, .28), (.10, .30, .38), (.30, .06, .06)
r = np.random.default_rng(4); RISE = [(r.random() * 2 - 1, r.random(), .8 + 1.5 * r.random() ** 2, .31 + .25 * r.random()) for _ in range(16)]
UP = [(r.random() * 2 - 1, r.random(), 1.0 + 2.1 * r.random() ** 2, .20 + .14 * r.random(), r.random() * 6.3) for _ in range(15)]
def draw(kind, f, t):
    c = BG.copy(); k = min(1, max(0, (.27 - f) / .09)); low = k * k * (3 - 2 * k); tint = mix(AIR, BLOOD, low); D = 2 * R * SPAN; lev = (2 * f - 1) * .93
    put(c, tex('br_glow'), 0, 0, D, D, tint, add=True); put(c, tex('br_back'), 0, 0, D, D, mix(BACK, BACKL, low))
    wy = (.1 - lev) * R - 1.1 * R; a = t * .12 % 1
    put(c, tex('br_water'), 0, wy, 2 * R, 2.2 * R, mask=MASK, tc=(a, a + .5, 0, 1), tiled=True)
    seen = ss(.62, .12, f); fire = ss(.20, .08, f) if kind > 1 else 0; j = 3 * ss(.13, .02, f) if kind > 2 else 0; z = 60; sy = -.5 if kind < 3 else 1.5
    if seen > 0:                                                                                       # under water only: it comes up with it
        yy = (np.arange(H) + .5 - CY) / U; under = MASK * np.clip((yy - lev * R) / 7 + .15, 0, 1)[:, None].astype(np.float32); drift = .6 * math.sin(t * .9); z *= 1 + .03 * math.sin(t * .6)
        i = min(2, int(j)); w = j - i; sh = drowned(JAWS[i][0] * (1 - w) + JAWS[i + 1][0] * w); fr = FIREMAP(*[JAWS[i][n] * (1 - w) + JAWS[i + 1][n] * w for n in (1, 0)])
        put(c, sh, drift, sy, z, z, mix((.36, .66, .82), (.86, .44, .42), low), seen * (.62 if kind == 1 else .74), mask=under)
        put(c, fr, drift, sy, z, z, (1.5, 1.2, 1.1), fire * (.8 + .2 * math.sin(t * 7)), add=True, mask=under)
    a2 = (t * .085 + .3) % 1; put(c, tex('br_wave'), 0, wy, 2 * R, 2.2 * R, tint, .35, True, MASK, tc=(a2 + .5, a2, 0, 1), tiled=True); put(c, tex('br_wave'), 0, wy, 2 * R, 2.2 * R, tint, 1, True, MASK, tc=(a, a + .5, 0, 1), tiled=True)
    deep = .9 - lev; vis = min(1, max(0, (deep - .12) * 6))
    for u, ph, br, sp in RISE:
        p = (ph + t * sp) % 1; y = .9 - deep * p; x = u * .75 * math.sqrt(max(0, 1 - y * y)) + .03 * math.sin(t * 3 + u * 9)
        put(c, tex('br_bubble'), x * R, -y * R, br * 2.6, br * 2.6, tint, min(1, p * 6) * min(1, (1 - p) * 9) * .8 * vis, True)
    put(c, tex('br_glass'), 0, 0, D, D, tint, add=True); put(c, tex('br_shine'), 0, 0, D, D, add=True)
    for n, (u, ph, br, sp, wo) in enumerate(UP):                                                       # out of the top and up, more of them as the air goes
        share = ss(n / len(UP) - .15, n / len(UP) + .1, .35 + .65 * (1 - f)); p = (ph + t * sp) % 1
        x = u * 15 * (1 + .35 * p) + math.sin(t * 2.1 + wo + p * 5) * (1 + 2.2 * p); y = math.sqrt(max(0, R * R - (u * 15) ** 2)) - 2 + 58 * p ** 1.15; b = br * (.7 + .55 * p)
        put(c, tex('br_bubble'), x, y, b * 2.6, b * 2.6, tint, min(1, p * 7) * min(1, (1 - p) * 2.6) * .95 * share, True)
    s = int(round(f * 60)); ty, ny = (-1, -13) if kind < 3 else (-1 - 14.5 * ss(.55, .3, f), -13); na = 1 if kind < 3 else 1 - ss(.55, .4, f)
    for txt, y, n, col, al in (('0:%02d' % s, ty, 16, (1, 1, 1), 1), ('Breath', ny, 8.5, (.8, .9, .97), na)):
        im = Image.new('L', (W, H)); ImageDraw.Draw(im).text((CX, CY - y * U), txt, 255, ImageFont.truetype(MED + 'Fonts/FiraSans-SemiBold.ttf', n * U), anchor='mm'); q = np.asarray(im, np.float32) / 255 * al
        sh = np.roll(q, (int(U), int(U)), (0, 1)); c += (np.float32((0, .01, .03)) - c) * np.maximum(sh, cv2.GaussianBlur(sh, (0, 0), 5))[..., None] * .9; c += (np.float32(col) - c) * q[..., None]
    return (np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)
NAMES = ['S1  Drowned: a ghost in the water', 'S2  Its eyes light up at the end', 'S3  ...and its jaw drops; time sits lower']
def label(w, s, h=40, n=22): im = Image.new('RGB', (w, h), (10, 18, 32)); ImageDraw.Draw(im).text((12, h // 2), s, (255, 176, 0), ImageFont.truetype(MED + 'Fonts/FiraSans-SemiBold.ttf', n), anchor='lm'); return np.asarray(im)
if __name__ == '__main__':
    F = (.95, .5, .3, .14, .04); cw, ch = W * 3 // 5, H * 3 // 5; rows = []
    for k in (1, 2, 3):
        cells = [cv2.resize(draw(k, f, 3 + 60 * (1 - f)), (cw, ch), interpolation=cv2.INTER_AREA) for f in F]
        act = np.full((ch, W // Z * 2 + 30, 3), (10, 18, 32), np.uint8)
        for i, f in enumerate((.5, .06)): q = cv2.resize(draw(k, f, 3 + 60 * (1 - f)), (W // Z, H // Z), interpolation=cv2.INTER_AREA); act[60:60 + H // Z, 10 + i * (W // Z + 10):10 + i * (W // Z + 10) + W // Z] = q
        row = np.hstack(cells + [act]); rows += [label(row.shape[1], NAMES[k - 1] + '        (right: actual size)'), row]
    Image.fromarray(np.vstack(rows)).save(OUT + '/breath_skull_options.png')
    if len(sys.argv) > 3:
        n, fps = 165, 15; gw, gh = 400, int(H * 400 / W); top = np.hstack([label(gw, s, 36, 17) for s in NAMES]); p = None
        for i in range(n):
            f = max(.0, 1 - i / (n - 12)); fr = np.vstack([top, np.hstack([cv2.resize(draw(k, f, i / fps * 1.3), (gw, gh), interpolation=cv2.INTER_AREA) for k in (1, 2, 3)])])
            if p is None: p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (fr.shape[1], fr.shape[0]), '-r', str(fps), '-i', '-', '-vf', 'split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle', OUT + '/breath_skull_moving.gif'], stdin=subprocess.PIPE)
            p.stdin.write(fr.tobytes())
        p.stdin.close(); p.wait()
