"""Mana bar from a Pixabay clip (user Dec 21 18:15, "can we use this for
mana?"; Pixabay license: free use, modified into new works; no standalone
redistribution). A teal rolling energy surface, 10 s, 640x360, 24 fps.
Cut into the mana bar's shape, looped seamlessly (the last second
cross-fades into the first), moving with the bar's fill.
  A its own teal, the clip's aspect kept (a thin slice)
  B recolored to our mana blue, same slice
  C blue, three times as much of the clip squeezed in (bigger swells)"""
import numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/aether-suite/mock')
import frames_crisp as FC, frames_liquid as FL
BOX = FC.BOX; FPS = 30; K = 3
# motion-interpolated to 30 fps (user 20:09: "a bit jerky at times"): the
# 24 fps clip doubled every 4th frame against the 30 fps bar
CLIP = '/home/claude/aether-suite/mock/ref/mana_energy_hd_band30.mp4'
# HD (user 21:07 sent the 1920x1080 download): only the middle band the bars
# use is kept (rows 452-627 of 1080), motion-interpolated to 30 fps
CW, CH = 1920, 176
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', CLIP, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
SRC = np.frombuffer(raw, np.uint8).reshape(-1, CH, CW, 3)
N = len(SRC); FADE = 30
LOOP = [np.clip(SRC[i].astype(np.float32) * (i / FADE) + SRC[N - FADE + i].astype(np.float32) * (1 - i / FADE), 0, 255).astype(np.uint8) if i < FADE else SRC[i]
        for i in range(N - FADE)]
NL = len(LOOP)
BLUE = ((4, 14, 48), (35, 113, 205), (170, 210, 255))
def _pnoise(hh, ww, cu, cv, seed):
    g = np.random.default_rng(seed); n = g.standard_normal((hh, ww))
    f = np.sqrt((np.fft.fftfreq(ww)[None, :] * ww / cu) ** 2 + (np.fft.fftfreq(hh)[:, None] * hh / cv) ** 2)
    o = np.real(np.fft.ifft2(np.fft.fft2(n) * np.exp(-f ** 2))); return ((o - o.mean()) / o.std()).astype(np.float32)
SMOKE = _pnoise(128, 512, 40, 10, 11)      # soft, curling smoke (periodic both ways)
SMOKE2 = _pnoise(128, 512, 90, 22, 12)     # finer curls
def _wrap(n, u, v):
    hh, ww = n.shape; x = u % ww; y = v % hh
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); fx = x - x0; fy = y - y0
    x1 = (x0 + 1) % ww; y1 = (y0 + 1) % hh; x0 %= ww; y0 %= hh
    return (n[y0, x0] * (1 - fx) + n[y0, x1] * fx) * (1 - fy) + (n[y1, x0] * (1 - fx) + n[y1, x1] * fx) * fy

def recolor(img):
    L = np.clip(img.max(-1) / 255.0 * 1.15, 0, 1)
    lo, mid, hi = (np.array(c, np.float32) for c in BLUE)
    return np.where((L < 0.55)[..., None], lo + (mid - lo) * (L / 0.55)[..., None], mid + (hi - mid) * ((L - 0.55) / 0.45)[..., None])

# the mana bars (FC.BARS index 1 = yours, 3 = the target's), script: 78% -> 60% -> 78%
EV = [(0, 0.78), (2.0, 0.60), (5.5, 0.78)]
def fill_at(t, p=[None], v=[0.0]):
    return FL.target(EV, t)

def bar(style, w, h, fill, fi, rev, fray=None):
    frame = LOOP[fi % NL]
    if style == 'C': band = CH                                # the whole band, squeezed
    else: band = min(CH, int(round(CW * h / w)))              # the clip's own aspect
    y0 = (CH - band) // 2
    crop = frame[y0:y0 + band]
    img = np.array(Image.fromarray(crop.astype(np.uint8)).resize((w * K, h * K), Image.LANCZOS)).astype(np.float32)
    if style != 'A': img = recolor(img)
    yy, xx = np.mgrid[0:h * K, 0:w * K].astype(np.float32)
    x = (xx + .5) / K; y = (yy + .5) / K
    if rev: x = w - x
    t = fi / FPS
    if fray is None:
        inside = np.clip((fill * w - x) * K * 0.6, 0, 1)[..., None]
    else:
        # a frayed end (user 18:19): the energy comes apart in strands past the fill
        r = np.random.default_rng(7)
        ph = r.uniform(0, 2 * np.pi, 8); fq = r.uniform(0.6, 2.2, 8)
        rowsK = np.arange(h * K) / K
        def strand(scale, speed):
            n = sum(np.sin(rowsK * fq[k] * scale + ph[k] + t * speed * (1 + k * 0.3)) for k in range(8)) / 8
            return np.clip(0.5 + n * 1.4, 0, 1)
        # one strand per pixel row: its length changes smoothly over time, its end is crisp
        rows = np.floor(np.arange(h * K) / K).astype(int)
        def lengths(seed, lmax, short, period):
            g = np.random.default_rng(seed)
            k0 = int(t / period); fr = t / period - k0
            def at(k):
                gg = np.random.default_rng(seed * 1000 + k)
                v = gg.uniform(0, 1, h)
                return np.where(gg.uniform(0, 1, h) < short, v * 0.25, v) * lmax
            return (at(k0) * (1 - fr) + at(k0 + 1) * fr)[rows]
        if fray in ('smoke', 'dark', 'darksmoke'):
            front = fill * w
            d = x - front
            if fray == 'dark':                     # strands that sink into darkness
                # stretched (user 19:13: "the transition is too abrupt"): the fade starts
                # 14 px before the value and the strands run up to 18 px past it
                L = 14.0 + lengths(4, 18.0, 0.25, 0.6)
                dd = d + 14.0
                a = np.clip((L[:, None] - dd) / 4.0, 0, 1)
                q = np.clip(1 - dd / L[:, None], 0, 1)
                fade = q * q * (3 - 2 * q)                      # a smooth, long ease out
            else:                                  # smoke curling off the end, drifting right and up
                SL = 16.0 if fray == 'smoke' else 20.0
                u = (x - t * 9.0) * 6.0; vv = (y + t * 5.0) * 6.0
                n = _wrap(SMOKE, u, vv) * 0.75 + _wrap(SMOKE2, u * 1.7 + 200, vv * 1.7) * 0.4
                reach = np.clip(1 - d / SL, 0, 1)
                dens = np.clip((n * 0.9 + 2.0 * reach - 0.55) / 0.7, 0, 1) * reach ** 0.6
                a = np.where(d < -2, 1.0, np.where(d < 0, np.maximum(dens, np.clip(-d / 2, 0, 1)), dens))
                fade = np.where(d < 0, 1.0, (reach ** (2.2 if fray == 'darksmoke' else 0.8)))
            fray_fade = fade[..., None]
        elif fray == 'fibers':                       # long thin strands, every row its own length
            L = lengths(3, 12.0, 0.35, 0.35); soft = 0.8
        elif fray == 'wisps':                      # longer, softer, slower
            L = lengths(5, 18.0, 0.30, 0.7); soft = 3.0
        else:                                      # torn: short, ragged, no strands
            L = lengths(9, 4.0, 0.0, 1.2); soft = 0.4
        if fray not in ('smoke', 'dark', 'darksmoke'):
            front = fill * w - 0.3 * L.max()
            d = x - front
            a = np.clip((L[:, None] - d) / soft, 0, 1)
            fray_fade = None
        inside = (a * (fill > 0))[..., None]
        loose = np.clip(d / 2.0, 0, 1)[..., None]           # how far into the frayed part: glows there
    shade = (1.18 - 0.40 * y / h)[..., None]                     # lit from above, like the bevel
    edge = (np.exp(-((y - 0.6) / 0.5) ** 2) * 60)[..., None]
    empty = np.array([8, 8, 14], np.float32)
    out = empty * (1 - inside) + np.clip(img * shade + edge, 0, 255) * inside
    if fray is None:
        tip = np.clip(1 - np.abs(x - fill * w) / 0.7, 0, 1)[..., None] * (fill > 0)   # a bright leading edge
        out = out + tip * 90
    elif fray_fade is not None:                    # into darkness: the colour sinks as it goes
        smoke_col = np.array([95, 145, 225], np.float32)
        body = np.clip(img * shade + edge, 0, 255)
        loosev = np.clip(d / 3.0, 0, 1)[..., None]
        mixc = body * (1 - loosev) + smoke_col * loosev if fray != 'dark' else body
        out = empty * (1 - inside) + mixc * fray_fade * inside + empty * (1 - fray_fade) * inside
    else:                                          # the loose energy glows as it comes apart
        glow = np.array([120, 185, 255], np.float32)
        gk = {'fibers': 0.75, 'wisps': 0.6, 'torn': 0.35}[fray]
        out = out * (1 - loose * inside * gk) + glow * loose * inside * gk
    return np.array(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS))

if __name__ == '__main__':
    full = FC.load()
    base = np.array(FC.coins(FC.draw_text(Image.fromarray(FC.bevel_bars(FC.clear_text(full))).crop(BOX))))
    h, w = base.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    meds = [np.hypot(xx + BOX[0] + .5 - bx, yy + BOX[1] + .5 - by) < br for bx, by, br in ((892.5, 1083.5, 13.5), (931.5, 1196.5, 10.5))]
    src = full[BOX[1]:BOX[3], BOX[0]:BOX[2]]
    VAR = [('Smoky wisps (curling off, drifting)', 'B', 'smoke'), ('Strands sinking into darkness', 'B', 'dark'), ('Smoke that fades into darkness', 'B', 'darksmoke')]
    F = ImageFont.truetype(FC.FIRA % 'SemiBold', 18)
    ZC = (40, 40, 340, 130); Z = 3; zw, zh = (ZC[2] - ZC[0]) * Z, (ZC[3] - ZC[1]) * Z
    ZW, ZH = zw + 20, 3 * (zh + 34) + 10
    RW, RH = w + 20, 3 * (h + 30) + 10
    enc = lambda path, W, H: subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15',
        '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    E1 = enc('/home/claude/mana/mana_smoke_zoom.mp4', ZW, ZH); E2 = enc('/home/claude/mana/mana_smoke_actual.mp4', RW, RH)
    l1 = Image.new('RGB', (ZW, ZH), (20, 20, 24)); d1 = ImageDraw.Draw(l1)
    l2 = Image.new('RGB', (RW, RH), (20, 20, 24)); d2 = ImageDraw.Draw(l2)
    for j, (lab, _s, _f) in enumerate(VAR):
        d1.text((10, 8 + j * (zh + 34)), lab + '  (3x)', fill=(240, 220, 150), font=F)
        d2.text((10, 6 + j * (h + 30)), lab + '  (actual size)', fill=(240, 220, 150), font=F)
    l1, l2 = np.array(l1), np.array(l2)
    sims = FL.simulate(EV, 70, 10)          # the fill moves smoothly to each new value
    for i in range(int(8.0 * FPS)):
        t = i / FPS; c1, c2 = l1.copy(), l2.copy()
        si = min(int(t * FL.FPS), len(sims) - 1); fill = sims[si][0]
        for j, (lab, style, fray) in enumerate(VAR):
            img = base.copy(); items = []
            for idx, f_ in ((1, fill), (3, 0.0)):
                y0, y1, x0, x1, lt, rt, lx, rx, pct, rev, _c = FC.BARS[idx]
                img[y0 - BOX[1]:y1 + 1 - BOX[1], x0 - BOX[0]:x1 + 1 - BOX[0]] = bar(style, x1 - x0 + 1, y1 - y0 + 1, f_, i, rev, fray)
                v = FL.target(EV, t) if idx == 1 else 0.0; mx = 1370 if idx == 1 else 0
                cy = (y0 + y1 + 1) / 2 - BOX[1]
                pc, num = '%d%%' % round(v * 100), '%d' % round(v * mx)
                a, b = (num, pc) if rev else (pc, num)
                items += [(lx - BOX[0], cy, a, 'lm', 14), (rx - BOX[0], cy, b, 'rm', 14)]
            for m in meds: img[m] = src[m]
            im = Image.fromarray(img).convert('RGBA'); im.alpha_composite(FL.text_layer((w, h), items)); im = np.array(im.convert('RGB'))
            c2[30 + j * (h + 30):30 + j * (h + 30) + h, 10:10 + w] = im
            c1[34 + j * (zh + 34):34 + j * (zh + 34) + zh, 10:10 + zw] = np.array(Image.fromarray(im[ZC[1]:ZC[3], ZC[0]:ZC[2]]).resize((zw, zh), Image.LANCZOS))
        E1.stdin.write(c1.tobytes()); E2.stdin.write(c2.tobytes())
    for E in (E1, E2): E.stdin.close(); E.wait()
