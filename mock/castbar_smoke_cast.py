# The cast as a cloud of smoke (user Dec 17 11:17: "at the start of the cast
# a cloud of smoke starts billowing from the left and starts getting blown
# towards the right, with smoke trailing behind it, representing the cast
# bar"). The cloud's front is the cast's progress; the smoke it leaves behind
# is the filled part. Game-doable: ~9 puff sprites (cast_billow1/2) cycling
# through the cloud (born at its front, rolling back through it, shed behind),
# shed puffs that settle into the existing tiled smoke band (masked up to the
# cloud), all placed from the cast's elapsed time.
#   A  smoke only, lit from inside in the cast's color (no flame)
#   B  a lit cloud: billows in the cast's color, dark smoke trailing (no flame)
#   C  dark smoke, only its leading edge burning
# (user 11:18: "smoke replaces the flame", so no flame in any of them)
import os, sys, math, subprocess
exec(open('/home/claude/aether-suite/mock/castbar_cast_billow.py').read().split("DUR, GAP = ")[0])
DUR, GAP = 3.0, 0.9
GOLD = np.array((1, 0.69, 0)); EMBER = np.array((0.95, 0.47, 0.04)); DARK = np.array((0.02, 0.027, 0.05))
SLOTS, CYCLE = 12, 0.8
def front(k): return X0 + W0 * min(1, max(0, k) / DUR)
def grow(k): return min(1, k / 0.35) ** 0.6            # the cloud billows up at the start

def cloud(kind, k, t):
    """returns lists of (alpha, color, k) layers, back to front"""
    F = front(k); g = grow(k)
    end = max(0, k - DUR)                               # after the cast: the cloud breaks up
    gone = min(1, end / 0.7)
    lays = []
    # shed puffs: each slot drops a puff at the end of each cycle; it lingers, drifting right
    for i in range(SLOTS):
        ph = i / SLOTS * CYCLE
        n0 = int(max(0, k - 1.4 - ph) / CYCLE); n1 = int(max(0, min(k, DUR) - ph) / CYCLE)
        for n in range(n0, n1 + 1):
            ts = ph + (n + 1) * CYCLE                   # when it was shed
            age = k - ts
            if age < 0 or age > 1.4 or ts > DUR: continue
            d = 1 if i % 2 else -1
            x = front(ts) - 42 + 5 * age
            y = MID + d * (3 + 5 * age) - 3 * age
            s = 24 * (1 + 0.5 * age) * grow(ts)
            fade = (1 - age / 1.4) ** 1.3
            lays.append(('smoke', puff(B1 if i % 2 else B2, x, y, s, i * 53 + age * 40 * d), 0.75 * fade))
    # the cloud: slots cycling from its front, rolling back through it
    for i in range(SLOTS):
        u = ((k + i / SLOTS * CYCLE) / CYCLE) % 1.0
        d = 1 if i % 2 else -1
        x = F + 4 - 46 * u * g + 10 * end              # long, leaning back from its front
        y = MID + d * (1.5 + 10 * u ** 0.8) - 4 * u + 1.5 * math.sin(t * 4 + i)
        s = (13 + 21 * u ** 0.6) * g * (1 + 0.6 * gone)
        deg = -d * u * 200 + i * 40                     # rolling forward
        heat = 1 - u                                     # hottest at the front
        a = (1 - gone) * (0.95 if u < 0.85 else (1 - u) / 0.15 * 0.95)
        lays.append(('cloud', puff(B2 if i % 2 else B1, x, y, s, deg), a, heat, x, y, s, deg, i))
    return lays

def strip(kind, t):
    k = t % (DUR + GAP)
    F = front(k)
    c = GOLD
    img = BG.copy()
    # the trail band: the tiled smoke up to the cloud, blown right
    fadeout = max(0, 1 - max(0, k - DUR) / 0.8)
    span = W0 / 64
    upto = np.clip((F - 8 - xs) / 14, 0, 1)[None, :] * (xs >= X0)[None, :]
    for P, sp, ph, kk in ((P1, 0.22, 0, 0.8), (P2, 0.32, 2.1, 0.65)):
        h = 30 * (1 + 0.12 * math.sin(t * 1.1 + ph)); bob = 2 * math.sin(t * 1.3 + ph)
        band = place(P, X0, MID - h / 2 + bob, W0, h, -t * sp, -t * sp + span, True) * upto * TAIL
        img = img * (1 - (band * kk * fadeout)[..., None]) + DARK * (band * kk * fadeout)[..., None]
        if kind == 'A':                                 # embers glowing inside the trail
            img = img + c * (band * 0.18 * fadeout * np.clip(1 - (F - xs) / 120, 0.3, 1)[None, :])[..., None]
    lays = cloud(kind, k, t)
    for L in lays:
        if L[0] == 'smoke':
            _, a, al = L
            img = img * (1 - (a * al)[..., None]) + DARK * (a * al)[..., None]
    for L in lays:
        if L[0] != 'cloud': continue
        _, a, al, heat, x, y, s, deg, i = L
        if kind == 'A':     # dark cloud, lit from inside
            img = img * (1 - (a * al)[..., None]) + DARK * (a * al)[..., None]
        elif kind == 'C':   # dark smoke; only the leading puffs burn
            hh = max(0, (heat - 0.65) / 0.35)
            col = EMBER * hh + DARK * (1 - hh)
            img = img * (1 - (a * al * 0.92)[..., None]) + col * (a * al * 0.92)[..., None]
        else:               # lit billows: ember at the front cooling to smoke
            col = EMBER * heat + (DARK + (EMBER - DARK) * 0.2) * (1 - heat)
            img = img * (1 - (a * al * 0.9)[..., None]) + col * (a * al * 0.9)[..., None]
    for L in lays:          # the hot insides
        if L[0] != 'cloud': continue
        _, a, al, heat, x, y, s, deg, i = L
        core = (place(art('cast_head'), x - s * 0.45, y - s * 0.35, s * 0.9, s * 0.7) if kind == 'A'
                else puff(B1 if i % 2 else B2, x + 2, y, s * 0.6, -deg))
        hot = c + (1 - c) * 0.4
        if kind == 'A':
            img = img + c * (core * al * 0.5 * heat ** 1.5)[..., None]
        else:
            hh = heat if kind == 'B' else max(0, (heat - 0.65) / 0.35)
            img = img * (1 - (core * al * hh * 0.9)[..., None]) + hot * (core * al * hh * 0.9)[..., None]
    if k <= DUR and kind != 'C':                        # a soft glow at the cloud's heart
        gl = place(art('cast_head'), F - 22, MID - 14, 34, 28) * grow(k)
        img = img + c * (gl * (0.35 if kind == 'A' else 0.25))[..., None]
    return np.clip(img, 0, 1)

ROWSB = [('now', 'Now'), ('A', 'A: smoke, lit from inside'), ('B', 'B: lit cloud, smoke trail'), ('C', 'C: dark smoke, burning front')]
_strip_now = None
def strip_any(kind, t):
    if kind == 'now':
        k = t % (DUR + GAP)
        if k > DUR: return BG.copy()
        return frame(k / DUR, tuple(GOLD), t, 'B')
    return strip(kind, t)
Y0C, Y1C, X0C = 0, 150, 150
def compose(t, zoom=False):
    tiles = []
    for kk, title in ROWSB:
        im = _I.fromarray((strip_any(kk, t)[Y0C:Y1C, X0C:] * 255).astype(np.uint8))
        if zoom: im = im.resize((im.width * 2, im.height * 2), _I.LANCZOS)
        d = ImageDraw.Draw(im)
        d.text((8, 4), title, font=CAPF, fill=(255, 176, 0), stroke_width=2, stroke_fill=(0, 0, 0))
        tiles.append(np.array(im))
    return np.vstack(tiles)
OUT = '/home/claude/mk/'
if os.environ.get('STILL'):
    _I.fromarray(np.vstack([compose(t) for t in (0.25, 1.5, 3.3)])).save(OUT + 'castbar_smoke_cast.png'); sys.exit()
def render(path, times, zoom=False):
    f0 = compose(times[0], zoom)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (f0.shape[1], f0.shape[0]), '-r', '30', '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for tt in times: p.stdin.write(compose(tt, zoom).tobytes())
    p.stdin.close(); p.wait()
render(OUT + 'castbar_smoke_cast.mp4', [i / 30 for i in range(int(30 * (DUR + GAP) * 2))])
render(OUT + 'castbar_smoke_cast_zoom_slow.mp4', [i / 30 * 0.4 for i in range(int(30 * (DUR + GAP) / 0.4 / 2))], True)
print('ok')
