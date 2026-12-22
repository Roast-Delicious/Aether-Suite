"""Liquid unit-frame bars (AetherFrames 1.26.0; user Dec 21 15:19-21:27).

Every look was picked on actual-size video over the user's clip; the mocks
in mock/ (frames_blood_health.py, frames_mana.py, frames_resources.py,
frames_options.py, frames_slosh2.py) are the reference, and the art here is
cut from the same sources:

  liq_blood   the user's own Gemini tube GIF (ref/blood_tube.gif, smoothed to
              60 fps as ref/blood_tube_60.mp4), all of it in order: the calm
              vial, then the strike that slams the blood left (85 cells)
  liq_mana    Pixabay 150765 (Pixabay Content License; the user's 1920x1080
              download, ref/mana_energy_hd.mp4, middle band at 30 fps) in
              Aether mana blue
  liq_rage    the threat ring's flames (the user's ref/flame_ring.png),
              unwrapped into a strip: tongues rise from a white-hot base
  liq_energy  dark gold plasma;  liq_bolts: forked lightning strikes;
              liq_bolt_big: the regen tick's full-length strike
  liq_focus   amber honey
  liq_glass   the tube's streaks;
              liq_rim the tube's glass end; liq_drop a droplet
  liq_end_NN  the mana bar's long ending as a mask (32 frames, + liq_endm_NN
              mirrored); liq_endh the blood's hard tube end
  liq_fireball rage's fireball (16 frames); gem_cp_full / gem_cp_empty the
              combo-point gems; badge_coin the coin badges

Atlases are cells of 256 x 16 (the bars are about 190 x 11 on screen), read
row by row, 8 cells per row. Run from the repo: python3 tools/gen_liquid_bars.py
"""
import os, sys
import numpy as np
import cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'mock'))
from gen_skins_art import write_rgba
MEDIA = os.path.join(HERE, '..', 'AetherHub', 'Media')
REF = os.path.join(HERE, '..', 'mock', 'ref')

CW, CH, COLS = 256, 16, 8
EDGE = 238                       # where the value sits in the 256-px ending mask
FIRE_LOOP, ENERGY_LOOP, FOCUS_LOOP = 1.6, 2.0, 6.0
NF = {'liq_blood': 85, 'liq_blood_full': 17, 'liq_mana': 128, 'liq_rage': 48, 'liq_energy': 64, 'liq_bolts': 64, 'liq_focus': 64}

def atlas(cells):
    n = len(cells); rows = (n + COLS - 1) // COLS
    H = 1
    while H < rows * CH: H *= 2
    out = np.zeros((H, CW * COLS, 4), np.uint8)
    for i, c in enumerate(cells):
        r, k = divmod(i, COLS)
        if c.shape[-1] == 3: c = np.dstack([c, np.full(c.shape[:2], 255, np.uint8)])
        out[r * CH:(r + 1) * CH, k * CW:(k + 1) * CW] = c
    return Image.fromarray(out, 'RGBA')

def u8(a): return np.clip(a + 0.5, 0, 255).astype(np.uint8)
def down(a, w=CW, h=CH): return cv2.resize(np.ascontiguousarray(a, np.float32), (w, h), interpolation=cv2.INTER_AREA)

def loopfade(frames, m):
    """the last m frames cross-faded into the first m: a seamless loop"""
    L = len(frames) - m
    return [frames[i] * (i / m) + frames[L + i] * (1 - i / m) if i < m else frames[i] for i in range(L)]

def pnoise(hh, ww, cu, cv, seed):
    r = np.random.default_rng(seed); n = r.standard_normal((hh, ww))
    f = np.sqrt((np.fft.fftfreq(ww)[None, :] * ww / cu) ** 2 + (np.fft.fftfreq(hh)[:, None] * hh / cv) ** 2)
    o = np.real(np.fft.ifft2(np.fft.fft2(n) * np.exp(-f ** 2))); return ((o - o.mean()) / o.std()).astype(np.float32)
def wrap(n, u, v):
    hh, ww = n.shape; x = u % ww; y = v % hh
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); fx = x - x0; fy = y - y0
    x1 = (x0 + 1) % ww; y1 = (y0 + 1) % hh; x0 %= ww; y0 %= hh
    return (n[y0, x0] * (1 - fx) + n[y0, x1] * fx) * (1 - fy) + (n[y1, x0] * (1 - fx) + n[y1, x1] * fx) * fy

SS = 3
yy, xx = np.mgrid[0:CH * SS, 0:CW * SS].astype(np.float32)
X = (xx + .5) / SS; Y = (yy + .5) / SS                       # cell pixels
C = lambda *v: np.array(v, np.float32)

# ---- blood: the user's tube ------------------------------------------------
# The whole clip, in order (user Dec 22 03:26: "understand what it
# represents"): a calm, sealed vial (cells 0-16), then something strikes its
# right end: the blood is slammed left toward the rounded end and the right
# side empties while it churns (to cell 65, the emptiest). Two cuts (user
# Dec 22 03:43, takes in mock/frames_blood_takes.py):
#   liq_blood       the vial (take C's band, ending just past the blood's
#                   tip): the calm vial thinning to a fine line at the value
#                   end, and the strike; brightened to take A's red, the
#                   empty glass dimmed to smoke (user 03:49: the cap)
#   liq_blood_full  the full bar at rest (take A: the calm vial's body,
#                   brightened), the calm cells only
BLOOD_CROP, BLOOD_FULL_CROP = (75, 205, 565, 272), (70, 218, 530, 262)   # the vial ends just past the blood's tip (user 03:49: the cap)
def _tube():
    raw = __import__('subprocess').run(['ffmpeg', '-v', 'error', '-i', os.path.join(REF, 'blood_tube_60.mp4'),
                                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 360, 640, 3)
def _level(f): return Image.fromarray(f).rotate(-4.3, resample=Image.BICUBIC, center=(320, 180))
def _redden(c, gain, glass=0.5):
    """brighten the blood (red-dominant pixels); dim the empty glass to a
    dark smoke so the vial's empty end doesn't read as a bright cap"""
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    dom = np.clip((r - np.maximum(g, b) * 1.4) / 25.0, 0, 1)[..., None]
    return np.clip(c * (glass + (gain - glass) * dom), 0, 255)
def blood():
    SM = _tube(); out = []
    for k in range(0, len(SM), 2):        # 60 fps smoothed -> 30 cells a second
        c = down(np.array(_level(SM[k]).crop(BLOOD_CROP)).astype(np.float32))
        out.append(u8(_redden(c, 1.9)))
    return out, len(out) / 30.0
def blood_full():
    SM = _tube(); out = []
    for k in range(0, 34, 2):             # the calm cells
        c = down(np.array(_level(SM[k]).crop(BLOOD_FULL_CROP)).astype(np.float32)) * 1.9
        out.append(u8(c))
    return out, len(out) / 30.0

# ---- mana: Pixabay 150765 in Aether blue -----------------------------------
BLUE = ((4, 14, 48), (35, 113, 205), (170, 210, 255))
def mana():
    raw = __import__('subprocess').run(['ffmpeg', '-v', 'error', '-i', os.path.join(REF, 'mana_energy_hd_band30.mp4'),
                                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    S = np.frombuffer(raw, np.uint8).reshape(-1, 176, 1920, 3)
    fr = loopfade([s.astype(np.float32) for s in S], 30)     # 268 frames = 8.93 s
    band = int(round(1920 * CH / CW)); y0 = (176 - band) // 2
    lo, mid, hi = (np.array(c, np.float32) for c in BLUE)
    n = NF['liq_mana']; out = []
    for c in range(n):
        p = c / n * len(fr); a = int(p); w = p - a
        img = down((fr[a % len(fr)] * (1 - w) + fr[(a + 1) % len(fr)] * w)[y0:y0 + band])
        L = np.clip(img.max(-1) / 255.0 * 1.15, 0, 1)
        col = np.where((L < 0.55)[..., None], lo + (mid - lo) * (L / 0.55)[..., None], mid + (hi - mid) * ((L - 0.55) / 0.45)[..., None])
        out.append(u8(col))
    return out, len(fr) / 30.0

# ---- rage: the threat ring's flames, unwrapped ------------------------------
FLR = np.array(Image.open(os.path.join(REF, 'flame_ring.png')).convert('RGB')).astype(np.float32) / 255
FCX, FCY = 522.0, 532.5
NT, NA = pnoise(256, 512, 9, 6, 5), pnoise(256, 512, 9, 6, 6)
def ws(n, u, v):
    hh, ww = n.shape; return wrap(n, (u % 1) * ww, (v % 1) * hh)
def rage():
    out = []; n = NF['liq_rage']; tip = 1.12
    for c in range(n):
        ph = c / n
        tr = (CH - Y) / CH / tip
        u = (X / CW * 1.9) % 1
        rho = tr * 0.5 - ph
        wt = ws(NT, u, rho) * 0.16; wa = ws(NA, u, rho * 0.7 + 0.3) * 0.05
        ts = np.clip(tr - wt * (0.4 + 0.6 * np.clip(tr, 0, 1)), -0.2, 2.0)
        sr = 295.0 + 140.0 * ts; ang = u * 2 * np.pi + wa
        sx = np.clip(FCX + sr * np.cos(ang), 0, FLR.shape[1] - 1.001); sy = np.clip(FCY + sr * np.sin(ang), 0, FLR.shape[0] - 1.001)
        fire = np.clip(cv2.remap(FLR, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR) * 1.1, 0, 1) * 255
        bed = C(60, 8, 2) + (C(120, 20, 4) - C(60, 8, 2)) * np.clip(1 - Y / CH, 0, 1)[..., None] ** 0.7
        col = 255 - (255 - bed) * (255 - fire) / 255
        col[..., 1] = np.minimum(col[..., 1], col[..., 0] * 0.9); col[..., 2] = np.minimum(col[..., 2], col[..., 1])
        out.append(u8(down(col)))
    return out, FIRE_LOOP

# ---- energy: plasma, bolts, the tick's strike -------------------------------
NFn, NSn = pnoise(128, 512, 90, 20, 32), pnoise(128, 512, 14, 5, 33)
def energy():
    n = NF['liq_energy']; m = 16; fr = []
    for c in range(n + m):
        t = c / n * ENERGY_LOOP
        u = X + t * 22.0
        nn = wrap(NFn, u * 0.3, Y * 4 + t * 2.0) + 0.6 * wrap(NSn, u * 0.7, Y * 6 - t * 3.5)
        base = np.clip(0.45 + 0.28 * nn, 0, 1)
        col = C(38, 24, 0) + (C(150, 108, 6) - C(38, 24, 0)) * base[..., None]
        col = col * (0.8 + 0.35 * np.exp(-((Y / CH - 0.5) / 0.3) ** 2))[..., None]
        fr.append(down(col))
    return [u8(f) for f in loopfade(fr, m)], ENERGY_LOOP

def _bolt(r, x0, x1, ymid, amp, depth):
    pts = [(x0, ymid + r.normal(0, amp * 0.3)), (x1, ymid + r.normal(0, amp * 0.3))]; d = amp
    for _ in range(depth):
        nxt = [pts[0]]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            nxt += [((ax + bx) / 2 + r.normal(0, abs(bx - ax) * 0.08), (ay + by) / 2 + r.normal(0, d)), (bx, by)]
        pts = nxt; d *= 0.55
    return pts
def _strike(r, W, H, big):
    x0 = 0 if big else r.uniform(0, W * 0.6); x1 = W if big else min(W, x0 + r.uniform(0.3, 0.8) * W)
    main = _bolt(r, x0, x1, H * r.uniform(0.35, 0.65), H * 0.32, 6); lines = [(main, 1.0)]
    for _ in range(r.integers(1, 4)):
        k = r.integers(4, len(main) - 4); bx, by = main[k]
        ex = bx + r.uniform(8, 30) * SS * (1 if r.uniform() < 0.6 else -1); ey = np.clip(by + r.normal(0, H * 0.5), 1, H - 1)
        fk = _bolt(r, bx, ex, by, H * 0.2, 4); fk[0] = (bx, by); fk[-1] = (ex, ey); lines.append((fk, 0.55))
    return lines
def _bolt_layer(strikes, W, H):
    core = np.zeros((H, W), np.float32); glow = np.zeros((H, W), np.float32)
    for lines, fade, big in strikes:
        lay = np.zeros((H, W), np.float32)
        for pts, br in lines:
            p = np.array(pts, np.float32); p[:, 1] = np.clip(p[:, 1], 0, H - 1)
            cv2.polylines(lay, [np.round(p * 4).astype(np.int32)], False, br, SS if big else SS - 1, cv2.LINE_AA, shift=2)
        core = np.maximum(core, lay * fade); glow = np.maximum(glow, lay * fade * (1.6 if big else 1.0))
    halo = cv2.resize(cv2.GaussianBlur(cv2.resize(glow, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), 2.6), (W, H)) * 4.5
    g = np.clip(halo, 0, 1) * 0.85; k = np.clip(core * 2.0, 0, 1)
    a = np.clip(np.maximum(g, k), 0, 1)
    rgb = (C(255, 215, 70) * g[..., None] * (1 - k[..., None]) + C(255, 255, 245) * k[..., None]) / np.maximum(a[..., None], 1e-3)
    return np.dstack([rgb, a * 255])
def bolts():
    n = NF['liq_bolts']; W, H = CW * SS, CH * SS; DT = 1 / 16.0; out = []
    for c in range(n):
        t = c / n * ENERGY_LOOP; k1 = int(t / DT); st = []
        for k in range(k1 - 3, k1 + 1):
            kk = k % int(round(ENERGY_LOOP / DT))                 # periodic over the loop
            age = t - k * DT
            r = np.random.default_rng(kk + 1000)
            if r.uniform() < 0.15: continue
            st.append((_strike(r, W, H, False), np.exp(-age * 12), False))
        out.append(u8(down(_bolt_layer(st, W, H))))
    big = [u8(down(_bolt_layer([(_strike(np.random.default_rng(9000 + i), W, H, True), 1.0, True)], W, H))) for i in range(4)]
    return out, big

# ---- focus: amber honey --------------------------------------------------------
NBn = pnoise(128, 512, 30, 8, 31)
def focus():
    n = NF['liq_focus']; m = 16; fr = []
    for c in range(n + m):
        t = c / n * FOCUS_LOOP; v = Y / CH
        u = X * 0.6 + t * 2.0
        nn = wrap(NBn, u * 0.6, Y * 1.5 + t * 0.25) + 0.4 * wrap(NFn, u * 1.2 + 40, Y * 2.5 - t * 0.4)
        s = np.clip(0.6 + 0.18 * nn, 0, 1)
        col = np.where((s < 0.5)[..., None], C(70, 28, 0) + (C(205, 112, 8) - C(70, 28, 0)) * (s / 0.5)[..., None],
                       C(205, 112, 8) + (C(255, 205, 95) - C(205, 112, 8)) * ((s - 0.5) / 0.5)[..., None])
        col = col * (0.7 + 0.5 * np.exp(-((v - 0.42) / 0.28) ** 2))[..., None]
        hl = np.exp(-((v - 0.3) / 0.09) ** 2) * (0.5 + 0.5 * np.sin(X * 0.05 + t * 0.8))
        col = col + hl[..., None] * (C(255, 235, 170) - col) * 0.45
        fr.append(down(col))
    return [u8(f) for f in loopfade(fr, m)], FOCUS_LOOP

# ---- the tube's glass, rim, drop ------------------------------------------------
FILL = 0.75                              # the rim: silver above, red below
def glass():
    # option C (AetherFrames 1.27.4, user Dec 22 09:49): no hard white line
    # near the top (it read as the bar's border, so the blood above it looked
    # outside the bar); a soft, wide reflection a little lower in the liquid.
    # Until 1.27.4: exp(-((Y - 1.6) / 0.85) ** 2) * 0.9 (art-archive).
    a = np.exp(-((Y - 4.9) / 1.5) ** 2) * 0.16 + np.exp(-((Y - (CH - 1.3)) / 0.55) ** 2) * 0.12
    return u8(down(np.dstack([np.broadcast_to(C(255, 235, 235), Y.shape + (3,)), a * 255])))
def rim():
    W = 8; y = (np.arange(CH * SS) + .5) / SS; x = (np.arange(W * SS) + .5) / SS
    Xg, Yg = np.meshgrid(x, y); cy = (Yg - CH / 2) / (CH / 2)
    endx = W - 0.8 - 2.6 * (1 - np.sqrt(np.clip(1 - cy ** 2, 0, 1)))
    r = np.clip(1 - np.abs(Xg - endx) / 0.7, 0, 1) * 0.9
    col = np.where((Yg > CH * (1 - FILL))[..., None], C(235, 70, 60), C(230, 220, 225))
    return u8(down(np.dstack([col, r * 255]), W, CH))
def drop():
    n = 16; y, x = np.mgrid[0:n, 0:n].astype(np.float32) + .5
    a = np.clip(1.25 - np.hypot(x - n / 2, y - n / 2) / (n * 0.42), 0, 1)
    return u8(np.dstack([np.full((n, n, 3), 255.0), a * 255]))

# ---- endings (masks) -----------------------------------------------------------
def ending(k):
    """the mana bar's long ending: fade from 14 px before the value, per-row
    strands up to 18 px past it (frames_mana.py 'dark'); 32 frames = 4.8 s"""
    t = k * 0.15; period = 0.6; k0 = int(t / period); fr = t / period - k0
    def at(kk):
        g = np.random.default_rng(4 * 1000 + kk % 8)
        v = g.uniform(0, 1, CH); return np.where(g.uniform(0, 1, CH) < 0.25, v * 0.25, v) * 18.0
    Lr = 14.0 + at(k0) * (1 - fr) + at(k0 + 1) * fr
    x = np.arange(CW) + .5
    dd = x[None, :] - EDGE + 14.0
    a = np.clip((Lr[:, None] - dd) / 4.0, 0, 1); q = np.clip(1 - dd / Lr[:, None], 0, 1)
    m = a * q * q * (3 - 2 * q)
    return m
def mask_img(m):
    return Image.fromarray(np.dstack([np.full(m.shape + (3,), 255, np.uint8), u8(m * 255)]), 'RGBA')

# The long ending's 32 frames in ONE file (AetherFrames 1.27.4, user Dec 22
# 09:21 clip: focus bars blinked out for a frame several times a second). The
# frames were 64 files (liq_end_NN, liq_endm_NN) swapped on the mask every
# 0.15 s; a file not loaded yet leaves the mask empty for a frame, and an
# empty mask hides the whole liquid. One atlas never changes file: the frame
# is picked by texture coordinates, mirrored by flipping u. Each 16-px frame
# sits in a 32-px slot, rows 8-23, its edge rows repeated above and below so
# filtering never reaches the next frame. END_SLOT/END_TOP must match
# LQ.END_SLOT and LQ.END_TOP in AetherFrames.lua.
END_SLOT, END_TOP = 32, 8
def end_atlas(frames):
    out = np.zeros((END_SLOT * len(frames), CW), np.float32)
    for k, m in enumerate(frames):
        y = k * END_SLOT
        out[y:y + END_TOP] = m[0]
        out[y + END_TOP:y + END_TOP + CH] = m
        out[y + END_TOP + CH:y + END_SLOT] = m[-1]
    return mask_img(out)

# ---- rage's fireball -----------------------------------------------------------
def fireball():
    W, H = 128, 64; out = np.zeros((H * 4, W * 4, 4), np.uint8)
    y, x = np.mgrid[0:H * SS, 0:W * SS].astype(np.float32) / SS
    bx, by, R0 = W - H * 0.55, H * 0.5, H * 0.42
    for f in range(16):
        dx = (x - bx) / np.where(x < bx, 3.0, 1.0); dy = y - by
        rr = np.hypot(dx, dy); ang = np.arctan2(dy, dx) + f / 16 * 2 * np.pi
        sr = 300.0 + 130.0 * rr / R0
        sx = np.clip(FCX + sr * np.cos(ang), 0, FLR.shape[1] - 1.001); sy = np.clip(FCY + sr * np.sin(ang), 0, FLR.shape[0] - 1.001)
        ball = cv2.remap(FLR, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR) * 255 * 1.3
        core = np.clip(1 - rr / (R0 * 0.7), 0, 1)[..., None]
        ball = np.clip(ball + core * C(255, 240, 190), 0, 255)
        a = np.clip(ball.max(-1) / 255 * 1.4, 0, 1)
        rgb = ball / np.maximum(a[..., None], 1e-3)
        cell = u8(down(np.dstack([rgb, a * 255]), W, H))
        r_, k_ = divmod(f, 4); out[r_ * H:(r_ + 1) * H, k_ * W:(k_ + 1) * W] = cell
    return Image.fromarray(out, 'RGBA')

# ---- combo gems, coin badge ----------------------------------------------------
def gem(full):
    n = 32 * 4; y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n
    d = np.hypot(x - 0.5, y - 0.5) / 0.40
    alpha = np.clip((1 - d) * 40, 0, 1)
    rim = np.clip((d - 0.80) / 0.08, 0, 1)
    if full:
        shade = np.clip(1.15 - y * 0.9, 0, 1)[..., None]
        col = C(70, 0, 4) + (C(215, 20, 30) - C(70, 0, 4)) * shade
        hl = np.exp(-(((x - 0.40) / 0.09) ** 2 + ((y - 0.36) / 0.07) ** 2))[..., None]
        col = col + hl * (C(255, 225, 225) - col) * 0.9
    else:
        col = np.broadcast_to(C(22, 12, 14), (n, n, 3)).copy()
    col = col * (1 - rim[..., None] * 0.8) + C(140, 105, 60) * rim[..., None] * 0.8
    im = np.dstack([col, alpha * 255])
    return Image.fromarray(u8(cv2.resize(im, (32, 32), interpolation=cv2.INTER_AREA)), 'RGBA')
def coin():
    """gray, lit from the top left, a bevelled rim and a dark outline: the
    frames tint it (gold, silver, the level's color); frames_crisp.coins()"""
    n = 64 * 4; yy_, xx_ = np.mgrid[0:n, 0:n].astype(np.float32)
    R = n * 0.47; dx, dy = xx_ + .5 - n / 2, yy_ + .5 - n / 2; d = np.hypot(dx, dy) / R
    lit = np.clip(0.5 - 0.5 * (dx * 0.55 + dy * 0.83) / R, 0, 1)
    g = 0.70 + 0.30 * lit
    rim = np.clip((d - 0.80) / 0.08, 0, 1)
    g = g * (1 - 0.35 * rim) + 0.35 * rim * (1 - lit)
    outline = np.clip((d - 0.93) / 0.05, 0, 1)
    g = g * (1 - outline) + 0.22 * outline
    alpha = np.clip((1 - d) * R + .5, 0, 1)
    im = np.dstack([np.repeat((g * 255)[..., None], 3, 2), alpha * 255])
    return Image.fromarray(u8(cv2.resize(im, (64, 64), interpolation=cv2.INTER_AREA)), 'RGBA')

if __name__ == '__main__':
    loops = {}
    for name, fn in (('liq_blood', blood), ('liq_blood_full', blood_full), ('liq_mana', mana), ('liq_rage', rage), ('liq_energy', energy), ('liq_focus', focus)):
        cells, loop = fn(); loops[name] = loop
        write_rgba(os.path.join(MEDIA, name + '.tga'), atlas(cells)); print('ok', name, len(cells), 'cells, loop %.2f s' % loop)
    b, big = bolts()
    write_rgba(os.path.join(MEDIA, 'liq_bolts.tga'), atlas(b)); write_rgba(os.path.join(MEDIA, 'liq_bolt_big.tga'), atlas(big))
    write_rgba(os.path.join(MEDIA, 'liq_glass.tga'), Image.fromarray(glass(), 'RGBA'))
    write_rgba(os.path.join(MEDIA, 'liq_rim.tga'), Image.fromarray(rim(), 'RGBA'))
    write_rgba(os.path.join(MEDIA, 'liq_drop.tga'), Image.fromarray(drop(), 'RGBA'))
    write_rgba(os.path.join(MEDIA, 'liq_ends.tga'), end_atlas([ending(k) for k in range(32)]))   # (liq_end_NN / liq_endm_NN until 1.27.4)
    hard = np.clip(EDGE - (np.arange(CW) + .5) + 0.5, 0, 1)[None, :].repeat(CH, 0)
    write_rgba(os.path.join(MEDIA, 'liq_endh.tga'), mask_img(hard)); write_rgba(os.path.join(MEDIA, 'liq_endhm.tga'), mask_img(hard[:, ::-1]))
    write_rgba(os.path.join(MEDIA, 'liq_fireball.tga'), fireball())
    write_rgba(os.path.join(MEDIA, 'gem_cp_full.tga'), gem(True)); write_rgba(os.path.join(MEDIA, 'gem_cp_empty.tga'), gem(False))
    # badge_coin retired in AetherFrames 1.27.0 (hex badges, tools/gen_hex_badges.py); kept in art-archive/
    # write_rgba(os.path.join(MEDIA, 'badge_coin.tga'), coin())
    print('loops', {k: round(v, 2) for k, v in loops.items()})
