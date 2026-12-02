# Armor display, round 2 (user Dec 2 16:34): one flat-art figure and one made
# of flames. White = fine, yellow (Aether gold) = damaged, red = destroyed.
# Shown with head, shoulders, legs and the bow damaged and the feet destroyed,
# so all three colors show. Left of the pills on refs/durability_src.png.
import math, numpy as np, cv2, importlib.util
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/Aether-Suite/'
FB = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'
spec = importlib.util.spec_from_file_location('du', R + 'mock/durability.py'); du = importlib.util.module_from_spec(spec); spec.loader.exec_module(du)
spec2 = importlib.util.spec_from_file_location('fs', R + 'mock/flame_sword.py'); fs = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(fs)
BASE = du.BASE
WHITE, GOLD, RED = (236, 241, 250), (255, 176, 0), (235, 55, 50)
STATE = {'head': GOLD, 'shoulders': GOLD, 'chest': WHITE, 'hands': WHITE, 'waist': WHITE, 'legs': GOLD, 'feet': RED, 'weapon': GOLD}
DW, DH = 46, 70             # design box (design px)
SC = 1.25                   # shown at 1.25x (about Blizzard's figure's size)
# armor pieces as polygons in design px
def ell(cx, cy, rx, ry, n=24): return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]
PIECES = {
    'head': [ [(16, 9), (17, 3), (21, 1), (25, 3), (26, 9), (25, 12), (17, 12)] ],                       # helm
    'shoulders': [ ell(11.5, 15.5, 6.5, 4.2), ell(30.5, 15.5, 6.5, 4.2) ],                              # pauldrons
    'chest': [ [(14, 14), (28, 14), (29, 22), (27, 31), (21, 33), (15, 31), (13, 22)] ],                # breastplate
    'hands': [ [(5, 20), (10, 20), (10, 30), (11, 35), (5, 35), (4, 30)], [(32, 20), (37, 20), (38, 30), (37, 35), (31, 35), (32, 30)] ],  # vambraces + gauntlets
    'waist': [ [(15, 33), (27, 33), (27, 37), (15, 37)] ],                                             # belt
    'legs': [ [(15, 38), (20.5, 38), (20, 55), (16, 55)], [(21.5, 38), (27, 38), (26, 55), (22, 55)] ],  # greaves
    'feet': [ [(15, 56), (20, 56), (20.5, 62), (12, 62), (12.5, 59)], [(22, 56), (27, 56), (29.5, 59), (30, 62), (21.5, 62)] ],   # boots
}
def bow(S):   # the bow beside the right hand: an arc + string
    pts = [(42 + 3.5 * math.sin(math.pi * t), 12 + 40 * t) for t in [i / 30 for i in range(31)]]
    return [(x * S, y * S) for x, y in pts], [(42 * S, 12 * S), (42 * S, 52 * S)]
# ---------- 1) flat art ----------
def flat(scale=1.0):
    S = 8 * scale; im = Image.new('RGBA', (int(DW * S), int(DH * S)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def poly(p): return [(x * S, y * S) for x, y in p]
    for part, polys in PIECES.items():                   # dark rim
        for p in polys:
            d.polygon(poly(p), fill=(8, 14, 28, 255), outline=(8, 14, 28, 255), width=int(2.6 * S))
    arc, string = bow(S)
    d.line(arc, fill=(8, 14, 28, 255), width=int(3.4 * S), joint='curve'); d.line(string, fill=(8, 14, 28, 255), width=int(1.6 * S))
    for part, polys in PIECES.items():
        c = STATE[part]
        dark = tuple(int(v * 0.72) for v in c)
        for p in polys:
            d.polygon(poly(p), fill=c + (255,))
            # a flat shade on the lower half: two-tone, no gradients
            ys = [y for _, y in p]; cut = (min(ys) + max(ys)) / 2 + (max(ys) - min(ys)) * 0.12
            lower = [(x, max(y, cut)) for x, y in p]
            d.polygon(poly(lower), fill=dark + (255,))
    d.line(arc, fill=STATE['weapon'] + (255,), width=int(1.8 * S), joint='curve'); d.line(string, fill=(200, 205, 215, 255), width=int(0.6 * S))
    # details: helm visor slit, breastplate ridge, belt buckle
    d.line(poly([(18, 7.5), (24, 7.5)]), fill=(8, 14, 28, 255), width=int(1.2 * S))
    d.line(poly([(21, 15.5), (21, 31)]), fill=(8, 14, 28, 160), width=int(0.8 * S))
    d.rectangle(poly([(19.8, 34), (22.2, 36)]), fill=(8, 14, 28, 255))
    return im.resize((int(DW * scale), int(DH * scale)), Image.LANCZOS)
# ---------- 2) flames: each piece a fire shape in its color ----------
K = 4
def masks():
    out = {}
    for part, polys in list(PIECES.items()) + [('weapon', None)]:
        im = Image.new('L', (DW * K * 2, DH * K * 2), 0); d = ImageDraw.Draw(im); S = K * 2
        if part == 'weapon':
            arc, string = bow(S); d.line(arc, fill=255, width=int(2.0 * S), joint='curve')
        else:
            for p in polys: d.polygon([(x * S, y * S) for x, y in p], fill=255)
        out[part] = np.asarray(im.resize((DW * K, DH * K), Image.LANCZOS)) / 255.0
    return out
MASKS = masks()
fs.H, fs.W = DH * K, DW * K; fs.NH = fs.H * 2
fs.N1 = fs.tile_noise(fs.NH, fs.W, 2.4 * K, 21); fs.N2 = fs.tile_noise(fs.NH, fs.W, 1.0 * K, 22)
def cores(m):
    # the hot core: the piece shrunk
    e = cv2.erode((m > 0.5).astype(np.uint8), np.ones((int(1.6 * K) * 2 + 1,) * 2, np.uint8))
    return e.astype(np.float32)
CORES = {k: cores(v) for k, v in MASKS.items()}
OW, OH = int(DW * SC), int(DH * SC)
yy, xx = np.mgrid[0:DH * K, 0:DW * K].astype(np.float32)
def flames(t):
    out = np.zeros((DH * K, DW * K, 4), np.float32)
    o1 = int(round(t * fs.NH)) % fs.NH; o2 = int(round(2 * t * fs.NH)) % fs.NH
    n1 = np.roll(fs.N1, -o1, axis=0)[:DH * K]; n2 = np.roll(fs.N2, -o2, axis=0)[:DH * K]
    for part, m in MASKS.items():
        m = cv2.erode(m.astype(np.float32), np.ones((3, 3), np.uint8))      # a hair of gap between pieces
        c = np.array(STATE[part], float); pale = 0.45 * c + 0.55 * np.array([255, 252, 245.])
        soft = cv2.GaussianBlur(m, (0, 0), 0.8 * K)
        dy = (3.0 + 2.6 * n1) * K; dx = 1.1 * n2 * K
        lick = cv2.remap(soft, xx + dx.astype(np.float32), yy + np.maximum(dy, 0).astype(np.float32), cv2.INTER_LINEAR, borderValue=0)
        heat = np.clip(0.5 + 0.4 * (0.7 * n1 + 0.3 * n2), 0, 1) ** 1.4
        body = np.clip(m * (0.72 + 0.28 * np.clip(n2, -1, 1)), 0, 1)
        a = np.clip(np.maximum(body, lick * (0.5 + 0.35 * n1)) * (0.7 + 0.45 * heat), 0, 1)
        glow = cv2.GaussianBlur(m, (0, 0), 2.2 * K) * (0.5 + 0.1 * math.sin(2 * math.pi * 2 * t))
        a = np.clip(a + glow * heat * 0.7, 0, 1)
        core = cv2.GaussianBlur(CORES[part], (0, 0), 0.6 * K) * (0.6 + 0.4 * heat)
        col = c[None, None] * (1 - core[..., None]) + pale[None, None] * core[..., None]
        # stack: over what's already there
        out[..., :3] = out[..., :3] * (1 - a[..., None]) + col * a[..., None]
        out[..., 3] = out[..., 3] * (1 - a) + a
    img = Image.fromarray(np.concatenate([out[..., :3] / np.maximum(out[..., 3:], 1e-4) * (out[..., 3:] > 0), out[..., 3:] * 255], axis=2).clip(0, 255).astype(np.uint8), 'RGBA')
    return img.resize((OW, OH), Image.LANCZOS)
font = ImageFont.truetype(FB, 15)
X0, YB = 146, 136
def scene(kind, t=0.0):
    im = BASE.copy()
    spr = flat(SC) if kind == 'flat' else flames(t)
    if kind == 'flat': im.alpha_composite(spr, (X0, YB - spr.height + 4))
    else: im = du_add(im, spr, X0, YB - spr.height + 4)
    return im
def du_add(base, spr, x, y): return fs.add(base, spr, x, y)
# the flat one: a still; the flames: an animation
flat_im = scene('flat').convert('RGB')
def tile(im, lab):
    z = im.crop((100, 40, 400, 205)).resize((600, 330), Image.LANCZOS)
    t = Image.new('RGB', (im.width + z.width + 30, max(im.height, z.height) + 36), (20, 22, 28))
    t.paste(im, (10, 30)); t.paste(z, (im.width + 20, 30))
    ImageDraw.Draw(t).text((10, 6), lab + '   (actual size; 2x)', font=font, fill=(230, 230, 235)); return t
tile(flat_im, '1  Flat art: white = fine, gold = damaged, red = destroyed').save(R + 'mock/out_durability_flat.png')
frames = []
for i in range(24):
    frames.append(tile(scene('flame', i / 24).convert('RGB'), '2  Made of flames: white = fine, gold = damaged, red = destroyed'))
frames[0].save(R + 'mock/out_durability_flame.gif', save_all=True, append_images=frames[1:], duration=83, loop=0)
frames[6].save('/tmp/duf.png'); print('done')
