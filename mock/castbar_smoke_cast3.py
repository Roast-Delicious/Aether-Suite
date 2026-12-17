# The cast as a cloud of smoke, take 3. Take 2 (mock/castbar_smoke_cast3.py)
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
      'B': [strands(5, 7, 2.4, 1.0), strands(6, 6, 2.0, 1.2)]}

def front(k): return X0 + W0 * min(1, max(0, k) / DUR)
def over(img, a, col, k=1.0): return img * (1 - (a * k)[..., None]) + np.asarray(col) * (a * k)[..., None]
def tint(col, lift): return np.asarray(col) + (1 - np.asarray(col)) * lift

def strip(kind, col, t):
    k = t % (DUR + GAP)
    img = BG.copy()
    if k > DUR + 0.8: return img
    F = front(k)
    out = max(0, k - DUR)
    fade = 1 - min(1, out / 0.8)
    deep = np.asarray(col) * 0.42 + SHADOW * 0.3          # older smoke: a darker shade of the color
    reach = np.clip((F - 14 - xs) / 16, 0, 1)[None, :] * np.clip((xs - X0) / 6, 0, 1)[None, :]
    near = np.clip(1 - (F - 14 - xs) / (55 if kind == 'A' else 400), 0, 1)[None, :]   # bright filaments: near the head (A) or all the way (B)
    age = np.clip(0.5 + 0.5 * (xs - X0) / max(8, F - X0), 0.5, 1)[None, :]
    # the deep smoke trail
    for j, S in enumerate(ST['A']):
        sp = 0.06 + 0.035 * j; h = (32 if kind == 'A' else 26) + 4 * j
        bob = 1.5 * math.sin(t * (1.1 + 0.3 * j) + j * 2)
        sm = place(S, X0 - 6, MID - h / 2 + bob, W0 + 6, h, -t * sp + j * 0.3, -t * sp + j * 0.3 + (W0 + 6) / 192, True) * reach * age
        a = (0.85 if kind == 'A' else 0.5) * fade
        img = over(img, sm, SHADOW, 0.35 * a)
        img = over(img, sm, deep + (np.asarray(col) - deep) * 0.35 * np.clip((xs - F + 70) / 70, 0, 1)[None, :, None][0], a)
    # bright filaments streaming back from the head
    for j, S in enumerate(ST['B']):
        sp = 0.1 + 0.05 * j; h = 22 + 6 * j
        bob = 1.2 * math.sin(t * (1.6 + 0.4 * j) + j)
        fl = place(S, X0 - 6, MID - h / 2 + bob, W0 + 6, h, -t * sp + j * 0.5, -t * sp + j * 0.5 + (W0 + 6) / 160, True) * reach * near
        fl = fl ** 2                                           # the strands more than their haze
        img = img + tint(col, 0.4) * (fl * (0.6 if kind == 'B' else 0.45) * fade)[..., None]
    # the head: the opening puff, then the glowing cap blown right
    W_, H_ = 62, 46
    if k < 0.45:
        q = k / 0.45; ix = min(11, int(q * 12))
        cx = X0 + 6 + 10 * q ** 0.6
        dens = place(OPEN[ix], cx - W_ / 2, MID - H_ / 2, W_, H_); rim = place(ORIM[ix], cx - W_ / 2, MID - H_ / 2, W_, H_)
        hot = 1.0
    else:
        i = int((k / 1.1) * 16) % 16
        grow = 1 + 0.5 * min(1, out / 0.8)
        w, h = W_ * grow, H_ * grow
        cx = max(X0 + 16, F - 10) + 6 * out
        y0 = MID - h / 2 + 1.2 * math.sin(t * 3)
        dens = place(CHURN[i], cx - w / 2, y0, w, h); rim = place(CRIM[i], cx - w / 2, y0, w, h)
        dens2 = place(CHURN[(i + 8) % 16], cx - w * 0.66, MID - h * 0.45 + 1.5 * math.sin(t * 2.3 + 1), w * 0.85, h * 0.9)
        dens = np.maximum(dens, dens2 * 0.7)
        hot = 0.8
    dens = np.clip(dens * 1.25, 0, 1) ** 0.75 * fade; rim = rim * fade * (1 - min(1, out / 0.4))
    img = over(img, dens, SHADOW, 0.25)
    img = over(img, dens, np.asarray(col) * 0.8, 0.85)
    lead = np.clip((xs - (cx - W_ * 0.15)) / (W_ * 0.4), 0, 1)[None, :] ** 1.5        # the front half of the cloud
    img = img + tint(col, 0.55) * (dens * lead * 0.9 * hot)[..., None]                # glows, brightest at the front
    core = place(art('cast_head'), cx - W_ * 0.05, MID - H_ * 0.28, W_ * 0.5, H_ * 0.56) * fade
    img = img + tint(col, 0.85) * (core * dens * 1.1 * hot)[..., None]                 # the near-white heart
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
def compose(t):
    rows = []
    for name, school, col in SCHOOLS:
        cells = [tile(strip(kk, np.array(col), t), lab, name) for kk, lab in (('A', 'A: glow, deep smoke'), ('B', 'B: glow, bright strands'))]
        rows.append(np.hstack([cells[0], np.zeros((cells[0].shape[0], 6, 3), np.uint8), cells[1]]))
    return np.vstack(rows)
OUT = '/home/claude/mk/'
if os.environ.get('STILL'):
    _I.fromarray(np.vstack([compose(t) for t in (0.2, 1.6)])).save(OUT + 'castbar_smoke_cast3.png'); sys.exit()
def render(path, times, zoom=False):
    f0 = compose(times[0])
    if zoom: f0 = f0
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (f0.shape[1], f0.shape[0]), '-r', '30', '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for tt in times: p.stdin.write(compose(tt).tobytes())
    p.stdin.close(); p.wait()
render(OUT + 'castbar_smoke_cast3.mp4', [i / 30 for i in range(int(30 * (DUR + GAP) * 2))])
if os.environ.get('SLOW'):
    render(OUT + 'castbar_smoke_cast3_slow.mp4', [i / 30 * 0.33 for i in range(int(30 * 1.6 / 0.33))])
print('ok')
