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
# round 3 (user 16:36: "the shape is a bit awkward"): a natural standing
# figure: rounded helm with cheek guards, broad pauldrons, a chest that
# tapers to the belt, arms down at the sides, legs slightly apart, boots
# turned out, the bow held upright in the left hand (screen right)
PIECES = {
    'head': [ ell(23, 7.2, 4.8, 5.4), [(18.6, 8), (27.4, 8), (26.6, 12.2), (23, 13.2), (19.4, 12.2)] ],
    'shoulders': [ ell(14.6, 15.8, 5.6, 3.9), ell(31.4, 15.8, 5.6, 3.9) ],
    'chest': [ [(17.2, 13.6), (28.8, 13.6), (30.4, 17.5), (29.2, 25), (26.6, 31.6), (19.4, 31.6), (16.8, 25), (15.6, 17.5)] ],
    'hands': [ [(10.2, 18.5), (14.6, 19.2), (13.9, 28.4), (10.6, 28.6), (9.8, 23)], ell(12.2, 31, 2.6, 3.2),
               [(31.4, 19.2), (35.8, 18.5), (36.2, 23), (35.4, 28.6), (32.1, 28.4)], ell(33.8, 31, 2.6, 3.2) ],
    'waist': [ [(19.2, 32.2), (26.8, 32.2), (27.2, 35.6), (23, 36.4), (18.8, 35.6)] ],
    'legs': [ [(18.9, 36.6), (22.7, 37.2), (22.2, 47), (21.4, 56), (18.4, 56), (18.3, 47)],
              [(23.3, 37.2), (27.1, 36.6), (27.7, 47), (27.6, 56), (24.6, 56), (23.8, 47)] ],
    'feet': [ [(18.1, 56.6), (21.6, 56.6), (21.9, 60.6), (15.6, 61), (15.9, 59.2)],
              [(24.4, 56.6), (27.9, 56.6), (30.1, 59.2), (30.4, 61), (24.1, 60.6)] ],
}
def bow(S):   # upright in the left hand (screen right), bulging outward
    pts = [(34.6 + 3.8 * math.sin(math.pi * t), 12 + 38 * t) for t in [i / 40 for i in range(41)]]
    return [(x * S, y * S) for x, y in pts], [(34.6 * S, 12 * S), (34.6 * S, 50 * S)]
def piece_mask(polys, S):
    im = Image.new('L', (int(DW * S), int(DH * S)), 0); d = ImageDraw.Draw(im)
    for p in polys: d.polygon([(x * S, y * S) for x, y in p], fill=255)
    a = cv2.GaussianBlur(np.asarray(im, np.float32) / 255, (0, 0), 0.55 * S)    # rounds the corners
    return np.clip((a - 0.5) * 6 + 0.5, 0, 1)
# ---------- 1) flat art ----------
def flat(scale=1.0):
    S = 8 * scale; Wp, Hp = int(DW * S), int(DH * S)
    rgb = np.zeros((Hp, Wp, 3), np.float32); al = np.zeros((Hp, Wp), np.float32)
    def over(m, col):
        nonlocal rgb, al
        rgb[:] = rgb * (1 - m[..., None]) + np.array(col, np.float32) * m[..., None]; al[:] = al * (1 - m) + m
    rim = (8, 14, 28)
    ms = {k: piece_mask(v, S) for k, v in PIECES.items()}
    bw = Image.new('L', (Wp, Hp), 0); d = ImageDraw.Draw(bw); arc, string = bow(S)
    d.line(arc, fill=255, width=int(1.9 * S), joint='curve')
    bowm = np.asarray(bw, np.float32) / 255
    sw = Image.new('L', (Wp, Hp), 0); ImageDraw.Draw(sw).line(string, fill=255, width=max(1, int(0.45 * S)))
    strm = np.asarray(sw, np.float32) / 255
    allm = np.clip(sum(ms.values()) + bowm, 0, 1)
    k = int(1.3 * S) * 2 + 1
    over(cv2.dilate(allm, np.ones((k, k), np.uint8)), rim)            # one dark outline round it all
    over(strm * 0.8, (190, 196, 210))
    order = ['legs', 'feet', 'hands', 'waist', 'chest', 'shoulders', 'head']
    for part in order:
        m = ms[part]; c = np.array(STATE[part], np.float32)
        over(cv2.dilate(m, np.ones((int(0.5 * S) * 2 + 1,) * 2, np.uint8)), rim)   # a thin gap between pieces
        over(m, c)
        # flat shade: the lower-right edge band a step darker
        sh = np.roll(np.roll(m, -int(1.4 * S), axis=0), -int(1.2 * S), axis=1)
        over(np.clip(m - sh, 0, 1) * m, c * 0.72)
    over(bowm, STATE['weapon'])
    # small details: visor slit, chest ridge, belt buckle
    det = Image.new('L', (Wp, Hp), 0); d = ImageDraw.Draw(det)
    d.line([(19.6 * S, 8.4 * S), (26.4 * S, 8.4 * S)], fill=255, width=int(1.1 * S))
    d.line([(23 * S, 15 * S), (23 * S, 29.5 * S)], fill=150, width=int(0.7 * S))
    d.rectangle([(21.8 * S, 33.2 * S), (24.2 * S, 35.2 * S)], fill=255)
    over(np.asarray(det, np.float32) / 255, rim)
    out = np.concatenate([rgb, al[..., None] * 255], axis=2).clip(0, 255).astype(np.uint8)
    return Image.fromarray(out, 'RGBA').resize((int(DW * scale), int(DH * scale)), Image.LANCZOS)
# ---------- 2) flames: each piece a fire shape in its color ----------
K = 4
def masks():
    out = {}
    for part, polys in list(PIECES.items()) + [('weapon', None)]:
        im = Image.new('L', (DW * K * 2, DH * K * 2), 0); d = ImageDraw.Draw(im); S = K * 2
        if part == 'weapon':
            arc, string = bow(S); d.line(arc, fill=255, width=int(2.0 * S), joint='curve')
            out[part] = np.asarray(im.resize((DW * K, DH * K), Image.LANCZOS)) / 255.0
        else:
            out[part] = cv2.resize(piece_mask(polys, S), (DW * K, DH * K), interpolation=cv2.INTER_AREA)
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
