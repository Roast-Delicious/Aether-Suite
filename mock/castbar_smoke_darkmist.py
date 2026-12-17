# A separate dark mist layer under the Glow smoke, billowing out from the
# bar's middle line (user Dec 17 14:11: "no. separate layer, dark mist
# billowing from the middle", after A Shadow / B Mist / C Rim of
# mock/castbar_smoke_backing.py, which were shaped from the smoke itself).
# Its own art and motion, not derived from the glow:
#   1 Roll    billows are born on the middle line all along the filled bar
#             and roll outward, up and down, thinning as they go
#   2 Cloud   they billow out of the middle of the cloud only, and drift
#             back along the trail as it moves on
#   3 Plume   born at the cloud's middle and left behind, the mist widens
#             and thins with age, like a spreading wake
import os, sys
os.environ.setdefault('SHOT', '/home/claude/clip5/bright_3.5.jpg')
exec(open('/home/claude/aether-suite/mock/castbar_smoke_backing.py').read().split("def backing(kind")[0])
def comp(L, a, m):
    ground = BG0 * (1 - m[..., None]) + INK * m[..., None]
    return np.clip(L + ground * (1 - a[..., None]), 0, 1)
# billow art: a tileable field (period 256 x 64 units, 2 px a unit)
NW, NH = 512, 128
F1 = 0.7 * noise(NH, NW, 601, 0.03, 0.014) + 0.3 * noise(NH, NW, 602, 0.07, 0.035)
F2 = 0.7 * noise(NH, NW, 603, 0.03, 0.014) + 0.3 * noise(NH, NW, 604, 0.07, 0.035)
def samp(F, xu, du):
    ix = (np.round(xu * 2).astype(int)) % NW; iy = (np.round(du * 2).astype(int)) % NH
    return F[iy, ix]
def billows(t, v):
    """the field scrolled outward from the middle at v units a second, top and bottom apart"""
    d = np.broadcast_to(ys - MID, (len(ys), len(xs))); ad = np.abs(d); side = np.where(d < 0, 0.0, 97.0)
    X = np.broadcast_to(xs[None, :], ad.shape)
    n = 0.55 * samp(F1, X + side - 0.6 * t, ad - v * t) + 0.45 * samp(F2, X + side + 0.4 * t, ad - v * 1.35 * t + 20)
    b = np.clip((n - 0.33) / 0.2, 0, 1); b = b * b * (3 - 2 * b)       # round puffs, soft edges
    core = np.exp(-(ad / 6.0) ** 2)                                    # dense along the middle, where it comes from
    return np.clip(gb(b, 1.6) * (0.7 + 0.3 * core) + 0.35 * core, 0, 1), ad
def darkmist(kind, t):
    k = t % (DUR + GAP); F = front(k)
    fade = 1 - min(1, max(0, k - DUR) / 0.8)
    born = min(1, k / (0.25 * DUR / 1.5 + 0.05))                        # comes in with the puff
    S = DUR / 3
    if kind == 'roll':
        b, ad = billows(t, 9)
        ex = np.clip((xs - X0) / 25, 0, 1) ** 0.8 * np.clip((F + 4 - xs) / 8, 0, 1)
        half = 4 + 14 * np.clip((xs - X0) / 60, 0, 1) ** 0.7                 # narrows to the left, like the trail
        ey = np.clip(1 - ad / half[None, :], 0, 1) ** 0.8
        m = b * ex[None, :] * ey
    elif kind == 'cloud':
        b, ad = billows(t, 12)
        cx = F - 14
        ex = np.exp(-np.clip(xs - cx, 0, None) ** 2 / (2 * 8 ** 2)) * np.exp(-np.clip(cx - xs, 0, None) / 45)
        half = 7 + 11 * np.exp(-np.clip(cx - xs, 0, None) / 35)
        ey = np.clip(1 - ad / half[None, :], 0, 1) ** 0.7
        m = b * ex[None, :] * ey
    else:
        b, ad = billows(t, 5)
        age = np.clip(F - 14 - xs, 0, None)                              # units behind the cloud
        half = 8 + 0.12 * age                                            # wider with age
        ey = np.clip(1 - ad / half[None, :], 0, 1) ** 0.7
        thin = (0.45 + 0.55 * np.exp(-age / 60)) * np.clip((xs - X0) / 20, 0, 1) * np.clip((F + 2 - xs) / 12, 0, 1)
        m = b * thin[None, :] * ey
    return np.clip(m * 1.3, 0, 1) * 0.8 * fade * born
KINDS = [('none', 'As built'), ('roll', '1  Roll'), ('cloud', '2  Cloud'), ('plume', '3  Plume')]
CASTS = [('Aimed Shot', 1.5, (1.00, 0.69, 0.00)), ('Flash of Light', 1.5, (1.00, 0.90, 0.50)),
         ('Frostbolt', 3.0, (0.50, 1.00, 1.00))]
def compose(t):
    global DUR
    cols = []
    for name, dur, col in CASTS:
        L, a, p = layers(np.array(col), t, dur)
        keep = DUR; DUR = dur
        try: ms = [np.zeros_like(a) if k_ == 'none' else darkmist(k_, t) for k_, _ in KINDS]
        finally: DUR = keep
        cols.append(np.vstack([tile(comp(L, a, m), lab, name) for m, (_, lab) in zip(ms, KINDS)]))
    gap = np.zeros((cols[0].shape[0], 6, 3), np.uint8)
    return np.hstack([cols[0], gap, cols[1], gap, cols[2]])
DUR = 3.0
if os.environ.get('STILL'):
    _I.fromarray(np.vstack([compose(t) for t in (0.6, 1.35)])).save(OUT + 'castbar_smoke_darkmist.png'); sys.exit()
render(OUT + 'castbar_smoke_darkmist.mp4', [i / 30 for i in range(int(30 * (3.0 + GAP) * 2))])
print('ok')
