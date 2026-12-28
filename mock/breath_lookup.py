# Sinking, looking up at the surface (user Dec 28 11:03 and 11:09: "start with
# a higher number of bubbles which are decreasing", "the numbers should start
# blinking in the last 10 seconds, making the skull a bit more visible"). His
# reference is a YouTube video (6KPbFgPK0Bw); everything here is our own
# drawing. The skull is S3 of breath_skull.py.
#   L1 the whole bubble is the view up: sun, bubbles shrinking away to it. A
#      ring around the rim is the air left. L2 today's bubble, still flooding,
#      with that view under the water line.
# usage: [BZ=zoom] breath_lookup.py <dive frame> <out dir> [gif]
import breath_skull as bs, sys, math, subprocess, numpy as np, cv2
from breath_skull import *
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32); X, Y = (XX + .5 - CX) / U / R, (CY - YY - .5) / U / R; D_ = np.hypot(X, Y); RIM = 2 * R * SPAN
def noise(n, o, seed):
    q = np.random.default_rng(seed); a = np.zeros((n, n), np.float32)
    for k in (1, 2, 4): g_ = np.pad(q.random((o * k, o * k)).astype(np.float32), 2, mode='wrap'); b = cv2.resize(g_, None, fx=n / (o * k), fy=n / (o * k), interpolation=cv2.INTER_CUBIC); p = int(2 * n / (o * k)); a += b[p:p + n, p:p + n] / k
    return (a - a.min()) / (a.max() - a.min())
N1 = noise(256, 4, 3)
def blob(seed):                                       # one real-looking air bubble: lumpy, dark rim, light on the sun's side
    q = np.random.default_rng(seed); n = 128; y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n * 2.5 - 1.25; th = np.arctan2(y, x); sq = q.uniform(.72, .98)
    a = q.uniform(0, 3.14); u, v = x * math.cos(a) + y * math.sin(a), (-x * math.sin(a) + y * math.cos(a)) / sq
    rad = 1 + sum(q.uniform(-.07, .07) * np.cos(k * th + q.uniform(0, 6.3)) for k in (2, 3, 5)); d = np.hypot(u, v) / rad; ins = 1 / (1 + np.exp((d - 1) * 28)); h = np.sqrt(np.clip(1 - d * d, 0, 1))
    nx, ny = x / np.maximum(np.hypot(x, y), .01) * np.clip(d, 0, 1), y / np.maximum(np.hypot(x, y), .01) * np.clip(d, 0, 1); toward = -nx * .55 - ny * .83
    rim = np.exp(-((d - .93) / .10) ** 2); lit = np.clip(toward, 0, 1) ** 2 * np.exp(-((d - .72) / .20) ** 2); back = np.clip(-toward, 0, 1) ** 2.5 * np.exp(-((d - .78) / .12) ** 2); sp = np.exp(-(((x + .36) ** 2 + (y + .44) ** 2) / .022))
    lum = np.clip(.36 + .20 * h - .34 * rim + .75 * lit + .5 * back + sp, 0, 1.0)
    col = np.stack([lum ** 1.7 * .9, .12 + lum * .86, .26 + lum * .80], -1); return np.dstack([np.clip(col, 0, 1), ins * np.clip(.30 + .55 * rim + .7 * lit + .5 * back + sp, 0, .96)]).astype(np.float32)
BLOBS = [blob(s) for s in range(6)]; SOFT = [np.dstack([cv2.GaussianBlur(b, (0, 0), 7)]) for b in BLOBS]
r = np.random.default_rng(9); VP = (-.24, .36)                                                        # where the sun is, and where they all go
B = [dict(a=r.uniform(0, 6.283), r=r.uniform(.45, 1.35), p=r.random(), v=r.uniform(.13, .22), s=2.2 + 7.6 * r.random() ** 2.2, k=int(r.integers(6)), w=r.uniform(0, 6.3)) for _ in range(120)]
MIST = [dict(a=r.uniform(0, 6.283), r=r.random() ** .6 * .9, p=r.random(), v=r.uniform(.10, .17), s=.7 + .9 * r.random(), k=int(r.integers(6)), w=0) for _ in range(150)]
def view(c, f, low, t, mask, amount=1):
    """The way up, into c where mask is."""
    sink = 1 - f; k = ss(0, .85, sink); w1 = cv2.remap(N1, ((X * .5 + t * .02) % 1 * 255).astype(np.float32), ((Y * .5 - t * .03) % 1 * 255).astype(np.float32), cv2.INTER_LINEAR)
    d = np.hypot(X - VP[0], Y - VP[1]) + (w1 - .5) * .10; d = np.maximum(d, 0); size = .30 * (1 - .62 * k); lightup = np.exp(-(d / (.95 - .45 * k)) ** 1.5)
    deep, mid, sun = mix((.015, .16, .36), (.055, .012, .03), low), mix((.02, .56, .84), (.42, .05, .05), low), mix((.80, 1, 1), (1, .50, .40), low)
    v = np.float32(deep)[None, None] * (1 - .55 * k) + np.float32(mid)[None, None] * (lightup * (1 - .62 * k))[..., None]
    th = np.arctan2(Y - VP[1], X - VP[0]); rays = .5 + .5 * np.sin(th * 9 + 2.2 * np.sin(th * 4 + t * .5) + t * .35); v += np.float32(mid)[None, None] * (rays * np.exp(-d / .55) * .28 * (1 - .7 * k))[..., None]
    core = 1 / (1 + np.exp((d - size) * 26)); v += np.float32(sun)[None, None] * ((core * (1 - .55 * k) + np.exp(-(d / (size * 1.9)) ** 2) * .5 * (1 - .4 * k)))[..., None]
    v = np.clip(v, 0, 1); v *= (1 - .55 * np.clip(D_, 0, 1) ** 5)[..., None]; c += (v - c) * (mask * amount)[..., None]
def swim(c, f, low, t, mask, near):
    """The bubbles: most of them at first, the last few at the end."""
    tint = mix((1, 1, 1), (1.25, .42, .38), low)
    for L, big in ((MIST, False), (B, True)):
        for i, b in enumerate(L):
            n = len(L); on = ss(i / n - .03, i / n + .05, f * 1.02 + .02 - (0 if big else .06)); p = (b['p'] + t * b['v']) % 1
            if on <= 0 or (p < .30) != near and big or near and not big: continue
            z = 1 + 4.2 * p; q = 1.9 / z; x = VP[0] + (math.cos(b['a']) * b['r'] - VP[0] * .5) * q + .015 * math.sin(t * 2.2 + b['w']); y = VP[1] + (math.sin(b['a']) * b['r'] - .30) * q; s = b['s'] * 1.9 / z ** .85
            if math.hypot(x, y) > 1.25: continue
            blur = near and p < .13 and b['s'] > 3; put(c, (SOFT if blur else BLOBS)[b['k']], x * R, y * R, s * 1.25, s * 1.25, tint, on * min(1, p * 9) * min(1, (1 - p) * 4) * (.75 if blur else 1), mask=mask)
def words(c, s, ty, a, name=0):
    for txt, y, n, col, al in (('0:%02d' % s, ty, 16, (1, 1, 1), a), ('Breath', -13, 8.5, (.8, .9, .97), name)):
        if al <= .01: continue
        im = Image.new('L', (W, H)); ImageDraw.Draw(im).text((CX, CY - y * U), txt, 255, ImageFont.truetype(MED + 'Fonts/FiraSans-SemiBold.ttf', n * U), anchor='mm'); q = np.asarray(im, np.float32) / 255 * al
        sh = np.roll(q, (int(U), int(U)), (0, 1)); c += (np.float32((0, .01, .03)) - c) * np.maximum(sh, cv2.GaussianBlur(sh, (0, 0), U))[..., None] * .9; c += (np.float32(col) - c) * q[..., None]
def bone(c, f, low, t, mask, show, jaw):
    i = min(2, int(jaw)); w = jaw - i; z = 60 * (1 + .03 * math.sin(t * .6)); fire = ss(.20, .08, f)
    sh = drowned(JAWS[i][0] * (1 - w) + JAWS[i + 1][0] * w); fr = FIREMAP(*[JAWS[i][n] * (1 - w) + JAWS[i + 1][n] * w for n in (1, 0)]); dr = .6 * math.sin(t * .9)
    put(c, sh, dr, 1.5, z, z, mix((.30, .62, .80), (.90, .47, .44), low), show, mask=mask); put(c, fr, dr, 1.5, z, z, (1.5, 1.2, 1.1), fire * (.8 + .2 * math.sin(t * 7)), add=True, mask=mask)
def draw(kind, sec, t, total=60):
    f = sec / total; c = BG.copy(); k = min(1, max(0, (.27 - f) / .09)); low = k * k * (3 - 2 * k); tint = mix(AIR, BLOOD, low); lev = (2 * f - 1) * .93
    blink = .5 - .5 * math.cos(2 * math.pi * sec) if sec < 10 else 0                                     # 0 the number shows, 1 it's gone: once a second
    blink = ss(.45, .85, blink); jaw = 3 * ss(.13, .02, f); show = ss(.60, .14, f) * (.66 + .34 * blink)
    put(c, tex('br_glow'), 0, 0, RIM, RIM, tint, add=True); put(c, tex('br_back'), 0, 0, RIM, RIM, mix(BACK, BACKL, low))
    if kind == 1: mask = MASK
    else:
        a = t * .12 % 1; wy = (.1 - lev) * R - 1.1 * R; m0 = np.zeros((H, W, 3), np.float32); put(m0, np.dstack([np.ones(tex('br_water').shape[:2] + (3,), np.float32), np.clip(tex('br_water')[..., 3] / .92, 0, 1)]), 0, wy, 2 * R, 2.2 * R, tc=(a, a + .5, 0, 1), tiled=True); mask = MASK * m0[..., 0]
    view(c, f, low, t, mask, 1 if kind == 1 else .94); swim(c, f, low, t, mask, False); bone(c, f, low, t, mask, show, jaw); swim(c, f, low, t, mask, True)
    if kind == 2:
        a2 = (t * .085 + .3) % 1; put(c, tex('br_wave'), 0, wy, 2 * R, 2.2 * R, tint, .35, True, MASK, tc=(a2 + .5, a2, 0, 1), tiled=True); put(c, tex('br_wave'), 0, wy, 2 * R, 2.2 * R, tint, 1, True, MASK, tc=(a, a + .5, 0, 1), tiled=True)
    put(c, tex('br_glass'), 0, 0, RIM, RIM, tint, .62 if kind == 1 else 1, add=True); put(c, tex('br_shine'), 0, 0, RIM, RIM, a=.45 if kind == 1 else 1, add=True)
    if kind == 1:                                                                                      # the ring: the air left, from the top, clockwise
        ang = (np.arctan2(X, Y) / 6.2832) % 1; band = np.exp(-((D_ - 1.065) / .026) ** 4); on = 1 / (1 + np.exp(np.clip((ang - f) * 500, -50, 50))); c += (np.float32((.02, .05, .09)) - c) * (band * .75)[..., None]; c += (np.float32(mix((.62, .94, 1), (1, .36, .30), low)) - c) * (band * on * .95)[..., None]
    words(c, int(round(sec)), -1 - 14.5 * ss(.62, .42, f), 1 - blink, 1 - ss(.62, .5, f)); return (np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)
NAMES = ['L1  Looking up: the whole bubble', 'L2  Looking up, and it still floods']
if __name__ == '__main__':
    y0, y1 = int(CY - 46 * U), int(min(H, CY + 46 * U)); cut = lambda im: im[y0:y1]
    if len(sys.argv) < 4:
        rows = []
        for k in (1, 2):
            cells = [cv2.resize(cut(draw(k, s, 70 - s)), None, fx=.62, fy=.62, interpolation=cv2.INTER_AREA) for s in (57, 38, 22, 11, 5, 3.5)]; act = np.full((cells[0].shape[0], 2 * (W // Z + 8) + 8, 3), (10, 18, 32), np.uint8)
            for i, s in enumerate((45, 4.5)): q = cut(draw(k, s, 70 - s)); q = cv2.resize(q, (W // Z, q.shape[0] // Z), interpolation=cv2.INTER_AREA); act[30:30 + q.shape[0], 8 + i * (W // Z + 8):8 + i * (W // Z + 8) + W // Z] = q
            row = np.hstack(cells + [act]); rows += [label(row.shape[1], NAMES[k - 1] + '      (5: number on; 4: between blinks; right: actual size)'), row]
        Image.fromarray(np.vstack(rows)).save(OUT + '/breath_lookup_options.png')
    else:
        fps = 14; times = list(np.linspace(60, 13, int(6.5 * fps))) + list(np.arange(13, 0, -1 / fps)); p = None; gw = 420
        top = np.hstack([label(gw, s, 36, 19) for s in NAMES])
        for i, s in enumerate(times):
            g_ = [cut(draw(k, s, i / fps)) for k in (1, 2)]; fr = np.vstack([top] + [np.hstack([cv2.resize(q, (gw, int(q.shape[0] * gw / W) // 2 * 2), interpolation=cv2.INTER_AREA) for q in g_])])
            if p is None: p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (fr.shape[1], fr.shape[0]), '-r', str(fps), '-i', '-', '-vf', 'split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle', OUT + '/breath_lookup_moving.gif'], stdin=subprocess.PIPE)
            p.stdin.write(fr.tobytes())
        p.stdin.close(); p.wait()
