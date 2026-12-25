# The gates where your trip enters and leaves a zone (user, Dec 24 08:09, U1;
# Dec 25 05:41, N1: many smaller stones; mockups mock/gate_masonry.py,
# mock/gates_final.py). 512 x 1024, 8 x 16 cells of 64, an 8.4 s loop:
#   gate       a zone, nothing in it yet (while the eyes open)
#   gate_eyes  a zone, with something in it
#   gate_undercity, _thunder, _orgrimmar, _stormwind, _ironforge, _darnassus
# python3 tools/gen_gate_art.py [out dir]
import sys, os, math, struct, cv2, numpy as np
HERE = os.path.dirname(os.path.realpath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'AetherHub', 'Media')
CELL, COLS, ROWS = 64, 8, 16; NF = COLS * ROWS; T = 8.4; W1 = 2 * math.pi / T      # every motion fits the loop a whole number of times
def write_tga(name, a):                                     # a: h x w x 4, RGBA 0-255, top row first
    a = np.clip(np.round(a), 0, 255).astype(np.uint8); h, w = a.shape[:2]
    with open(os.path.join(OUT, name + '.tga'), 'wb') as fh:
        fh.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8)); fh.write(a[::-1][..., [2, 1, 0, 3]].tobytes())
R = 288; yy, xx = np.mgrid[:R, :R] * 32 / R; X, Y = (xx - 16) / 7, (yy - 21) / 9.5       # inside the arch: -1..1
def hole():                                                 # the opening: a round arch
    n = R * 4; y, x = (np.mgrid[:n, :n] + .5) * 32 / n; m = (np.abs(x - 16) < 7.3) & (y < 29.3) & ((y > 16.1) | (np.hypot(x - 16, y - 16.1) < 7.3))
    return cv2.resize(m.astype(np.float32), (R, R), interpolation=cv2.INTER_AREA)[..., None]
HOLE = hole()
def fbm(seed, w=512, h=256):
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32)
    for g, a in ((3, 1), (6, .6), (12, .35), (24, .2)): n = r.random((g + 3, g * 2)).astype(np.float32); o += a * cv2.resize(np.hstack([n] * 3), (w * 3, h * (g + 3) // g), interpolation=cv2.INTER_CUBIC)[:h, w:w * 2]
    o -= o.min(); return o / o.max()
F = [fbm(i) for i in (2, 5, 9)]
def tap(f, u, v): return cv2.remap(np.hstack([f, f[:, :1]]), ((u % 1) * 512).astype(np.float32), (np.clip(v, 0, .999) * 255).astype(np.float32), cv2.INTER_LINEAR)
def ramp(k, *st):                                             # RGB stops -> BGR
    p = [s[0] for s in st]; return np.dstack([np.interp(k, p, [s[1][i] for s in st]) for i in (2, 1, 0)]).astype(np.float32)
def drift(f, t):                                              # mist that drifts on, blended into its own start
    k = t / T; a, b = f(t), f(t - T); m = a.mean() * (1 - k) + b.mean() * k
    return m + ((a - a.mean()) * (1 - k) + (b - b.mean()) * k) / math.sqrt(k * k + (1 - k) ** 2)
def fog(t, eyes=False):
    pu = .88 + .12 * math.sin(t * W1 * 2); lamp = np.exp(-((X / .42) ** 2 + ((Y + .12) / .50) ** 2)) * pu          # a cold light, far back
    im = ramp(np.clip(lamp * .62, 0, 1), (0, (4, 7, 18)), (.3, (20, 44, 98)), (.62, (74, 148, 235)))
    for i, (sp, amt) in enumerate(((.035, .7), (-.055, .9))):
        n = drift(lambda u: tap(F[i], X * .16 + u * sp + i * .4 + .04 * np.sin(Y * 5 + t * W1), Y * .30 + .5 + .03 * math.sin(t * W1 + i)), t); d = np.clip((n - .34) * 2.2, 0, 1) * np.clip((Y + .85 - i * .45) * .75, 0, 1) * amt
        im = im * (1 - d[..., None]) + np.array(((190, 140, 84), (235, 205, 150))[i], np.float32) * d[..., None] * (.62 + .38 * np.clip(lamp + (Y + 1) * .4, 0, 1))[..., None]
    if eyes:
        q = t % 4.2; o = (1 - math.exp(-((q - 3.6) / .07) ** 2)); dx = .05 * math.sin(t * W1)
        for s in (-1, 1): e = np.exp(-(((X - dx - s * .27) / .155) ** 2 + ((Y + .02 - s * (X - dx) * .22) / max(.01, .078 * o)) ** 2)) * o; h = np.exp(-(((X - dx - s * .27) / .33) ** 2 + ((Y + .02) / .2) ** 2)) * o; im = im * (1 - .55 * h[..., None]) + h[..., None] * np.array((20, 45, 130)) + e[..., None] * np.array((70, 165, 255)) * 1.5
    return im
def spill(t, cold):                                           # mist creeping over the threshold and round its foot
    n = drift(lambda u: tap(F[2], xx / 32 * .5 + u * .03, np.clip((yy - 20) / 12, 0, 1)) * .6 + tap(F[0], xx / 32 * .7 - u * .05, np.clip((yy - 18) / 14, 0, 1)) * .4, t)
    a = np.clip((n - .36) * 2.7, 0, 1) * np.exp(-((xx - 16) / 9.5) ** 4) * np.clip((yy - 23.5) / 5, 0, 1) * np.clip((31.6 - yy) / 2.6, 0, 1) * .85
    return a[..., None], np.array(cold, np.float32)
Q = R * 2; hy, hx = np.mgrid[:Q, :Q] * 32 / Q + 16 / Q
def noise(seed, s, amp=1):
    n = cv2.GaussianBlur(np.random.default_rng(seed).random((Q, Q)).astype(np.float32), (0, 0), s * Q / 576); return (n - n.mean()) / n.std() * amp
def sm(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
RIN, ROUT, CY, FOOT = 7.0, 12.9, 16.0, 29.8
WOB = noise(1, 7, .13) + noise(2, 3, .06); WOB2 = noise(3, 7, .13) + noise(4, 3, .06)
STYLE = {      # stones: colors a block can have (RGB); stain: patches; mortar; gap: joint width; pit, rough, bevel
    4: dict(stones=[(.36, .39, .42), (.42, .44, .44), (.30, .33, .37)], odd=(.66, .50, .32), stain=(.72, .42, .16), sa=.45, mortar=(.80, .77, .70), gap=.20, pit=0, rough=1.15, bev=.48)}
HEART = (25.15, 23.95)
# N1: a small keystone, 8 thin wedges a side, legs of 7 rows laid like bricks
def keystone(X, Y, w, lo, hi): h = w + (CY - Y - 7) * .11; kd = np.minimum(np.minimum(h - np.abs(X), CY - lo - Y), Y - (CY - hi)); return kd > 0, kd
def wedge(X, Y, up, r, ang, n, aK, off=0):                 # n wedges a side: number, distance to the nearest joint
    fa = np.clip(ang / aK, 0, 1) * n + off; ia = np.floor(fa); return ia.astype(int), np.minimum(fa - ia, ia + 1 - fa) * aK / n * r
def rows(Y, h): f_ = (Y - CY) / h; q = np.floor(f_); return q.astype(int), np.minimum(f_ - q, q + 1 - f_) * h
def fin(X, d, ids, side, key, kd): return key, kd, np.where(key, 1, ids + np.where(X > 0, 500, 0)), np.where(key, kd, d), side
def lay(X, Y, up, r, ang):
    side = np.minimum(r - RIN, ROUT - r); ia, da = wedge(X, Y, up, r, ang, 8, math.pi / 2 - .12); q, dy = rows(Y, 1.98); cut = np.where(q % 2 == 0, RIN + 2.1, RIN + 3.9); dx = np.abs(r - cut)
    d = np.where(up, np.minimum(da, side), np.minimum(np.minimum(dy, dx), side)); ids = np.where(up, 10 + ia, 40 + q * 2 + (r > cut)); key, kd = keystone(X, Y, 1.35, RIN - .5, ROUT + 1.2); return *fin(X, d, ids, side, key, kd), ROUT
def blocks(kind):
    st = STYLE.get(kind)
    X, Y = hx - 16 + WOB, hy + WOB2; up = Y < CY; r = np.where(up, np.hypot(X, Y - CY), np.abs(X)); ang = np.arctan2(CY - Y, np.abs(X))       # 0 at the springing, pi/2 at the top
    key, kd, ids, d, side, out = lay(X, Y, up, r, ang)
    rg = np.random.default_rng(7); prop = {i: rg.normal(0, 1, 5) for i in np.unique(ids)}; P = np.stack([np.vectorize(lambda i, k=k: prop[i][k])(ids) for k in range(4)], 0).astype(np.float32)
    old = kind == 2; chip = np.clip(noise(8, 5, .5) + .1, 0, 1) * (.75 if old else .4); bev = st['bev'] if st else .75 if old else .5; gap = st['gap'] if st else .10
    solid = np.clip((d - gap - chip * .35) * Q / 32 / 1.6, 0, 1)                      # the gaps between them
    rough = st['rough'] if st else 1; h = sm((d - (gap - .1) - chip * .5) / bev) * 1.0 + (noise(9, 2.2, .045) + noise(10, 7, .10) + noise(11, 1.0, .03)) * rough; pits = np.zeros((Q, Q), np.float32)
    if st and st['pit']: pits = sm(noise(40, 3.0, .55) - .42) * np.clip(P[1] * .6 + .8, .15, 1.3) * st['pit']; h = h - pits * .5
    h = h + (P[0] * .05 * (hx - 16) * .3 + P[1] * .05 * (hy - 18) * .25) + np.where(ids == 1, .5, P[2] * .10)
    crack = np.zeros((Q, Q), np.float32); cr = np.random.default_rng(3)
    for sx, sy, a0, n in (((10.2, 6.0, 1.2, 15), (5.6, 22, 1.4, 17), (24.6, 9.8, 1.9, 14), (26.6, 26, 2.0, 13), (20.8, 5.2, 1.8, 10)) if old else ((24.6, 9.8, 1.9, 12), (5.4, 21, 1.3, 11))):
        pts = [(sx, sy)]; a = a0
        for _ in range(n): a += cr.normal(0, .55); pts.append((pts[-1][0] + .33 * math.cos(a), pts[-1][1] + .33 * math.sin(a)))
        cv2.polylines(crack, [np.int32(np.array(pts) * Q / 32)], False, 1, max(1, Q // 260), cv2.LINE_AA)
    crack = cv2.GaussianBlur(crack, (0, 0), .8); h -= crack * .55
    gy, gx = np.gradient(cv2.GaussianBlur(h.astype(np.float32), (0, 0), .9), 32 / Q); nz = 1 / np.sqrt(1 + (gx * 1.15) ** 2 + (gy * 1.15) ** 2); nx, ny = -gx * 1.15 * nz, -gy * 1.15 * nz
    lit = np.clip(nx * -.50 + ny * -.62 + nz * .60, 0, 1); spec = np.clip(nx * -.33 + ny * -.42 + nz * .85, 0, 1) ** 26
    base = (.5,) * 3 if st else {1: (.60, .65, .75), 2: (.55, .57, .58), 3: (.25, .27, .35)}[kind]; tone = 1 + P[3] * (.05 if kind == 3 else .085) + noise(12, 14, .05)
    B = np.array(base[::-1], np.float32)
    if st:
        pal = np.array(st['stones'], np.float32); pick = {i: (np.array(st['odd']) * (.88 + .24 * ((j * 13) % 5) / 4) if (j * 5) % 7 == 2 else pal[(j * 7 + 1) % len(pal)]) for j, i in enumerate(sorted(prop))}
        B = np.stack([np.vectorize(lambda i, k=k: pick[i][k])(ids) for k in (2, 1, 0)], 2).astype(np.float32); w = (sm(noise(41, 6, .5) + noise(42, 2, .22) - .25) * st['sa'])[..., None]; B = B * (1 - w) + np.array(st['stain'][::-1]) * w
    col = B * tone[..., None] * (.20 + 1.12 * lit[..., None]) + spec[..., None] * (.34 if kind == 3 else .15) * np.array((1, .96, .92))
    col *= (1 - .75 * crack[..., None]) * (.72 + .28 * sm(d / .9))[..., None]                                                               # dirt in the joints
    col *= (1 - .55 * np.clip(pits, 0, 1))[..., None]
    if old:                                                                                                                                  # moss where water sits
        m = sm(noise(20, 8, .42) + noise(21, 2, .14) + (hy - 21.5) / 11 + np.clip(-ny, 0, 1) * .35 - .12) * .85; g = np.array((.12, .36, .25)) * (.45 + .95 * lit[..., None]) * (1 + noise(22, 1.2, .16))[..., None]; col = col * (1 - m[..., None]) + g * m[..., None]
    inner = np.exp(-np.clip(r - RIN, 0, 9) / 1.5) * np.clip(1 - (np.where(up, 0, Y - CY)) * .02, .5, 1); face = np.clip(-(nx * np.sign(X) * np.where(up, np.cos(ang), 1)) + ny * np.where(up, np.sin(ang), 0), 0, 1)
    col += (inner * (.10 + .75 * face))[..., None] * np.array((1.0, .60, .24))                                                                  # its light on the inner faces
    ink = np.clip((np.where(key, kd, np.where(up, np.minimum(r - RIN, out - r), np.minimum(side, FOOT - Y))) + .42) * Q / 32 / 1.6, 0, 1)        # a thin dark edge all round
    gapc = np.broadcast_to(np.array((.075, .05, .035)), col.shape)
    if st and st['mortar']:                                   # mortar, set back: shaded by the block above it
        band = np.clip((np.minimum(r - RIN, out - r) - .22) * 5, 0, 1)[..., None]; sh = .62 + .38 * sm((gap - d) / (gap * .9)); mc = np.array(st['mortar'][::-1]) * (sh * (1 + noise(50, 1.5, .08)) * (.72 + .5 * lit))[..., None]; gapc = gapc * (1 - band) + (mc + (inner * .25)[..., None] * np.array((1.0, .60, .24))) * band
    col = col * solid[..., None] + gapc * (1 - solid[..., None])
    ux, uy = (hx - HEART[0]) / .62, -(hy - HEART[1]) / .62; he = np.clip(-((ux ** 2 + uy ** 2 - 1) ** 3 - ux ** 2 * uy ** 3) * 300, 0, 1)[..., None]; col = col * (1 - he) + np.array((.10, .08, .90)) * he * (.75 + .35 * lit[..., None])      # the little painted heart, on a joint
    a = np.dstack([np.clip(col, 0, 1) * 255 * ink[..., None], ink * 255]).astype(np.float32); return cv2.resize(a, (R, R), interpolation=cv2.INTER_AREA)
def iron():                                                   # round, rusted bars
    h = np.full((Q, Q), -9., np.float32)
    for k in range(-2, 3): x = 16 + k * 2.7; w = .52 * np.where(hy > 13.2, np.clip((15.6 - hy) / 2.4, 0, 1), 1); h = np.maximum(h, np.where(hy < 15.6, w ** 2 - (hx - x) ** 2, -9))
    for y in (8.6, 11.9): h = np.maximum(h, .46 ** 2 - (hy - y) ** 2)
    a = np.clip(h * 14 + .6, 0, 1); z = np.sqrt(np.clip(h, 0, 1)); gy, gx = np.gradient(z, 32 / Q); l = np.clip(.42 - .50 * gx * -1 * -1 - .35 * gy + z * .5, .08, 1.1); rust = sm(noise(30, 4, .5))[..., None]
    c = np.array((.56, .50, .46)) * (1 - rust) + np.array((.20, .30, .48)) * rust; m = HOLE[..., 0]; o = np.dstack([np.clip(c * l[..., None], 0, 1) * 255 * a[..., None], a * 255]).astype(np.float32); return cv2.resize(o, (R, R), interpolation=cv2.INTER_AREA) * m[..., None]
IRON = iron()
def build(kind): b = blocks(kind); k = b[..., 3:] / 255; return IRON * (1 - k) + b
FRONT = build(4)
SHADE = cv2.GaussianBlur(cv2.dilate(FRONT[..., 3], np.ones((5, 5))), (0, 0), 7) * .8
EDGE = np.clip(np.minimum(np.minimum(xx, 31.9 - xx), np.minimum(yy, 31.9 - yy)) / .9, 0, 1); SHADE = SHADE * EDGE       # nothing touches the next cell
def gate(t, eyes):                                          # BGR, premultiplied
    f = FRONT; inside = fog(t, eyes) * (np.clip((yy - 6.5) / 6, .35, 1))[..., None]; a = np.dstack([np.clip(inside, 0, 255) * HOLE, HOLE * 255]); k = f[..., 3:] / 255; a = a * (1 - k) + f
    m, c = spill(t, (240, 205, 150)); a = a * (1 - m) + np.dstack([np.broadcast_to(c, (R, R, 3)), np.full((R, R), 255.)]) * m
    a[..., 3] = np.maximum(a[..., 3], SHADE * (1 - a[..., 3] / 255) + a[..., 3]); return np.clip(a, 0, 255) * np.clip(EDGE * 2, 0, 1)[..., None]
# --- the capitals (user, Dec 25 05:22-05:41; mock/city_mist.py): each has its
# own mist, and its own way of watching you. No outlines: you only know
# something's alive in there because it blinks. No tan or orange mist: city maps
# are yellow (11:58, "brown on yellow doesn't read very well").
def over(a, b): return b + a * (1 - b[..., 3:] / 255)
def tint(front, L):                                     # the stone's own light, turned from blue to the city's
    f = front.copy(); a = f[..., 3:]; blue = np.clip(f[..., 0] - np.maximum(f[..., 1], f[..., 2]) * 1.02, 0, 255)[..., None]; f[..., :3] = np.clip(f[..., :3] - blue * np.array((1, .55, .2)) + blue * np.array(L)[::-1] * 1.7, 0, 255); return f
def bl(t, *at, w=.07):                                  # open, but for blinks at these seconds
    o = 1.
    for q in at: d = (t - q + T / 2) % T - T / 2; o *= 1 - math.exp(-(d / w) ** 2)
    return o
def show(t, a, b, f=.35): return sm(min((t - a) / f, (b - t) / f)) if a < t < b else 0.      # there from a to b only
# (across, up/down: -1..1 in the arch, size, how open: one number, or one for each eye)
def undercity(t): return [(-.30, .30, .85, (bl(t, 2.6, 6.5), bl(t, 2.95, 6.5)))]
def thunder(t): return [(.04, -.22, 1.45, bl(t, 3.3, 7.5, w=.20))]
def orgrimmar(t): return [(-.42, .12, .62, bl(t, 1.6, 5.8)), (.36, -.16, .78, bl(t, 3.1, 7.4)), (.16, .42, .54, bl(t, 2.4, 2.75, 6.7))]
def stormwind(t): return [(-.34, -.06, .85, show(t, .2, 3.9, .12) * bl(t, 2.2)), (.34, .24, .85, show(t, 4.7, 8.2, .12) * bl(t, 6.4))]
def ironforge(t): return [(-.53, .38, .66, bl(t, 1.2, 6.0)), (.02, .14, .66, bl(t, 1.55, 6.35)), (.55, .40, .66, bl(t, 1.9, 6.7))]
def darnassus(t): return [(0, .16, .95, (bl(t, 3.0, 7.0), bl(t, 3.0, 7.0), bl(t, 3.45, 5.2)))]        # and a third, above
C6 = dict(                                              # light, its two mists, eyes; the look in words
    undercity=('Undercity', 'low, and one eye blinks before the other', (.16, .80, .26), (.20, .46, .20), (.52, .82, .42), (1, .80, .25), undercity),
    thunder=('Thunder Bluff', 'high up, wide apart, a slow blink', (.10, .72, .68), (.06, .32, .32), (.42, .86, .80), (1, .80, .35), thunder),
    orgrimmar=('Orgrimmar', 'three of them, never blinking together', (.86, .12, .06), (.44, .10, .08), (.80, .36, .28), (1, .78, .34), orgrimmar),
    stormwind=('Stormwind', 'shuts its eyes, opens them somewhere else', (.60, .70, .84), (.38, .42, .50), (.84, .88, .94), (1, .70, .28), stormwind),
    ironforge=('Ironforge', 'three pairs, blinking down the line', (1, .30, .02), (.10, .05, .04), (.24, .13, .10), (1, .80, .30), ironforge),
    darnassus=('Darnassus', 'three eyes, and the third has its own mind', (.50, .24, .95), (.30, .17, .50), (.72, .56, .92), (.82, .95, 1), darnassus))
def mist(t, i):
    sp, amt = ((.035, .7), (-.055, .9))[i]
    n = drift(lambda u: tap(F[i], X * .16 + u * sp + i * .4 + .04 * np.sin(Y * 5 + t * W1), Y * .30 + .5 + .03 * math.sin(t * W1 + i)), t); return np.clip((n - .34) * 2.2, 0, 1) * np.clip((Y + .85 - i * .45) * .75, 0, 1) * amt
def inside(key, t):
    _, _, L, m1, m2, e, watch = C6[key]; pu = .88 + .12 * math.sin(t * W1 * 2); lamp = np.exp(-((X / .42) ** 2 + ((Y + .12) / .50) ** 2)) * pu; k = np.array(L) * 255
    im = ramp(np.clip(lamp * .62, 0, 1), (0, tuple(k * .05 + 2)), (.3, tuple(k * .38)), (.62, tuple(k * .92))); lit = (.62 + .38 * np.clip(lamp + (Y + 1) * .4, 0, 1))[..., None]; ds = [mist(t, 0), mist(t, 1)]; cs = [np.array(c, np.float32)[::-1] * 255 for c in (m1, m2)]
    for d, c in zip(ds, cs): im = im * (1 - d[..., None]) + c * d[..., None] * lit
    E = np.array(e)[::-1] * 255
    for (x, y, z, o) in watch(t):
        o = o if isinstance(o, tuple) else (o, o); dx = x + .05 * math.sin(t * W1) * (1 if z > .6 else .5)
        spots = [(-.27, 0, o[0]), (.27, 0, o[1])] + ([(0, -.34, o[2])] if len(o) > 2 else [])
        for q, up, op in spots:
            u, v = X - dx - q * z, Y - y - up * z; sl = .22 * (1 if q > 0 else -1 if q < 0 else 0)
            g = np.exp(-((u / (.155 * z)) ** 2 + ((v - sl * (X - dx)) / max(.01, .078 * z * op * 1.05)) ** 2)) * op; h = np.exp(-((u / (.33 * z)) ** 2 + (v / (.2 * z)) ** 2)) * op
            im = im * (1 - .55 * h[..., None]) + h[..., None] * E * .24 * np.array((.6, .75, 1)) + g[..., None] * E * 1.35
    v = np.clip(ds[1] * .55, 0, .5)[..., None]; return im * (1 - v) + cs[1] * lit * v     # the near mist drifts across the eyes too
TF6 = {k: tint(FRONT, v[2]) for k, v in C6.items()}
def misty(key, t):
    ins = inside(key, t) * np.clip((yy - 6.5) / 6, .35, 1)[..., None]; a = over(np.dstack([np.clip(ins, 0, 255) * HOLE, HOLE * 255]), TF6[key])
    m, c = spill(t, np.array(C6[key][4])[::-1] * 240); a = over(a, np.dstack([np.broadcast_to(c, (R, R, 3)), np.full((R, R), 255.)]) * m)
    a[..., 3] = np.maximum(a[..., 3], SHADE * (1 - a[..., 3] / 255) + a[..., 3]); return np.clip(a, 0, 255) * np.clip(EDGE * 2, 0, 1)[..., None]
def cell(a):                                                # RGBA, straight
    a = cv2.resize(a.astype(np.float32), (CELL, CELL), interpolation=cv2.INTER_AREA); al = a[..., 3:]
    return np.dstack([np.clip(a[..., 2::-1] / np.maximum(al, 1) * 255, 0, 255), al])
if __name__ == '__main__':
    todo = [('gate', lambda t: gate(t, False)), ('gate_eyes', lambda t: gate(t, True))] + [('gate_' + k, lambda t, k=k: misty(k, t)) for k in C6]
    for name, draw in todo:
        S = np.zeros((ROWS * CELL, COLS * CELL, 4), np.float32)
        for i in range(NF): y, x = i // COLS * CELL, i % COLS * CELL; S[y:y + CELL, x:x + CELL] = cell(draw(i * T / NF))
        write_tga(name, S)
