# S3 of route_gates_spooky.py in carved stone (user, Dec 24 08:03: "love s3!
# Anything we can do to improve the stone somewhat?"): a height map of separate
# blocks, lit from the upper left, the gate's own blue light on the inner faces.
# U1-U4 (08:05, "more texture ideas", four photos of old walls): looks taken from
# them, nothing copied: pale mortar, rust, sunlit warm blocks, deep pits.
# python3 route_gates_stone.py <map.png> <out dir> [frames] [more]
import sys, os, math, cv2, numpy as np
HERE = os.path.dirname(os.path.realpath(__file__)); MAP, OUT = sys.argv[1:3]
exec(open(HERE + '/route_gates_spooky.py').read().split("if __name__ ==")[0]); S3FRONT = FRONT
Q = R * 2; hy, hx = np.mgrid[:Q, :Q] * 32 / Q + 16 / Q
def noise(seed, s, amp=1):
    n = cv2.GaussianBlur(np.random.default_rng(seed).random((Q, Q)).astype(np.float32), (0, 0), s * Q / 576); return (n - n.mean()) / n.std() * amp
def sm(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
RIN, ROUT, CY, FOOT = 7.0, 12.9, 16.0, 29.8
WOB = noise(1, 9, .16) + noise(2, 3, .07); WOB2 = noise(3, 9, .16) + noise(4, 3, .07)
STYLE = {      # stones: colors a block can have (RGB); stain: patches; mortar; gap: joint width; pit, rough, bevel
    4: dict(stones=[(.36, .39, .42), (.42, .44, .44), (.30, .33, .37)], odd=(.66, .50, .32), stain=(.72, .42, .16), sa=.45, mortar=(.80, .77, .70), gap=.34, pit=0, rough=1.5, bev=.7),
    5: dict(stones=[(.66, .61, .50), (.60, .55, .45), (.70, .63, .48), (.54, .50, .43)], odd=(.68, .54, .34), stain=(.26, .25, .23), sa=.65, mortar=None, gap=.12, pit=0, rough=.55, bev=.28),
    6: dict(stones=[(.62, .41, .22), (.52, .34, .20), (.70, .47, .25), (.44, .30, .20)], odd=(.80, .69, .48), stain=(.30, .17, .10), sa=.6, mortar=None, gap=.16, pit=.55, rough=1.7, bev=.55),
    7: dict(stones=[(.33, .31, .33), (.40, .38, .38), (.36, .36, .33)], odd=(.50, .27, .17), stain=(.62, .66, .70), sa=.5, mortar=(.86, .66, .43), gap=.36, pit=1.0, rough=1.8, bev=.5)}
def blocks(kind):
    st = STYLE.get(kind)
    X, Y = hx - 16 + WOB, hy + WOB2; up = Y < CY; r = np.where(up, np.hypot(X, Y - CY), np.abs(X)); ang = np.arctan2(CY - Y, np.abs(X))       # 0 at the springing, pi/2 at the top
    key = np.abs(X) < 1.9 + (CY - Y - 7) * .16                                       # the keystone's wedge
    key &= (Y < CY - RIN + .6) & (Y > CY - ROUT - 1.5)
    nA = 4; aK = math.pi / 2 - .17; fa = np.clip(ang / aK, 0, 1) * nA; ia = np.minimum(fa.astype(int), nA - 1); da = np.minimum(fa - ia, ia + 1 - fa) * aK / nA * r
    joints = [CY, 20.2, 24.9, FOOT]; ic = np.clip(np.digitize(Y, joints) - 1, 0, 2); jl = np.array(joints)[ic]; jh = np.array(joints)[ic + 1]; dl = np.minimum(Y - jl, jh - Y)
    along = np.where(up, da, dl); out = np.where(up, ROUT, ROUT + np.where(ic == 2, .75, 0)); side = np.minimum(r - RIN, out - r); d = np.minimum(along, side)
    ids = np.where(up, 10 + ia, 20 + ic) + np.where(X > 0, 50, 0)
    kd = np.minimum(np.minimum(1.9 + (CY - Y - 7) * .16 - np.abs(X), CY - RIN + .6 - Y), Y - (CY - ROUT - 1.5)); d = np.where(key, kd, d); ids = np.where(key, 1, ids)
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
        pal = np.array(st['stones'], np.float32); pick = {i: (np.array(st['odd']) if j % 4 == 2 else pal[(j * 7 + 1) % len(pal)]) for j, i in enumerate(sorted(prop))}
        B = np.stack([np.vectorize(lambda i, k=k: pick[i][k])(ids) for k in (2, 1, 0)], 2).astype(np.float32); w = (sm(noise(41, 6, .5) + noise(42, 2, .22) - .25) * st['sa'])[..., None]; B = B * (1 - w) + np.array(st['stain'][::-1]) * w
    col = B * tone[..., None] * (.20 + 1.12 * lit[..., None]) + spec[..., None] * (.34 if kind == 3 else .15) * np.array((1, .96, .92))
    col *= (1 - .75 * crack[..., None]) * (.72 + .28 * sm(d / .9))[..., None]                                                               # dirt in the joints
    col *= (1 - .55 * np.clip(pits, 0, 1))[..., None]
    if old:                                                                                                                                  # moss where water sits
        m = sm(noise(20, 8, .42) + noise(21, 2, .14) + (hy - 21.5) / 11 + np.clip(-ny, 0, 1) * .35 - .12) * .85; g = np.array((.12, .36, .25)) * (.45 + .95 * lit[..., None]) * (1 + noise(22, 1.2, .16))[..., None]; col = col * (1 - m[..., None]) + g * m[..., None]
    inner = np.exp(-np.clip(r - RIN, 0, 9) / 1.5) * np.clip(1 - (np.where(up, 0, Y - CY)) * .02, .5, 1); face = np.clip(-(nx * np.sign(X) * np.where(up, np.cos(ang), 1)) + ny * np.where(up, np.sin(ang), 0), 0, 1)
    col += (inner * (.10 + .75 * face))[..., None] * np.array((1.0, .60, .24))                                                                  # its light on the inner faces
    if kind == 4:                                             # the little painted heart in the mortar of his first photo
        ux, uy = (hx - 25.7) / .60, -(hy - 24.85) / .60; he = np.clip(-((ux ** 2 + uy ** 2 - 1) ** 3 - ux ** 2 * uy ** 3) * 300, 0, 1)[..., None]; col = col * (1 - he) + np.array((.10, .08, .90)) * he
    ink = np.clip((np.where(key, kd, np.where(up, np.minimum(r - RIN, out - r), np.minimum(side, FOOT - Y))) + .42) * Q / 32 / 1.6, 0, 1)        # a thin dark edge all round
    gapc = np.broadcast_to(np.array((.075, .05, .035)), col.shape)
    if st and st['mortar']:                                   # mortar, set back: shaded by the block above it
        band = np.clip((np.minimum(r - RIN, out - r) - .22) * 5, 0, 1)[..., None]; sh = .62 + .38 * sm((gap - d) / (gap * .9)); mc = np.array(st['mortar'][::-1]) * (sh * (1 + noise(50, 1.5, .08)) * (.72 + .5 * lit))[..., None]; gapc = gapc * (1 - band) + (mc + (inner * .25)[..., None] * np.array((1.0, .60, .24))) * band
    col = col * solid[..., None] + gapc * (1 - solid[..., None]); a = np.dstack([np.clip(col, 0, 1) * 255 * ink[..., None], ink * 255]).astype(np.float32); return cv2.resize(a, (R, R), interpolation=cv2.INTER_AREA)
def iron():                                                   # round, rusted bars
    h = np.full((Q, Q), -9., np.float32)
    for k in range(-2, 3): x = 16 + k * 2.7; w = .52 * np.where(hy > 13.2, np.clip((15.6 - hy) / 2.4, 0, 1), 1); h = np.maximum(h, np.where(hy < 15.6, w ** 2 - (hx - x) ** 2, -9))
    for y in (8.6, 11.9): h = np.maximum(h, .46 ** 2 - (hy - y) ** 2)
    a = np.clip(h * 14 + .6, 0, 1); z = np.sqrt(np.clip(h, 0, 1)); gy, gx = np.gradient(z, 32 / Q); l = np.clip(.42 - .50 * gx * -1 * -1 - .35 * gy + z * .5, .08, 1.1); rust = sm(noise(30, 4, .5))[..., None]
    c = np.array((.56, .50, .46)) * (1 - rust) + np.array((.20, .30, .48)) * rust; m = HOLE[..., 0]; o = np.dstack([np.clip(c * l[..., None], 0, 1) * 255 * a[..., None], a * 255]).astype(np.float32); return cv2.resize(o, (R, R), interpolation=cv2.INTER_AREA) * m[..., None]
IRON = iron()
def build(kind): b = blocks(kind); k = b[..., 3:] / 255; return IRON * (1 - k) + b
MORE = len(sys.argv) > 4
FR = {k: build(k) for k in ((1, 4, 5, 6, 7) if MORE else (1, 2, 3))}
def gate2(kind, t):
    if kind == 0: return gate(3, t)
    f = FR[kind]; inside = fog(t, True) * (np.clip((yy - 6.5) / 6, .35, 1))[..., None]; a = np.dstack([np.clip(inside, 0, 255) * HOLE, HOLE * 255]); k = f[..., 3:] / 255; a = a * (1 - k) + f
    m, c = spill(t, (240, 205, 150)); a = a * (1 - m) + np.dstack([np.broadcast_to(c, (R, R, 3)), np.full((R, R), 255.)]) * m
    sh = cv2.GaussianBlur(cv2.dilate(f[..., 3], np.ones((5, 5))), (0, 0), 7) * .8; a[..., 3] = np.maximum(a[..., 3], sh * (1 - a[..., 3] / 255) + a[..., 3]); return np.clip(a, 0, 255)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); T = [(0, "S3, before"), (1, "T1  Cut stone"), (2, "T2  Old and mossy"), (3, "T3  Black stone")]
    if MORE: T = [(1, "T1, before"), (4, "U1  Granite, pale mortar"), (5, "U2  Castle stone"), (6, "U3  Sunlit ruin"), (7, "U4  Pitted, warm mortar")]
    CW = 330; bg = cv2.resize(M[380:470, 200:290], (330, 330), interpolation=cv2.INTER_CUBIC)
    for i in range(int(sys.argv[3]) if len(sys.argv) > 3 else 260):
        t = i / 30 + .9; S = np.full((520, len(T) * (CW + 20) + 20, 3), (24, 20, 16), np.uint8)
        for j, (kk, n) in enumerate(T):
            x = 20 + j * (CW + 20); a = gate2(kk, t); cv2.putText(S, n, (x, 38), cv2.FONT_HERSHEY_SIMPLEX, .8, (240, 240, 240), 2, cv2.LINE_AA)
            z = bg.copy(); paste(z, a, 165, 165, 288); S[56:386, x:x + CW] = z; q = cv2.resize(M[395:485, 20:350], (CW, 90))
            for sx, sz in ((85, 60), (195, 45), (280, 30)): paste(q, a, sx, 45, sz)
            S[400:490, x:x + CW] = q; cv2.putText(S, "2x, 1.5x, and actual size", (x, 510), cv2.FONT_HERSHEY_SIMPLEX, .45, (170, 170, 170), 1, cv2.LINE_AA)
        cv2.imwrite('%s/f%04d.jpg' % (OUT, i), S, [cv2.IMWRITE_JPEG_QUALITY, 96])
