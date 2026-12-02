# Crossed flame swords at 12 (user Dec 1 21:15), on refs/minimap_night2_src.png
# (built 1.14.0, night). The swords' outlines are turned, but the fire still
# rises straight up (the flames are made after the turn).
import math, numpy as np, cv2, importlib.util
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/Aether-Suite/'
spec = importlib.util.spec_from_file_location('fs', R + 'mock/flame_sword.py'); fs = importlib.util.module_from_spec(spec); spec.loader.exec_module(fs)
FB = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'
SIL0, CORE0 = fs.SIL.copy(), fs.CORE.copy()
h0, w0 = SIL0.shape
S = h0                                   # square canvas, so a turn fits
def padsq(a):
    o = np.zeros((S, S), np.float32); x = (S - w0) // 2; o[:, x:x + w0] = a; return o
SILQ, COREQ = padsq(SIL0), padsq(CORE0)
fs.H, fs.W = S, S; fs.NH = S * 2
fs.N1 = fs.tile_noise(fs.NH, S, 3.2 * fs.K, 1); fs.N2 = fs.tile_noise(fs.NH, S, 1.3 * fs.K, 2)
# turn about the blade's middle (the crossing point): rows 6..56 of 66 -> middle 31
MID = (S / 2, 31 / 66 * S)
def turned(a, deg):
    M = cv2.getRotationMatrix2D(MID, deg, 1.0)
    return cv2.warpAffine(a, M, (S, S), flags=cv2.INTER_LINEAR)
GOLD0, PALE0 = fs.GOLD.copy(), fs.PALE.copy()
SILVER, SCORE = np.array([196, 210, 230.]), np.array([248, 251, 255.])
SCALE = 0.65
OUT = round(fs.SH * SCALE)               # square sprite, 43 px
def sword(t, deg, silver):
    fs.SIL, fs.CORE = turned(SILQ, deg), turned(COREQ, deg)
    fs.GOLD, fs.PALE = (SILVER, SCORE) if silver else (GOLD0, PALE0)
    return fs.frame(t, (OUT, OUT))
src = np.asarray(Image.open(R + 'refs/minimap_night2_src.png').convert('RGB')).astype(float)
# the built swords out: background from 52 px to the left, feathered
x0, x1, y0, y1 = 198, 246, 24, 69
w = np.ones(x1 - x0); r = np.linspace(0, 1, 8); w[:8] = r; w[-8:] = r[::-1]
v = np.ones(y1 - y0); r2 = np.linspace(0, 1, 4); v[:4] = r2; v[-4:] = r2[::-1]
ww = (w[None, :] * v[:, None])[..., None]
src[y0:y1, x0:x1] = (0.5 * src[y0:y1, x0 - 52:x1 - 52] + 0.5 * src[y0:y1, x0 + 56:x1 + 56]) * ww + src[y0:y1, x0:x1] * (1 - ww)
BASE = Image.fromarray(src.astype(np.uint8)).convert('RGBA')
CX, CY = 221.5, 32 + 31 * SCALE          # crossing point: the blades' middles, where they were
RCX, RCY, RO = 220.5, 225.0, 154.5
yy, xx = np.mgrid[0:src.shape[0], 0:src.shape[1]]
rr = np.hypot(xx - RCX, yy - RCY)
def crisp_ring(im):
    # night ring fix: near-white silver band + a thin dark line just outside it
    a = np.asarray(im.convert('RGB')).astype(float)
    keep = np.zeros(rr.shape, bool)       # the ring's buttons sit above the ring in game
    for bx, by in ((115, 116), (329, 116), (101, 321)):
        keep |= np.hypot(xx - bx, yy - by) < 21
    band = (rr > RO - 5) & (rr < RO + 0.5) & ~keep
    a[band] = a[band] * 0.25 + np.array([236, 242, 252.]) * 0.75
    line = (np.clip(1 - np.abs(rr - (RO + 1.4)) / 1.0, 0, 1) * ~keep)[..., None]
    a = a * (1 - 0.75 * line) + np.array([8, 14, 30.]) * 0.75 * line
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
def scene(t, deg, scale, cy_off=0, crisp=False):
    global OUT
    out = round(fs.SH * scale)
    im = crisp_ring(BASE) if crisp else BASE
    cy = 32 + 31 * 0.65 + cy_off
    tl = (int(round(CX - out / 2)), int(round(cy - MID[1] / S * out)))
    def sw(tt, d, silver):
        fs.SIL, fs.CORE = turned(SILQ, d), turned(COREQ, d)
        fs.GOLD, fs.PALE = (SILVER, SCORE) if silver else (GOLD0, PALE0)
        return fs.frame(tt, (out, out))
    im = fs.add(im, sw(t, -deg, False), *tl)
    im = fs.add(im, sw((t + 0.37) % 1, deg, True), *tl)
    return im.convert('RGB')
if __name__ == '__main__':
    font = ImageFont.truetype(FB, 16)
    opts = [('A', 'Crossed, the size they are now', dict(deg=30, scale=0.65)),
            ('B', 'Crossed, bigger (90%)', dict(deg=30, scale=0.9, cy_off=-6)),
            ('C', 'Crossed, bigger, sitting on the ring', dict(deg=30, scale=0.9, cy_off=6)),
            ('D', 'B + the crisper silver ring at night', dict(deg=30, scale=0.9, cy_off=-6, crisp=True))]
    frames = []
    for i in range(24):
        t = i / 24; tiles = []
        for k, lab, kw in opts:
            full = scene(t, **kw)
            c = full.crop((40, 0, 410, 430))
            z = full.crop((150, 10, 295, 110)); z = z.resize((z.width * 3, z.height * 3), Image.LANCZOS)
            tl_ = Image.new('RGB', (c.width + z.width + 30, max(c.height, z.height) + 36), (20, 22, 28))
            tl_.paste(c, (10, 30)); tl_.paste(z, (c.width + 20, 30))
            ImageDraw.Draw(tl_).text((10, 6), k + '  ' + lab + '   (actual size; the top at 3x)', font=font, fill=(230, 230, 235)); tiles.append(tl_)
        W_, H_ = tiles[0].size
        sh = Image.new('RGB', (W_ * 2 + 10, H_ * 2 + 10), (10, 10, 12))
        for j, t_ in enumerate(tiles): sh.paste(t_, ((j % 2) * (W_ + 10), (j // 2) * (H_ + 10)))
        frames.append(sh)   # full size: "actual size" must stay actual
    frames[0].save(R + 'mock/out_crossed_swords.gif', save_all=True, append_images=frames[1:], duration=83, loop=0)
    frames[5].save('/tmp/cs.png'); print('done', frames[0].size)
