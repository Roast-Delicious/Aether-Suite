# (12:55: B picked; "the strands should blow/burn to the left as well"; "show me what B
# would look like for skills in different colors ... the same animation left to right":
# rows of B in spell colors, channels burning back and casts burning left to right.)
# How a CHANNEL should look in the smoke cast bar (user Dec 17 12:49: "can
# you show mockups of the 3 options?"). A channel's bar starts full and runs
# back toward the portrait (Wool Bandage, 7 s, in the user's 12:46 clip).
#   A  as built (Frames 1.21.1 + the fixes on claude/smoke-shimmer): the
#      cloud bursts at the far end and drifts back over its own trail
#   B  the smoke burns away: the bar fills with smoke at once, then the cloud
#      eats its way back toward the portrait, leaving clear air (its leavings
#      thin out and rise off behind it)
#   C  the cloud stays by the portrait: its strands reach out to the bar's
#      end and are drawn back in as the time runs down
# Same renderer and art as the approved look (mock/castbar_smoke_speeds.py),
# on the user's Stormwind screenshot.
import os, sys, math, subprocess
exec(open('/home/claude/aether-suite/mock/castbar_smoke_speeds.py').read().split("def strip(kind, col, t):")[0])
DUR, GAP = 7.0, 1.2
COL = np.array((0.30, 1.00, 0.30))          # First Aid: the game's own color for it is physical gold; green here reads
COL = np.array((1.00, 0.69, 0.00))          # (gold, as in the user's clip)
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)

def head(k): return X0 + W0 * (1 - min(1, max(0, k) / DUR))
W_, H_ = 62 * 1.3, 46 * 1.3

def cloud(img, cx, k, t, col, S, thin, fade, bright=1.0):
    """the churning cloud at cx: its middle band, its top and bottom drifting off (thin 0..1)"""
    i = int((t / 1.1) * 16) % 16
    w, h = W_, H_
    y0 = MID - h / 2 + 1.2 * math.sin(t * 3)
    dens = place(CHURN[i], cx - w / 2, y0, w, h)
    dens = np.maximum(dens, place(CHURN[(i + 8) % 16], cx - w * 0.66, MID - h * 0.45 + 1.5 * math.sin(t * 2.3 + 1), w * 0.85, h * 0.9) * 0.7)
    hh = h * 0.5 * (1 - 0.62 * thin); band = ragged(hh, 3 + 8 * thin, xs, t, 600)
    outer = dens * (1 - band); sh = int(round(8 * thin * U))
    lo = np.clip((ys - MID + 3) / 6, 0, 1); lo = lo * lo * (3 - 2 * lo)
    moved = (np.roll(outer * (1 - lo), -sh, 0) + np.roll(outer * lo, sh, 0)) * (1 - thin) ** 1.4
    mv = np.clip(moved * 1.2, 0, 1) ** 0.8 * fade
    img = over(img, mv, col * 0.7, 0.7); img = img + tint(col, 0.3) * (mv * 0.25)[..., None]
    d = np.clip(dens * band * 1.25, 0, 1) ** 0.75 * fade
    img = over(img, d, SHADOW, 0.25); img = over(img, d, col * 0.8, 0.8)
    img = img + tint(col, 0.4) * (d * 0.4 * bright)[..., None]
    return img

def puff(img, cx, q, k, col, S):
    """the opening puff growing to full size at cx"""
    ix = min(11, int(q ** 0.6 * 12))
    sc = (0.35 + 0.95 * (1 - math.exp(-q * 6)) / (1 - math.exp(-6))) / 1.3
    w, h = W_ * sc, H_ * sc
    sh = 1.6 * (1 - q) * math.sin(k * 140)
    d = np.clip(place(OPEN[ix], cx - w / 2 + sh, MID - h / 2 + sh * 0.6, w, h) * 1.25, 0, 1) ** 0.75
    img = over(img, d, SHADOW, 0.25); img = over(img, d, col * 0.8, 0.8 * (1 - q * 0.3))
    return img + tint(col, 0.4) * (d * 0.4)[..., None]

def debris(img, x0, sdir, k, q, col, S):
    for n, (deg, v) in enumerate(DEBRIS):
        r = 150 * v * (1 - math.exp(-k / S * 9)) / 9
        px = x0 + sdir * (8 + r * math.cos(math.radians(deg))); py = MID - r * math.sin(math.radians(deg)) * 0.55
        ss = 7 + 9 * q
        img = over(img, place(CHURN[(n * 5) % 16], px - ss / 2, py - ss / 2, ss, ss) * (1 - q) ** 0.7 * 0.9, tint(col, 0.3), 0.9)
    return img

def strands(img, lo, hi, t, col, fade, scroll, narrow_at, near_x, near_len=70, few_only=False):
    """the trail between lo and hi: a ragged funnel narrowing to one strand at narrow_at
    ('lo' or 'hi'), many wisps near near_x, three strands the rest"""
    span = np.clip((xs - lo) if narrow_at == 'lo' else (hi - xs), 0, None)
    tx = np.clip(span / 60, 0, 1)[None, :]
    funnel = ragged(0.9 + 13 * tx ** 0.7, 1.5 + 5 * tx, xs, t, 0) * np.clip(span / 3, 0, 1)[None, :]
    inside = (np.clip((xs - lo) / 6, 0, 1) * np.clip((hi - xs) / 6, 0, 1))[None, :] * funnel
    near = np.clip(1 - np.abs(xs - near_x) / near_len, 0, 1)[None, :] ** 1.3
    if not few_only:
        for j, S_ in enumerate(ST['B']):
            sp = scroll * (0.1 + 0.05 * j); h = 24 + 6 * j; bob = 1.2 * math.sin(t * (1.6 + 0.4 * j) + j)
            fl = place(S_, X0 - 6, MID - h / 2 + bob, W0 + 6, h, -t * sp + j * 0.5, -t * sp + j * 0.5 + (W0 + 6) / 160, True) ** 1.6 * inside * near
            img = over(img, fl, col * 0.8, 0.5 * fade); img = img + tint(col, 0.4) * (fl * 0.5 * fade)[..., None]
    for S_ in ST['FEW']:
        fl = place(S_, X0 - 6, MID - 12 + math.sin(t * 1.3), W0 + 6, 24, -t * 0.12 * scroll, -t * 0.12 * scroll + (W0 + 6) / 160, True) ** 1.4 * inside * (1 - 0.6 * near)
        img = over(img, fl, col * 0.8, 0.5 * fade); img = img + tint(col, 0.4) * (fl * 0.55 * fade)[..., None]
    end = lo if narrow_at == 'lo' else hi
    yc = MID + 1.3 * np.sin(xs * 0.12 - t * 2.5 * scroll)
    line = np.exp(-((ys - yc[None, :]) / 0.9) ** 2)
    along = np.clip(span / 14, 0, 1) ** 1.5 * np.clip(1 - span / 60, 0, 1) * (np.clip((xs - lo) / 2, 0, 1) * np.clip((hi - xs) / 2, 0, 1))
    return img + tint(col, 0.35) * (line * along[None, :] * 0.45 * fade)[..., None]

def stretched(img, cx, lo, hi, t, col, fade, side, strength=1.0, L=34, tall=13.0, taper=False, scroll=1, taper_at='lo'):
    """the cloud pulled out into streaks on one side of it ('left' or 'right'), fading off"""
    streak = place(ST['STREAK'][0], X0 - 4, MID - 24, W0 + 8, 48, -t * 0.3 * scroll, -t * 0.3 * scroll + (W0 + 8) / 150, True)
    vprof = ragged(tall, 6, xs, t, 900)
    dist = np.maximum(0, (cx - xs) if side == 'left' else (xs - cx)) - 8
    back = np.exp(-np.maximum(0, dist) / L)[None, :] * (np.clip((xs - lo) / 4, 0, 1) * np.clip((hi - xs) / 4, 0, 1))[None, :]
    if taper:                                            # narrowing to one strand at the portrait, like the trail
        span = np.clip((xs - X0) if taper_at == 'lo' else (X0 + W0 - xs), 0, None); tx = np.clip(span / 60, 0, 1)[None, :]
        back = back * ragged(0.9 + 15 * tx ** 0.7, 1.5 + 5 * tx, xs, t, 0) * np.clip(span / 3, 0, 1)[None, :]
    d = np.clip((0.05 + 0.85 * streak ** 1.5) * vprof * back * 0.8 * strength, 0, 1) * fade
    img = over(img, d, col * 0.8, 0.8); return img + tint(col, 0.4) * (d * 0.4)[..., None]

def burn(img, col, t, k, S, BURST, fade, cast):
    """B: the bar fills with smoke at once; a burning edge eats through it. A channel
    (cast False) burns back toward the portrait, and its strands and wisps blow that way
    too (user 12:55, "the strands should blow/burn to the left as well"); a cast (cast
    True) burns out from the portrait, left to right, its smoke blowing right."""
    E = X0 + W0 * (min(1, k / DUR) if cast else 1 - min(1, k / DUR))     # the burning edge
    sc = 1 if cast else -1                                              # which way the smoke blows
    fill = X0 + W0 * ease(k / BURST)                                    # the quick fill at the start
    if cast:
        lo, hi = max(E, X0), fill                                       # what's left: from the edge out
        narrow, nearx = 'hi', lo + 30
    else:
        lo, hi = X0, min(E, fill)
        narrow, nearx = 'lo', hi - 30
    if hi > lo + 2:
        img = strands(img, lo, hi, t, col, fade, sc, narrow, nearx, near_len=120)
        img = stretched(img, E, lo, hi, t, col, fade, 'right' if cast else 'left', 1.25, L=2000, tall=15.0,
                        taper=True, scroll=sc, taper_at=narrow)
    if k > BURST:
        for lay in range(3):                         # thinning, rising wisps where it has burned away
            dist = (E - xs) if cast else (xs - E)
            gone = np.clip(1 - dist / 60, 0, 1)[None, :] ** 1.5 * np.clip((dist + 4) / 8, 0, 1)[None, :]
            u = t * (0.2 + 0.1 * lay) * sc
            rise = place(ST['B'][lay % 2], X0, MID - 14 - 6 * lay - 2 * math.sin(t + lay), W0, 30, -u, -u + W0 / 160, True)
            d = np.clip(rise ** 1.4 * gone * (0.85 - 0.25 * lay), 0, 1) * fade
            img = over(img, d, col * 0.75, 0.75); img = img + tint(col, 0.4) * (d * 0.3)[..., None]
        img = cloud(img, E + (-2 if cast else 2), k, t, col, S, 0.45, fade * ease((k - BURST) / (0.3 * S) + 0.3), bright=1.1)
        edge = place(art('cast_head'), E - 9, MID - 14, 18, 28)        # a soft glow where it burns (no hot white spot: 11:54)
        img = img + tint(col, 0.3) * (edge * 0.22 * fade)[..., None]
    else:
        img = debris(img, fill, -1, k, min(1, k / BURST), col, S)
    return img

def strip_ch(kind, col, t):
    k = t % (DUR + GAP)
    img = BG.copy()
    out = max(0, k - DUR)
    if out > 0.8: return img
    fade = 1 - min(1, out / 0.8)
    S = DUR / 3.0; BURST = 0.3 * S
    F = head(k)
    q = min(1, k / BURST)
    if kind == 'A':
        off = 6 - 16 * ease(k / (0.6 * S))
        cx = F + off
        img = strands(img, X0, F - 4, t, col, fade, 1, 'lo', F - 10)
        img = stretched(img, cx, X0, F, t, col, fade * min(1, k / BURST), 'left')
        if k < BURST: img = puff(img, cx, q, k, col, S); img = debris(img, X0 + W0, -1, k, q, col, S)
        else: img = cloud(img, cx, k, t, col, S, ease((k - BURST) / (0.45 * S)), fade)
    elif kind in ('B', 'BL'):
        img = burn(img, col, t, k, S, BURST, fade, kind == 'BL')
    else:
        # the cloud stays by the portrait; its strands reach out to the bar's end and are drawn in
        cx = X0 + 18
        if k < BURST:
            img = puff(img, X0 + 6 + 12 * q ** 0.5, q, k, col, S); img = debris(img, X0, 1, k, q, col, S)
            reach = X0 + 18 + (W0 - 18) * ease(k / BURST)
            img = strands(img, cx, reach, t, col, fade, -1, 'hi', cx + 20, near_len=90)
        else:
            img = strands(img, cx + 10, F, t, col, fade, -1, 'hi', cx + 20, near_len=90)
            img = stretched(img, cx, cx, F, t, col, fade, 'right', 0.8)
            # the cloud swells a little as its strands come home
            img = cloud(img, cx, k, t, col, S, 0.25, fade)
    return np.clip(img, 0, 1)

_sp = open('/home/claude/aether-suite/mock/castbar_smoke_speeds.py').read()
exec(_sp[_sp.index("Y0C, Y1C, X0C = 20, 150, 150"):_sp.index("SPEEDS = [")])
OUT = '/home/claude/mk/'
exec(_sp[_sp.index("def render(path, times, zoom=False):"):_sp.index("render(OUT + 'castbar_smoke_speeds.mp4'")])
ROWS = [('B', 'Channel: burns back', 'Drain Life', 5.0, (0.30, 1.00, 0.30)),
        ('B', 'Channel: burns back', 'Arcane Missiles', 5.0, (1.00, 0.50, 1.00)),
        ('B', 'Channel: burns back', 'Mind Flay', 5.0, (0.50, 0.50, 1.00)),
        ('BL', 'Cast: burns left to right', 'Frostbolt', 3.0, (0.50, 1.00, 1.00)),
        ('BL', 'Cast: burns left to right', 'Fireball', 3.0, (1.00, 0.50, 0.00)),
        ('BL', 'Cast: burns left to right', 'Smite', 3.0, (1.00, 0.90, 0.50))]
def compose(t):
    global DUR
    rows = []
    for kk, lab, name, dur, col in ROWS:
        keep = DUR; DUR = dur
        try: img = strip_ch(kk, np.array(col), t)
        finally: DUR = keep
        rows.append(tile(img, lab, name))
    return np.vstack(rows)
if os.environ.get('STILL'):
    _I.fromarray(np.vstack([compose(t) for t in (0.3, 1.5, 2.6)])).save(OUT + 'castbar_smoke_burn.png'); sys.exit()
render(OUT + 'castbar_smoke_burn.mp4', [i / 30 for i in range(int(30 * 12.4))])
print('ok')
