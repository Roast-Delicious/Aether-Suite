# C1 of route_gates.py with a stranger way through (user, Dec 24 07:54: "make the
# blue entry way look a bit more mysterious ... spooky/mysterious"), moving.
# python3 route_gates_spooky.py <map.png> <out dir>
import sys, os, math, cv2, numpy as np
OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True); HERE = os.path.dirname(os.path.realpath(__file__))
src = open(HERE + '/route_gates.py').read(); OLDSRC = src; src = src.replace("portcullis(c, 16, 7, 6, 17.5)", "portcullis(c, 16, 7, 5, GRATE)"); GRATE = 17.5; exec(src[:src.index("def g2(c)")]); exec(src[src.index("def paste("):src.index("rows = [")])
def layer(f, n=N):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n); c = cairo.Context(s); c.scale(n / 32, n / 32); f(c); return np.frombuffer(s.get_data(), np.uint8).reshape(n, n, 4).astype(np.float32).copy()
R = 288; OLD = layer(g1, R)
GRATE = 13.6                                                  # raised higher: more of the inside shows
def glow(c, *a): pass                                         # the same arch and portcullis, nothing behind them
FRONT = layer(g1, R)
_r = np.random.default_rng(12); _n = cv2.GaussianBlur(_r.random((R, R)).astype(np.float32), (0, 0), 1.6) * .5 + cv2.GaussianBlur(_r.random((R, R)).astype(np.float32), (0, 0), 7) * 3
_n = (_n - _n.mean()) / _n.std(); FRONT[..., :3] = np.clip(FRONT[..., :3] * (1 + .085 * _n[..., None]), 0, FRONT[..., 3:])      # weathered stone
def hole(c): arch(c, 16, 7.3, 8.8, 29.3); c.set_source_rgb(1, 1, 1); c.fill()
HOLE = layer(hole, R)[..., 3:] / 255
yy, xx = np.mgrid[:R, :R] * 32 / R; X, Y = (xx - 16) / 7, (yy - 21) / 9.5       # inside the arch: -1..1
def fbm(seed, w=512, h=256):
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32)
    for g, a in ((3, 1), (6, .6), (12, .35), (24, .2)): n = r.random((g + 3, g * 2)).astype(np.float32); o += a * cv2.resize(np.hstack([n] * 3), (w * 3, h * (g + 3) // g), interpolation=cv2.INTER_CUBIC)[:h, w:w * 2]
    o -= o.min(); return o / o.max()
F = [fbm(i) for i in (2, 5, 9)]
def tap(f, u, v): return cv2.remap(np.hstack([f, f[:, :1]]), ((u % 1) * 512).astype(np.float32), (np.clip(v, 0, .999) * 255).astype(np.float32), cv2.INTER_LINEAR)
def ramp(k, *st):                                             # RGB stops -> BGR
    p = [s[0] for s in st]; return np.dstack([np.interp(k, p, [s[1][i] for s in st]) for i in (2, 1, 0)]).astype(np.float32)
def vortex(t):
    r = np.hypot(X * .95, Y * 1.05) + 1e-3; a = np.arctan2(Y, X) / (2 * math.pi); tw = .42 * np.log(r + .08)
    n = tap(F[0], a + tw + t * .045, r * .5) * .6 + tap(F[1], a * 2 + tw * 2.2 + t * .08, r * .7) * .5
    arm = .5 + .5 * np.sin((a * 2 + tw * 2.3 + t * .09) * 2 * math.pi + n * 2.2)
    k = np.clip(arm * .55 + n * .45, 0, 1) * np.clip(1.15 - r * .62, 0, 1) + np.exp(-(r / .17) ** 2) * .55
    return ramp(np.clip(k * 1.12, 0, 1), (0, (6, 6, 22)), (.35, (36, 30, 104)), (.62, (52, 112, 215)), (.85, (110, 190, 255)), (1, (225, 245, 255)))
def fog(t, eyes=False):
    pu = .88 + .12 * math.sin(t * 1.3); lamp = np.exp(-((X / .42) ** 2 + ((Y + .12) / .50) ** 2)) * pu          # a cold light, far back
    im = ramp(np.clip(lamp * .62, 0, 1), (0, (4, 7, 18)), (.3, (20, 44, 98)), (.62, (74, 148, 235)))
    for i, (sp, amt) in enumerate(((.035, .7), (-.055, .9))):
        n = tap(F[i], X * .16 + t * sp + i * .4 + .04 * np.sin(Y * 5 + t), Y * .30 + .5 + .03 * math.sin(t * .7 + i)); d = np.clip((n - .34) * 2.2, 0, 1) * np.clip((Y + .85 - i * .45) * .75, 0, 1) * amt
        im = im * (1 - d[..., None]) + np.array(((190, 140, 84), (235, 205, 150))[i], np.float32) * d[..., None] * (.62 + .38 * np.clip(lamp + (Y + 1) * .4, 0, 1))[..., None]
    if eyes:
        q = t % 4.2; o = np.clip((t - .6) / .8, 0, 1) * (1 - math.exp(-((q - 3.6) / .07) ** 2)); dx = .05 * math.sin(t * .8)
        for s in (-1, 1): e = np.exp(-(((X - dx - s * .27) / .155) ** 2 + ((Y + .02 - s * (X - dx) * .22) / max(.01, .078 * o)) ** 2)) * o; h = np.exp(-(((X - dx - s * .27) / .33) ** 2 + ((Y + .02) / .2) ** 2)) * o; im = im * (1 - .55 * h[..., None]) + h[..., None] * np.array((20, 45, 130)) + e[..., None] * np.array((70, 165, 255)) * 1.5
    return im
def spill(t, cold):                                           # mist creeping over the threshold and round its foot
    n = tap(F[2], xx / 32 * .5 + t * .03, np.clip((yy - 20) / 12, 0, 1)) * .6 + tap(F[0], xx / 32 * .7 - t * .05, np.clip((yy - 18) / 14, 0, 1)) * .4
    a = np.clip((n - .36) * 2.7, 0, 1) * np.exp(-((xx - 16) / 9.5) ** 4) * np.clip((yy - 23.5) / 5, 0, 1) * np.clip((31.6 - yy) / 2.6, 0, 1) * .85
    return a[..., None], np.array(cold, np.float32)
def gate(kind, t):
    if kind == 0: a = OLD.copy()
    else:
        inside = vortex(t) if kind == 1 else fog(t, kind == 3); a = np.dstack([np.clip(inside, 0, 255) * HOLE, HOLE * 255]); k = FRONT[..., 3:] / 255; a = a * (1 - k) + FRONT
        rim = cv2.GaussianBlur(HOLE[..., 0].astype(np.float32), (0, 0), 7) * (1 - HOLE[..., 0]) * k[..., 0] * (.75 + .15 * math.sin(t * 1.3)); a[..., :3] += rim[..., None] * np.array((255, 150, 60)) * .75      # its light on the stone
        m, c = spill(t, (240, 205, 150) if kind > 1 else (255, 165, 95)); a = a * (1 - m) + np.dstack([np.broadcast_to(c, (R, R, 3)), np.full((R, R), 255.)]) * m
    sh = cv2.GaussianBlur(cv2.dilate(FRONT[..., 3], np.ones((5, 5))), (0, 0), 7) * .75; a[..., 3] = np.maximum(a[..., 3], sh * (1 - a[..., 3] / 255) + a[..., 3]); return np.clip(a, 0, 255)
if __name__ == '__main__':
    T = ["Before", "S1  Swirling portal", "S2  Fog and a far light", "S3  ... and something in it"]; CW = 330
    bg = cv2.resize(M[380:470, 200:290], (330, 330), interpolation=cv2.INTER_CUBIC); strip = M[395:455, 20:350]
    for i in range(300):
        t = i / 30; S = np.full((520, 4 * CW + 100, 3), (24, 20, 16), np.uint8)
        for j, n in enumerate(T):
            x = 20 + j * (CW + 20); a = gate(j, t); cv2.putText(S, n, (x, 38), cv2.FONT_HERSHEY_SIMPLEX, .72, (240, 240, 240), 2, cv2.LINE_AA)
            z = bg.copy(); paste(z, a, 165, 165, 288); S[56:386, x:x + CW] = z; q = np.zeros((90, CW, 3), np.uint8); q[:] = cv2.resize(M[395:485, 20:350], (CW, 90))
            for sx, sz in ((85, 60), (195, 45), (280, 30)): paste(q, a, sx, 45, sz)
            S[400:490, x:x + CW] = q; cv2.putText(S, "2x, 1.5x, and actual size", (x, 510), cv2.FONT_HERSHEY_SIMPLEX, .45, (170, 170, 170), 1, cv2.LINE_AA)
        cv2.imwrite('%s/f%04d.jpg' % (OUT, i), S, [cv2.IMWRITE_JPEG_QUALITY, 96])
