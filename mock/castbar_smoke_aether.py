# A cast's smoke, with a new opening and a more aethereal cloud (user Dec 17
# 13:00: "the strands should zoom in from the right where the cloud puffs
# into existence. those strands should disappear quickly. the cloud should
# then move to the right leaving strands behind as before. ... I'm not crazy
# about the look of the cloud. It should be more aethereal").
# Built on the approved cast look (mock/castbar_smoke_speeds.py: the cloud
# blown right, stretching into strands) with:
#   - an opening: strands rush in from the bar's far end toward the crest,
#     converging where the puff appears, and fade out quickly
#   - three cloud looks, lighter and more see-through than the lumpy cloud:
#       Mist   soft hazy cloud, blurred edges, translucent
#       Veils  the cloud is thin curling filaments of light (like the
#              luminous smoke in the user's 11:28 clip)
#       Glow   mostly light: a soft glowing body with a faint misty rim
import os, sys, math, subprocess
_sp = open('/home/claude/aether-suite/mock/castbar_smoke_speeds.py').read()
exec(_sp.split("def strip(kind, col, t):")[0])
from PIL import ImageFilter

EDGE0 = None
def border(a):                                              # nothing near the frame's edge (no cut-off side)
    n = a.shape[0]; g = (np.arange(n) + 0.5) / n
    gx, gy = np.meshgrid(g, g)
    r = np.hypot((gx - 0.5) / 0.5, (gy - 0.5) / 0.5)           # rounded: fades out in a circle, no straight side
    e = np.clip((1.0 - r) / 0.3, 0, 1)
    return a * e * e * (3 - 2 * e)
def roomy(a, r, f=None):
    """pad the frame so the blur never reaches its edge, blur, shrink back (the cloud
    ends up 3/4 size: the strip draws these frames 4/3 bigger)"""
    n = a.shape[0]; p = n // 6
    g_ = (np.arange(n) + 0.5) / n; gx, gy = np.meshgrid(g_, g_)
    rr = np.hypot((gx - 0.5) / 1.1, gy - 0.5)                     # round its outline first (its sides were flat)
    a = a * np.clip((0.5 - rr) / 0.1, 0, 1)
    big = np.pad(a, p); big = blur(big, r)
    if f: big = f(big)
    return np.array(_I.fromarray((np.clip(big, 0, 1) * 255).astype(np.uint8)).resize((n, n), _I.LANCZOS)).astype(np.float32) / 255
def blur(a, r): return np.array(_I.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255
N = 96
yy, xx = (np.mgrid[0:N, 0:N] + 0.5) / N
W1 = noise(N, N, 81, 0.06, 0.06); W2 = noise(N, N, 82, 0.1, 0.1)
# The aethereal cloud's shape: a cluster of soft round puffs slowly circling
# each other (blurring the old lumpy cloud made a box with flat sides)
_rng = np.random.default_rng(7)
PUFFS = []
for _i in range(11):
    _ang, _d = _rng.uniform(0, 2 * np.pi), _rng.uniform(0.05, 0.25)
    _bx = 1.35 if np.cos(_ang) < 0 else 0.95                  # more of it trailing behind (left)
    PUFFS.append((0.52 + _bx * _d * np.cos(_ang), 0.5 + 0.75 * _d * np.sin(_ang), _rng.uniform(0.05, 0.09), _rng.uniform(0, 6.3), _rng.uniform(0.55, 1.0)))
NN = noise(N, N, 91, 0.12, 0.12)
def blobs(age, th, opening):
    g_ = (np.arange(N) + 0.5) / N; gx, gy = np.meshgrid(g_, g_)
    grow = (0.35 + 0.65 * age ** 0.6) if opening else 1.0
    shift = (-0.08 * (1 - age)) if opening else 0.0
    out = np.zeros((N, N))
    for (px, py, r, ph, wt) in PUFFS:
        cx_ = 0.5 + (px - 0.5) * grow + shift + 0.035 * math.cos(th + ph)
        cy_ = 0.5 + (py - 0.5) * grow + 0.03 * math.sin(th * 1.3 + ph)
        rr = r * grow * (1 + 0.15 * math.sin(th + 2 * ph))
        out = out + wt * np.exp(-((gx - cx_) ** 2 + (gy - cy_) ** 2) / (2 * rr * rr))
    out = out / out.max() * (0.8 + 0.2 * roll(NN, 4 * math.cos(th), 4 * math.sin(th)))
    return np.clip(out * 1.15, 0, 1)
def veil_frame(age, th, opening):
    base = blobs(age, th, opening)                             # the cloud's shape
    blob = blur(base, 4) ** 0.8
    ox, oy = 6 * math.cos(th), 6 * math.sin(th)
    w1 = roll(W1, ox, oy) - 0.5; w2 = roll(W2, -oy, ox) - 0.5
    # curling filaments: thin ridges along a warped, slowly turning field
    # soft flowing veils: broad, gently curling bands of light running along the cloud
    ph = (yy * 6 + 1.3 * w1 + 0.7 * w2 + 0.35 * np.sin(xx * 5 + th)) * 2 * math.pi
    ridges = (0.5 + 0.5 * np.cos(ph)) ** 4
    ph2 = (yy * 3.5 - 1.0 * w2 + 0.3 * np.cos(xx * 3 - th)) * 2 * math.pi
    ridges = np.maximum(ridges, 0.6 * (0.5 + 0.5 * np.cos(ph2)) ** 4)
    return roomy(np.clip(blob * (0.22 + 0.9 * blur(ridges, 1.0)), 0, 1), 0.8)
def mist_frame(age, th, opening):
    return roomy(blobs(age, th, opening), 1.4, lambda b: np.clip(b ** 1.1 * 0.9, 0, 1))
FR = {
    'mist': ([mist_frame(i / 11, i * 0.35, True) for i in range(12)], [mist_frame(1, i / 16 * 2 * math.pi, False) for i in range(16)]),
    'veils': ([veil_frame(i / 11, i * 0.35, True) for i in range(12)], [veil_frame(1, i / 16 * 2 * math.pi, False) for i in range(16)]),
}
def glow_frame(age, th, opening):
    return roomy(blobs(age, th, opening), 2.6, lambda b: np.clip(b ** 0.9, 0, 1))
FR['glow'] = ([glow_frame(i / 11, i * 0.35, True) for i in range(12)], [glow_frame(1, i / 16 * 2 * math.pi, False) for i in range(16)])
# how each look is lit: smoke (over) strength, its added light, how pale that light is, the shadow
LOOK = {'mist': dict(a=0.5, add=0.5, lift=0.45, sh=0.08),
        'veils': dict(a=0.42, add=0.6, lift=0.45, sh=0.05),
        'glow': dict(a=0.24, add=0.55, lift=0.32, sh=0.0)}

src = _sp[_sp.index("def strip(kind, col, t):"):_sp.index("def strip_now(col, t):")]
src = src.replace("def strip(kind, col, t):", "def strip(kind, col, t, look='mist'):\n    OPEN, CHURN = FR[look]; LK = LOOK[look]")
src = src.replace("    W_, H_ = 62, 46", "    W_, H_ = 62 * 1.55, 30 * 1.55")   # shorter: only its middle band shows, and a tall cloud's middle has straight sides
src = src.replace("""    img = over(img, dens, SHADOW, 0.25)
    # smoke, not a fireball (user 11:54): lit like the trail, a little brighter at its front, no white heart
    img = over(img, dens, np.asarray(col) * 0.8, 0.8)
    img = img + tint(col, 0.4) * (dens * 0.4)[..., None]""", """    img = over(img, dens, SHADOW, LK['sh'])
    img = over(img, dens, np.asarray(col) * 0.85, LK['a'])
    img = img + tint(col, LK['lift']) * (dens * LK['add'])[..., None]""")
src = src.replace("""        img = over(img, mv, np.asarray(col) * 0.7, 0.7)
        img = img + tint(col, 0.3) * (mv * 0.25)[..., None]""", """        img = over(img, mv, np.asarray(col) * 0.8, LK['a'] * 0.85)
        img = img + tint(col, LK['lift']) * (mv * LK['add'] * 0.6)[..., None]""")
# the opening: strands rush in from the far end to where the puff appears, then go
assert "    # the head\n" in src
src = src.replace("""    # the head
""", """    # the opening: strands zoom in from the far end, converging on the puff, then fade fast
    Si = DUR / 3.0
    T1, T2 = 0.16 * Si, 0.2 * Si
    if k < T1 + T2:
        lead = X0 + 8 + (W0 - 8) * (1 - ease(k / T1))                # their front, rushing left
        a_in = 1 if k < T1 else 1 - (k - T1) / T2
        conv = np.clip((xs - lead) / 50, 0, 1)[None, :]
        rush = ragged(0.9 + 12 * conv ** 0.7, 1.5 + 4 * conv, xs, t, 2200) * np.clip((xs - lead) / 3, 0, 1)[None, :]
        rush = rush * np.clip((X0 + W0 + 10 - xs) / 30, 0, 1)[None, :]
        for j, S_ in enumerate(ST['B']):
            u = t * (2.2 + 0.6 * j)                               # zooming leftward
            fl = place(S_, X0 - 6, MID - 13 - 2 * j, W0 + 16, 26 + 4 * j, u + j * 0.4, u + j * 0.4 + (W0 + 16) / 160, True) ** 1.5 * rush
            img = over(img, fl, np.asarray(col) * 0.85, 0.45 * a_in)
            img = img + tint(col, 0.5) * (fl * 0.6 * a_in)[..., None]
    # the head
""", 1)
assert "zooming leftward" in src
exec(src)
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)

_rest = _sp[_sp.index("Y0C, Y1C, X0C = 20, 150, 150"):_sp.index("SPEEDS = [")]
exec(_rest)
OUT = '/home/claude/mk/'
exec(_sp[_sp.index("def render(path, times, zoom=False):"):_sp.index("render(OUT + 'castbar_smoke_speeds.mp4'")])
ROWS = [('mist', 'Mist'), ('veils', 'Veils'), ('glow', 'Glow')]
CASTS = [('Frostbolt', 3.0, (0.50, 1.00, 1.00)), ('Fireball', 3.0, (1.00, 0.50, 0.00))]
def compose(t):
    global DUR
    rows = []
    for name, dur, col in CASTS:
        for look, lab in ROWS:
            keep = DUR; DUR = dur
            try: img = strip('B', np.array(col), t, look)
            finally: DUR = keep
            rows.append(tile(img, lab, name))
    return np.vstack(rows)
if os.environ.get('STILL'):
    _I.fromarray(np.vstack([compose(t) for t in (0.25, 0.6, 1.6)])).save(OUT + 'castbar_smoke_aether.png'); sys.exit()
render(OUT + 'castbar_smoke_aether.mp4', [i / 30 for i in range(int(30 * (3.0 + GAP) * 3))])
render(OUT + 'castbar_smoke_aether_slow.mp4', [i / 30 * 0.3 for i in range(int(30 * 1.4 / 0.3))])
print('ok')
