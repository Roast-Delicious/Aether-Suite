# Dead pet: our own animation in the circle instead of the 3D model (user,
# Dec 24 06:28: "two flopping wings with a halo ... or something a bit more
# menacing"). python3 dead_spirit.py <dir with base.png up*.png s*.raw> <out dir>
import sys, os, glob, math, cv2, numpy as np, cairocffi as cairo
D, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
FPS, Z, S = 30, 4, 224                         # the face is drawn at 4x: 56 px across in game
base = cv2.imread(D + '/base.png'); ups = [cv2.imread(p) for p in sorted(glob.glob(D + '/up*.png'))]
CX, CY = 53, 57
def skull(j):
    a = np.fromfile(D + '/s%s.raw' % j, np.uint8).reshape(480, 480, 4).astype(np.float32); return a
SK = [skull(j) for j in ('0.05', '0.25', '0.45', '0.7', '0.95')]
ys, xs = np.nonzero(SK[-1][..., 3] > 40); BB = (ys.min(), ys.max(), xs.min(), xs.max())
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def surf():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(s)
    c.translate(S / 2, S / 2); c.scale(S / 2, S / 2); return s, c
def arr(s): return np.frombuffer(s.get_data(), np.uint8).reshape(S, S, 4).astype(np.float32).copy()   # BGRA premultiplied
def over(dst, src, a=1.0): return dst * (1 - src[..., 3:] * a / 255) + src[..., :3] * a
yy, xx = np.mgrid[:S, :S]; rx, ry = (xx - S / 2 + .5) / (S / 2), (yy - S / 2 + .5) / (S / 2); rr = np.hypot(rx, ry)
def radial(inner, outer, p=1.5, cx=0, cy=0):
    k = np.clip(np.hypot(rx - cx, ry - cy), 0, 1)[..., None] ** p
    return np.array(inner[::-1], np.float32) * (1 - k) + np.array(outer[::-1], np.float32) * k
def feather(c, x, y, ang, L, W, fill, line):
    c.save(); c.translate(x, y); c.rotate(ang); c.move_to(0, 0)
    c.curve_to(L * .25, -W, L * .8, -W * .9, L, 0); c.curve_to(L * .85, W * .75, L * .3, W * .7, 0, 0)
    g = cairo.LinearGradient(0, 0, L, 0); g.add_color_stop_rgb(0, *[v * .86 for v in fill]); g.add_color_stop_rgb(1, *fill)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(*line); c.set_line_width(.014); c.stroke(); c.restore()
def angel_wing(c, side, a, lag):               # a: 1 up ... -1 flopped down
    c.save(); c.scale(side, 1); c.translate(.10, .16)
    arm = -.95 * a + .12; L = .34; wx, wy = L * math.cos(arm), L * math.sin(arm); tip = -.95 * lag + .1
    W1, W2, W3, LN = (.99, .99, 1), (.90, .95, 1), (1, 1, 1), (.42, .56, .78, .75)
    for i in range(6):                          # flight feathers, from the wrist
        k = i / 5; feather(c, wx, wy, tip - .30 + k * 1.55, .50 - .20 * k, .075, W1 if i % 2 else W2, LN)
    for i in range(5):                          # along the arm
        k = i / 4; feather(c, wx * (1 - k * .85), wy * (1 - k * .85), tip + 1.05 + k * .45, .32 - .06 * k, .07, W2, LN)
    for i in range(5):
        k = i / 4; feather(c, wx * (1.05 - k * .9), wy * (1.05 - k * .9), tip + .55 + k * .7, .19, .055, W3, LN)
    c.restore()
def flop(t):                                    # heave up, hang, flop, little bounce, rest
    p = (t / 1.7) % 1
    if p < .30: return -0.75 + 1.65 * ease(p / .30)
    if p < .40: return .90
    if p < .56: return .90 - 1.75 * ease((p - .40) / .16)
    q = (p - .56) / .44; return -.75 - .10 * math.cos(q * 13) * math.exp(-4 * q) 
def light(t):
    im = radial((176, 220, 255), (30, 74, 140), 1.3, 0, -.15)
    a, lag = flop(t), flop(t - .075); lift = -.10 * max(0, flop(t - .16)) + .03
    s, c = surf()
    for i in range(7):                          # motes
        k = (t * .22 + i * .37) % 1; x = -.75 + (i * .61 % 1) * 1.5 + .05 * math.sin(t * 2 + i)
        c.arc(x, .9 - 1.7 * k, .022, 0, 7); c.set_source_rgba(1, 1, 1, .75 * math.sin(math.pi * k)); c.fill()
    c.translate(0, lift)
    c.save(); c.translate(0, -.03); c.scale(1.22, 1.22)
    for side in (-1, 1): angel_wing(c, side, a, lag)
    c.restore()
    g = cairo.RadialGradient(0, .2, 0, 0, .2, .26)      # the spirit between them
    for o, col in ((0, (1, 1, 1, 1)), (.45, (.93, .98, 1, 1)), (.62, (.62, .84, 1, .75)), (1, (.4, .7, 1, 0))): g.add_color_stop_rgba(o, *col)
    c.set_source(g); c.arc(0, .2, .26, 0, 7); c.fill()
    c.translate(0, -.30 - .05 * math.sin(t * 3.7 - .8) - lift * .4); c.rotate(.10 * math.sin(t * 1.85))   # halo
    for w, al, col in ((.17, .28, (1, .69, 0)), (.085, 1, (1, .69, 0)), (.03, .9, (1, .86, .5))):
        c.save(); c.scale(1, .34); c.arc(0, 0, .30, 0, 7); c.restore(); c.set_source_rgba(*col, al); c.set_line_width(w); c.stroke()
    return over(im, arr(s))
def bat_wing(c, side, a, lag):
    c.save(); c.scale(side, 1); c.translate(.16, .06)
    arm = -.55 - .42 * a; wx, wy = .40 * math.cos(arm), .40 * math.sin(arm)
    tips = []
    for i, (da, L) in enumerate(((-.05, .56), (.55, .60), (1.12, .56), (1.75, .46))):
        an = arm * .45 - .12 - .38 * lag * (1 - i * .15) + da; tips.append((wx + L * math.cos(an), wy + L * math.sin(an)))
    c.move_to(0, 0); c.line_to(wx, wy); c.line_to(*tips[0])
    pts = tips + [(.0, .42)]
    for p, q in zip(pts, pts[1:]):
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2; mx += (wx - mx) * .38; my += (wy - my) * .38
        c.curve_to(mx, my, mx, my, *q)
    c.close_path(); g = cairo.RadialGradient(0, .2, .05, .3, 0, .85)
    g.add_color_stop_rgb(0, .74, .09, .06); g.add_color_stop_rgb(1, .40, .04, .07); c.set_source(g); c.fill_preserve()
    c.set_source_rgba(1, .36, .14, 1); c.set_line_width(.032); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for p in tips: c.move_to(wx, wy); c.line_to(*p); c.set_line_width(.028); c.set_source_rgb(.03, .01, .03); c.stroke()
    c.move_to(0, 0); c.line_to(wx, wy); c.set_line_width(.055); c.stroke(); c.restore()
rng = np.random.default_rng(4); N1 = cv2.GaussianBlur(np.tile(rng.random((S * 2, S)).astype(np.float32), (3, 1)), (0, 0), 13)[S * 2:S * 4]   # wraps top to bottom
N1 = (N1 - N1.min()) / (N1.max() - N1.min())
def dark(t):
    fl = .85 + .15 * math.sin(t * 9) * math.sin(t * 5.3)
    im = radial((150 * fl, 22 * fl, 14), (14, 4, 12), .9, 0, .55)
    a, lag = math.sin(t * 2.6), math.sin(t * 2.6 - .5); s, c = surf(); c.translate(0, -.05 * lag)
    for side in (-1, 1): bat_wing(c, side, a, lag)
    im = over(im, arr(s))
    j = max(0, math.sin(t * 2.6 - .3)) ** 2 * 3.99; k = int(j); f = j - k; sk = SK[k] * (1 - f) + SK[min(4, k + 1)] * f    # the jaw drops
    y0, y1, x0, x1 = BB; sk = sk[y0:y1 + 1, x0:x1 + 1]; h = int(S * .54); w = int(h * sk.shape[1] / sk.shape[0]); sk = cv2.resize(sk, (w, h), interpolation=cv2.INTER_AREA)
    L = np.zeros((S, S, 4), np.float32); oy, ox = int(S * (.27 - .025 * lag)), (S - w) // 2
    L[oy:oy + h, ox:ox + w, 3] = sk[..., 3]; L[oy:oy + h, ox:ox + w, :3] = sk[..., 2::-1] * (sk[..., 3:] / 255)
    sh = cv2.GaussianBlur(L[..., 3], (0, 0), 7) * .8; im = im * (1 - sh[..., None] / 255); im = over(im, L)
    o = int(t * 46) % (S * 2); n = np.roll(N1, -o, 0)[:S]                            # smoke along the bottom
    m = np.clip((n - .35) * 2.2, 0, 1) * np.clip((ry - .30) * 1.7, 0, 1); im = im * (1 - m[..., None] * .85) + np.array((20, 10, 34), np.float32) * m[..., None] * .85
    s, c = surf()
    for i in range(9):                          # embers
        k = (t * .45 + i * .31) % 1; x = -.7 + (i * .47 % 1) * 1.4 + .07 * math.sin(t * 4 + i * 2)
        c.arc(x, .85 - 1.6 * k, .026 * (1 - k * .5), 0, 7); c.set_source_rgba(1, .45 - .25 * k, .08, math.sin(math.pi * k)); c.fill()
    return over(im, arr(s))
def pet(i):
    u = ups[min(i, len(ups) - 1)]; h = S // Z // 2
    return cv2.resize(u[CY - h:CY + h, CX - h:CX + h], (S, S), interpolation=cv2.INTER_CUBIC).astype(np.float32)
def mask(z):
    H, W = 100 * z, 330 * z; y, x = np.mgrid[:H, :W]; x = (x + .5) / z; y = (y + .5) / z
    e = lambda d: np.clip(d * z + .5, 0, 1)
    m = e(27.3 - np.hypot(x - 53.4, y - 57)) * e(np.hypot(x - 84.5, y - 57) - 7.6)
    hexd = np.maximum(np.abs(x - 53.5) - 9.5, (82.5 + np.abs(x - 53.5) * .55) * -1 + y); return (m * e(np.where(np.abs(x - 53.5) < 9.5, 82 + np.abs(x - 53.5) * .5 - y - 1, 9)))[..., None]
M1, MZ = mask(1), mask(Z); BZ = cv2.resize(base, None, fx=Z, fy=Z, interpolation=cv2.INTER_CUBIC).astype(np.float32)
def frame(face):
    h = S // Z // 2; a = base.astype(np.float32); f1 = np.zeros_like(a); f1[CY - h:CY + h, CX - h:CX + h] = cv2.resize(face, (S // Z, S // Z), interpolation=cv2.INTER_AREA)
    b = np.zeros_like(BZ); b[(CY - h) * Z:(CY + h) * Z, (CX - h) * Z:(CX + h) * Z] = face
    return a * (1 - M1) + f1 * M1, BZ * (1 - MZ) + b * MZ
ALIVE, SWAP, T = 1.2, .55, 1.2 + 1.7 * 4
def text(im, s, x, y, k, col, w): cv2.putText(im, s, (x, y), cv2.FONT_HERSHEY_SIMPLEX, k, col, w, cv2.LINE_AA)
n = int(T * FPS)
for i in range(n):
    t = i / FPS; sheet = np.full((560, 1200, 3), (24, 20, 16), np.uint8)
    for col, (title, fn, fc) in enumerate((("1  Light", light, (255, 250, 235)), ("2  Menacing", dark, (20, 30, 160)))):
        q = (t - ALIVE) / SWAP
        if q <= 0: face = pet(i)
        else:
            k = ease(q * 1.6 - .6); face = pet(int(ALIVE * FPS)) * (1 - k) + fn(t - ALIVE) * k
            fl = max(0, math.sin(math.pi * min(1, q))) * .9 * np.clip(1.25 - rr * .6, 0, 1)[..., None]; face = face * (1 - fl) + np.array(fc, np.float32) * fl
        a, b = frame(np.clip(face, 0, 255)); x = 20 + col * 590
        text(sheet, title, x, 40, .95, (240, 240, 240), 2)
        sheet[60:420, x:x + 560] = np.clip(b[32:392, 24:584], 0, 255)
        text(sheet, "actual size", x, 505, .5, (170, 170, 170), 1); sheet[440:540, x + 130:x + 460] = np.clip(a, 0, 255)
    cv2.imwrite('%s/f%04d.jpg' % (OUT, i), sheet, [cv2.IMWRITE_JPEG_QUALITY, 96])
