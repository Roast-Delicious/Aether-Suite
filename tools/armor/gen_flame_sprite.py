# A single flame tongue, animated: 16 frames (4x4 atlas of 64x128 cells) for
# AetherSkins_Armor.lua (Dec 3 03:17: the scrolling-noise fake read as lines
# washing down the figure; the game can't bend images like the mockup did, so
# real tongues are drawn here and spawned along each damaged piece's edges).
# The tongue rises from its base, sways, flickers, and its tip breaks off and
# fades. White with darker edges (tinted gold or red in game); flame_core.tga
# is its bright heart (added on top, tinted pale).
import numpy as np, cv2, math, struct
OUT = '/home/claude/Aether-Suite/AetherHub/Media/armor/'
CW, CH, N, COLS = 64, 128, 16, 4
SS = 4                                   # supersampling
rng = np.random.default_rng(5)
def fnoise(h, w, sig, seed):
    r = np.random.default_rng(seed).standard_normal((h, w)); F = np.fft.fft2(r)
    ky = np.fft.fftfreq(h)[:, None]; kx = np.fft.fftfreq(w)[None, :]
    F *= np.exp(-2 * math.pi ** 2 * sig ** 2 * (kx ** 2 + ky ** 2)); n = np.real(np.fft.ifft2(F)); return (n - n.mean()) / n.std()
H, W = CH * SS, CW * SS
NZ = fnoise(H * 2, W, 5 * SS, 3)          # tall, so it can scroll through the life
def frame(k):
    p = k / N                              # 0..1 through the tongue's life (loops)
    y = (H - 1 - np.arange(H))[:, None] / (H - 1)     # 0 at the base, 1 at the top
    x = (np.arange(W)[None, :] - W / 2) / (W / 2)     # -1..1
    grow = math.sin(math.pi * min(1, p * 1.25)) ** 0.8          # rises, then sinks
    top = 0.35 + 0.6 * grow                                       # the tongue's height
    sway = 0.18 * np.sin(2 * math.pi * (y * 1.3 - p * 2)) * y     # more sway near the tip
    noise = NZ[int(p * H): int(p * H) + H]                        # rising flicker
    width = 0.62 * np.clip(1 - y / max(top, 1e-3), 0, 1) ** 0.75 * (0.75 + 0.25 * np.clip(y * 6, 0, 1))
    d = np.abs(x - sway - 0.05 * noise) / np.maximum(width, 1e-3)
    a = np.clip(1.25 - d, 0, 1) * (y <= top)
    a *= np.clip(0.75 + 0.35 * noise, 0, 1)
    # the tip breaks off and rises late in the life
    if p > 0.45:
        q = (p - 0.45) / 0.55
        cy = top + 0.08 + 0.3 * q; r = 0.12 * (1 - q)
        blob = np.clip(1 - np.hypot((x - sway * 1.5) / max(r * 1.4, 1e-3), (y - cy) / max(r * 2.2, 1e-3)), 0, 1)
        a = np.maximum(a, blob * (1 - q) * 0.9)
    a *= np.clip(1.3 - p * 0.6, 0, 1)
    a = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 1.2 * SS)
    core = np.clip(1 - d * 1.9, 0, 1) * (y <= top * 0.75) * grow
    core = cv2.GaussianBlur(core.astype(np.float32), (0, 0), 1.6 * SS)
    shade = np.clip(0.55 + 0.45 * (1 - d), 0.55, 1)
    small = lambda m: cv2.resize(m, (CW, CH), interpolation=cv2.INTER_AREA)
    return small(a), small(shade), small(core)
atlas = np.zeros((CH * N // COLS, CW * COLS, 4), np.float32)
coreA = np.zeros_like(atlas)
for k in range(N):
    a, sh, c = frame(k); r, col = divmod(k, COLS)
    sl = (slice(r * CH, (r + 1) * CH), slice(col * CW, (col + 1) * CW))
    atlas[sl][..., :3] = (sh * 255)[..., None]; atlas[sl][..., 3] = np.clip(a, 0, 1) * 255
    coreA[sl][..., :3] = 255; coreA[sl][..., 3] = np.clip(c, 0, 1) * 255
def write(name, rgba):
    h, w = rgba.shape[:2]
    with open(OUT + name + '.tga', 'wb') as fh:
        fh.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8))
        fh.write(rgba[::-1][..., [2, 1, 0, 3]].astype(np.uint8).tobytes())
write('flame_tongue', atlas); write('flame_core', coreA)
print('atlas', atlas.shape)
