# Crossed swords on a shield, animated mist behind it (user Dec 3 17:09-17:14),
# on the user's day shot refs/minimap_day_shield_src.png.
# Round 1 navy shield (out_sword_shield_mist.gif), round 2 Aether-blue
# shield + ring-free mist (..._mist2.gif), round 3: darker mist, deeper blue,
# navy edge on the swords (..._mist3.gif).
import numpy as np, cv2, importlib.util, shutil, os
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
SRC = R + 'refs/minimap_day_shield_src.png'
if not os.path.exists(SRC): shutil.copy('/mnt/user-data/uploads/921642cd-image.png', SRC)
cs = importlib.util.module_from_spec(importlib.util.spec_from_file_location('cs', R + 'mock/crossed_swords.py'))
src_txt = open(R + 'mock/crossed_swords.py').read().replace("/home/claude/Aether-Suite/", R)
exec(compile(src_txt.split("if __name__ == '__main__':")[0], 'cs', 'exec'), cs.__dict__)
fs = cs.fs
FB = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'
NAVY = (19, 40, 74); BLUE = (77, 166, 255); GOLD = (255, 176, 0); SILV = (206, 220, 240)
DEEP = (38, 112, 200)           # a deeper Aether blue: more contrast for the silver sword
PALE_MIST = (214, 226, 244)
DARK_MIST = (34, 50, 84)        # smoky navy

base = np.asarray(Image.open(SRC).convert('RGB')).astype(float)
# take the built swords out (background from 46 px either side, feathered)
x0, x1, y0, y1 = 378, 424, 26, 78
w = np.ones(x1 - x0); r = np.linspace(0, 1, 8); w[:8] = r; w[-8:] = r[::-1]
v = np.ones(y1 - y0); r2 = np.linspace(0, 1, 5); v[:5] = r2; v[-5:] = r2[::-1]
ww = (w[None, :] * v[:, None])[..., None]
patch = 0.5 * base[y0:y1, x0 - 46:x1 - 46] + 0.5 * base[y0:y1, x0 + 46:x1 + 46]
base[y0:y1, x0:x1] = patch * ww + base[y0:y1, x0:x1] * (1 - ww)
BASE = Image.fromarray(base.astype(np.uint8)).convert('RGBA')
CX, CY = 400.0, 50.0            # where the swords cross now

# ---- mist: looping noise, two layers drifting opposite ways plus a slow rise
def loop_noise(h, w, blur, seed):
    a = np.random.default_rng(seed).random((h, w)).astype(np.float32)
    a = cv2.GaussianBlur(np.tile(a, (3, 3)), (0, 0), blur)[h:2 * h, w:2 * w]   # tiled: loops seamlessly
    return (a - a.min()) / (a.max() - a.min())
NW = 384
N1, N2 = loop_noise(128, NW, 9, 1), loop_noise(128, NW, 5, 2)
MW, MH = 220, 80   # round 5 (17:38): wider
yy, xx = np.mgrid[0:MH, 0:MW]
# a soft bell, not a cut-off oval: the noise sets where the mist ends (no ring)
oval = np.exp(-3.2 * (((xx - MW / 2) / (MW / 2)) ** 2 + ((yy - MH / 2) / (MH / 2)) ** 2))
def mist(t, col, strength=0.85):
    # t = mist time 0..1 over one mist loop (3x longer than the flames' loop)
    s1 = int(round(t * NW)); s2 = int(round(-2 * t * NW)) % NW
    a = np.roll(N1, s1, axis=1)[20:20 + MH, :MW] * 0.6 + np.roll(N2, s2, axis=1)[40:40 + MH, :MW] * 0.4
    rise = int(round(t * 128)) % 128
    a = 0.5 * a + 0.5 * np.roll(N1, -rise, axis=0)[:MH, 60:60 + MW]
    a = np.clip((a * oval - 0.12) / 0.38, 0, 1) ** 1.3 * strength
    img = np.zeros((MH, MW, 4), np.uint8); img[..., :3] = col; img[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(img, 'RGBA')

# ---- smoke (17:38 idea): rises from behind the shield in a widening plume,
# charcoal low, paler and thinner as it climbs; slow sideways sway.
SW_, SH_ = 90, 112                    # 18:06: room for strands up to 2x the shield's height
PAD = 20                              # (kept for older rounds)
SX0, SY0 = (90 - 25) // 2, 112 - 30 - 8   # shield's top-left inside the smoke canvas
sy, sx = np.mgrid[0:SH_, 0:SW_]
up = 1 - sy / SH_                                    # 0 at the bottom, 1 at the top
# 18:00 "a bit more wispy": thin strands instead of puffs. Ridged noise
# (bright where the field crosses its middle) makes threads; stretched tall so
# they read as rising streaks; each row is pushed sideways by a slow wave so
# the strands curl as they climb.
WISP = loop_noise(128, NW, 1.6, 3)  # 18:03 finer strands; 18:06 loops every 128 rows
def ridged(a): return np.clip(1 - np.abs(a - 0.5) * 4.5, 0, 1) ** 1.3  # threads where the field crosses its middle
def smoke(t, strength=0.6):   # 17:58: this see-through level is right
    # t: 0..1 over one SLOW loop (12 s). The texture rises one full height
    # (128 rows) per loop: about 11 px a second, far slower than the flames.
    rise = -int(round(t * 128)) % 128
    w = np.roll(WISP, rise, axis=0)
    out = np.zeros((SH_, SW_), np.float32)
    for row in range(SH_):
        h = up[row, 0]                                   # 0 bottom .. 1 top
        curl = int(round((1 + 6 * h) * np.sin(2 * np.pi * (t + row / 30.0))))   # strands bend more as they climb
        out[row] = np.roll(w[row % 128], curl)[60:60 + SW_]
    a = np.clip(ridged(out) * SMASK * 1.7, 0, 1) * strength
    col = np.stack([78 + 60 * up, 80 + 60 * up, 88 + 62 * up], -1)     # smoke grey, paler as it climbs
    img = np.zeros((SH_, SW_, 4), np.uint8); img[..., :3] = col.astype(np.uint8); img[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(img, 'RGBA')

# ---- smoke as wisps (18:09 "too contained, it should reach out randomly").
# Each wisp leaves a random point along the blades, rises at its own speed,
# drifts and curls sideways, lives a random time, then fades. Drawn as a
# trail (its last ~1.5 s) that widens and pales. Timings repeat every LOOP
# seconds, so the animation loops seamlessly.
LOOP = 12.0
PW, PH = 170, 160                        # wisp canvas, crossing point at (PW/2, PH - 45)
PCX, PCY = PW / 2, PH - 45
_rng = np.random.default_rng(42)
# 18:12 "occasionally looks like fireworks": no more detached streaks flying
# off at angles. Each wisp is now a RIBBON: for E seconds the blade releases
# smoke at one spot; every bit of it rises mostly straight up and only drifts
# sideways gradually as it ages (the lean grows with age), with a slow sway.
# The ribbon stays attached to the blade while it's being made, then lifts
# off and thins out. Thickest near the source, fading with age: no bright heads.
WISPS = []
for k in range(26):
    WISPS.append(dict(
        t0=_rng.uniform(0, LOOP), E=_rng.uniform(2.0, 4.5),   # releases smoke for E seconds
        life=_rng.uniform(4.0, 9.0),                           # how long each bit of smoke lasts
        sx=_rng.uniform(-10, 10), sy=_rng.uniform(-12, 18),    # where on the blades (tips to hilts)
        vy=_rng.uniform(4.5, 7.5),                             # px/s upward: slow
        lean=_rng.normal(0, 0.55),                             # sideways drift, grows with age
        amp=_rng.uniform(1.0, 4.0), freq=_rng.uniform(0.10, 0.25), ph=_rng.uniform(0, 6.28),
        w=_rng.uniform(1.0, 1.8), a=_rng.uniform(0.5, 1.0)))
def bit_pos(p, te, now):
    age = now - te
    x = PCX + p['sx'] + p['lean'] * age ** 1.6 + p['amp'] * min(1, age / 3) * np.sin(p['ph'] + 2 * np.pi * p['freq'] * now - 0.9 * age)
    y = PCY + p['sy'] - p['vy'] * age - 0.12 * age * age
    return x, y
def smoke(t, strength=0.6):
    now0 = t * LOOP; S = 4
    acc = np.zeros((PH * S, PW * S), np.float32)
    for p in WISPS:
        for wrap in (0, LOOP):                     # loop seamlessly
            now = now0 + wrap
            if now < p['t0']: continue
            te_hi = min(now, p['t0'] + p['E'])
            te_lo = max(p['t0'], now - p['life'])
            if te_hi <= te_lo: continue
            tes = np.linspace(te_hi, te_lo, 18)    # youngest (at the blade) to oldest (highest)
            pts = [bit_pos(p, te, now) for te in tes]
            for j in range(len(pts) - 1):
                age = now - tes[j]
                fade = np.clip(1 - age / p['life'], 0, 1) ** 1.3
                width = (p['w'] + 2.4 * age / p['life']) * S
                (x0, y0), (x1, y1) = pts[j], pts[j + 1]
                cv2.line(acc, (int(x0 * S), int(y0 * S)), (int(x1 * S), int(y1 * S)),
                         float(p['a'] * fade), max(1, int(width)), cv2.LINE_AA)
    acc = cv2.GaussianBlur(acc, (0, 0), 1.0 * S)
    acc = cv2.resize(acc, (PW, PH), interpolation=cv2.INTER_AREA)
    a = np.clip(acc * 2.4, 0, 1) * strength
    hgt = np.clip((PCY + 20 - np.mgrid[0:PH, 0:PW][0]) / 110, 0, 1)
    col = np.stack([78 + 60 * hgt, 80 + 60 * hgt, 88 + 62 * hgt], -1)
    img = np.zeros((PH, PW, 4), np.uint8); img[..., :3] = col.astype(np.uint8); img[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(img, 'RGBA')

# ---- smoke, simulated (18:15: user's reference, Pixabay "Smoke, White Smoke,
# Rising" 326933: one smooth stream that breaks into folded, see-through
# sheets with fine bright edges, curling and billowing; soft white).
# Particles leave the blades and rise; a swirling flow (curl of a drifting
# noise field) carries them, weak at the source (smooth stream), stronger with
# height (curls and sheets). Paths are drawn as faint lines that add up, so
# filaments and sheets appear on their own. Recorded after a warm-up; the
# first second is cross-faded with the frames one loop later, so it loops.
SIM_W, SIM_H = PW, PH
_psi_big = loop_noise(256, 256, 12, 21); _psi_small = loop_noise(256, 256, 5, 22)
PSI = _psi_big * 1.0 + _psi_small * 0.15
GY, GX = np.gradient(PSI)
def flow(x, y, tsec):
    # stream function drifting upward slowly -> the swirls themselves rise
    yy_ = (y * 1.6 + tsec * 9.0) % 256; xx_ = (x * 1.6 + 30) % 256
    xi = xx_.astype(int); yi = yy_.astype(int)
    return GY[yi, xi] * 900, -GX[yi, xi] * 900          # curl: (dpsi/dy, -dpsi/dx)
BLADES = [((-14, 24), (14, -24)), ((14, 24), (-14, -24))]   # the crossed blades, tips to hilts (canvas px from the crossing)
def simulate(n_frames, fps=12, warm=10.0, seed=5, sub=4, k=160):
    rng = np.random.default_rng(seed)
    dt = 1.0 / fps / sub
    P = np.zeros((0, 2)); A = np.zeros(0); L = np.zeros(0)
    frames = []
    S = 4
    total = int(warm * fps) + n_frames
    for step in range(total):
        rec = step >= int(warm * fps)
        acc = np.zeros((SIM_H * S, SIM_W * S), np.float32) if rec else None
        for ss in range(sub):
            tsec = (step * sub + ss) * dt
            kk = k // sub
            b = rng.integers(0, 2, kk); u = rng.random(kk)
            (ax, ay), (bx, by) = np.array(BLADES)[b, 0].T, np.array(BLADES)[b, 1].T
            px = PCX + ax + (bx - ax) * u + rng.normal(0, 0.5, kk)
            py = PCY + ay + (by - ay) * u + rng.normal(0, 0.5, kk)
            P = np.vstack([P, np.stack([px, py], 1)]); A = np.concatenate([A, np.zeros(kk)]); L = np.concatenate([L, rng.uniform(5, 9, kk)])
            h = np.clip((PCY + 20 - P[:, 1]) / 50, 0, 1)
            fx, fy = flow(P[:, 0], P[:, 1], tsec)
            turb = 0.15 + 0.85 * h ** 1.2
            P[:, 0] += (fx * turb - 1.2 * h) * dt
            P[:, 1] += (-7.5 + fy * turb * 0.6 + 2.5 * h) * dt
            A += dt
            keep = (A < L) & (P[:, 1] > -10) & (P[:, 0] > -10) & (P[:, 0] < SIM_W + 10)
            P, A, L = P[keep], A[keep], L[keep]
            if rec:   # splat every particle at every sub-step: smooth trails
                ix = np.clip((P[:, 0] * S).astype(int), 0, SIM_W * S - 1); iy = np.clip((P[:, 1] * S).astype(int), 0, SIM_H * S - 1)
                np.add.at(acc, (iy, ix), (np.clip(1 - A / L, 0, 1) ** 1.2) * 0.05)
        if rec:
            acc = cv2.GaussianBlur(acc, (0, 0), 1.3 * S)
            frames.append(cv2.resize(acc, (SIM_W, SIM_H), interpolation=cv2.INTER_AREA) * S * S)
    return frames
def smoke_frames(n, fade=12):
    raw = simulate(n + fade)
    out = []
    for i in range(n):
        f = raw[i]
        if i < fade:                         # cross-fade the start with one loop later
            w = i / fade; f = raw[i + n] * (1 - w) + raw[i] * w
        out.append(f)
    return out
SMOKE_WHITE = (226, 232, 240)
def smoke_img(acc, strength=0.6):
    a = (1 - np.exp(-acc * 1.0)) * strength
    img = np.zeros(acc.shape + (4,), np.uint8); img[..., :3] = SMOKE_WHITE; img[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(img, 'RGBA')
SMK = None                                    # filled by main: one smoke frame per GIF frame

# ---- heater shield, drawn at 8x then shrunk
def shield(w, h, rim, rimw, fill):
    S = 8; Wp, Hp = w * S, h * S
    im = Image.new('RGBA', (Wp, Hp), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def shape(inset, col):
        i = inset * S; mid = Hp * 0.42
        pts = [(i, i), (Wp - i, i), (Wp - i, mid)]
        for k in range(1, 21):
            u = k / 20
            pts.append((Wp - i - (Wp / 2 - i) * (u ** 1.6), mid + (Hp - i * 1.4 - mid) * (1 - (1 - u) ** 2)))
        pts += [(Wp - p[0], p[1]) for p in reversed(pts[2:-1])] + [(i, mid)]
        d.polygon(pts, fill=col)
    shape(0, rim + (255,)); shape(rimw, fill + (255,))
    return im.resize((w, h), Image.LANCZOS)
SHW, SHH = 25, 30
# 18:06: where smoke can be. No hard outline anywhere (a soft blob read as a
# circle): density falls off smoothly sideways (a bit wider higher up), fades
# within a few px below the shield, and above the shield thins out over up to
# 2x its height; a slow low-frequency field breaks it into uneven tongues so
# the strands, not the mask, make the edges.
_cx = SX0 + SHW / 2
_top, _bot = SY0, SY0 + SHH
_sig = 9 + 9 * np.clip((_top - sy) / (2 * SHH), 0, 1)          # wider as it climbs
_side = np.exp(-((sx - _cx) / _sig) ** 2)
_below = np.clip(1 - (sy - _bot) / 5, 0, 1)                     # gone 5 px under the shield
_above = np.clip(1 - (_top - sy) / (2 * SHH), 0, 1) ** 1.4      # fades out by 2x the shield's height
_vert = np.where(sy > _bot, _below, np.where(sy < _top, _above, 1.0))
_tongue = 0.55 + 0.45 * loop_noise(SH_, SW_, 6, 9)              # uneven reach
SMASK = _side * _vert * _tongue

def outline(im, spr, x, y):
    # a thin navy edge round each blade, so the swords stand off the shield
    a = np.asarray(spr)[..., 3]
    m = cv2.dilate((a > 120).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(float) * 0.85
    lay = np.zeros(a.shape + (4,), np.uint8); lay[..., :3] = NAVY; lay[..., 3] = (m * 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(lay, 'RGBA'), (x, y)); return im

def scene(t, fill=BLUE, mist_col=PALE_MIST, edge=False, rim=GOLD, rimw=2, between=False, tm=None, smoke_on=False):
    im = BASE.copy()
    if smoke_on:
        m = smoke_img(SMK[int(round((t if tm is None else tm) * len(SMK))) % len(SMK)]) if SMK else smoke(t if tm is None else tm); mxy = (int(CX - PCX), int(CY - PCY))   # wisp canvas: crossing point on the swords' crossing
    else:
        m = mist(t if tm is None else tm, mist_col); mxy = (int(CX - MW / 2), int(CY - MH / 2 + 2))
    if not between: im.alpha_composite(m, mxy)
    im.alpha_composite(shield(SHW, SHH, rim, rimw, fill), (int(CX - SHW / 2), int(CY - SHH / 2 + 1)))
    if between: im.alpha_composite(m, mxy)      # round 4 (17:23): shield, then mist, then swords
    out = round(fs.SH * 0.9)
    tl = (int(round(CX - out / 2)), int(round(CY - cs.MID[1] / cs.S * out)))
    def sw(tt, deg, silver):
        fs.SIL, fs.CORE = cs.turned(cs.SILQ, deg), cs.turned(cs.COREQ, deg)
        fs.GOLD, fs.PALE = (cs.SILVER, cs.SCORE) if silver else (cs.GOLD0, cs.PALE0)
        return fs.frame(tt, (out, out))
    g, sv = sw(t, -30, False), sw((t + 0.37) % 1, 30, True)
    if edge: im = outline(im, g, *tl)
    im = fs.add(im, g, *tl)
    if edge: im = outline(im, sv, *tl)
    im = fs.add(im, sv, *tl)
    return im.convert('RGB')

OPTS = [('B', 'Smoke, simulated like your reference: smooth stream breaking into curling sheets', dict(between=True, smoke_on=True))]
SLOW = 6     # 18:06: one smoke loop = 6 flame loops (12 s)

if __name__ == '__main__':
    font = ImageFont.truetype(FB, 16)
    SMK = smoke_frames(24 * SLOW)
    frames = []
    for i in range(24 * SLOW):
        t = (i % 24) / 24; tiles = []
        for k, lab, kw in OPTS:
            full = scene(t, tm=i / (24 * SLOW), **kw)
            c = full.crop((230, 0, 570, 270))
            z = full.crop((300, 0, 500, 100)); z = z.resize((z.width * 3, z.height * 3), Image.LANCZOS)
            tile = Image.new('RGB', (c.width + z.width + 30, max(c.height, z.height) + 36), (20, 22, 28))
            tile.paste(c, (10, 30)); tile.paste(z, (c.width + 20, 30))
            ImageDraw.Draw(tile).text((10, 6), k + '  ' + lab + '   (actual size; the top at 3x)', font=font, fill=(230, 230, 235))
            tiles.append(tile)
        Wt, Ht = tiles[0].size
        sheet = Image.new('RGB', (Wt, Ht * len(tiles) + 10 * len(tiles)), (10, 10, 12))
        for j, tl_ in enumerate(tiles): sheet.paste(tl_, (0, j * (Ht + 10)))
        frames.append(sheet)
    frames[0].save(R + 'mock/out_sword_shield_smoke_sim.gif', save_all=True, append_images=frames[1:], duration=83, loop=0)
    frames[6].save('/tmp/ssm.png'); print('done', frames[0].size)
