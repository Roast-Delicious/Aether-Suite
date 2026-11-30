# Flat art, Nov 30 (user 14:41-15:10, mockups mock/flat_ring_chev.py and
# mock/aether_logo_ab.py):
#  * the gold chevrons lose their 3D bevel. The files the code already uses
#    (chev3d_<dir>, chev58_<dir>_gold3d, chev80_<dir>_gold3d) now hold look A:
#    a flat gold double chevron, two equal rounded strokes, with a soft dark
#    edge baked in; the dark backings (win_chev_dark, chev58|80_<dir>_dark)
#    are empty now. Same 128x128 canvas and spot as the 3D one.
#  * the minimap ring (ring_plain, ring_day, ring_night) is a flat Aether-blue
#    band: no bevel, no shadow (day and night look the same now).
#  * the Aether logo: the chevron A with a blue orbit passing in front
#    (aether_logo.tga, 256x256).
import struct, sys, math, numpy as np
sys.path.insert(0, '/home/claude/aether-suite/tools')
from PIL import Image, ImageDraw
from mail_art import bleed
MEDIA = '/home/claude/brand/AetherHub/Media/'
GOLD, BLUE, NAVY = (255, 176, 0), (77, 166, 255), (19, 38, 70)
def read(n): return Image.open(MEDIA + n + '.tga').convert('RGBA')
def write(n, im):
    a = np.asarray(im.convert('RGBA')); h, w = a.shape[:2]
    with open(MEDIA + n + '.tga', 'wb') as fh:
        fh.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8)); fh.write(a[::-1][..., [2, 1, 0, 3]].tobytes())
def stroke(d, pts, col, w):
    d.line(pts, fill=col, width=int(w), joint="curve")
    for p in (pts[0], pts[-1]): d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=col)
def flat_chevron(N=128):
    """Look A (mockup flat_ring_chev.py): two equal rounded gold strokes with
    a soft dark edge baked in, pointing up, where the 3D one sat."""
    S2 = 8; M = N * S2
    from PIL import ImageFilter
    size = 0.56 * M; cx, cy = 0.5 * M, 0.40 * M
    h = size * 0.42
    def shape(d, col, w):
        for oy in (-size * 0.18, size * 0.18):
            stroke(d, [(cx - size / 2, cy + oy + h / 2), (cx, cy + oy - h / 2), (cx + size / 2, cy + oy + h / 2)], col, w)
    edge = Image.new('RGBA', (M, M), (0, 0, 0, 0)); shape(ImageDraw.Draw(edge), (0, 0, 0, 150), size * 0.30)
    edge = edge.filter(ImageFilter.GaussianBlur(size * 0.02))
    gold = Image.new('RGBA', (M, M), (0, 0, 0, 0)); shape(ImageDraw.Draw(gold), GOLD + (255,), size * 0.19)
    L = Image.alpha_composite(edge, gold)
    return L.convert('RGBa').resize((N, N), Image.LANCZOS).convert('RGBA')
ROT = {"up": 0, "left": 90, "down": 180, "right": -90}
up = flat_chevron()
for d, deg in ROT.items():
    art = bleed(up.rotate(deg, resample=Image.BICUBIC))
    write('chev3d_' + d, art)
    for s in ('58', '80'): write('chev%s_%s_gold3d' % (s, d), art)
# the dark backings were the 3D look's outline; the flat chevron carries its
# own soft edge, so they become empty (the code still places them)
empty = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
write('win_chev_dark', empty)
for d in ROT:
    for s in ('58', '80'): write('chev%s_%s_dark' % (s, d), empty)
# the ring: same outer edge as before (r 215 of 512), a 13-unit-ish band
N, S = 512, 4
B = N * S
im = Image.new('RGBA', (B, B), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
c = B / 2; ro, ri = 215 * S, 202 * S
dr.ellipse((c - ro, c - ro, c + ro, c + ro), fill=BLUE + (255,))
dr.ellipse((c - ri, c - ri, c + ri, c + ri), fill=(0, 0, 0, 0))
ring = bleed(im.convert('RGBa').resize((N, N), Image.LANCZOS).convert('RGBA'))
for n in ('ring_plain', 'ring_day', 'ring_night'): write(n, ring)
# the logo
def stroke3(d, pts, col, w): stroke(d, pts, col + (255,), w)
def logo(N=256, tilt=-22):
    S2 = 8; M = N * S2
    L = Image.new('RGBA', (M, M), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    c, r = M / 2, M / 2 * 0.96
    d.ellipse((c - r, c - r, c + r, c + r), fill=BLUE + (255,))
    ri = r * 0.93; d.ellipse((c - ri, c - ri, c + ri, c + ri), fill=NAVY + (255,))
    def orbit(front):
        o = Image.new('RGBA', L.size, (0, 0, 0, 0)); od = ImageDraw.Draw(o)
        od.ellipse((c - r * 0.82, c - r * 0.30, c + r * 0.82, c + r * 0.30), outline=BLUE + (255,), width=int(r * 0.06))
        if front: a = np.asarray(o).copy(); a[:int(c), :, 3] = 0; o = Image.fromarray(a)
        return o.rotate(tilt, resample=Image.BICUBIC, center=(c, c))
    L = Image.alpha_composite(L, orbit(False)); d = ImageDraw.Draw(L)
    w = r * 0.16
    stroke3(d, [(c - r * 0.48, c + r * 0.50), (c, c - r * 0.52), (c + r * 0.48, c + r * 0.50)], GOLD, w)
    stroke3(d, [(c - r * 0.22, c + r * 0.30), (c, c + r * 0.06), (c + r * 0.22, c + r * 0.30)], GOLD, w * 0.85)
    L = Image.alpha_composite(L, orbit(True))
    return bleed(L.convert('RGBa').resize((N, N), Image.LANCZOS).convert('RGBA'))
write('aether_logo', logo())
# a soft round shadow for the Hub's crest
sh = Image.new('L', (128, 128), 0); ImageDraw.Draw(sh).ellipse((14, 14, 114, 114), fill=255)
from PIL import ImageFilter
sh = sh.filter(ImageFilter.GaussianBlur(9))
shim = Image.new('RGBA', (128, 128), (0, 0, 0, 0)); shim.putalpha(sh)
write('crest_shadow', shim)
print("ok")
