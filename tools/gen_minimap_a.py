# Minimap look A (user, Nov 30 17:04: "let's go with A as long as the fine
# gold line is high res"; mockup mock/mm_colors.py): a navy band with a gold
# line on each edge, gold-rimmed buttons, and logo C on the Hub's button.
#  * ring_plain/day/night.tga: 1024x1024 (twice the old size), same geometry
#    (band r 404-430 of 512 = the old 202-215 of 256). Each gold line is
#    5.5 texels: about 2 screen pixels on a 1.0-scale minimap, so it stays crisp.
#  * btn_disc_gold.tga: 128x128 navy disc with a gold rim (minimap buttons).
#  * aether_logo_small.tga: 64x64 logo C (bold A, thicker full orbit) on that
#    disc, for the Hub's minimap button. The Hub crest keeps aether_logo.
import struct, sys, numpy as np
sys.path.insert(0, '/home/claude/aether-suite/tools')
from PIL import Image, ImageDraw
from mail_art import bleed
MEDIA = '/home/claude/brand/AetherHub/Media/'
GOLD, BLUE, NAVY, NAVY2 = (255, 176, 0), (77, 166, 255), (19, 40, 74), (24, 48, 92)

def write(n, im):
    a = np.asarray(im.convert('RGBA')); h, w = a.shape[:2]
    with open(MEDIA + n + '.tga', 'wb') as fh:
        fh.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8))
        fh.write(a[::-1][..., [2, 1, 0, 3]].tobytes())

def disc(d, c, r, col): d.ellipse((c - r, c - r, c + r, c + r), fill=col + (255,))
def down(im, n): return bleed(im.convert('RGBa').resize((n, n), Image.LANCZOS).convert('RGBA'))

# --- the ring
N, S = 1024, 8
B = N * S; c = B / 2
RO, RI, LINE = 430, 404, 5.5
im = Image.new('RGBA', (B, B), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
disc(d, c, RO * S, GOLD)
disc(d, c, (RO - LINE) * S, NAVY2)
disc(d, c, (RI + LINE) * S, GOLD)
d.ellipse((c - RI * S, c - RI * S, c + RI * S, c + RI * S), fill=(0, 0, 0, 0))
ring = down(im, N)
for n in ('ring_plain', 'ring_day', 'ring_night'): write(n, ring)

# --- the gold-rimmed button disc
def gold_disc(n, rim=6 / 128):
    M = n * 16; cc = M / 2; r = M / 2
    L = Image.new('RGBA', (M, M), (0, 0, 0, 0)); dd = ImageDraw.Draw(L)
    disc(dd, cc, r, GOLD); disc(dd, cc, r * (1 - 2 * rim), NAVY)
    return L
write('btn_disc_gold', down(gold_disc(128), 128))

# --- logo C, small, on the gold-rimmed disc
def stroke(d, pts, col, w):
    d.line(pts, fill=col + (255,), width=int(w), joint="curve")
    for p in (pts[0], pts[-1]): d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=col + (255,))
def logo_c(n):
    L = gold_disc(n, rim=4 / 64); M = L.size[0]; cc = M / 2; r = M / 2 * 0.97
    def orbit(front):
        o = Image.new('RGBA', L.size, (0, 0, 0, 0)); od = ImageDraw.Draw(o)
        od.ellipse((cc - r * 0.86, cc - r * 0.32, cc + r * 0.86, cc + r * 0.32), outline=BLUE + (255,), width=int(r * 0.10))
        if front: a = np.asarray(o).copy(); a[:int(cc), :, 3] = 0; o = Image.fromarray(a)
        return o.rotate(-22, resample=Image.BICUBIC, center=(cc, cc))
    L = Image.alpha_composite(L, orbit(False)); d = ImageDraw.Draw(L)
    w = r * 0.20
    stroke(d, [(cc - r * 0.52, cc + r * 0.52), (cc, cc - r * 0.54), (cc + r * 0.52, cc + r * 0.52)], GOLD, w)
    stroke(d, [(cc - r * 0.24, cc + r * 0.32), (cc, cc + r * 0.07), (cc + r * 0.24, cc + r * 0.32)], GOLD, w * 0.85)
    return Image.alpha_composite(L, orbit(True))
# aether_logo_small: removed Dec 9 (nothing loaded it)
print('ok')
