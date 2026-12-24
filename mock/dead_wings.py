# Dead pet: painted wings in the circle (user, Dec 24 06:36: the flat ones
# were "a bit at odds stylistically with the rest of the unit frame"; three
# reference clips for the mood only, nothing is taken from them).
# python3 dead_wings.py <dir with base.png up*.png> <out dir> [storm]
# storm: "storm, but with the entire wings visible, and a dark halo" (06:52)
import sys, os, glob, math, cv2, numpy as np, cairocffi as cairo
D, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
FPS, Z, S, SS = 30, 4, 224, 448
base = cv2.imread(D + '/base.png'); ups = [cv2.imread(p) for p in sorted(glob.glob(D + '/up*.png'))]
CX, CY = 53, 57; rng = np.random.default_rng(11)
def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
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
# ---- sky ----
yy, xx = np.mgrid[:S, :S]; rx, ry = (xx - S / 2 + .5) / (S / 2), (yy - S / 2 + .5) / (S / 2); rr = np.hypot(rx, ry)
def fbm(seed):                                              # tiles in x
    r = np.random.default_rng(seed); o = np.zeros((S, S * 2), np.float32)
    for g, amp in ((4, 1), (8, .55), (16, .3), (32, .16)):
        n = r.random((g + 3, g * 2)).astype(np.float32); n = np.hstack([n, n, n]); big = cv2.resize(n, (S * 6, S * (g + 3) // g), interpolation=cv2.INTER_CUBIC)
        o += amp * big[:S, S * 2:S * 4]
    o -= o.min(); return o / o.max()
C1, C2 = fbm(3), fbm(8)
def clouds(t, sp): return np.roll(C1, -int(t * sp), 1)[:, :S] * .6 + np.roll(C2, -int(t * sp * 1.9), 1)[:, :S] * .4
def rgb(*c): return np.array(c[::-1], np.float32)
def mix(a, b, k): return a * (1 - k[..., None]) + b * k[..., None]
VIG = (1 - .55 * np.clip(rr, 0, 1) ** 3.2)[..., None]
def finish(im, w, rimcol, bloom, light):
    al = w[..., 3] / 255; rim = np.clip(al * (1 - cv2.GaussianBlur(al, (0, 0), 3.2)) * 1.9, 0, 1) * light
    im = im * (1 - al[..., None]) + w[..., :3]; im = im + rim[..., None] * rimcol
    b = cv2.GaussianBlur(np.clip(im - 120, 0, 255), (0, 0), 9); return (im + b * bloom) * VIG
P = 3.6; NF = int(P * FPS)
def beat(ph, lag, s): return .5 - .5 * math.cos(2 * math.pi * ph - lag * s)
def bake(A, B, lag, tex, size): return [wing(lambda s, p=i / NF: (A, B, beat(p, lag, s)), tex, size) for i in range(NF)]
T_DUSK = textures([((.62, .60, .70), (1, .80, .42), 1.5), ((.72, .71, .80), (1, .88, .66), 2), ((.80, .80, .88), (.98, .92, .84), 2), ((.88, .88, .94), (.96, .94, .94), 1), ((.96, .95, .98), (1, .98, .95), 1)])
T_STORM = textures([((.34, .37, .42), (.12, .14, .18), 1), ((.44, .47, .53), (.22, .25, .30), 1), ((.68, .72, .78), (.42, .46, .52), 1), ((.86, .90, .95), (.64, .68, .74), 1), ((.98, 1, 1), (.86, .90, .95), 1)])
T_DARK = textures([((.09, .10, .15), (.02, .02, .04), 1), ((.12, .13, .19), (.04, .04, .07), 1), ((.15, .17, .24), (.05, .06, .10), 1), ((.18, .20, .28), (.08, .09, .14), 1), ((.24, .27, .37), (.12, .13, .20), 1)])
W1, W2, W3 = bake(OPEN, UP, 1.0, T_DUSK, .80), bake(OPEN, UP, 1.0, T_STORM, .84), bake(LOW, HANG, .8, T_DARK, .86)
def at(W, t): return W[int(t * FPS) % NF]
def glow(cx, cy, r, p=1.6): return np.clip(1 - np.hypot(rx - cx, ry - cy) / r, 0, 1) ** p
def dusk(t):
    c = clouds(t, 7); im = mix(rgb(26, 32, 58), rgb(96, 74, 98), np.clip((c - .30) * 1.9, 0, 1)); pu = .92 + .08 * math.sin(t * 2.1)
    im = im + (glow(0, .02, .95) * (.55 + .7 * c) * pu)[..., None] * rgb(255, 150, 30) + (glow(0, .02, .34) * pu)[..., None] * rgb(255, 215, 150)
    im = finish(im, at(W1, t), rgb(255, 190, 90), .55, 1); s_ = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); k = cairo.Context(s_)
    k.translate(S / 2, S / 2); k.scale(S / 2, S / 2); k.translate(0, -.50 + .025 * math.sin(t * 2 * math.pi / P)); k.scale(1, .30); k.arc(0, 0, .25, 0, 7); k.identity_matrix()
    k.set_line_width(5); k.set_source_rgb(1, .69, 0); k.stroke_preserve(); k.set_line_width(1.5); k.set_source_rgb(1, .84, .52); k.stroke()
    h = np.frombuffer(s_.get_data(), np.uint8).reshape(S, S, 4).astype(np.float32); g = cv2.GaussianBlur(h[..., :3], (0, 0), 6)
    return (im + g * np.array((0, .45, .9), np.float32)) * (1 - h[..., 3:] / 255) + h[..., :3]       # an orange glow: the ring itself stays Aether gold
def bolt(t):
    q = t % 4.3; return max(0, math.exp(-q * 9) if q < 1 else 0, .8 * math.exp(-(q - .22) * 10) if .22 < q < 1 else 0)
def storm(t):
    c = clouds(t, 13); f = bolt(t + 2.6); im = mix(rgb(20, 26, 36), rgb(140, 160, 178), np.clip((c - .24) * 1.7, 0, 1))
    im = im + (glow(.05, -.15, .8) * (.35 + .5 * c))[..., None] * rgb(120, 160, 190) + (f * (.25 + c) * glow(.2, -.5, 1.7, 1))[..., None] * rgb(190, 215, 255)
    return finish(im, at(W2, t) * np.array((1 + .3 * f,) * 3 + (1,), np.float32), rgb(215, 232, 245), .40, 1.0 + .8 * f)
FALL = [(rng.uniform(-.7, .7), rng.uniform(0, 1), rng.uniform(.10, .17), rng.uniform(0, 6)) for _ in range(5)]
def dark(t):
    c = clouds(t, 6); im = mix(rgb(10, 24, 32), rgb(70, 112, 120), np.clip((c - .22) * 1.5, 0, 1))
    im = im + (glow(0, -.12, 1.0, 1.2) * (.45 + .6 * c))[..., None] * rgb(120, 175, 178)
    im = finish(im, at(W3, t), rgb(70, 130, 145), .30, .8); s_ = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); k = cairo.Context(s_)
    k.translate(S / 2, S / 2); k.scale(S / 2, S / 2)
    for x, p, L, o in FALL:
        q = (t * .17 + p) % 1; k.save(); k.translate(x + .13 * math.sin(t * 1.7 + o), -1.1 + 2.2 * q); k.rotate(.9 * math.sin(t * 1.7 + o + 1) + .4); k.scale(L * 1.6 / FW, L * .55 / FH)
        k.set_source_surface(T_DARK[1][int(o) % 8]); k.paint(); k.restore()
    h = np.frombuffer(s_.get_data(), np.uint8).reshape(S, S, 4).astype(np.float32); im = im * (1 - h[..., 3:] / 255) + h[..., :3]
    im = im * (1 - .88 * np.exp(-((rx / .17) ** 2 + ((ry - .02) / .30) ** 2) ** 1.5))[..., None]       # a shadow between them, with eyes
    q = t % 3.1; op = ease(min(1, max(0, t - .7) / .6)) * (1 - math.exp(-((q - 2.8) / .06) ** 2)); e = np.zeros((S, S), np.float32)
    for sx in (-1, 1):
        ex, ey = (rx - sx * .066), (ry + .07 - sx * rx * .35 + .0); e += np.exp(-((ex / .036) ** 2 + (ey / max(.004, .024 * op)) ** 2))
    e *= op; return im + e[..., None] * rgb(255, 120, 60) + cv2.GaussianBlur(e, (0, 0), 6)[..., None] * rgb(330, 45, 15)
# ---- storm again: the whole wings inside the circle, and a dark halo ----
def fit(W, R, dy=.0):                                       # every frame of the beat inside radius R
    u = np.max([w[..., 3] for w in W], 0); pts = np.argwhere(u > 24)[:, ::-1].astype(np.float32)
    (x, y), q = cv2.minEnclosingCircle(pts); k = R * S / 2 / q
    m = np.float32([[k, 0, S / 2 - k * x], [0, k, S / 2 * (1 + dy) - k * y]])
    return [cv2.warpAffine(w, m, (S, S), flags=cv2.INTER_AREA) for w in W], k
def bakebig(A, B, lag, tex, size):                          # drawn smaller, so no tip leaves the sheet
    global G; G = .70; W = bake(A, B, lag, tex, size); G = 1.0; return W
W4, K4 = fit(bakebig(OPEN, UP, 1.0, T_STORM, .84), .93, .06)
def ring(cy, a, b, w):                                      # soft-edged ellipse ring, and which side faces us
    d = np.abs(np.hypot(rx / a, (ry - cy) / b) - 1) * np.hypot(rx, (ry - cy)) / np.maximum(np.hypot(rx / a, (ry - cy) / b), .05)
    return np.clip((w - d) * S / 2 + .5, 0, 1)
def storm2(t, kind):
    c = clouds(t, 13); f = bolt(t + 2.6); im = mix(rgb(20, 26, 36), rgb(140, 160, 178), np.clip((c - .24) * 1.7, 0, 1))
    im = im + (glow(0, -.30, .85) * (.40 + .5 * c))[..., None] * rgb(130, 165, 195) + (f * (.22 + c) * glow(0, -.4, 1.6, 1))[..., None] * rgb(180, 205, 245)
    im = finish(im, W4[int(t * FPS) % NF] * np.array((1 + .3 * f,) * 3 + (1,), np.float32), rgb(215, 232, 245), .35, 1 + .8 * f)
    y = -.50 + .022 * math.sin(t * 2 * math.pi / P); a, b = .27, .092
    if kind == 0:                                           # black iron, lit from behind
        o = ring(y, a, b, .040); i = ring(y + .006, a, b, .026); e = cv2.GaussianBlur(o, (0, 0), 4)
        im = im + e[..., None] * rgb(120, 150, 175) * (.5 + f); im = im * (1 - o[..., None]) + o[..., None] * rgb(150, 175, 200) * (.75 + .5 * f)
        im = im * (1 - i[..., None]) + i[..., None] * rgb(8, 9, 14)
    else:                                                   # an eclipse: a black ring in a pale corona
        o = ring(y, a, b, .034); an = np.arctan2((ry - y) / b, rx / a); fl = .72 + .28 * np.sin(an * 5 + t * 1.3) * np.sin(an * 3 - t * .9)
        e = np.clip(cv2.GaussianBlur(ring(y, a, b, .055), (0, 0), 3.5) * 1.3 + cv2.GaussianBlur(ring(y, a, b, .06), (0, 0), 11) * 1.1, 0, 1.5) * fl
        e = e * np.where(np.hypot(rx / a, (ry - y) / b) < 1, .30, 1)     # the light is around it, not in it
        im = im + e[..., None] * rgb(190, 215, 245) * (1 + .5 * f); im = im * (1 - o[..., None]) + o[..., None] * rgb(4, 4, 9)
    return im
# ---- on the user's frame ----
def pet(i):
    h = S // Z // 2; return cv2.resize(ups[min(i, len(ups) - 1)][CY - h:CY + h, CX - h:CX + h], (S, S), interpolation=cv2.INTER_CUBIC).astype(np.float32)
def mask(z):
    y, x = np.mgrid[:100 * z, :330 * z]; x = (x + .5) / z; y = (y + .5) / z; e = lambda d: np.clip(d * z + .5, 0, 1); q = np.abs(x - 53.5)
    return (e(27.3 - np.hypot(x - 53.4, y - 57)) * e(np.hypot(x - 84.5, y - 57) - 7.6) * e(np.where(q < 9.5, 81 + q * .5 - y, 9)))[..., None]
M1, MZ = mask(1), mask(Z); BZ = cv2.resize(base, None, fx=Z, fy=Z, interpolation=cv2.INTER_CUBIC).astype(np.float32)
def frame(face):
    h = S // Z // 2; a = base.astype(np.float32); f1 = np.zeros_like(a); f1[CY - h:CY + h, CX - h:CX + h] = cv2.resize(face, (S // Z,) * 2, interpolation=cv2.INTER_AREA)
    b = np.zeros_like(BZ); b[(CY - h) * Z:(CY + h) * Z, (CX - h) * Z:(CX + h) * Z] = face; return a * (1 - M1) + f1 * M1, BZ * (1 - MZ) + b * MZ
LOOKS = len(sys.argv) > 3 and (("2  Storm, before", storm, rgb(205, 225, 245)), ("2A  Black iron halo", lambda t: storm2(t, 0), rgb(205, 225, 245)),
    ("2B  Eclipse halo", lambda t: storm2(t, 1), rgb(205, 225, 245)))
ALIVE, SWAP = 1.0, .8; n = int((ALIVE + P * 2.5) * FPS)
for i in range(n):
    t = i / FPS; sheet = np.full((580, 1200, 3), (24, 20, 16), np.uint8)
    for col, (title, fn, fc) in enumerate(LOOKS or (("1  Dusk", dusk, rgb(255, 225, 170)), ("2  Storm", storm, rgb(205, 225, 245)), ("3  Dark", dark, rgb(20, 40, 46)))):
        q = (t - ALIVE) / SWAP
        if q <= 0: face = pet(i)
        else:
            k = ease(q * 1.5 - .4); face = pet(int(ALIVE * FPS)) * (1 - k) + fn(t - ALIVE) * k; fl = max(0, math.sin(math.pi * min(1, q))) * .85; face = face * (1 - fl) + fc * fl
        a, b = frame(np.clip(face, 0, 255)); x = 25 + col * 395
        cv2.putText(sheet, title, (x, 42), cv2.FONT_HERSHEY_SIMPLEX, .85, (240, 240, 240), 2, cv2.LINE_AA)
        sheet[60:420, x:x + 360] = np.clip(b[36:396, 34:394], 0, 255); sheet[440:540, x:x + 330] = np.clip(a, 0, 255)
        cv2.putText(sheet, "actual size", (x, 565), cv2.FONT_HERSHEY_SIMPLEX, .5, (170, 170, 170), 1, cv2.LINE_AA)
    cv2.imwrite('%s/f%04d.jpg' % (OUT, i), sheet, [cv2.IMWRITE_JPEG_QUALITY, 96])
