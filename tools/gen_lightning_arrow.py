# The minimap's player arrow (AetherPathfinder 1.23.0): solid black, its dark
# steel edge lit only by one bolt of lightning that circles it, light green at
# the head, cooling to blue, then dark (user, Dec 27 06:14-07:18; mock/
# player_arrow_lightning.py). All our own drawing.
#   pf_arrow.tga   an 8 x 8 flipbook of 64 px cells: 2 laps of 32 frames, the
#                  arrow pointing up. The arrow is SPAN of a cell long, so a
#                  square turned any way stays off the neighboring cells.
#   pf_arrow_map.tga  the same at 128 px a cell with finer lines, for the world
#                  map, where the game's arrow (and so ours) is 1.5x bigger.
# The shape is a little wider than the mock's: Forever has no way to hide or
# change its own arrow, so ours has to cover it (measured in his 03:06 clip:
# lit corners 5.7 units out, 4 behind the center).
# Run from tools/: python3 gen_lightning_arrow.py
import os, sys, math, numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
CELL, GRID, LAPS, LAP, SPAN = 64, 8, 2, 32, 1 / 2.1
OUT = np.array([(.50, 0), (-.44, .42), (-.32, 0), (-.44, -.42)])                 # along, across; the tip leads
HEAD, MIDC, TAIL = np.array([170, 255, 190.]), np.array([40, 240, 130.]), np.array([66, 150, 255.])
DARK = .78                                                                       # the tail lights this much of the edge
W = 2.1                                                                          # line weight at this size (the mock's real-size view)
def frac(a, b, amp, g, lv=6, hug=False):
    p = np.array([a, b], float)
    for z in range(lv):
        if hug: amp = (.012, .024, .055, .085, .11, .11)[z]
        m = (p[1:] + p[:-1]) / 2; d = np.diff(p, axis=0); m += np.stack([d[:, 1], -d[:, 0]], 1) * g.normal(0, amp, (len(m), 1)).clip(-2 * amp, 2 * amp)
        q = np.empty((len(p) + len(m), 2)); q[::2] = p; q[1::2] = m; p = q
    return p
def lap(n):                                                                      # the bolt, each point's place (0-1), and its forks
    g = np.random.default_rng(40 + n); P = np.vstack([OUT, OUT[:1]]); L_ = np.hypot(*np.diff(P, axis=0).T); C = np.r_[0, np.cumsum(L_)] / L_.sum(); pts, pos = [], []
    for k in range(4):
        q = frac(P[k], P[k + 1], 0, g, 6, True); pts.append(q[:-1]); pos.append(np.linspace(C[k], C[k + 1], len(q))[:-1])
    pts, pos = np.vstack(pts + [OUT[:1]]), np.r_[np.concatenate(pos), 1.0]; forks = []
    for _ in range(26):
        j = int(g.integers(3, len(pts) - 4)); dr = pts[j + 3] - pts[j - 3]; dr /= np.hypot(*dr) + 1e-6; o = np.array([dr[1], -dr[0]]) * (1 if np.dot([dr[1], -dr[0]], pts[j] - np.array([-.12, 0])) > 0 else -1)
        ln = g.uniform(.07, .20); q = frac(pts[j], pts[j] + ln * (dr * g.uniform(.2, .9) + o * g.uniform(.5, 1)), .13, g, 4); forks.append((q, pos[j]))
    return pts, pos, forks
LAPN = [lap(n) for n in range(LAPS)]
def tint(a): return HEAD + (MIDC - HEAD) * min(1, a / .05) if a < .05 else MIDC + (TAIL - MIDC) * min(1, (a - .05) / .34)
def bright(a):
    k = max(0, 1 - a / DARK); k = k * k * (3 - 2 * k); return (.80 * k ** .75 + .20 * math.exp(-a / .08)) if k else 0
def cell(f, size=CELL, weight=W):
    """Frame f as straight-alpha RGBA, 0-1, the arrow pointing up."""
    A = max(4, 512 // size); Z = size * A; L = size * SPAN * A; w = weight
    to = lambda q: Z / 2 + np.stack([q[:, 1], -q[:, 0]], 1) * L; sub = lambda q: np.int32(np.round((to(q) - .5) * 16))
    c, a = np.zeros((Z, Z, 3), np.float32), np.zeros((Z, Z, 1), np.float32)
    def put(fn, col, blur=0, k=1):
        nonlocal c, a; m = np.zeros((Z, Z), np.uint8); fn(m); m = m.astype(np.float32) / 255
        if blur: m = cv2.GaussianBlur(m, (0, 0), blur)
        m = m[..., None] * k; c = c * (1 - m) + np.float32(col) * m; a = a + (1 - a) * m
    put(lambda m: cv2.polylines(m, [sub(OUT)], True, 255, int(L * .17), cv2.LINE_AA, 4), (2, 4, 8), L * .018, .93)
    put(lambda m: cv2.fillPoly(m, [sub(OUT)], 255, cv2.LINE_AA, 4), (5, 6, 10))
    put(lambda m: cv2.fillPoly(m, [sub(np.array([(.42, 0), (-.37, .33), (-.31, 0)]))], 255, cv2.LINE_AA, 4), (20, 24, 33))
    put(lambda m: cv2.polylines(m, [sub(OUT)], True, 255, max(1, round(L * .0064 * w)), cv2.LINE_AA, 4), (30, 35, 48))
    hd, n = (f % LAP) / LAP, f // LAP % LAPS; E, H, G2 = (np.zeros((Z, Z, 3), np.uint8) for _ in range(3)); jit = np.random.default_rng(f)
    def seg(im, q, col, th): cv2.polylines(im, [q], False, tuple(float(v) for v in col), max(1, round(th * L * w)), cv2.LINE_AA, 4)
    segs = []
    for which, off in ((n, 0), ((n - 1) % LAPS, 1)):
        pts, pos, forks = LAPN[which]; q = sub(pts)
        for i in range(0, len(pts) - 1, 4):
            age = hd - pos[i] + off
            if 0 <= age < DARK: segs.append((age, q[i:min(i + 5, max(i + 2, int(np.searchsorted(pos, hd)) + 1)) if off == 0 else i + 5]))
        for z, at in forks:
            age = hd - at + off
            if 0 <= age < .20: v = (1 - age / .20) ** .8 * jit.uniform(.55, 1); seg(G2, sub(z), tint(age) * v * .8, .005); (seg(H, sub(z), np.ones(3) * 255 * v * .5, .003) if age < .06 else None)
    for age, q in sorted(segs, key=lambda z: -z[0]):
        seg(E, q, tint(age) * bright(age), .0072 + .0064 * math.exp(-age / .12)); hot = math.exp(-(age / .16) ** 2) + .5 * bright(age) ** 1.5; seg(H, q, np.ones(3) * 255 * min(1, hot), .0046 * (.5 + .5 * bright(age)))
    E, H = np.maximum(E, G2).astype(np.float32), H.astype(np.float32); hp = to(LAPN[n][0][[int(np.argmin(np.abs(LAPN[n][1] - hd)))]])[0]
    yy, xx = np.mgrid[0:Z, 0:Z].astype(np.float32) + .5; dd = np.hypot(xx - hp[0], yy - hp[1]) / L
    E = np.maximum(E, np.exp(-(dd / .034) ** 2)[..., None] * HEAD.astype(np.float32)); H = np.maximum(H, np.exp(-(dd / .018) ** 2)[..., None] * 255)
    lo = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
    ins = np.zeros((Z, Z), np.uint8); cv2.fillPoly(ins, [sub(OUT * .9 + np.array([-.012, 0]))], 255, cv2.LINE_AA, 4)
    G = (lo(E, L * .055) * 2.1 + lo(E, L * .014)) * (1 - .70 * lo(ins.astype(np.float32) / 255, L * .015))[..., None]
    G *= np.clip((1.02 - np.hypot(xx - Z / 2, yy - Z / 2) / L) / .15, 0, 1)[..., None]                   # nothing reaches the cell's edge
    def add(e): 
        nonlocal c, a; e = np.minimum(e, 255); m = e.max(-1, keepdims=True) / 255; c = c * (1 - m) + e; a = a + (1 - a) * m
    add(G * .85); add(E); wh = H.max(-1, keepdims=True) / 255 * .92; c = c * (1 - wh) + np.array([238, 255, 244.], np.float32) * wh; a = np.maximum(a, wh)
    r = cv2.resize(np.dstack([c / 255, a]).astype(np.float32), (size, size), interpolation=cv2.INTER_AREA); al = r[..., 3:]
    fill = cv2.GaussianBlur(r, (0, 0), 2) + 1e-6; rgb = np.where(al > .004, r[..., :3] / np.maximum(al, .004), fill[..., :3] / fill[..., 3:])   # color past the edge, for clean blending
    return np.clip(np.dstack([rgb, al]), 0, 1)
def sheet(size=CELL, weight=W): return np.vstack([np.hstack([cell(r * GRID + k, size, weight) for k in range(GRID)]) for r in range(GRID)])
if __name__ == '__main__':
    from gen_skins_art import write_rgba
    for name, size, weight in (('pf_arrow', CELL, W), ('pf_arrow_map', 128, 1.6)):
        M = os.path.join(HERE, '..', 'AetherHub', 'Media', name + '.tga'); write_rgba(M, Image.fromarray((sheet(size, weight) * 255 + .5).astype(np.uint8), 'RGBA')); print(name, os.path.getsize(M))
