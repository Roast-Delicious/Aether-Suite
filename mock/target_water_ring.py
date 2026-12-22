# Dec 22 14:23: "why don't we have the same water indicator for the target?
# ... the sides and centering will match better" and "the blue line around
# the bars ... should match the threat indicator water circle, unless it
# reads too dark around the black name background, or is too close to the
# mana bar". On the 13:40 screenshot (self targeted, so the target's crest
# can borrow your own crest as-is): the target and target-of-target crests
# take your crest's water ring (same geometry: face to 0.80 R, the ring
# outside); the class medallions on the ring's outer side (15% larger than
# B), the pet's face on the bar side; the bars' outline now / the ring's
# light tone / the ring's mean tone.
#   python3 mock/target_water_ring.py <shot> <outdir>
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import gen_medal_art as G
SHOT, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
FT = ImageFont.truetype(os.path.join(HERE, '..', 'AetherHub', 'Media', 'Fonts', 'FiraSans-Bold.ttf'), 22)
GOLD = (1.0, 0.69, 0.0); DARK = (0.07, 0.07, 0.09)
A = G.make()
shot = Image.open(SHOT).convert('RGB')
src = open(os.path.join(HERE, 'medal_on_ring.py')).read().split('\ndef variant')[0]
ns = {'__file__': os.path.join(HERE, 'medal_on_ring.py')}; argv = sys.argv; sys.argv = ['x', SHOT, OUT]; exec(src, ns); sys.argv = argv
move = ns['move']

def tint(im, col):
    a = np.asarray(im).astype(float) / 255
    return np.dstack([a[..., :3] * col, a[..., 3:]]) if col else a
def stack(layers):
    out = np.zeros((G.N, G.N, 4))
    for l in layers:
        a = l[..., 3:]; out[..., :3] = out[..., :3] * (1 - a) + l[..., :3] * a; out[..., 3:] = out[..., 3:] + a * (1 - out[..., 3:])
    return Image.fromarray((out * 255).clip(0, 255).astype(np.uint8), 'RGBA')
MEDAL = stack([tint(A['medal_shadow'], (0, 0, 0)), tint(A['medal_rim'], GOLD), tint(A['medal_face'], None),
               tint(A['medal_glyphshadow_hunter'], (0, 0, 0)), tint(A['class_hunter'], GOLD)])
FACE = stack([tint(A['medal_shadow'], (0, 0, 0)), tint(A['medal_rim'], GOLD), tint(A['face_disc'], GOLD),
              tint(A['face_happy'], DARK), tint(A['face_gloss'], (1, 1, 1))])

PC, PRF, PRO = (937.9, 1203.1), 43.4, 50.6           # your crest: centre, face line, ring's outer edge
TC, TOT, PET = (1621.3, 1204.0), (1561.7, 1330.0), (996.5, 1327.8)
SMALL = 37.5 / PRO                                    # the small crests (pet size), of yours

def paste_crest(img, centre, k):
    """your crest (ring, face, level hex) onto another crest, scaled by k"""
    R = 58
    box = (int(PC[0] - R), int(PC[1] - R), int(PC[0] + R), int(PC[1] + R + 16))
    c = img.crop(box)
    m = Image.new('L', c.size, 0); d = ImageDraw.Draw(m)
    d.ellipse([R - (PRO + 3), R - (PRO + 3), R + PRO + 3, R + PRO + 3], fill=255)
    d.polygon([(R - 15, R + 38), (R + 15, R + 38), (R + 15, R + 72), (R - 15, R + 72)], fill=255)   # the level hex
    m = m.filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(1))
    if k != 1: c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS); m = m.resize(c.size, Image.LANCZOS)
    img.paste(c, (int(round(centre[0] - R * k)), int(round(centre[1] - R * k))), m)

def crests(base):
    img = base.copy()
    paste_crest(img, TC, 1.0); paste_crest(img, TOT, SMALL)
    a = np.asarray(img).copy()
    # take away every old medallion: yours, the pet's, the target's own (left), the copies the paste brought (right)
    olds = [(PC, PRF, PRO, (991.3, 1205.0), 12.5, +1), (PET, 30.1, 37.5, (1036.0, 1328.0), 10.0, +1),
            (TC, PRF, PRO, (1568.0, 1203.8), 12.5, -1), (TC, PRF, PRO, (TC[0] + 53.4, 1205.9), 12.5, +1),
            (TOT, PRF * SMALL, PRO * SMALL, (1524.0, 1328.0), 9.8, -1), (TOT, PRF * SMALL, PRO * SMALL, (TOT[0] + 53.4 * SMALL, 1331.4), 9.3, +1)]
    for (c, rf, ro, m, r, side) in olds:
        move(a, (c, rf, ro, m, r + 3.5, side), 0.01)
    img = Image.fromarray(a)
    # the new ones: class on the ring's outer side, the pet's face on the bar side
    def put(im, x, y, dia):
        s = im.resize((int(round(dia)),) * 2, Image.LANCZOS); img.paste(s, (int(round(x - s.width / 2)), int(round(y - s.height / 2))), s)
    dmid = (PRF + PRO) / 2
    put(MEDAL, PC[0] - dmid, PC[1] + 1.9, 2 * 12.5 * 0.85 * 1.15)
    put(MEDAL, TC[0] + dmid, TC[1] + 1.9, 2 * 12.5 * 0.85 * 1.15)
    put(MEDAL, TOT[0] + dmid * SMALL, TOT[1] + 1.4, 2 * 9.3 * 0.85 * 1.15)
    put(FACE, PET[0] + (30.1 + 37.5) / 2, PET[1], 2 * 10.0 * 0.85)
    return img

def outline(img, col):
    """the bars' outline (thin, bright sky blue) in another color"""
    if col is None: return img
    a = np.asarray(img).astype(float)
    box = (870, 1150, 1690, 1390)
    seg = a[box[1]:box[3], box[0]:box[2]]
    r, g, b = seg[..., 0], seg[..., 1], seg[..., 2]
    blue = (b > 110) & (b > r * 1.9) & (g > r * 1.3)
    thick = ndi.binary_dilation(ndi.binary_opening(blue, np.ones((4, 4))), iterations=6)   # the mana bars' fill
    line = blue & ~thick
    al = np.clip((b - 25) / (255 - 25), 0, 1)
    new = np.array([21, 22, 19.]) * (1 - al[..., None]) + np.array(col, float) * al[..., None] * 1.25
    seg[line] = new[line]
    a[box[1]:box[3], box[0]:box[2]] = seg
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

ring = crests(shot)
V = [("Now", shot),
     ("Water ring on the target too; class medallions on the ring's outer side; outline as now", ring),
     ("...and the outline in the ring's light tone", outline(ring, (61, 93, 114))),
     ("...or in the ring's mean tone (darker)", outline(ring, (41, 58, 71)))]
rows = []
for title, v in V:
    real = v.crop((870, 1150, 1690, 1390))
    z1 = v.crop((878, 1150, 1100, 1260)).resize((444, 220), Image.LANCZOS)
    z2 = v.crop((1460, 1150, 1690, 1260)).resize((460, 220), Image.LANCZOS)
    w = max(real.width, z1.width + z2.width + 10)
    r = Image.new('RGB', (w, 40 + real.height + 10 + 220), (14, 16, 20))
    ImageDraw.Draw(r).text((10, 8), title, font=FT, fill=(250, 214, 110))
    r.paste(real, (0, 40)); r.paste(z1, (0, 50 + real.height)); r.paste(z2, (z1.width + 10, 50 + real.height))
    rows.append(r)
sheet = Image.new('RGB', (max(r.width for r in rows), sum(r.height + 14 for r in rows)), (14, 16, 20)); y = 0
for r in rows: sheet.paste(r, (0, y)); y += r.height + 14
sheet.save(os.path.join(OUT, 'target_water_ring.png')); print('ok', sheet.size)
