# The Wisp logo (user, Dec 8 15:23-15:29: Wisp C, the orbit lowered to his
# waist, blinks with a squash, a bob, and a glance; Hub crest and minimap
# button). Layers, each the logo's whole square so they line up:
#   wisp_base   navy disc, blue rim, the orbit's back half, two sparkles
#   wisp_body   the gold flame body (moves: bob, squash)
#   wisp_face   eyes and smile, 4 cells across: open, half, shut, open
#   wisp_front  the orbit's front half (over the body)
# 256 px for the Hub crest, 64 px (_small) for the minimap button.
# Drawn from mock/logo_ideas.py, mock/wisp_blink.py, mock/wisp_final.py.
# Run from tools/.
import struct, sys, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '../mock')
import logo_ideas as L, wisp_blink as W, wisp_final   # wisp_final lowers the orbit (dy 0.09)
N = L.N
M = '../AetherHub/Media/'

def write_tga(path, im):
    a = np.array(im.convert('RGBA'))
    h, w = a.shape[:2]
    bgra = a[::-1][..., [2, 1, 0, 3]]
    hdr = struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8)
    with open(path, 'wb') as fh: fh.write(hdr); fh.write(bgra.tobytes())

def layer(kind, open_=1.0):
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    full, c, r = W.body()                       # (reference geometry: c, r)
    if kind == 'base':
        L.disc(d, L.NAVY, L.BLUE)
        im.alpha_composite(L.orbit(im, L.BLUE, front=False))
        d = ImageDraw.Draw(im)
        for (sx, sy, sr) in ((0.80, 0.33, 0.035), (0.20, 0.66, 0.025)):
            L.star(d, N * sx, N * sy, N * sr, L.WHITE)
    elif kind == 'body':
        # the body alone on a clear square (same shape as wisp_blink.body)
        import math
        s_ = r * 0.78
        pts = []
        for k in range(181):
            t = math.radians(k * 2)
            x = math.sin(t) * s_ * 0.62
            y = -math.cos(t) * s_ * 0.62
            if y < 0: y *= 1.0 + 0.9 * (-y / (s_ * 0.62)) ** 1.6
            x += s_ * 0.18 * max(0, -y / s_) ** 2.2
            pts.append((c + x, c + r * 0.12 + y))
        d.polygon(pts, fill=L.GOLD)
    elif kind == 'face':
        W.eyes(im, c, r, open_)
    elif kind == 'front':
        im.alpha_composite(L.orbit(im, L.BLUE, front=True))
    return im

def shrink(im, s):
    return im.resize((s, s), Image.LANCZOS)

for suffix, S in (('', 256), ('_small', 64)):
    write_tga(M + 'wisp_base%s.tga' % suffix, shrink(layer('base'), S))
    write_tga(M + 'wisp_body%s.tga' % suffix, shrink(layer('body'), S))
    write_tga(M + 'wisp_front%s.tga' % suffix, shrink(layer('front'), S))
    sheet = Image.new('RGBA', (S * 4, S), (0, 0, 0, 0))
    for i, o in enumerate((1.0, 0.4, 0.0, 1.0)):
        sheet.paste(shrink(layer('face', o), S), (i * S, 0))
    write_tga(M + 'wisp_face%s.tga' % suffix, sheet)
    print('wisp%s: %d px' % (suffix, S))
