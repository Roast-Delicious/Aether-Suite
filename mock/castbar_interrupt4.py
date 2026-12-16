# Interrupt, take 4 (user Dec 15 18:23 clip: "you can clearly see rectangular
# lines around the interrupt flames. we need the billowing to go past the
# frame"). The red billows were a tiled band clipped to a box. Now they're
# 8 round puff sprites (cast_billow1/2) laid along the burned part; each
# catches as the front reaches it, swells and rolls up or down out past the
# strip, then darkens and fades. Game-doable: 8 anchor points at 1/16..15/16
# of the burned part from halving anchors (no reading of the hidden progress),
# a sprite per point resized, moved and rotated each frame.
#   A  puffs roll a little past the strip
#   B  bigger puffs roll farther, and leave dark smoke drifting off
exec(open('/home/claude/aether-suite/mock/castbar_interrupt2.py').read().split("ROWS2 = [")[0])
from PIL import Image
B1, B2 = art('cast_billow1'), art('cast_billow2')
_rot = {}
def rot(a, deg):
    k = (id(a), int(deg) % 360 // 5)
    if k not in _rot:
        _rot[k] = np.array(Image.fromarray((a * 255).astype(np.uint8)).rotate(k[1] * 5, Image.BILINEAR)).astype(np.float32) / 255
    return _rot[k]
def puff(a, x, y, s, deg):
    return place(rot(a, deg), x - s / 2, y - s / 2, s, s)
def strip4(kind, t):
    lt = t % LOOP
    if lt < CUT:
        return frame(PROG * lt / CUT, (1, 0.69, 0), t, 'B'), 'Small Silk Pack', (1, 0.84, 0.47), 1.0
    k = lt - CUT
    head = X0 + W0 * PROG
    lo, hi = X0, head; cx = (lo + hi) / 2
    SPREAD, GLOOM = 0.3, 0.9
    if k > SPREAD + GLOOM: return BG.copy(), '', None, 0
    base = frame(PROG, (1, 0.69, 0), t, 'B')
    gold = max(0, 1 - k / 0.25)
    img = BG * (1 - gold) + base * gold
    frac = min(1, (k / SPREAD) ** 0.7)
    R = (hi - lo) / 2 * frac + 2
    g = max(0, (k - SPREAD) / GLOOM); a = 1 - g ** 1.4
    col = np.array(RED) * (1 - 0.65 * g) + np.array((0.25, 0.03, 0.02)) * 0.65 * g
    hot = col + (np.array((1.0, 0.55, 0.15)) - col) * (1 - g) * 0.7
    big = kind == 'B'
    size, drift = (24, 5) if not big else (30, 11)
    # the thin red core under the puffs (the spread mask with soft ends)
    body, fl, gl = red_fire(t, lo, hi, cx, R, 1, RED, 1)
    img = img + col * (gl * 0.45 * a)[..., None]
    smoke = []; reds = []
    for i in range(8):
        p = (2 * i + 1) / 16; x = lo + p * (hi - lo)
        ti = SPREAD * (abs(p - 0.5) * 2) ** (1 / 0.7)
        age = k - ti
        if age < 0: continue
        d = 1 if i % 2 == 0 else -1
        if i in (3, 4): d = -d * 0.4                       # the middle ones stay nearer
        sc = min(1, max(0.35, (x - X0) / 30))              # small at the crest end
        s = size * sc * (0.45 + 0.55 * min(1, age / 0.15)) * (1 + (0.6 if big else 0.3) * min(1, age / 1.0))
        y = MID + d * drift * (1 - math.exp(-age * 2.5)) + 1.5 * math.sin(t * 5 + i)
        deg = i * 47 + age * 70 * (1 if i % 2 else -1)
        art_ = B1 if i % 2 else B2
        reds.append((puff(art_, x, y, s, deg), puff(B2 if i % 2 else B1, x + 0.1 * s, y - 0.05 * s, s * 0.6, -deg)))
        if big and age > 0.25:
            sa = min(1, (age - 0.25) / 0.3) * (1 - g * g)
            smoke.append((puff(art_, x, y + d * 6 * min(1, (age - 0.25)) - 4 * (age - 0.25), s * 1.3, deg + 30), sa))
    for sm, sa in smoke:
        img = img * (1 - (sm * 0.8 * sa)[..., None]) + np.array((0.03, 0.02, 0.02)) * (sm * 0.8 * sa)[..., None]
    for o, c in reds:
        img = img * (1 - (o * 0.85 * a)[..., None]) + col * (o * 0.85 * a)[..., None]
    for o, c in reds:
        img = img * (1 - (c * 0.8 * a)[..., None]) + hot * (c * 0.8 * a)[..., None]
    img = img * (1 - (body * a * 0.8)[..., None]) + (col + (1 - col) * 0.3 * (1 - g)) * (body * a * 0.8)[..., None]
    if k < SPREAD + 0.1:
        tip = max(0, 1 - max(0, k - SPREAD) / 0.1)
        for x in (max(lo, cx - R), min(hi, cx + R)):
            img = img + np.array((1, 0.5, 0.3)) * (place(art('cast_head'), x - 9, MID - 7, 18, 14) * 1.1 * tip)[..., None]
    return np.clip(img, 0, 1), 'Interrupted', (1, 0.35, 0.3), max(0, 1 - g ** 2)
ROWS4 = [('A', 'A: puffs roll just past the strip'), ('B', 'B: bigger, farther, leaving smoke')]
def compose(t):
    tiles = []
    for kk, title in ROWS4:
        img, s, col, a = strip4(kk, t)
        im = label(img, s, col, a)[0:166, 120:700]
        im2 = Image.fromarray(im); ImageDraw.Draw(im2).text((8, 4), title, font=CAP, fill=(255, 176, 0), stroke_width=2, stroke_fill=(0, 0, 0))
        tiles.append(np.array(im2))
    return np.vstack(tiles)
if os.environ.get('STILL'):
    Image.fromarray(np.vstack([compose(CUT + d) for d in (0.12, 0.3, 0.6, 0.95)])).save('/home/claude/mk/castbar_interrupt4.png'); sys.exit()
f0 = compose(0)
def render(path, times):
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (f0.shape[1], f0.shape[0]), '-r', '30', '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for tt in times: p.stdin.write(compose(tt).tobytes())
    p.stdin.close(); p.wait()
render('/home/claude/mk/castbar_interrupt4.mp4', [i / 30 for i in range(int(30 * LOOP * 2))])
render('/home/claude/mk/castbar_interrupt4_slow.mp4', [CUT - 0.2 + i / 30 * 0.33 for i in range(30 * 5)])
print('ok')
