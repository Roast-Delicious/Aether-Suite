# The storm (user, Dec 24 06:28-07:01; mockups mock/dead_wings.py ... storm, 2B,
# and mock/portrait_clouds.py):
#   storm_cloud      512 x 256, white, the density in alpha; repeats sideways.
#                    Two layers of it drift behind every portrait, tinted
#   storm_mask       the clouds' circle: fades toward the rim
#   storm_facemask   the flat portrait's soft edge, so clouds show around it
#   storm_wings      1024 x 1024, 10 x 10 cells of 102: one beat, 3.6 s
#   storm_halo       the eclipse's black ring
#   storm_corona_1/2 its light (ADD), two flicker patterns to cross-fade
#   storm_glow       the light behind the wings (ADD), also the lightning
# Everything but the clouds is drawn on the face's own square, so in game each
# simply fills the face. python3 tools/gen_storm_art.py [out dir]
import sys, os, math, struct, cv2, numpy as np, cairocffi as cairo
HERE = os.path.dirname(os.path.realpath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'AetherHub', 'Media')
S, SS = 224, 448; rng = np.random.default_rng(11)
CELL, GRID, NF = 102, 10, 100
def write_tga(name, a):                                     # a: h x w x 4, RGBA 0-255, top row first
    a = np.clip(np.round(a), 0, 255).astype(np.uint8); h, w = a.shape[:2]
    with open(os.path.join(OUT, name + '.tga'), 'wb') as fh:
        fh.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8)); fh.write(a[::-1][..., [2, 1, 0, 3]].tobytes())
def grid(n):
    y, x = np.mgrid[:n, :n]; return (x + .5) / n * 2 - 1, (y + .5) / n * 2 - 1
# ---- one painted feather, root at x=0, tip at x=1 ----
FW, FH = 256, 72
def feather(seed, pointy):
    r = np.random.default_rng(seed); u = (np.arange(FW) + .5) / FW; v = ((np.arange(FH) + .5) / FH - .5) * 2
    U, V = np.meshgrid(u, v); V = V + .10 * np.sin(U * 2.4)                         # a slight curve
    prof = np.clip(U / .16, 0, 1) ** .6 * np.clip((1 - U) / (.42 if pointy else .16), 0, 1) ** (.75 if pointy else .5)
    up, dn = .55 * prof, .86 * prof; edge = np.where(V < 0, up, dn)
    for _ in range(3):                                                              # splits in the vane
        p = r.uniform(.45, .92); sd = r.choice([-1, 1]); w = r.uniform(.010, .02)
        cut = np.abs(U - p - .28 * np.abs(V)) < w * np.abs(V) * 2; edge = np.where(cut & (V * sd > .12), 0.10, edge)
    al = np.clip((edge - np.abs(V)) * FH / 3.2, 0, 1)
    barb = np.sin((U - .33 * np.abs(V)) * 150 + r.uniform(0, 6)) * .5 + np.sin((U - .33 * np.abs(V)) * 61 + r.uniform(0, 6)) * .5
    lum = .80 + .11 * barb - .22 * np.clip(V, 0, 1) + .12 * np.clip(-V, 0, 1)
    shaft = np.exp(-(V / .055) ** 2) * (1 - U * .7); return al, np.clip(lum + .30 * shaft, 0, 1.25), U
F = [feather(i, i % 2) for i in range(8)]
def tinted(f, root, tip, p):
    al, lum, U = f; k = (U ** p)[..., None]; col = (np.array(root) * (1 - k) + np.array(tip) * k) * lum[..., None]
    a = np.zeros((FH, FW, 4), np.uint8); a[..., 3] = al * 255; a[..., :3] = np.clip(col[..., ::-1] * al[..., None] * 255, 0, 255)
    return cairo.ImageSurface.create_for_data(bytearray(np.minimum(a, a[..., 3:]).tobytes()), cairo.FORMAT_ARGB32, FW, FH, FW * 4)
def shade(f):
    a = np.zeros((FH, FW, 4), np.uint8); a[..., 3] = cv2.GaussianBlur((f[0] * 150).astype(np.float32), (0, 0), 3)
    return cairo.ImageSurface.create_for_data(bytearray(a.tobytes()), cairo.FORMAT_ARGB32, FW, FH, FW * 4)
SH = [shade(f) for f in F]
# ---- a wing: feathers rooted along a leading edge that bends with the pose ----
# pose: (elbow, wrist, hand end, angle of the inner feathers, angle at the tip)
UP   = ((.17, -.08), (.40, -.50), (.55, -.70), 92, -48)
OPEN = ((.22, -.02), (.52, -.33), (.72, -.38), 96, 12)
HANG = ((.16, -.16), (.34, -.46), (.58, -.30), 98, 62)
LOW  = ((.18, -.10), (.42, -.34), (.66, -.12), 100, 74)
ROWS = ((21, 1.0, .150, 0), (20, .60, .125, 1), (20, .40, .105, 2), (22, .26, .085, 3), (26, .15, .065, 4))   # count, length, width, row
JIT = rng.normal(0, 1, (5, 32, 3))
def lead(P, s):
    p0, (p1, p2, p3) = np.array((.045, .16)), [np.array(q) for q in P[:3]]
    return (1 - s) ** 3 * p0 + 3 * (1 - s) ** 2 * s * p1 * 1.0 + 3 * (1 - s) * s * s * p2 * 1.12 + s ** 3 * p3
G = 1.0                                                     # the whole drawing's scale
def wing(posefn, tex, size=.80):
    s_ = cairo.ImageSurface(cairo.FORMAT_ARGB32, SS, SS); c = cairo.Context(s_)
    c.translate(SS / 2, SS / 2); c.scale(SS / 2 * G, SS / 2 * G)
    for n, ln, wd, row in ROWS:
        for i in range(n - 1, -1, -1):                      # the outer ones lie under
            s = i / (n - 1); A, B, k = posefn(s)
            x, y = lead(A, s) * (1 - k) + lead(B, s) * k
            fan = s ** 1.25; an = (A[3] + (A[4] - A[3]) * fan) * (1 - k) + (B[3] + (B[4] - B[3]) * fan) * k
            j = JIT[row, i]; an = math.radians(an + j[0] * (2.2 + row * 1.6))
            L = size * ln * (.52 + .48 * math.sin(math.pi * min(1, .10 + s * .72))) * (1 + .05 * j[1]); W = wd * (1 + .08 * j[2]) * (1 - .25 * s if row == 0 else 1)
            t = (i * 5 + row * 3) % 8
            for surf, off, al in ((SH[t], .016, .8), (tex[row][t], 0, 1)):
                c.save(); c.translate(x, y + off); c.rotate(an); c.scale(L / FW, W / FH); c.translate(0, -FH / 2)
                c.set_source_surface(surf); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(al); c.restore()
    a = np.frombuffer(s_.get_data(), np.uint8).reshape(SS, SS, 4); a = cv2.resize(a, (S, S), interpolation=cv2.INTER_AREA).astype(np.float32)
    b = a[:, ::-1]; return a + b * (1 - a[..., 3:] / 255)                            # and its mirror
def textures(rows): return [[tinted(f, *r) for f in F] for r in rows]
T_STORM = textures([((.34, .37, .42), (.12, .14, .18), 1), ((.44, .47, .53), (.22, .25, .30), 1), ((.68, .72, .78), (.42, .46, .52), 1), ((.86, .90, .95), (.64, .68, .74), 1), ((.98, 1, 1), (.86, .90, .95), 1)])
def fit(W, R, dy=.0):                                       # every frame of the beat inside radius R
    u = np.max([w[..., 3] for w in W], 0); pts = np.argwhere(u > 24)[:, ::-1].astype(np.float32)
    (x, y), q = cv2.minEnclosingCircle(pts); k = R * S / 2 / q
    m = np.float32([[k, 0, S / 2 - k * x], [0, k, S / 2 * (1 + dy) - k * y]])
    return [cv2.warpAffine(w, m, (S, S), flags=cv2.INTER_AREA) for w in W], k

def ring(cy, a, b, w):                                      # soft-edged ellipse ring, and which side faces us
    d = np.abs(np.hypot(rx / a, (ry - cy) / b) - 1) * np.hypot(rx, (ry - cy)) / np.maximum(np.hypot(rx / a, (ry - cy) / b), .05)
    return np.clip((w - d) * S / 2 + .5, 0, 1)
def beat(ph, lag, s): return .5 - .5 * math.cos(2 * math.pi * ph - lag * s)
def white(al): return np.dstack([np.full(al.shape, 255.)] * 3 + [al * 255])
def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def clouds():
    W, H = 512, 256; r = np.random.default_rng(3); o = np.zeros((H, W), np.float32)
    for g, amp in ((3, 1), (6, .55), (12, .3), (24, .15)):
        n = r.random((g + 3, g * 2)).astype(np.float32); o += amp * cv2.resize(np.hstack([n] * 3), (W * 3, H * (g + 3) // g), interpolation=cv2.INTER_CUBIC)[:H, W:W * 2]
    o -= o.min(); o /= o.max(); write_tga('storm_cloud', white(np.clip((o - .27) * 1.80, 0, 1)))
def masks():
    x, y = grid(128); r = np.hypot(x, y); edge = np.clip((1 - r) * 64 + .5, 0, 1)
    k = np.minimum(1, (.80 + .50 * np.clip(1 - r / 1.05, 0, 1) ** 1.3) * (1 - .55 * np.clip(r, 0, 1) ** 3))
    write_tga('storm_mask', white(np.clip((k - .31) / .69, 0, 1) * edge))
    write_tga('storm_facemask', white(smooth((.98 - r) / .52)))
def wings():
    global G
    G = .70; W = [wing(lambda s, p=i / NF: (OPEN, UP, beat(p, 1.0, s)), T_STORM, .84) for i in range(NF)]; G = 1.0
    W, _ = fit(W, .93, .06); x, y = grid(S); vig = 1 - .55 * np.clip(np.hypot(x, y), 0, 1) ** 3.2
    sheet = np.zeros((1024, 1024, 4)); rimc = np.array((245, 232, 215.))
    for i, w in enumerate(W):                               # premultiplied BGR in, straight RGBA out
        al = w[..., 3] / 255; rim = np.clip(al * (1 - cv2.GaussianBlur(al, (0, 0), 3.2)) * 1.9, 0, 1)
        pm = np.dstack([np.minimum((w[..., :3] * 1.12 + rim[..., None] * rimc) * vig[..., None], w[..., 3:]), w[..., 3]]).astype(np.float32)
        pm = cv2.resize(pm, (CELL, CELL), interpolation=cv2.INTER_AREA); a = pm[..., 3:]
        soft = cv2.GaussianBlur(pm, (0, 0), 2.5); col = np.where(a > 8, pm[..., :3] / np.maximum(a, 1), soft[..., :3] / np.maximum(soft[..., 3:], .5))   # no dark fringe
        cy, cx = divmod(i, GRID); sheet[cy * CELL:(cy + 1) * CELL, cx * CELL:(cx + 1) * CELL] = np.dstack([np.clip(col, 0, 1)[..., ::-1] * 255, a])
    write_tga('storm_wings', sheet)
def halo():
    global S, rx, ry
    old = S; S = 256; rx, ry = grid(S); y, a, b = -.50, .27, .092
    write_tga('storm_halo', np.dstack([np.full((S, S), v) for v in (9., 4., 4.)] + [ring(y, a, b, .034) * 255]))
    an = np.arctan2((ry - y) / b, rx / a); inside = np.where(np.hypot(rx / a, (ry - y) / b) < 1, .30, 1)
    e = (cv2.GaussianBlur(ring(y, a, b, .055), (0, 0), 4) * 1.3 + cv2.GaussianBlur(ring(y, a, b, .06), (0, 0), 12.5) * 1.1) * inside
    for n, (p, q) in enumerate(((0, 0), (2.2, 1.4)), 1):
        k = np.clip(e * (.72 + .28 * np.sin(an * 5 + p) * np.sin(an * 3 - q)), 0, 1)[..., None]
        write_tga('storm_corona_%d' % n, np.dstack([k * np.array((190, 215, 245.)), np.full((S, S), 255.)]))
    S = old
def glow():
    x, y = grid(128); r = np.hypot(x, y); g = np.clip(1 - np.hypot(x, y + .30) / 1.0, 0, 1) ** 1.4 * (1 - .55 * np.clip(r, 0, 1) ** 3.2) * np.clip((1 - r) * 64 + .5, 0, 1)
    write_tga('storm_glow', np.dstack([g * 255] * 3 + [np.full((128, 128), 255.)]))
if __name__ == '__main__':
    clouds(); masks(); halo(); glow(); wings()
