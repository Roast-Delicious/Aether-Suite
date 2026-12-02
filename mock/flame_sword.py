# Minimap bottom: a sword MADE of flame, pointing down (user Dec 1 16:17:
# "a sword made of flame with a similar effect to the shimmer ... around the
# minimap"). Same technique as the minimap heat: a gold glow shaped like the
# sword, with tileable noise scrolling up through it (two layers, two speeds),
# and the sword's outline pulled upward by the noise so its edges lick like
# flame. Additive gold on the map, like the ring's glow.
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import importlib.util
R = '/home/claude/Aether-Suite/'
spec = importlib.util.spec_from_file_location('mb', R + 'mock/minimap_bottom.py'); mb = importlib.util.module_from_spec(spec); spec.loader.exec_module(mb)
FB = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'
GOLD = np.array([255, 176, 0], float); PALE = np.array([255, 236, 190], float)
K = 4                               # work at 4x, shown at 1x
SW, SH = 44, 66                     # sprite box (screen px)
def silhouette(L=50, guard_w=22):
    S = 8; W, H = SW * S, SH * S; cx = W / 2
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    y0 = 6 * S; pom, grip, guard = 3.4 * S, 9 * S, 3.2 * S
    gy = y0 + 2 * pom + grip; by0 = gy + guard; by1 = y0 + L * S; bw = 2.6 * S; tip = 6 * S
    d.polygon([(cx - bw, by0), (cx + bw, by0), (cx + bw, by1 - tip), (cx, by1), (cx - bw, by1 - tip)], fill=255)
    gh = guard_w / 2 * S
    d.rounded_rectangle([cx - gh, gy, cx + gh, gy + guard], 1.6 * S, fill=255)
    d.rectangle([cx - 2.2 * S, y0 + 2 * pom - S, cx + 2.2 * S, gy], fill=255)
    d.ellipse([cx - pom, y0, cx + pom, y0 + 2 * pom], fill=255)
    core = Image.new('L', (W, H), 0); cd = ImageDraw.Draw(core)    # the blade's hot center line
    cd.line([(cx, by0 + 1 * S), (cx, by1 - 4 * S)], fill=255, width=int(2.0 * S))
    cd.ellipse([cx - pom * 0.45, y0 + pom * 0.55, cx + pom * 0.45, y0 + pom * 1.45], fill=255)
    cd.line([(cx - gh * 0.7, gy + guard / 2), (cx + gh * 0.7, gy + guard / 2)], fill=255, width=int(1.0 * S))
    sz = (SW * K, SH * K)
    return (np.asarray(im.resize(sz, Image.LANCZOS)) / 255.0, np.asarray(core.resize(sz, Image.LANCZOS)) / 255.0, by1 / S * K)
SIL, CORE, TIPY = silhouette()
H, W = SIL.shape
def tile_noise(h, w, sigma, seed):
    r = np.random.default_rng(seed).standard_normal((h, w))
    f = np.fft.fft2(r); ky = np.fft.fftfreq(h)[:, None]; kx = np.fft.fftfreq(w)[None, :]
    f *= np.exp(-(kx ** 2 + ky ** 2) * (2 * math.pi * sigma) ** 2 / 2)
    n = np.real(np.fft.ifft2(f)); return (n - n.mean()) / n.std()
NH = H * 2
N1 = tile_noise(NH, W, 3.2 * K, 1)     # coarse tongues
N2 = tile_noise(NH, W, 1.3 * K, 2)     # fine shimmer
def frame(t, size=None):
    # noise scrolls up: layer 1 one full height per loop, layer 2 twice
    o1 = int(round(t * NH)) % NH; o2 = int(round(2 * t * NH)) % NH
    n1 = np.roll(N1, -o1, axis=0)[:H]; n2 = np.roll(N2, -o2, axis=0)[:H]
    # flame edge: sample the silhouette from below (displaced by the noise),
    # so tongues rise off every edge; stronger near the top of each part
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dy = (2.2 + 2.0 * n1) * K
    dx = (0.9 * n2) * K
    soft = cv2.GaussianBlur(SIL.astype(np.float32), (0, 0), 0.9 * K)
    lick = cv2.remap(soft, xx + dx.astype(np.float32), yy + np.maximum(dy, 0).astype(np.float32), cv2.INTER_LINEAR, borderValue=0)
    body = np.clip(np.maximum(SIL * (0.82 + 0.18 * np.clip(n2, -1, 1)), lick * (0.55 + 0.3 * n1)), 0, 1)
    glow = cv2.GaussianBlur(SIL.astype(np.float32), (0, 0), 3.0 * K) * (0.55 + 0.12 * math.sin(2 * math.pi * 2 * t))
    heat = np.clip(0.5 + 0.38 * (0.7 * n1 + 0.3 * n2), 0, 1) ** 1.6
    a = np.clip(body * (0.78 + 0.35 * heat) + glow * heat * 0.9, 0, 1)
    hot = np.clip(cv2.GaussianBlur(CORE.astype(np.float32), (0, 0), 0.6 * K) * (0.7 + 0.3 * heat), 0, 1)
    col = GOLD[None, None] * (1 - hot[..., None]) + PALE[None, None] * hot[..., None]
    rgba = np.concatenate([col, a[..., None] * 255], axis=2).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA').resize(size or (SW, SH), Image.LANCZOS)
def add(base, spr, x, y):
    b = np.asarray(base.convert('RGB')).astype(float)
    s = np.asarray(spr).astype(float); al = s[..., 3:4] / 255
    h, w = s.shape[:2]
    reg = b[y:y + h, x:x + w]
    reg[:] = np.clip(reg + s[..., :3] * al * 1.0 + 0 * reg, 0, 255) * 0 + np.clip(reg * (1 - al * 0.55) + s[..., :3] * al, 0, 255)
    return Image.fromarray(b.astype(np.uint8)).convert('RGBA')
CX, RB = mb.CX, mb.RING_BOT
def scene(t):
    im0 = mb.clean.copy(); im = Image.new('RGBA', (im0.width, im0.height + 26), (0, 0, 0, 255))
    im.paste(im0, (0, 0)); im.paste(im0.crop((0, im0.height - 26, im0.width, im0.height)).transpose(Image.FLIP_TOP_BOTTOM), (0, im0.height))
    spr = frame(t)
    im = add(im, spr, int(CX - SW / 2), int(RB))
    mb.H = im.height; im = Image.alpha_composite(im, mb.pill(RB + 62))
    return im.convert('RGB')
if __name__ == '__main__':
    crop = (150, 280, 315, 437)
    fr = []
    for i in range(24):
        c = scene(i / 24).crop(crop); z = c.resize((c.width * 3, c.height * 3), Image.LANCZOS)
        tl = Image.new('RGB', (c.width + z.width + 30, z.height + 20), (20, 22, 28))
        tl.paste(c, (10, 10 + (z.height - c.height) // 2)); tl.paste(z, (c.width + 20, 10)); fr.append(tl)
    fr[0].save(R + 'mock/out_flame_sword.gif', save_all=True, append_images=fr[1:], duration=83, loop=0)
    big = []
    for i in range(24):
        s = frame(i / 24); z = s.resize((SW * 6, SH * 6), Image.LANCZOS)
        bg = Image.new('RGB', z.size, (14, 22, 34)); bg = add(bg.convert('RGBA'), z, 0, 0).convert('RGB'); big.append(bg)
    big[0].save(R + 'mock/out_flame_sword_art.gif', save_all=True, append_images=big[1:], duration=83, loop=0)
    w, h = big[0].size; st = Image.new('RGB', (w * 4, h))
    for j, i in enumerate((0, 6, 12, 18)): st.paste(big[i], (j * w, 0))
    st.save('/tmp/fs_strip.png'); fr[5].save('/tmp/fs_scene.png'); print('done')
