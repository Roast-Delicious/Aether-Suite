# The cast opening redone and a dark mist that stays put (user Dec 17
# 14:30, clip 14-19-03, Expert Fishing / Expert Cook 17 s casts: "the mist
# should not move with the cloud. it should stay in place, billowing behind
# the cast bar ... not happy with the animation. A. it starts with a
# rectangle B. This is the flow, strands zip in from the right resulting
# in the puff, which then starts moving to the right").
# In 1.22.0 the puff came first, then the rush (scaled to the cast: ~1 s on
# a 17 s cast) filled the whole bar from its front to the far end: a band.
# Now: a few thin strands zip in from the right (same short time on every
# cast), converging on the puff's spot; the puff is born as they arrive;
# then the cloud is blown right as before.
# Dark mist, its own layer, stationary behind the bar, billowing out from
# the middle line in place:
#   M1 Bed      the whole bar, from the start
#   M2 Wake     the same mist, but it only appears where the bar has filled
#               (it doesn't travel: once there it stays)
#   M3 Churn    the whole bar, thicker puffs turning over in place instead
#               of rolling outward
import os, sys
os.environ.setdefault('SHOT', '/home/claude/clip5/bright_3.5.jpg')
_dm = open('/home/claude/aether-suite/mock/castbar_smoke_darkmist.py').read()
exec(_dm.split("def darkmist(kind, t):")[0])
# --- the new opening ---------------------------------------------------
a0 = src.index("    # the opening: strands zoom in"); a1 = src.index("    # the head\n")
src = src[:a0] + src[a1:]
src = src.replace("""    # the head
""", """    # the opening: thin strands zip in from the far end, converging on the
    # puff's spot; the puff is born as they arrive (same speed on every cast)
    ZIP = zipT()
    if k < ZIP + 0.12:
        Xp, X1 = X0 + 8, X0 + W0 + 6
        for j, (off, lag, wd) in enumerate(ZS):
            hx = X1 - (X1 - Xp) * zease(k / ZIP)                     # its tip
            tx = X1 + 30 - (X1 + 30 - Xp) * zease((k - lag) / ZIP)   # its tail, a little behind
            if tx <= hx + 0.5: continue
            sp = np.clip((xs - Xp) / (W0 * 0.7), 0, 1) ** 0.55             # fanned out at the far end, meeting at the puff
            yc = MID + off * sp + 1.6 * np.sin(xs * 0.11 + j * 2.1 + k * 25) * sp
            wv = 0.35 + 0.65 * ZN[j][(np.round((xs - hx) * 2).astype(int) + 7) % ZN.shape[1]]   # wispy: breaks and swells along it
            line = np.exp(-((ys - yc[None, :]) / (wd * (0.7 + 0.8 * wv))[None, :]) ** 2) * wv[None, :]
            al = np.clip((xs - hx) / 2, 0, 1) * np.clip((tx - xs) / max(1, (tx - hx)), 0, 1) ** 1.6
            al = al * np.clip((X1 + 2 - xs) / 8, 0, 1)
            fl = line * al[None, :]
            img = over(img, fl, np.asarray(col) * 0.85, 0.5)
            img = img + tint(col, 0.55) * (fl * 0.9)[..., None]
    k = k - ZIP                                                      # the puff's own clock
    if k < 0: return np.clip(img, 0, 1)
    # the head
""", 1)
src = src.replace("    near = np.clip(1 - (F - 10 - xs) / 70, 0, 1)[None, :] ** 1.3",
                  "    reach = reach * min(1, max(0, (k - zipT()) / 0.15))\n    near = np.clip(1 - (F - 10 - xs) / 70, 0, 1)[None, :] ** 1.3", 1)
src = src.replace("        along = np.clip((xs - X0) / 14, 0, 1) ** 1.5",
                  "        along = min(1, max(0, (k - zipT()) / 0.3)) * np.clip((xs - X0) / 14, 0, 1) ** 1.5", 1)
assert "zease(k / ZIP)" in src and "zipT()) / 0.15" in src and "zipT()) / 0.3" in src
ZN = noise(4, 1024, 777, 0.02, 0.012); ZN = (ZN - ZN.min()) / (ZN.max() - ZN.min())
ZN = np.stack([noise(1, 1024, 770 + j, 0.5, 0.012)[0] for j in range(4)])
def zipT(): return min(0.26, max(0.16, 0.1 * DUR))
def zease(x): x = min(1, max(0, x)); return x ** 1.6                      # speeding up into the puff
ZS = [(-11, 0.07, 0.8), (-4, 0.05, 1.0), (3.5, 0.06, 0.9), (10, 0.08, 0.75)]   # spread at the far end, lag, width
exec(src)
# --- the mist ----------------------------------------------------------
def churn(t):
    d = np.broadcast_to(ys - MID, (len(ys), len(xs))); ad = np.abs(d); side = np.where(d < 0, 0.0, 97.0)
    X = np.broadcast_to(xs[None, :], ad.shape)
    n = 0.5 * samp(F1, X + side + 4 * math.sin(0.5 * t), ad + 4 * math.cos(0.4 * t)) \
      + 0.5 * samp(F2, X + side - 4 * math.cos(0.35 * t), ad - 4 * math.sin(0.55 * t))
    b = np.clip((n - 0.3) / 0.18, 0, 1); b = b * b * (3 - 2 * b)
    core = np.exp(-(ad / 6.0) ** 2)
    return np.clip(gb(b, 1.6) * (0.7 + 0.3 * core) + 0.35 * core, 0, 1), ad
HN = noise(1, 1024, 880, 0.5, 0.01)[0]; HN = (HN - HN.min()) / (HN.max() - HN.min())
def mist(kind, t):
    k = t % (DUR + GAP); F = front(k)
    fade = 1 - min(1, max(0, k - DUR) / 0.8)
    born = min(1, k / 0.3)
    b, ad = churn(t) if kind == 'churn' else billows(t, 7)
    ex = np.clip((xs - X0 + 4) / 30, 0, 1) ** 1.3 * np.clip((X0 + W0 + 6 - xs) / 30, 0, 1) ** 1.3   # long soft ends
    if kind == 'wake': ex = ex * np.clip((F + 6 - xs) / 14, 0, 1)
    hn = HN[(np.round(xs * 2 + 3 * t).astype(int)) % HN.shape[0]]          # ragged, slowly changing top and bottom
    half = (8 + 9 * hn)[None, :]
    ey = np.clip(1 - ad / half, 0, 1) ** 0.6
    return np.clip(b * ex[None, :] * ey * 1.2, 0, 1) * 0.6 * fade * born
KINDS = [('bed', 'M1  Bed'), ('wake', 'M2  Wake'), ('churn', 'M3  Churn')]
CASTS = [('Aimed Shot', 1.5, (1.00, 0.69, 0.00)), ('Frostbolt', 3.0, (0.50, 1.00, 1.00)),
         ('Expert Cooking', 17.0, (1.00, 0.69, 0.00))]
LOOP = 18.0
def compose(t):
    global DUR
    cols = []
    for name, dur, col in CASTS:
        tt = t % (dur + GAP) if dur < 10 else t                            # short casts repeat
        L, a, p = layers(np.array(col), tt, dur)
        keep = DUR; DUR = dur
        try: ms = [mist(k_, tt) for k_, _ in KINDS]
        finally: DUR = keep
        cols.append(np.vstack([tile(comp(L, a, m), lab, name) for m, (_, lab) in zip(ms, KINDS)]))
    gap = np.zeros((cols[0].shape[0], 6, 3), np.uint8)
    return np.hstack([cols[0], gap, cols[1], gap, cols[2]])
def compose_open(t):
    """the opening alone, no mist, close up"""
    global DUR
    rows = []
    for name, dur, col in [('Aimed Shot', 1.5, (1.00, 0.69, 0.00)), ('Expert Cooking', 17.0, (1.00, 0.69, 0.00)),
                           ('Frostbolt', 3.0, (0.50, 1.00, 1.00))]:
        L, a, p = layers(np.array(col), t, dur)
        rows.append(tile(comp(L, a, np.zeros_like(a)), 'New opening', name))
    return np.vstack(rows)
DUR = 3.0
if __name__ == '__main__' and os.environ.get('STILL'):
    ts = [float(v) for v in os.environ['STILL'].split(',')]
    _I.fromarray(np.vstack([compose(t) for t in ts])).save(OUT + 'castbar_smoke_zipmist.png')
    _I.fromarray(np.hstack([compose_open(t) for t in (0.06, 0.12, 0.18, 0.24, 0.35)])).save(OUT + 'castbar_smoke_zipopen.png'); sys.exit()
if os.environ.get('PART') == 'open':
    compose = compose_open
    render(OUT + 'castbar_smoke_zipopen.mp4', [i / 30 * 0.25 for i in range(int(30 * 1.0 / 0.25))] + [1.0 + i / 30 for i in range(30)], zoom=True)
else:
    render(OUT + 'castbar_smoke_zipmist.mp4', [i / 30 for i in range(int(30 * LOOP))])
print('ok')
