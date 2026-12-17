# (12:10, "try shortening the time between the cloud appearing and the
# trail": the stretch starts halfway through the burst and takes 0.25S
# (was after it, 0.5S); top/bottom fade 0.45S (was 0.8S).)
# (12:04: the cloud looked disconnected from the trail on the slow cast: the
# stretched smoke now runs from the cloud all the way back, cloud-tall where
# it leaves the cloud and fading into the strands.)
# (12:03: a line through the middle of Fireball: ragged() switched from the
# top edge to the bottom edge at MID in one row; now blended over 6 units,
# and the top/bottom split of the drifting parts is soft too.)
# (11:58: rectangles again (the band and funnel masks had straight edges:
# both now ragged, top and bottom wandering apart along x); the end of a
# cast, as Frostbolt ends, billows more: the band opens back up and five
# billows roll up and down off the cloud as it fades.)
# (11:54, "the cloud is still too bright. it looks more like a fireball than a
# cloud": the cloud is lit like the trail, slightly brighter at its front,
# no near-white heart.)
# (11:50, "let's make the initial cloud less bright": the burst's glow 0.45-0.6
# instead of 1.6-1.0, rising to the head's 0.8 after it; the flash much softer.)
# The cast as a cloud of smoke, take 6 at three cast speeds (user 11:44:
# "the speed of the cloud appearing on a slower cast should match the speed
# of the cast bar. show mockups both for fast and slow animations"). Every
# timing of the cloud (burst, flash, flung bits, top/bottom fading, the
# stretch) scales with the cast time: S = cast time / 3 s. The churning
# inside the cloud keeps its own pace (it's the air, not the cast).
#
# Take 6 (user 11:42: "the cloud should not
# shrink after the initial explosion. middle should turn into strands, top
# and bottom should dissipate as it's blown to the right"). The burst grows
# to its full size and stays there (no overshoot); then over 0.8 s the
# cloud's top and bottom drift apart and fade while its middle band carries
# on as the head and stretches into the strands.
#
# Take 5 (user 11:38: "much better, but there
# are still too many strands on the left. Also, the cloud looks separate from
# the strands. Remember, the cloud should appear then be blown to the right,
# stretching into strands as it moves"). The cloud's back half is drawn again
# stretched out behind it and torn into streaks, in the cloud's own colors,
# so the strands grow out of it; the strands thin out with distance: several
# just behind the cloud, three farther back, one at the start.
#
# Take 4: take 3's B (user 11:34: "I like B
# but the strands should be a bit wispier. the initial appearance of the
# cloud should be a bit more violent. Also, I can clearly see the cast bar
# rectangle on the left side and above/below the smoke - this should not be
# the case. the left side should end in a single strand").
# Changes: finer, more torn and curling strands; the opening bursts (a flash,
# the puff overshooting its size, bits of smoke flung out, a shake); every
# strand texture fades to nothing at its top and bottom rows; the smoke
# narrows toward the left into one thin strand (no cut edge).
#
# Take 3: take 2 (mock/castbar_smoke_cast2.py)
# plus the user's clip (11:28, "some ideas": luminous ink-like smoke): the
# front is a bright, bulbous glowing cap (near white core, the spell color at
# its rim), fine bright filaments stream back from it, and the older smoke
# behind deepens to a darker shade of the same color.
#   A  glowing head, a deep smoke trail (a few bright filaments near the head)
#   B  glowing head, bright filaments the whole way back over thin smoke
# Take 2's request (user Dec 17 11:25: "remember, we're
# trying to use spell specific colors. Also, see this site for the initial
# puff [makeagif 98Y0aS, smoke puff stock footage], though it should puff
# from left to right. it should then be blown to the right, with wispy
# strands of the same color smoke trailing behind it"; 11:18: "smoke
# replaces the flame").
# The reference: a small dense puff blooms in ~0.5 s into a soft, turbulent
# cloud with fine ragged edges, then keeps swelling and thinning.
# Game-doable: the puff and the cloud are flipbooks (frames picked with
# SetTexCoord from one sheet), white art tinted with SetVertexColor in the
# spell's color (SCHOOL_COLOR); the strands are a wrapping strand texture
# scrolled right by texture coordinates, masked up to the cloud.
import os, sys, math, subprocess
exec(open('/home/claude/aether-suite/mock/castbar_cast_billow.py').read().split("DUR, GAP = ")[0])
DUR, GAP = 3.0, 1.0
SHADOW = np.array((0.02, 0.027, 0.05))
SCHOOLS = [('Fireball', 'fire', (1.00, 0.50, 0.00)), ('Frostbolt', 'frost', (0.50, 1.00, 1.00)),
           ('Healing Touch', 'nature', (0.30, 1.00, 0.30)), ('Shadow Bolt', 'shadow', (0.50, 0.50, 1.00))]

# ---------- art: the puff flipbook (opening) and the churning cloud loop ----------
N = 96
yy, xx = (np.mgrid[0:N, 0:N] + 0.5) / N
F1 = noise(N, N, 31, 0.08, 0.08); F2 = noise(N, N, 32, 0.18, 0.18); F3 = noise(N, N, 33, 0.35, 0.35)
E1 = noise(N, N, 34, 0.05, 0.05)
def roll(a, dx, dy): return np.roll(np.roll(a, int(dy), 0), int(dx), 1)
def smoke_frame(age, th, open_):
    """age 0..1 along the opening; th: churn phase (radians); open_: True for the opening puff"""
    ox, oy = 6 * math.cos(th), 6 * math.sin(th)
    fb = 0.5 * roll(F1, ox, oy) + 0.3 * roll(F2, -oy * 1.5, ox * 1.5) + 0.2 * roll(F3, ox * 2.5, -oy * 2.5)
    edge = roll(E1, -ox, oy)
    if open_:
        cx = 0.32 + 0.16 * age ** 0.6; R = 0.12 + 0.30 * age ** 0.55
        r = np.hypot((xx - cx) / 1.1, yy - 0.5)
        soft = 0.06 + 0.16 * age
        detail = 0.55 + 0.45 * age                 # dense and smooth at first, more torn as it grows
    else:
        cx = 0.55; R = 0.36
        r = np.hypot((xx - cx) / np.where(xx < cx, 1.45, 1.0), yy - 0.5)   # its back drags out to the left
        soft = 0.2; detail = 1.0
    rr = R * (0.8 + 0.45 * (edge - 0.5) * 2 * detail + 0.25 * (fb - 0.5) * detail)
    body = np.clip((rr - r) / soft, 0, 1)
    dens = body * np.clip(0.35 + 0.9 * (fb - 0.25) * (0.5 + 0.5 * detail), 0, 1) ** 0.9
    if open_: dens = dens * (1.0 - 0.15 * age) + np.clip((0.1 - r) / 0.1, 0, 1) * (1 - age) * 0.6
    rim = body * np.clip((r - (rr - 0.13)) / 0.07, 0, 1) * np.clip((xx - cx + 0.12) / 0.22, 0, 1)   # the bright front edge
    if RIM[0]: return np.clip(rim * (0.6 + 0.4 * fb), 0, 1).astype(np.float32)
    return np.clip(dens, 0, 1).astype(np.float32)
RIM = [False]
OPEN = [smoke_frame(i / 11, i * 0.35, True) for i in range(12)]          # 12 frames, ~0.45 s
CHURN = [smoke_frame(1, i / 16 * 2 * math.pi, False) for i in range(16)]   # a seamless loop, ~1.1 s
RIM[0] = True
CRIM = [smoke_frame(1, i / 16 * 2 * math.pi, False) for i in range(16)]    # its glowing front edge
ORIM = [smoke_frame(i / 11, i * 0.35, True) for i in range(12)]
RIM[0] = False

# ---------- art: wispy strands (wraps left-right) ----------
def strands(seed, n, thick, curl):
    """soft smoke wisps: thick and thin along their length, torn by noise, blurred"""
    from PIL import ImageFilter
    Hs, Ws = 64, 512
    out = np.zeros((Hs, Ws), np.float32); rng = np.random.default_rng(seed)
    X = np.arange(Ws)[None, :]; Y = np.arange(Hs)[:, None]
    warp = noise(Hs, Ws, seed + 3, 0.05, 0.012) - 0.5               # the air moving them about
    torn = noise(Hs, Ws, seed + 4, 0.12, 0.03)
    for i in range(n):
        y0 = rng.uniform(22, 42); ph = rng.uniform(0, 6.3)
        f = 2 * math.pi * rng.integers(1, 3) / Ws
        yc = y0 + 5 * curl * np.sin(X * f + ph) + 14 * curl * warp
        w = thick * (0.4 + 1.6 * noise(1, Ws, seed * 10 + i, 1, 0.012)[0][None, :])
        line = np.exp(-((Y - yc) / w) ** 2)
        out = np.maximum(out, line * rng.uniform(0.55, 1))
    out = out * np.clip((torn - 0.2) / 0.45, 0, 1)
    haze = noise(Hs, Ws, seed + 7, 0.07, 0.02) * np.exp(-((Y - 32) / 11.0) ** 2)
    out = np.clip(out + 0.3 * haze, 0, 1)
    im = _I.fromarray((out * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6))
    return np.array(im).astype(np.float32) / 255
ST = {'A': [strands(3, 4, 4.5, 0.7), strands(4, 3, 3.8, 0.6)],
      'B': [strands(9, 10, 1.3, 1.5), strands(10, 9, 1.1, 1.7)],
      'FEW': [strands(11, 3, 1.2, 1.2)], 'STREAK': [strands(12, 8, 3.0, 0.5)]}
_rows = np.sin(np.pi * (np.arange(64) + 0.5) / 64)[:, None] ** 2     # nothing at the top and bottom rows
for _k in ST:
    for _j in range(len(ST[_k])):
        _tear = np.clip((noise(64, 512, 50 + 7 * _j + len(_k), 0.2, 0.06) - 0.3) / 0.3, 0, 1)
        ST[_k][_j] = ST[_k][_j] * _rows * (_tear if _k == 'B' else 1)

EDGE = noise(1, 4096, 77, 1, 0.004)[0]                 # 1-D noise for ragged smoke edges (no straight lines)
def edge(xu, t, seed):
    idx = ((np.asarray(xu) * 9 + t * 25 + seed) % 4096).astype(int)
    return EDGE[idx]
def ragged(half, soft, xu, t, seed):
    """a soft band around MID whose top and bottom edges wander independently along x"""
    top = half * (0.55 + 0.9 * edge(xu, t, seed))[None, :]
    bot = half * (0.55 + 0.9 * edge(xu, t, seed + 1700))[None, :]
    d = ys - MID
    sb = np.clip((d + 3) / 6, 0, 1); sb = sb * sb * (3 - 2 * sb)     # blend the two edges across the middle (no seam)
    return np.clip((top * (1 - sb) + bot * sb - np.abs(d)) / soft, 0, 1)
def front(k): return X0 + W0 * min(1, max(0, k) / DUR)
def over(img, a, col, k=1.0): return img * (1 - (a * k)[..., None]) + np.asarray(col) * (a * k)[..., None]
def tint(col, lift): return np.asarray(col) + (1 - np.asarray(col)) * lift

DEBRIS = [(-62, 1.0), (-35, 0.8), (-12, 1.1), (8, 0.9), (30, 1.0), (55, 0.8), (75, 0.7)]   # degrees from "right", speed
def strip(kind, col, t):
    k = t % (DUR + GAP)
    img = BG.copy()
    if k > DUR + 0.8: return img
    F = front(k)
    out = max(0, k - DUR)
    fade = 1 - min(1, out / 0.8)
    deep = np.asarray(col) * 0.42 + SHADOW * 0.3
    # the trail narrows to the left (no box): full height near the cloud, one strand at the start
    tx = np.clip((xs - X0) / 60, 0, 1)[None, :]
    half = 0.9 + 13 * tx ** 0.7
    funnel = ragged(half, 1.5 + 5 * tx, xs, t, 0) * np.clip((xs - X0) / 3, 0, 1)[None, :]
    reach = np.clip((F - 4 - xs) / 22, 0, 1)[None, :] * funnel     # reaches into the cloud
    age = np.clip(0.5 + 0.5 * (xs - X0) / max(8, F - X0), 0.5, 1)[None, :]
    near = np.clip(1 - (F - 10 - xs) / 70, 0, 1)[None, :] ** 1.3      # just behind the cloud
    for j, S in enumerate(ST['B']):                       # many wisps, only just behind the cloud
        sp = 0.1 + 0.05 * j; h = 24 + 6 * j
        bob = 1.2 * math.sin(t * (1.6 + 0.4 * j) + j)
        fl = place(S, X0 - 6, MID - h / 2 + bob, W0 + 6, h, -t * sp + j * 0.5, -t * sp + j * 0.5 + (W0 + 6) / 160, True) * reach * near
        fl = fl ** 1.6
        img = over(img, fl, np.asarray(col) * 0.8, 0.5 * fade)
        img = img + tint(col, 0.4) * (fl * 0.5 * fade)[..., None]
    for S in ST['FEW']:                                   # three strands the rest of the way
        bob = 1.0 * math.sin(t * 1.3)
        fl = place(S, X0 - 6, MID - 12 + bob, W0 + 6, 24, -t * 0.12, -t * 0.12 + (W0 + 6) / 160, True) * reach
        fl = fl ** 1.4 * np.clip((xs - X0) / 25, 0.3, 1)[None, :] * (1 - 0.6 * near)
        img = over(img, fl, np.asarray(col) * 0.8, 0.5 * fade)
        img = img + tint(col, 0.4) * (fl * 0.55 * fade)[..., None]
    # the single strand the trail ends in
    if F > X0 + 20:
        yc = MID + 1.3 * np.sin(xs * 0.12 - t * 2.5) * np.clip((xs - X0) / 40, 0, 1)
        line = np.exp(-((ys - yc[None, :]) / 0.9) ** 2)
        along = np.clip((xs - X0) / 14, 0, 1) ** 1.5 * np.clip(1 - (xs - X0) / 60, 0, 1) * np.clip((F - 14 - xs) / 16, 0, 1)
        img = img + tint(col, 0.35) * (line * along[None, :] * 0.45 * fade)[..., None]
    # the head
    W_, H_ = 62, 46
    S = DUR / 3.0                                       # the cloud keeps pace with the bar
    BURST = 0.3 * S
    endpuffs = []
    moved = None
    if k < BURST:                                       # it bursts out: flash, overshoot, flung smoke, shake
        q = k / BURST; ix = min(11, int(q ** 0.6 * 12))
        sc = 0.35 + 0.95 * (1 - math.exp(-q * 6)) / (1 - math.exp(-6))     # grows to full size, no shrinking back
        sh = 1.6 * (1 - q) * math.sin(k * 140)
        cx = X0 + 6 + 12 * q ** 0.5 + sh
        w, h = W_ * 1.3 * sc / 1.3, H_ * 1.3 * sc / 1.3
        dens = place(OPEN[ix], cx - w / 2, MID - h / 2 + sh * 0.6, w, h)
        hot = 0.45 + 0.15 * q                              # the new cloud is dimmer (user 11:50)
        for n, (deg, v) in enumerate(DEBRIS):
            r = 150 * v * (1 - math.exp(-k / S * 9)) / 9
            px = X0 + 8 + r * math.cos(math.radians(deg)); py = MID - r * math.sin(math.radians(deg)) * 0.55
            ss = 7 + 9 * q
            bit = place(CHURN[(n * 5) % 16], px - ss / 2, py - ss / 2, ss, ss) * (1 - q) ** 0.7 * 0.9
            img = over(img, bit, tint(col, 0.3), 0.9)
    else:
        i = int((k / 1.1) * 16) % 16
        grow = 1 + 0.5 * min(1, out / 0.8)
        w, h = W_ * 1.3 * grow, H_ * 1.3 * grow                 # the burst's full size
        cx = max(X0 + 16, F - 10) + 6 * out
        y0 = MID - h / 2 + 1.2 * math.sin(t * 3)
        dens = place(CHURN[i], cx - w / 2, y0, w, h)
        dens2 = place(CHURN[(i + 8) % 16], cx - w * 0.66, MID - h * 0.45 + 1.5 * math.sin(t * 2.3 + 1), w * 0.85, h * 0.9)
        dens = np.maximum(dens, dens2 * 0.7)
        # the cloud's back, pulled out behind it and torn into streaks (it grows out as the wind takes it)
        pull = min(1, (k - BURST * 0.5) / (0.25 * S))      # (12:10) starts mid-burst, quicker
        # (12:04) the stretched smoke runs from the cloud all the way back, as tall as the
        # cloud where it leaves it, thinning and narrowing into the strands: no gap, no step
        dd0 = min(1, (k - BURST) / (0.45 * S))
        L0 = X0 - 4; Lw = (cx + w * 0.3) - L0
        streak = place(ST['STREAK'][0], L0, MID - h * 0.42, Lw, h * 0.84, -t * 0.3, -t * 0.3 + Lw / 150, True)
        vprof = ragged(h * 0.36 * (1 - 0.45 * dd0), 5 + 4 * dd0, xs, t, 900)
        dist = np.maximum(0, cx - w * 0.15 - xs)
        back = np.clip((cx + w * 0.1 - xs) / (w * 0.3), 0, 1)[None, :] * np.exp(-dist / (28 + 18 * dd0))[None, :]
        tear = (0.05 + 0.85 * streak ** 1.5) * vprof * back * (0.4 + 0.6 * pull) * funnel * 0.8
        dens = np.maximum(dens, np.clip(tear, 0, 1))
        # top and bottom drift apart and fade; the middle band carries on
        dd = min(1, (k - BURST) / (0.45 * S))
        e = min(1, out / 0.8)                               # after the cast: it billows open again as it fades
        hh = h * 0.5 * (1 - 0.62 * dd) * (1 + 1.3 * e); soft = 3 + 8 * dd + 6 * e
        band = ragged(hh, soft, xs, t, 600)
        outer = dens * (1 - band)
        sh = int(round(8 * dd * U))
        lo = np.clip((ys - MID + 3) / 6, 0, 1); lo = lo * lo * (3 - 2 * lo)   # soft split, no seam
        moved = (np.roll(outer * (1 - lo), -sh, 0) + np.roll(outer * lo, sh, 0)) * (1 - dd) ** 1.4
        dens = dens * band
        hot = 0.8 - 0.2 * max(0, 1 - (k - BURST) / (0.3 * S))   # brightens into the head's glow
        if out > 0:                                          # billows rolling up and down off it as it goes
            for j in range(5):
                d_ = 1 if j % 2 else -1
                px = cx - w * 0.1 - j * w * 0.2 + 4 * e; py = MID + d_ * (3 + 12 * e) - 3 * e
                ss = 16 + 20 * e
                pb = place(CHURN[(i + 3 * j) % 16], px - ss / 2, py - ss / 2, ss, ss) * 0.75 * (1 - e) ** 1.2 * min(1, out / 0.15)
                endpuffs.append(pb)
    for pb in endpuffs:
        img = over(img, pb, np.asarray(col) * 0.75, 0.75)
        img = img + tint(col, 0.4) * (pb * 0.3)[..., None]
    if moved is not None:
        mv = np.clip(moved * 1.2, 0, 1) ** 0.8 * fade
        img = over(img, mv, np.asarray(col) * 0.7, 0.7)
        img = img + tint(col, 0.3) * (mv * 0.25)[..., None]
    dens = np.clip(dens * 1.25, 0, 1) ** 0.75 * fade
    img = over(img, dens, SHADOW, 0.25)
    # smoke, not a fireball (user 11:54): lit like the trail, a little brighter at its front, no white heart
    img = over(img, dens, np.asarray(col) * 0.8, 0.8)
    img = img + tint(col, 0.4) * (dens * 0.4)[..., None]
    lead = np.clip((xs - (cx - w * 0.15)) / (w * 0.4), 0, 1)[None, :] ** 1.5
    img = img + tint(col, 0.4) * (dens * lead * 0.2 * hot)[..., None]
    if k < 0.2 * S:                                      # the flash as it bursts
        fl = place(art('cast_head'), X0 - 14, MID - 18, 44, 36) * (1 - k / (0.2 * S)) ** 1.5
        img = img + tint(col, 0.7) * (fl * 0.5)[..., None]
    return np.clip(img, 0, 1)

def strip_now(col, t):
    k = t % (DUR + GAP)
    if k > DUR: return BG.copy()
    return frame(k / DUR, tuple(col), t, 'B')

Y0C, Y1C, X0C = 20, 150, 150
CAPS = ImageFont.truetype(FD + 'SemiBold.ttf', 18)
def tile(img, title, sub):
    im = _I.fromarray((img[Y0C:Y1C, X0C:] * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.text((8, 4), title, font=CAPF, fill=(255, 176, 0), stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((im.width - 8, 6), sub, font=CAPS, anchor='ra', fill=(230, 230, 230), stroke_width=2, stroke_fill=(0, 0, 0))
    return np.array(im)
SPEEDS = [('Frostbolt', '1.5 s cast', 1.5, (0.50, 1.00, 1.00)),
          ('Fireball', '3 s cast', 3.0, (1.00, 0.50, 0.00)),
          ('Hearthstone', '10 s cast', 10.0, (1.00, 0.50, 1.00))]
def compose(t):
    global DUR
    rows = []
    for name, label, dur, col in SPEEDS:
        keep = DUR; DUR = dur
        try: img = strip('B', np.array(col), t)
        finally: DUR = keep
        rows.append(tile(img, label, name))
    return np.vstack(rows)
OUT = '/home/claude/mk/'
if os.environ.get('STILL'):
    _I.fromarray(np.vstack([compose(t) for t in (0.3, 1.0, 2.5)])).save(OUT + 'castbar_smoke_speeds.png'); sys.exit()
def render(path, times, zoom=False):
    f0 = compose(times[0])
    if zoom: f0 = np.zeros((f0.shape[0] * 2, f0.shape[1] * 2, 3), np.uint8)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (f0.shape[1], f0.shape[0]), '-r', '30', '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for tt in times:
        fr = compose(tt)
        if zoom: fr = np.array(_I.fromarray(fr).resize((fr.shape[1] * 2, fr.shape[0] * 2), _I.LANCZOS))
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
render(OUT + 'castbar_smoke_speeds.mp4', [i / 30 for i in range(int(30 * (10.0 + GAP) * 2))])

print('ok')
