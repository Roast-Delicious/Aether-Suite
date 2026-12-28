# Breath bar ideas (user Dec 28 02:57: "Can we do anything for the breath bar?
# I'm thinking hi-res, maybe something with bubbles"), on his 02:55 clip.
# usage: breath_bar.py <frame.png> <outdir>     (frame: 2304 x 1440, underwater)
# A tube: Aether pill, pale air with bubbles; B ten bubbles that pop one by
# one; C one big bubble that floods. All our own drawing.
import sys, math, numpy as np, cv2, os, subprocess
from PIL import Image, ImageDraw, ImageFont
SRC, OUT = sys.argv[1], sys.argv[2]
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../AetherHub/Media/Fonts/")
S = 1440 / 1066.0; Z = 4; U = S * Z            # screen px per unit, zoom, zoom px per unit
W, H = int(250 * U), int(78 * U)
full = cv2.imread(SRC)[:, :, ::-1].copy()
# his bar out: the water beside it, feathered in
x0, x1, y0, y1 = 985, 1320, 108, 200
patch = full[y0:y1, x0 - 350:x1 - 350].astype(np.float32)
m = np.zeros((y1 - y0, x1 - x0), np.float32); m[8:-8, 10:-10] = 1; m = cv2.GaussianBlur(m, (0, 0), 4)[..., None]
full[y0:y1, x0:x1] = (patch * m + full[y0:y1, x0:x1] * (1 - m)).astype(np.uint8)
CX, CY = 1152, 152
def bg():
    w, h = int(W / Z), int(H / Z)
    c = full[CY - h // 2:CY - h // 2 + h, CX - w // 2:CX - w // 2 + w]
    return cv2.resize(c, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
BG = bg()
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32); XX /= U; YY /= U      # units
rng = np.random.default_rng(7)
def tile(n, sc, seed):
    r = np.random.default_rng(seed); a = np.zeros((n, n), np.float32)
    for o, k in ((sc, 1), (sc * 2, .5), (sc * 4, .25)):
        g = r.random((o, o)).astype(np.float32); g = np.pad(g, 2, mode="wrap")
        b = cv2.resize(g, None, fx=n / o, fy=n / o, interpolation=cv2.INTER_CUBIC); p = int(2 * n / o)
        a += k * b[p:p + n, p:p + n]
    return (a - a.min()) / (a.max() - a.min())
N1, N2 = tile(512, 4, 1), tile(512, 5, 2)
def samp(n, u, v): return cv2.remap(n, (u % 1 * 511).astype(np.float32), (v % 1 * 511).astype(np.float32), cv2.INTER_LINEAR)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def over(c, col, a): c += (np.array(col, np.float32) - c) * a[..., None]
def add(c, col, a): c += np.array(col, np.float32) * a[..., None]
RED = np.array([.95, .16, .12])
def mix(a, b, t): return np.array(a) * (1 - t) + np.array(b) * t
def bubble(c, x, y, r, a=1, tint=(.55, .88, 1), body=.10):
    p = r * 1.35 + 1; i0, i1 = max(0, int((y - p) * U)), min(H, int((y + p) * U) + 1); j0, j1 = max(0, int((x - p) * U)), min(W, int((x + p) * U) + 1)
    if i1 <= i0 or j1 <= j0 or a <= 0: return
    X, Y = (XX[i0:i1, j0:j1] - x) / r, (YY[i0:i1, j0:j1] - y) / r; d = np.sqrt(X * X + Y * Y); v = c[i0:i1, j0:j1]
    e = .7 / (r * U); ins = 1 - ss(1 - e, 1 + e, d)
    over(v, np.array(tint) * .25, ins * .22 * a)                                  # a little body
    fres = np.clip(d, 0, 1) ** 5; light = .55 + .45 * np.clip((-X * .5 - Y * .85) / np.maximum(d, .01), -1, 1)
    add(v, tint, ins * a * (body * (1 - d * .5) + fres * (.25 + .75 * light)))
    q = np.sqrt((X * .8 - Y * .1 + .16) ** 2 + (Y + .02) ** 2)
    arc = np.exp(-((d - .80) / .07) ** 2) * ss(.72, .97, (X * .55 + Y * .83) / np.maximum(d, .01)); add(v, tint, arc * ins * a * .55)
    sp = np.exp(-(((X + .40) * .83 + (Y + .46) * -.55) ** 2 / .035 + ((X + .40) * .55 + (Y + .46) * .83) ** 2 / .009)); add(v, (1, 1, 1), sp * ins * a * .95)
    add(v, tint, np.exp(-((d - 1) / .16) ** 2) * (d > 1) * a * .16)                # faint glow
FONT = lambda s, w="SemiBold": ImageFont.truetype(FD + f"FiraSans-{w}.ttf", int(s * U))
def text(c, s, x, y, size, anchor="mm", col=(1, 1, 1)):
    im = Image.new("L", (W, H)); ImageDraw.Draw(im).text((x * U, y * U), s, 255, FONT(size), anchor=anchor); a = np.asarray(im, np.float32) / 255
    sh = cv2.GaussianBlur(np.roll(a, (int(.6 * U), int(.5 * U)), (0, 1)), (0, 0), .8 * U / 2); over(c, (0, .01, .03), np.clip(sh * 1.5, 0, .9)); over(c, col, a)
def clock(f): s = int(round(f * 120)); return f"{s // 60}:{s % 60:02d}"
mx, my = 125, 42
def low(f): return float(ss(.27, .18, np.float32(f)))
# ---------- A: the tube
R = np.random.default_rng(3)
AB = [(R.random(), R.random(), .7 + 1.7 * R.random() ** 2, R.random() * 6.3, .35 + .35 * R.random(), R.random() < .4) for _ in range(46)]
def A(f, t):
    c = BG.copy(); hw, hh = 106, 8.5; lo = low(f); pul = lo * (.6 + .4 * math.sin(t * 5))
    dx = np.maximum(np.abs(XX - mx) - (hw - hh), 0); d = np.sqrt(dx * dx + (YY - my) ** 2) - hh
    aa = .5 / U; ins = 1 - ss(-aa, aa, d)
    over(c, (0, .01, .02), np.exp(-np.maximum(d, 0) / 2.2) * .5 * (1 - ins)); over(c, (.018, .045, .085), ins * .93)
    in2 = 1 - ss(-aa, aa, d + 1.6); L = mx - hw; end = L + 2 * hw * f
    wob = .9 * np.sin(YY * .55 + t * 3.1) + .5 * np.sin(YY * 1.1 - t * 4.3); edge = end + wob - XX; fill = ss(-aa, aa, edge) * in2
    vy = (YY - my) / hh; w = samp(N2, XX / 90 + t * .03, YY / 60 - t * .05)
    n = samp(N1, XX / 70 - t * .05 + w * .25, YY / 34 + w * .35 + t * .03); caus = np.exp(-((n - .5) / .055) ** 2)
    base = mix((.06, .36, .50), (.42, .05, .07), lo * .9); hi = mix((.45, .90, 1), (1, .42, .36), lo * .9)
    shade = .55 + .55 * n - .35 * vy ** 2 * (vy > 0) - .1 * vy
    col = base[None, None] * shade[..., None] * 1.25 + hi[None, None] * (caus * .26)[..., None]
    c += (col.astype(np.float32) - c) * (fill * .95)[..., None]
    add(c, hi, fill * (np.exp(-(edge / .7) ** 2) * .75 + np.exp(-edge / 5) * .28 * (edge > 0)))
    for u, ph, r, wp, sp, esc in AB:                                     # bubbles rise through it; some slip out of the top
        p = (ph + t * sp * (1 + .8 * lo)) % 1; x = L + 5 + u * (2 * hw - 10)
        if x > end - 3: x = end - 1.5 - (x * 7 % 5); r *= .8
        top = my - hh - (17 if esc else -2.4); y0_ = my + hh - 2.6; y = y0_ + (top - y0_) * p
        x += math.sin(t * 2.3 + wp) * (1 + 1.4 * p); a = min(1, p * 8) * min(1, (1 - p) * (3 if esc else 7))
        if x > L + 3: bubble(c, x, y, r * (.8 + .35 * p), a * .85, hi)
    add(c, (.75, .92, 1), in2 * np.exp(-((vy + .62) / .13) ** 2) * .16)      # the glass
    line = np.exp(-((d + .55) / .5) ** 2); over(c, mix((.30, .56, .80), RED, pul * .8), np.clip(line * 1.15, 0, 1))
    text(c, "Breath", L + 9, my + .2, 10.5, "lm"); text(c, clock(f), mx + hw - 9, my + .2, 10.5, "rm"); return c
# ---------- B: ten bubbles
def B(f, t):
    c = BG.copy(); n = 10; lo = low(f); k = f * n; tint = mix((.50, .86, 1), (1, .34, .28), lo * .85); r0 = 8.6
    for i in range(n):
        x = mx + (i - 4.5) * 20.5; y = my - 5 + 1.3 * math.sin(t * 1.7 + i * 1.1); left = k - i
        dd = np.sqrt((XX - x) ** 2 + (YY - (my - 5)) ** 2); add(c, (.30, .56, .80), np.exp(-((dd - r0 * .93) / .45) ** 2) * (.30 if left < 0 else 0))   # where one was
        if left > 0:
            s = 1.0 if left >= 1 else .62 + .38 * left; tr = 0 if left > .35 else (.35 - left) * 1.6 * math.sin(t * 38)
            bubble(c, x + tr, y, r0 * s, 1, tint, .16)
            for j in range(3):                                             # little ones inside
                q = (t * .35 + j / 3 + i * .37) % 1; bubble(c, x + math.sin(i * 3 + j * 2.4 + t) * 3 * s, y + (4.5 - 9 * q) * s, (.7 + .35 * j) * s, .6 * math.sin(math.pi * q), tint)
        elif left > -.28:                                                 # the pop
            p = -left / .28; add(c, tint, np.exp(-((dd - r0 * (.75 + .8 * p)) / (.5 + .5 * p)) ** 2) * (1 - p) ** 1.5 * .8)
            for j in range(9): an = j * .698 + i; q = r0 * (.8 + 1.1 * p); bubble(c, x + math.cos(an) * q, y + math.sin(an) * q - 7 * p, 1.5 * (1 - p * .5), 1 - p, tint)
    text(c, "Breath", mx - 3, my + 13, 10, "rm"); text(c, clock(f), mx + 3, my + 13, 10, "lm", mix((.55, .85, 1), (1, .45, .4), lo)); return c
# ---------- C: one bubble that floods
CB = [(R.random() * 2 - 1, R.random(), .8 + 1.6 * R.random() ** 2, .3 + .3 * R.random()) for _ in range(16)]
def C(f, t):
    c = BG.copy(); lo = low(f); y = my - 3; r = 31; tint = mix((.50, .86, 1), (1, .34, .28), lo * .85)
    X, Y = (XX - mx) / r, (YY - y) / r; d = np.sqrt(X * X + Y * Y); aa = .5 / (r * U); ins = 1 - ss(.97 - aa, .97 + aa, d)
    lev = -1 + 2 * f; surf = lev * .93 + .035 * np.sin(X * 5 + t * 2.4) + .02 * np.sin(X * 9 - t * 3.3); dep = Y - surf
    wat = ss(-aa, aa, dep) * ins; n = samp(N1, X * .4 + t * .04 + samp(N2, X * .4, Y * .4 - t * .03) * .3, Y * .55 - t * .05); caus = np.exp(-((n - .5) / .05) ** 2)
    over(c, mix((.10, .30, .38), (.30, .06, .06), lo), ins * .35)
    wc = np.array([.02, .09, .17], np.float32)[None, None] * (1.5 - .5 * np.clip(dep, 0, 2))[..., None] + np.array(tint)[None, None] * (caus * .10 * np.exp(-np.clip(dep, 0, 9) * 1.3))[..., None]
    c += (wc.astype(np.float32) - c) * (wat * .92)[..., None]; add(c, tint, ins * np.exp(-(dep / .022) ** 2) * .85 + wat * np.exp(-np.clip(dep, 0, 9) / .12) * .22)
    for u, ph, br, sp in CB:
        p = (ph + t * sp) % 1; yy = .9 + (lev * .93 - .9) * p; xx = u * .75 * math.sqrt(max(0, 1 - yy * yy)) + .03 * math.sin(t * 3 + u * 9)
        if .9 - lev * .93 > .12: bubble(c, mx + xx * r, y + yy * r, br, min(1, p * 6) * min(1, (1 - p) * 9) * .8, tint)
    bubble(c, mx, y, r, 1, tint, .05); text(c, clock(f), mx, y + 1, 16); text(c, "Breath", mx, y + 13, 8.5, col=(.8, .9, .97)); return c
OPT = [("A", "Tube: bubbles rise through the bar, some slip out", A), ("B", "Ten bubbles: they pop one by one", B), ("C", "One big bubble: it floods as you run out", C)]
def label(w, s, h=46):
    im = Image.new("RGB", (w, h), (10, 18, 32)); ImageDraw.Draw(im).text((16, h // 2), s, (255, 176, 0), ImageFont.truetype(FD + "FiraSans-SemiBold.ttf", 26), anchor="lm"); return np.asarray(im)
to8 = lambda c: (np.clip(c, 0, 1) * 255).astype(np.uint8)
if __name__ == "__main__":
    rows = []
    for k, d, fn in OPT:
        cells = [cv2.resize(to8(fn(f, t)), (W // 2 + 60, int(H * (W // 2 + 60) / W)), interpolation=cv2.INTER_AREA) for f, t in ((.82, 1.3), (.43, 4.1), (.13, 7.3))]
        g = np.hstack(cells); rows += [label(g.shape[1], f"{k}  {d}   (zoomed; plenty, half, almost out)"), g]
    w = rows[1].shape[1]; tw = w // 3; real = []
    for k, d, fn in OPT:                                                    # actual size, on the real screen
        s = cv2.resize(to8(fn(.6, 2.2)), (W // Z, H // Z), interpolation=cv2.INTER_AREA); p = full.copy(); h_, w_ = s.shape[:2]
        p[CY - h_ // 2:CY - h_ // 2 + h_, CX - w_ // 2:CX - w_ // 2 + w_] = s; real.append(p[60:360, CX - tw // 2:CX - tw // 2 + tw])
    g = np.hstack(real); g = np.pad(g, ((0, 0), (0, w - g.shape[1]), (0, 0))); rows += [label(w, "Actual size on your screen:  A  |  B  |  C"), g]
    Image.fromarray(np.vstack(rows)).save(OUT + "/breath_bar_options.png")
    if len(sys.argv) > 3:
        n, fps = 135, 15; gw = 900; gh = int(H * gw / W); im0 = [label(gw, f"{k}  {d}", 40) for k, d, _ in OPT]
        p = None
        for i in range(n):
            f = max(0, 1 - i / (n - 8)); t = i / fps
            fr = np.vstack([x for l, o in zip(im0, OPT) for x in (l, cv2.resize(to8(o[2](f, t)), (gw, gh), interpolation=cv2.INTER_AREA))])
            if p is None: p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{gw}x{fr.shape[0]}", "-r", str(fps), "-i", "-", "-vf", "split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle", OUT + "/breath_bar_moving.gif"], stdin=subprocess.PIPE)
            p.stdin.write(fr.tobytes())
        p.stdin.close(); p.wait()
