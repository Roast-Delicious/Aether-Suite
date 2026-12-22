"""Other classes' power (user 20:31), on Sauce's power bar, beside the
chosen blood health (B: the energy clip in blood red, hit spray off the
value end). All three drawn from scratch (no footage, no license):

  rage    molten magma: dark crust over glowing cracks, embers drifting,
          flashes as rage is gained, boils harder as it fills
  energy  liquid lightning: yellow plasma, crackling arcs, and a pulse that
          runs to the front on every 2 s regen tick
  focus   amber honey (hunter pets): thick, slow, glossy

Everything inside flows toward the full end (left), as the blood does."""
import numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/aether-suite/mock')
import frames_crisp as FC, frames_liquid as FL, frames_slosh2 as S2, frames_blood_health as BH, frames_mana as FM
BOX = FL.BOX; FPS = FL.FPS; NFR = FL.NFR; K = 3
NB = FM._pnoise(128, 512, 30, 8, 31); NF = FM._pnoise(128, 512, 90, 20, 32); NS = FM._pnoise(128, 512, 14, 5, 33)
C = lambda *v: np.array(v, np.float32)

EVENTS = {   # value over the 8 s loop
    'rage':   [(0, 0.10), (0.8, 0.30), (1.6, 0.48), (2.4, 0.30), (3.2, 0.55), (4.0, 0.74), (4.8, 0.95), (5.6, 0.62), (6.6, 0.38), (7.4, 0.16)],
    'energy': [(0, 1.00), (0.9, 0.60), (2.0, 0.80), (3.1, 0.40), (4.0, 0.60), (6.0, 0.80)],
    'focus':  [(0, 1.00), (1.4, 0.75), (3.0, 0.88), (4.4, 0.62), (5.8, 0.80), (7.2, 0.94)],
}

def last_gain(ev, t):
    g = -9.0
    for (ta, va), (tb, vb) in zip(ev, ev[1:]):
        if tb <= t and vb > va: g = tb
    return t - g

def grid(w, h, rev):
    yy, xx = np.mgrid[0:h * K, 0:w * K].astype(np.float32)
    x = (xx + .5) / K; y = (yy + .5) / K
    return (w - x if rev else x), y

def _lengths(t, h, seed, lmax, short, period):
    k0 = int(t / period); fr = t / period - k0
    def at(k):
        g = np.random.default_rng(seed * 1000 + k)
        v = g.uniform(0, 1, h)
        return np.where(g.uniform(0, 1, h) < short, v * 0.25, v) * lmax
    return at(k0) * (1 - fr) + at(k0 + 1) * fr
def finish(col, x, y, w, h, front, edge, t=0.0, soft=False, seed=4):
    """track past the front, the glass streak on top, downsample. soft: the
    mana bar's long ending (user 20:56): the fade starts 14 px before the
    value and strands run up to 18 px past it, every row its own length"""
    if soft and front > 0:
        rows = np.floor(y[:, 0]).astype(int).clip(0, h - 1)
        L = (14.0 + _lengths(t, h, seed, 18.0, 0.25, 0.6))[rows][:, None]
        dd = x - front + 14.0
        a = np.clip((L - dd) / 4.0, 0, 1); q = np.clip(1 - dd / L, 0, 1)
        inside = (a * q * q * (3 - 2 * q))[..., None]
    else:
        inside = np.clip((front - x) * K * 0.7, 0, 1)[..., None]
    out = C(8, 8, 14) * (1 - inside) + col * inside
    out = out + edge
    gl = (np.exp(-((y - 1.4) / 0.7) ** 2) * 0.55)[..., None] * np.clip(inside * 1.5, 0, 1)
    out = out * (1 - gl) + C(255, 240, 225) * gl
    return np.array(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS))

# round 2 (user 20:45: "you have better flame textures we used for other
# things"): the flames of the threat ring (the user's flame_ring.png),
# unwrapped into a strip: angle runs along the bar, radius up it, so the
# flames rise from the bottom. The ring is periodic, so the strip scrolls
# toward the full end forever. Same noise warp as the ring's fire.
import cv2, os
FLR = np.array(Image.open('/home/claude/aether-suite/mock/ref/flame_ring.png').convert('RGB')).astype(np.float32) / 255
FCX, FCY, F_IN, F_TIP = 522.0, 532.5, 225.0, 440.0
def _pn(hh, ww, cu, cv, seed):
    r = np.random.default_rng(seed); n = r.standard_normal((hh, ww))
    f = np.sqrt((np.fft.fftfreq(ww)[None, :] * ww / cu) ** 2 + (np.fft.fftfreq(hh)[:, None] * hh / cv) ** 2)
    o = np.real(np.fft.ifft2(np.fft.fft2(n) * np.exp(-f ** 2))); return ((o - o.mean()) / o.std()).astype(np.float32)
FNT, FNA = _pn(256, 512, 9, 6, 5), _pn(256, 512, 9, 6, 6)
def _ws(n, u, v):
    hh, ww = n.shape
    return FM._wrap(n, (u % 1) * ww, (v % 1) * hh)
FIREBALL = False
ARC = 1.9                                    # the ring ~twice along the bar, so the flames stand upright
def rage(w, h, fill, t, rev, ev):
    x, y = grid(w, h, rev); front = fill * w
    gain = np.exp(-last_gain(ev, t) * 4.0)
    tip = 1.0 + 0.25 * fill ** 2 + 0.25 * gain              # taller when full, flares when rage comes in
    tr = (h - y) / h / tip                                  # 0 at the bar's floor, 1 near the top
    u = (x / w * ARC + t * 0.035) % 1                       # drifts toward the full end
    ph = t / 1.6
    rho = tr * 0.5 - ph
    wt = _ws(FNT, u, rho) * 0.16; wa = _ws(FNA, u, rho * 0.7 + 0.3) * 0.05
    ts = np.clip(tr - wt * (0.4 + 0.6 * np.clip(tr, 0, 1)), -0.2, 2.0)
    sr = 295.0 + 140.0 * ts                       # the bar's floor is the ring's hottest band, its top the tips
    ang = u * 2 * np.pi + wa
    sx = np.clip(FCX + sr * np.cos(ang), 0, FLR.shape[1] - 1.001); sy = np.clip(FCY + sr * np.sin(ang), 0, FLR.shape[0] - 1.001)
    fire = cv2.remap(FLR, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR) * (1.1 + 0.45 * gain)
    fire = np.clip(fire, 0, 1) * 255
    bed = C(60, 8, 2) + (C(120, 20, 4) - C(60, 8, 2)) * np.clip(1 - y / h, 0, 1)[..., None] ** 0.7   # embers under the flames
    col = 255 - (255 - bed) * (255 - fire) / 255            # screen the fire over the bed
    if FIREBALL:                                            # user 20:47 idea: a fireball rolls from the full end to the new value
        dg = last_gain(ev, t)
        if dg < 0.6:
            prog = 1 - (1 - min(dg / 0.38, 1.0)) ** 3
            bx = -4 + (front + 2) * prog; by = h * 0.55
            R0 = h * 0.6 * (0.6 + 0.6 * min(dg / 0.12, 1.0))
            dx = (x - bx) / np.where(x < bx, 3.0, 1.0); dy = y - by       # a comet tail behind it
            rr = np.hypot(dx, dy); ang = np.arctan2(dy, dx) + t * 2.5
            sr = 300.0 + 130.0 * rr / R0
            sx = np.clip(FCX + sr * np.cos(ang), 0, FLR.shape[1] - 1.001); sy = np.clip(FCY + sr * np.sin(ang), 0, FLR.shape[0] - 1.001)
            ball = cv2.remap(FLR, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR) * 255 * 1.3
            core = np.clip(1 - rr / (R0 * 0.7), 0, 1)[..., None]
            ball = np.clip(ball + core * C(255, 240, 190), 0, 255)
            fo = np.clip(1 - (dg - 0.38) / 0.22, 0, 1)
            ball = ball * fo
            col = 255 - (255 - col) * (255 - ball) / 255
    col[..., 1] = np.minimum(col[..., 1], col[..., 0] * 0.9); col[..., 2] = np.minimum(col[..., 2], col[..., 1])   # fire stays warm
    return finish(col, x, y, w, h, front, 0.0, t, soft=True, seed=4)     # the mana bar's long ending (user 20:57)

# round 2 (user 20:45: "looks like a squiggly yellow bar, not lightning"):
# real bolts. Each strike is a jagged main channel (midpoint displacement)
# with forks, a white-hot core and a gold glow; strikes come ~12 a second
# and fade in a few frames, over darker gold plasma so they pop. Every 2 s
# regen tick lands a big full-length strike and flashes the bar.
def _bolt(r, x0, x1, ymid, amp, depth):
    pts = [(x0, ymid + r.normal(0, amp * 0.3)), (x1, ymid + r.normal(0, amp * 0.3))]
    d = amp
    for _ in range(depth):
        nxt = [pts[0]]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            nxt += [((ax + bx) / 2 + r.normal(0, abs(bx - ax) * 0.08), (ay + by) / 2 + r.normal(0, d)), (bx, by)]
        pts = nxt; d *= 0.55
    return pts
def _strike(r, W, H, front, big):
    """polylines in K-scaled pixels"""
    lines = []
    x0 = 0 if big else r.uniform(0, max(front * 0.6, 1)); x1 = front + 10 if big else min(front + 10, x0 + r.uniform(0.3, 0.8) * front)   # bolts crackle out into the ending
    main = _bolt(r, x0 * K, x1 * K, H * r.uniform(0.35, 0.65), H * 0.32, 6)
    lines.append((main, 1.0))
    for _ in range(r.integers(1, 4)):                        # forks off the main channel
        k = r.integers(4, len(main) - 4); bx, by = main[k]
        ex = bx + r.uniform(8, 30) * K * (1 if r.uniform() < 0.6 else -1); ey = np.clip(by + r.normal(0, H * 0.5), 1, H - 1)
        fk = _bolt(r, bx, ex, by, H * 0.2, 4); fk[0] = (bx, by); fk[-1] = (ex, ey)
        lines.append((fk, 0.55))
    return lines
def energy(w, h, fill, t, rev, ev):
    x, y = grid(w, h, rev); front = fill * w; v = y / h; W, H = w * K, h * K
    u = x + t * 22.0
    n = FM._wrap(NF, u * 0.3, y * 4 + t * 2.0) + 0.6 * FM._wrap(NS, u * 0.7, y * 6 - t * 3.5)
    base = np.clip(0.45 + 0.28 * n, 0, 1)
    col = C(38, 24, 0) + (C(150, 108, 6) - C(38, 24, 0)) * base[..., None]
    col = col * (0.8 + 0.35 * np.exp(-((v - 0.5) / 0.3) ** 2))[..., None]
    core = np.zeros((H, W), np.float32); glow = np.zeros((H, W), np.float32)
    DT = 1 / 16.0; k1 = int(t / DT)
    tp = t % 2.0
    jobs = [(k, (t - k * DT), False) for k in range(k1 - 3, k1 + 1)]
    if tp < 0.25: jobs.append((int(t / 2.0) + 9000, tp, True))
    for k, age, big in jobs:
        if age < 0: continue
        r = np.random.default_rng(k + 1000)
        if not big and r.uniform() < 0.15: continue          # a gap now and then
        fade = np.exp(-age * (8 if big else 12))
        lay = np.zeros((H, W), np.float32)
        for pts, br in _strike(r, W, H, front, big):
            p = np.array(pts, np.float32); p[:, 1] = np.clip(p[:, 1], 0, H - 1)
            if rev: p[:, 0] = W - p[:, 0]
            cv2.polylines(lay, [np.round(p * 4).astype(np.int32)], False, br, K if big else max(2, K - 1), cv2.LINE_AA, shift=2)
        core = np.maximum(core, lay * fade)
        glow = np.maximum(glow, lay * fade * (1.6 if big else 1.0))
    small = cv2.resize(glow, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    halo = cv2.resize(cv2.GaussianBlur(small, (0, 0), 2.6), (W, H)) * 4.5
    flash = np.exp(-tp * 9) * 0.35 if tp < 0.5 else 0.0
    col = col + (np.clip(halo, 0, 1) * 0.85 + flash)[..., None] * (C(255, 215, 70) - col)
    col = col + np.clip(core * 2.0, 0, 1)[..., None] * (C(255, 255, 245) - col)
    return finish(col, x, y, w, h, front, 0.0, t, soft=True, seed=6)

FOCUS_SOFT = False
def focus(w, h, fill, t, rev, ev):
    x, y = grid(w, h, rev); front = fill * w; v = y / h
    u = x * 0.6 + t * 2.0
    n = FM._wrap(NB, u * 0.6, y * 1.5 + t * 0.25) + 0.4 * FM._wrap(NF, u * 1.2 + 40, y * 2.5 - t * 0.4)
    s = np.clip(0.6 + 0.18 * n, 0, 1)
    col = np.where((s < 0.5)[..., None], C(70, 28, 0) + (C(205, 112, 8) - C(70, 28, 0)) * (s / 0.5)[..., None],
                   C(205, 112, 8) + (C(255, 205, 95) - C(205, 112, 8)) * ((s - 0.5) / 0.5)[..., None])
    col = col * (0.7 + 0.5 * np.exp(-((v - 0.42) / 0.28) ** 2))[..., None]      # lit through, like honey
    hl = np.exp(-((v - 0.3) / 0.09) ** 2) * (0.5 + 0.5 * np.sin(x * 0.05 + t * 0.8))
    col = col + hl[..., None] * (C(255, 235, 170) - col) * 0.45
    cy = (y - h / 2) / (h / 2)                                   # a rounded, glossy end
    fr = front - 2.0 * (1 - np.sqrt(np.clip(1 - cy ** 2, 0, 1)))
    rim = np.exp(-((x - fr + 0.4) / 0.6) ** 2)[..., None] * C(255, 200, 90) * 0.7
    if FOCUS_SOFT: return finish(col, x, y, w, h, front, 0.0, t, soft=True, seed=8)
    return finish(col, x, y, w, h, fr, rim)

DRAW = {'rage': rage, 'energy': energy, 'focus': focus}
LABEL = {'rage': 'Rage: the threat ring flames (warriors, bears)', 'energy': 'Energy: lightning (rogues, cats)',
         'focus': 'Focus: amber honey (hunter pets)'}

if __name__ == '__main__':
    full = FC.load()
    base = np.array(FC.coins(Image.fromarray(FC.clear_text(full)).crop(BOX)))
    hsims = {bi: S2.simulate(ev) for bi, (idx, kind, mx, ev) in enumerate(FL.SCRIPT) if kind == 'hp'}
    rsims = {k: FL.simulate(ev, 70, 10) for k, ev in EVENTS.items()}
    h, w = base.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    meds = [np.hypot(xx + BOX[0] + .5 - bx, yy + BOX[1] + .5 - by) < br for bx, by, br in ((892.5, 1083.5, 13.5), (931.5, 1196.5, 10.5))]
    src = full[BOX[1]:BOX[3], BOX[0]:BOX[2]]
    VAR = ['rage', 'energy']
    F = ImageFont.truetype(FC.FIRA % 'SemiBold', 18)
    ZC = (40, 20, 340, 120); Z = 3; zw, zh = (ZC[2] - ZC[0]) * Z, (ZC[3] - ZC[1]) * Z
    ZW, ZH = zw + 20, 3 * (zh + 34) + 10
    RW, RH = 3 * (w + 10) + 10, h + 40
    enc = lambda path, Wd, Hd: subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', f'{Wd}x{Hd}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15',
        '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    E1 = enc('/home/claude/blood/resources3_zoom.mp4', ZW, ZH); E2 = enc('/home/claude/blood/resources3_actual.mp4', RW, RH)
    l1 = Image.new('RGB', (ZW, ZH), (20, 20, 24)); d1 = ImageDraw.Draw(l1)
    l2 = Image.new('RGB', (RW, RH), (20, 20, 24)); d2 = ImageDraw.Draw(l2)
    F2 = ImageFont.truetype(FC.FIRA % 'SemiBold', 15)
    for j, k in enumerate(VAR):
        d1.text((10, 8 + j * (zh + 34)), LABEL[k] + '  (3x)', fill=(240, 220, 150), font=F)
        d2.text((10 + j * (w + 10), 8), k.capitalize() + '  (actual size)', fill=(240, 220, 150), font=F2)
    l1, l2 = np.array(l1), np.array(l2)
    for i in range(NFR):
        t = i / FPS; c1, c2 = l1.copy(), l2.copy()
        for j, k in enumerate(VAR):
            img = base.copy(); items = []
            for bi, (idx, kind, mx, ev) in enumerate(FL.SCRIPT):
                y0, y1, x0, x1, lt, rt, lx, rx, pct, rev, _c = FC.BARS[idx]
                cy = (y0 + y1 + 1) / 2 - BOX[1]; fs = 15 if y1 - y0 > 12 else 14
                bw, bh = x1 - x0 + 1, y1 - y0 + 1
                if kind == 'hp':
                    wall, s, live = hsims[bi][i]
                    patch = BH.bar_patch(bw, bh, rev, wall, s, live, t, kind, bi * 7, 'redclip'); v = FL.target(ev, t)
                elif idx == 1:
                    p = rsims[k][i][0]
                    patch = DRAW[k](bw, bh, p, t, rev, EVENTS[k]); v = FL.target(EVENTS[k], t); mx = 100
                else:
                    patch = DRAW[k](bw, bh, 0.0, t, rev, EVENTS[k]); v = 0.0; mx = 0
                img[y0 - BOX[1]:y1 + 1 - BOX[1], x0 - BOX[0]:x1 + 1 - BOX[0]] = patch
                pc, num = '%d%%' % round(v * 100), '%d' % round(v * mx)
                a, b = (num, pc) if rev else (pc, num)
                items += [(lx - BOX[0], cy, a, 'lm', fs), (rx - BOX[0], cy, b, 'rm', fs)]
            for m in meds: img[m] = src[m]
            im = Image.fromarray(img).convert('RGBA'); im.alpha_composite(FL.text_layer((w, h), items)); im = np.array(im.convert('RGB'))
            c2[32:32 + h, 10 + j * (w + 10):10 + j * (w + 10) + w] = im
            c1[36 + j * (zh + 34):36 + j * (zh + 34) + zh, 10:10 + zw] = np.array(Image.fromarray(im[ZC[1]:ZC[3], ZC[0]:ZC[2]]).resize((zw, zh), Image.LANCZOS))
        E1.stdin.write(c1.tobytes()); E2.stdin.write(c2.tobytes())
    for E in (E1, E2): E.stdin.close(); E.wait()
