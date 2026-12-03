# Armor figure art for AetherSkins_Armor.lua (user Dec 2-3; mockups
# mock/out_flames_redder.gif, mock/out_weapon_beside.png).
#
# Figures come from the user's wow.export models (Stand pose, front), one per
# race and sex; tools/armor/figs.py turns a model into piece masks on a
# 592x784 canvas (S = 8 px per design unit). The models themselves are not in
# the repo (Blizzard's, ~100 MB each, in /home/claude/models); figs.py caches
# each figure to /tmp/fig_<race><sex>.pkl.
#
# Writes to AetherHub/Media/armor/:
#   fig_<race><sex>.tga        128x128: the figure, near-black with a gray
#                              outline round every piece (always shown)
#   fz_<race><sex>_<piece>.tga 128x128: that piece's flame zone (white +
#                              alpha): its outline, lifted upward a little,
#                              brightest at the edge; the flame noise is seen
#                              through it in game (a mask)
#   wp_<type>.tga, wz_<type>.tga  the weapon shapes and their flame zones
#   flame.tga                  128x128 tileable sparse rising tongues
# and AetherSkins/AetherSkins_ArmorData.lua (figure and weapon geometry).
import sys, math, os, pickle, struct
sys.argv = ['x']; sys.path.insert(0, '/home/claude/models')
import numpy as np, cv2
from PIL import Image
import weapons as W
sys.path.insert(0, '/home/claude/Aether-Suite/tools/armor')
import gen_flame_books as FB

S, Wp, Hp = W.S, W.Wp, W.Hp
R = '/home/claude/Aether-Suite/'
OUT = R + 'AetherHub/Media/armor/'
os.makedirs(OUT, exist_ok=True)
SQ = Hp                       # figures are padded to a square, Hp on a side
PADX = (SQ - Wp) // 2
TEX = 256          # the figure (Dec 3 02:50: 128 was blurry on a 1440p screen)
ZTEX = 128         # flame zones are soft: half that is plenty
BODY_RGB = np.array([16, 18, 24.])
EDGE_RGB = np.array([112, 120, 136.])
PIECES = ['head', 'shoulders', 'chest', 'waist', 'legs', 'feet', 'wrists', 'hands']

def write(name, rgba):
    h, w = rgba.shape[:2]
    with open(OUT + name + '.tga', 'wb') as fh:
        fh.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8))
        fh.write(rgba[::-1][..., [2, 1, 0, 3]].astype(np.uint8).tobytes())

def k(px): n = max(1, int(px)); return np.ones((2 * n + 1, 2 * n + 1), np.uint8)

def flat(masks, H, Wd):
    """near-black fill, gray outline round each piece (the mockup's look with nothing lit)"""
    rgb = np.zeros((H, Wd, 3), np.float32); al = np.zeros((H, Wd), np.float32)
    yy = np.arange(H, dtype=np.float32)[:, None]
    body = BODY_RGB + 22 * np.clip(1 - yy / H, 0, 1)[..., None] * np.array([0.6, 0.7, 1.0])
    ALL = np.clip(sum(masks), 0, 1)
    rgb[:] = body * ALL[..., None]; al[:] = ALL
    for m in masks:
        e = np.clip(m - cv2.erode(m, k(0.45 * S)), 0, 1) * 0.9
        rgb[:] = rgb * (1 - e[..., None]) + EDGE_RGB * e[..., None]; al[:] = np.maximum(al, e)
    return np.dstack([rgb, al * 255])

def zone(m):
    """where a piece's flames show: a thin band at its outline, lifted up a
    little (Dec 3 02:50: matched to the approved mockup in tools/armor/emu.py,
    which draws what the game draws)"""
    band = np.clip(m - cv2.erode(m, k(0.5 * S)), 0, 1)
    sb = cv2.GaussianBlur(band, (0, 0), 0.45 * S)
    def lift(a, D):
        out = a.copy()
        for s_ in range(1, int(D) + 1):
            sh = np.zeros_like(a); sh[:-s_] = a[s_:]
            out = np.maximum(out, sh * (1 - s_ / (D + 1)))
        return out
    inner = lift(sb, 2.4 * S) * np.clip(cv2.dilate(m, k(0.5 * S)), 0, 1)
    return np.clip(inner * 1.25, 0, 1)

def to_tex(a, size=TEX):
    """canvas (Hp x Wp, float or rgba) -> padded square -> size x size"""
    if a.ndim == 2:
        sq = np.zeros((SQ, SQ), np.float32); sq[:, PADX:PADX + Wp] = a
        r = cv2.resize(sq, (size, size), interpolation=cv2.INTER_AREA)
        out = np.zeros((size, size, 4), np.float32); out[..., :3] = 255; out[..., 3] = np.clip(r, 0, 1) * 255
        return out
    sq = np.zeros((SQ, SQ, 4), np.float32); sq[:, PADX:PADX + Wp] = a
    pm = sq.copy(); pm[..., :3] *= pm[..., 3:4] / 255          # premultiplied, so edges don't pick up black
    r = cv2.resize(pm, (size, size), interpolation=cv2.INTER_AREA)
    a_ = r[..., 3:4]; r[..., :3] = np.where(a_ > 0, r[..., :3] * 255 / np.maximum(a_, 1e-3), 0)
    return r

# Some models texture stray bits from the wrong part of the body atlas (the
# tauren's mane, the undead's bones): each piece keeps only what lies in a
# sensible band of the body's height; stray bits go to the nearest piece.
BANDS = {'head': (0, 0.42), 'shoulders': (0, 0.6), 'chest': (0, 0.62), 'waist': (0.2, 0.72), 'legs': (0.3, 0.92),
         'feet': (0.5, 1.01), 'wrists': (0.2, 0.75), 'hands': (0.35, 0.92)}
def clean(f):
    lab = np.zeros((Hp, Wp), np.int32); stack = np.stack([f.MS[p] for p in PIECES])
    inside = stack.max(0) > 0.5; lab[inside] = stack.argmax(0)[inside] + 1
    yrel = (np.arange(Hp)[:, None] - f.top) / f.h
    for i, p in enumerate(PIECES):
        lo, hi = BANDS[p]; bad = (lab == i + 1) & ((yrel < lo) | (yrel > hi)); lab[bad] = 0
    for _ in range(200):
        hole = inside & (lab == 0)
        if not hole.any(): break
        g = cv2.dilate(lab.astype(np.float32), np.ones((3, 3), np.uint8)).astype(np.int32)
        lab = np.where(hole, g, lab)
    for i, p in enumerate(PIECES):
        f.MS[p] = cv2.GaussianBlur((lab == i + 1).astype(np.float32), (0, 0), 0.2 * S)

def edge_points(m, n=24, ox=0, oy=0, side=None, scale=1.0, seed=1):
    """n spots spread along a piece's outline (not its underside), as
    fractions of the square texture: flame tongues start there"""
    inside = m > 0.5
    if not inside.any(): return []
    er = cv2.erode(inside.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    edge = inside & ~er
    below = np.zeros_like(inside); below[:-3] = inside[3:]          # piece continues below: an upper or side edge
    keep = edge & below
    ys, xs = np.where(keep if keep.sum() > 20 else edge)
    rng_ = np.random.default_rng(seed)
    order = rng_.permutation(len(xs))
    pts = []
    for i in order:                                                 # spread them out: no two closer than a few px
        x, y = xs[i], ys[i]
        if all((x - px) ** 2 + (y - py) ** 2 > (1.2 * S) ** 2 for px, py in pts): pts.append((x, y))
        if len(pts) >= n: break
    side = side or SQ
    return [((x + ox) / side, (y + oy) / side) for x, y in pts]
def lua_pts(pts): return '{' + ', '.join('%.3f, %.3f' % p for p in pts) + '}'

RACES = ['troll', 'orc', 'scourge', 'tauren', 'human', 'dwarf', 'nightelf', 'gnome', 'skyborne']
lua = ['-- generated by tools/armor/gen_armor_art.py: do not edit by hand',
       '-- figure geometry: fractions of the square figure texture (0..1, from the top-left)',
       'AetherSkins_ArmorData = { figures = {']
for race in RACES:
    for sx in ('male', 'female'):
        key = race + sx
        f = W.Fig(pickle.load(open(f'/tmp/fig_{key}.pkl', 'rb')))
        clean(f)
        masks = [f.MS[p] for p in PIECES]
        write('fig_' + key, to_tex(flat(masks, Hp, Wp)))
        # the approved flames, pre-rendered per piece (gen_flame_books.py): damaged,
        # broken (fuller) and the flare (taller; a bigger square for its reach)
        n1t, n2t = FB.noise_tiles(Hp, Wp)
        books, flares = {}, {}
        for p in PIECES:
            rx, ry, side = FB.rect_for(f.MS[p])
            write('fb_%s_%s' % (key, p), FB.book(f.MS[p], n1t, n2t, (rx, ry, side)))
            write('fb_%s_%s_b' % (key, p), FB.book(f.MS[p], n1t, n2t, (rx, ry, side), 'b'))
            books[p] = ((rx + PADX) / SQ, ry / SQ, side / SQ)
            rx, ry, side = FB.rect_for(f.MS[p], padx=2.6 * S, padup=5.6 * S, paddn=1.6 * S)
            write('fb_%s_%s_f' % (key, p), FB.book(f.MS[p], n1t, n2t, (rx, ry, side), 'f'))
            flares[p] = ((rx + PADX) / SQ, ry / SQ, side / SQ)
        ys, xs = np.where(f.BODY > 0.5)
        fx = lambda x: (x + PADX) / SQ
        fy = lambda y: y / SQ
        lua.append('  %s = { top = %.4f, bottom = %.4f, left = %.4f, right = %.4f, cx = %.4f, lx = %.4f, ly = %.4f, rx = %.4f, ry = %.4f,'
                   % (key, fy(ys.min()), fy(ys.max()), fx(xs.min()), fx(xs.max()), fx(f.cx), fx(f.L[0]), fy(f.L[1]), fx(f.R[0]), fy(f.R[1])))
        lua.append('    books = { ' + ', '.join('%s = { %.4f, %.4f, %.4f }' % ((p,) + books[p]) for p in PIECES) + ' },')
        lua.append('    flares = { ' + ', '.join('%s = { %.4f, %.4f, %.4f }' % ((p,) + flares[p]) for p in PIECES) + ' } },')
        print(key, end=' ', flush=True)
lua.append('}, weapons = {')
print()

# ---- weapons: drawn once at a reference height on a big canvas, then
# cropped to a square; the game places each crop from its anchor
BIG = 1600; H = 66 * S
W.Wp, W.Hp = BIG, BIG
class Ref: pass
ref = Ref(); ref.h = H; ref.cx = BIG / 2; ref.top = BIG / 2; ref.R = (BIG / 2, BIG / 2); ref.L = (BIG / 2, BIG / 2)
ref.BODY = np.zeros((BIG, BIG), np.float32)
AX, AY = BIG / 2, BIG / 2
# kind: where the anchor sits in game. "beside": left of the body
# (x = body left - 0.07 h, y = top + yf * h); "off": the left hand; "back": (cx, top)
WEAPONS = [  # name, fn, kind, yf
    ('staff', W.staff, 'beside', 0.66), ('polearm', W.polearm, 'beside', 0.76), ('sword2h', W.sword2h, 'beside', 0.12),
    ('axe2h', W.axe2h, 'beside', 0.52), ('mace2h', W.mace2h, 'beside', 0.52), ('sword', W.sword1h, 'beside', 0.28),
    ('axe', W.axe1h, 'beside', 0.30), ('mace', W.mace1h, 'beside', 0.30), ('dagger', W.dagger1h, 'beside', 0.36),
    ('fist', W.fist, 'beside', 0.40),
    ('shield', W.shield, 'off', 0), ('offdagger', W.dagger_off, 'off', 0), ('tome', W.tome, 'off', 0), ('orb', W.orb, 'off', 0),
    ('bow', W.bow, 'back', 0), ('crossbow', W.crossbow, 'back', 0), ('gun', W.gun, 'back', 0), ('wand', W.wand, 'back', 0),
    ('thrown', W.thrown, 'back', 0)]
for name, fn, kind, yf in WEAPONS:
    m = fn(ref).astype(np.float32)
    ys, xs = np.where(m > 0.3)
    pad = 3 * S
    x0, x1, y0, y1 = xs.min() - pad, xs.max() + pad, ys.min() - pad, ys.max() + pad
    side = max(x1 - x0, y1 - y0); cxm, cym = (x0 + x1) / 2, (y0 + y1) / 2
    X0, Y0 = int(cxm - side / 2), int(cym - side / 2); side = int(side)
    crop = m[Y0:Y0 + side, X0:X0 + side]
    img = flat([crop], side, side)
    sz = 256
    def sq(a):
        if a.ndim == 2:
            r = cv2.resize(a, (sz, sz), interpolation=cv2.INTER_AREA)
            o = np.zeros((sz, sz, 4), np.float32); o[..., :3] = 255; o[..., 3] = np.clip(r, 0, 1) * 255; return o
        pm = a.copy(); pm[..., :3] *= pm[..., 3:4] / 255
        r = cv2.resize(pm, (sz, sz), interpolation=cv2.INTER_AREA); a_ = r[..., 3:4]
        r[..., :3] = np.where(a_ > 0, r[..., :3] * 255 / np.maximum(a_, 1e-3), 0); return r
    write('wp_' + name, sq(img))
    sz = 256
    # the crop's center from the anchor, and its side, in figure heights
    # its flames: the books cover the whole crop square (the flare's too: a weapon's crop has room)
    n1t, n2t = FB.noise_tiles(side, side)
    for bk, suf in (('n', ''), ('b', '_b'), ('f', '_f')):
        write('fb_w_' + name + suf, FB.book(crop.astype(np.float32), n1t, n2t, (0, 0, side), bk))
    # and the shape's own extent (no padding), for keeping it clear of the minimap
    yy_, xx_ = np.where(m > 0.3)
    lua.append('  %s = { kind = "%s", yf = %.3f, dx = %.4f, dy = %.4f, size = %.4f, ex0 = %.4f, ey0 = %.4f, ex1 = %.4f, ey1 = %.4f },'
               % (name, kind, yf, (X0 + side / 2 - AX) / H, (Y0 + side / 2 - AY) / H, side / H,
                  (xx_.min() - AX) / H, (yy_.min() - AY) / H, (xx_.max() - AX) / H, (yy_.max() - AY) / H))
lua.append('} }')
open(R + 'AetherSkins/AetherSkins_ArmorData.lua', 'w').write('\n'.join(lua) + '\n')

print('done')
