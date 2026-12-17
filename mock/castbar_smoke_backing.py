# (Dec 17 14:11 the user turned these down: "no. separate layer, dark mist
# billowing from the middle"; see mock/castbar_smoke_darkmist.py.)
# A dark backing behind the Glow smoke, so it stands out on bright ground
# (user Dec 17 14:04: "love the glow but I think we may need a dark mist or
# something similar behind it to help it stand out against a bright
# background"). Drawn over a bright frame of the user's 14:03 clip (golden
# grass, Westfall).
#   none    the Glow as built (1.22.0)
#   Shadow  a soft dark haze the shape of the smoke, just under it
#   Mist    a wider dark mist that drifts around the smoke, wispy and
#           see-through (like the Aether window's mist)
#   Rim     a dark outline only, around the cloud and the strands
# The smoke is rendered on black and on white; that gives its own light and
# how much it covers, so each backing can be slid under it.
import os, sys
os.environ.setdefault('SHOT', '/home/claude/clip5/bright_3.5.jpg')
exec(open('/home/claude/aether-suite/mock/castbar_smoke_aether.py').read().split("ROWS = [('mist', 'Mist')")[0])
import cv2
BG0 = BG.copy()
INK = np.array([0.035, 0.03, 0.045])                           # the backing's color: near-black, a touch cool
H_, W_ = BG0.shape[:2]
MN = noise(H_ // 4, W_ // 2, 515, 0.12, 0.06)                  # slow mist, scrolled
def gb(a, r): return cv2.GaussianBlur(a.astype(np.float32), (0, 0), r) if r > 0 else a
def layers(col, t, dur):
    global BG, DUR
    keep = (BG, DUR); DUR = dur
    try:
        BG = np.zeros_like(BG0); L = strip('B', col, t, 'glow')
        BG = np.ones_like(BG0); Wt = strip('B', col, t, 'glow')
    finally: BG, DUR = keep
    a = np.clip(1 - (Wt - L).mean(axis=2), 0, 1)                # how much the smoke covers the ground
    lum = L.max(axis=2)                                        # its own light
    p = np.clip(a * 1.5 + lum * 1.6, 0, 1)                     # where the smoke is
    return L, a, p
def backing(kind, p, t):
    if kind == 'none': return np.zeros_like(p)
    if kind == 'shadow':
        return np.clip(gb(p, 3) * 1.3, 0, 1) * 0.6
    if kind == 'mist':
        m = np.clip(gb(p, 18) * 3.2, 0, 1) * 0.7 + np.clip(gb(p, 4) * 1.3, 0, 1) * 0.3
        n = cv2.resize(roll(MN, -t * 6, t * 1.5).astype(np.float32), (W_, H_), interpolation=cv2.INTER_LINEAR)
        return np.clip(m * (0.25 + 1.1 * n), 0, 1) * 0.62
    if kind == 'rim':
        g = gb(p, 5)
        return np.clip(g * 3.0 - gb(p, 1.2) * 1.8, 0, 1) * 0.9
def comp(L, a, m):
    ground = BG0 * (1 - m[..., None]) + INK * m[..., None]
    return np.clip(L + ground * (1 - a[..., None]), 0, 1)
KINDS = [('none', 'As built'), ('shadow', 'A  Shadow'), ('mist', 'B  Mist'), ('rim', 'C  Rim')]
CASTS = [('Aimed Shot', 1.5, (1.00, 0.69, 0.00)), ('Flash of Light', 1.5, (1.00, 0.90, 0.50)),
         ('Frostbolt', 1.5, (0.50, 1.00, 1.00))]
def compose(t):
    cols = []
    for name, dur, col in CASTS:
        L, a, p = layers(np.array(col), t, dur)
        cols.append(np.vstack([tile(comp(L, a, backing(k, p, t)), lab, name) for k, lab in KINDS]))
    gap = np.zeros((cols[0].shape[0], 6, 3), np.uint8)
    return np.hstack([cols[0], gap, cols[1], gap, cols[2]])
DUR = 1.5
if os.environ.get('STILL'):
    _I.fromarray(np.vstack([compose(t) for t in (0.3, 1.1)])).save(OUT + 'castbar_smoke_backing.png'); sys.exit()
render(OUT + 'castbar_smoke_backing.mp4', [i / 30 for i in range(int(30 * (1.5 + GAP) * 3))])
print('ok')
