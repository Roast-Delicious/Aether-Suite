# Dec 22 14:32: "I want the gap that exists between the mana bar and portrait
# to exist, and follow the shape of the circle, between the HP bar and the
# portrait" (not running behind it). In the art, the health bar's background
# follows the circle (gapR = R + 3), but its outline and its fill end on a
# straight line at P0; the mana bar's outline follows the circle. Here the
# health bar's outline and fill end on the circle too, a gap of 3 units from
# the crest like the mana bar's (its true geometry: your crest R 40, the bar
# 4.5 above to 6.5 below its centre, so the curve is gentle there). With the
# water ring on the target, the class medallions on the ring's outer side and
# the outline in the water ring's highlight blue.
#   python3 mock/hp_gap_follows.py <shot> <outdir>
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
SHOT, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
FT = ImageFont.truetype(os.path.join(HERE, '..', 'AetherHub', 'Media', 'Fonts', 'FiraSans-Bold.ttf'), 22)
shot = Image.open(SHOT).convert('RGB')
src = open(os.path.join(HERE, 'target_water_ring.py')).read().split('\nring = crests(shot)')[0]
ns = {'__file__': os.path.join(HERE, 'target_water_ring.py')}; argv = sys.argv; sys.argv = ['x', SHOT, OUT]; exec(src, ns); sys.argv = argv
LINE = (72, 128, 179)                       # the water ring's highlight blue
GAPC = np.array([21, 22, 19.])              # the capsule's dark, in the gap
# crest centre (screen), px per unit, side, the health bar's top and height (units from the crest centre), R
BARS = [((937.9, 1203.1), 1.369, +1, -4.5, 11, 40),
        ((1621.3, 1204.0), 1.369, -1, -4.5, 11, 40),
        ((1561.7, 1330.0), 1.369 * 37.5 / 50.6 * 40 / 29, -1, 0.0, 10, 29)]

def hp_end(img):
    a = np.asarray(img).astype(float).copy()
    for (cx, cy), s, side, top, h, R in BARS:
        gap = R + 3
        ro = R * 37 / 40                                              # the water ring's visible edge (37 of 40 units)
        cols = [int(round(cx + side * k * s)) for k in np.arange(gap + 4, gap + 9, 0.5)]   # the bar's inside, left of the text
        xs = int(round(cx + side * (gap + 10) * s))
        for y in range(int(cy + (top - 2.5) * s), int(cy + (top + h + 2.5) * s) + 1):
            dy = (y - cy) / s
            p = a[y, xs]
            line = p[2] > 90 and p[2] > p[0] * 1.6                    # one of the bar's own outline rows
            bar = (top <= dy <= top + h) and not line
            if not (line or bar): continue
            edge = math.sqrt(max(ro * ro - dy * dy, 0)) * s + 1.0     # past the crest's water ring
            end = math.sqrt(gap * gap - dy * dy) * s                  # the bar's end: on the circle
            if bar:
                px = np.array([a[y, c] for c in cols]); lum = px.mean(1); ok = px[lum < 150]
                inside = np.median(ok if len(ok) else px, 0)
            for k in range(int(edge) - 1, int((gap + 10) * s)):
                x = int(round(cx + side * k))
                if math.hypot(x - cx, y - cy) < edge - 0.5: continue
                if k < end - 0.5: a[y, x] = GAPC                       # the gap
                elif line: a[y, x] = p                                  # its outline's top and bottom reach the end
                elif k < end + 1.3: a[y, x] = LINE                      # the outline's end
                else: a[y, x] = inside                                  # the bar
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

prop = hp_end(ns['outline'](ns['crests'](shot), LINE))
V = [("Now (in game)", shot), ("Proposed: the health bar's gap follows the circle like the mana bar's", prop)]
rows = []
for title, v in V:
    real = v.crop((870, 1150, 1690, 1390))
    z1 = v.crop((950, 1165, 1070, 1245)).resize((480, 320), Image.LANCZOS)
    z2 = v.crop((1490, 1165, 1610, 1245)).resize((480, 320), Image.LANCZOS)
    r = Image.new('RGB', (z1.width + z2.width + 10, 40 + real.height + 10 + 320), (14, 16, 20))
    ImageDraw.Draw(r).text((10, 8), title, font=FT, fill=(250, 214, 110))
    r.paste(real, (0, 40)); r.paste(z1, (0, 50 + real.height)); r.paste(z2, (490, 50 + real.height))
    rows.append(r)
sheet = Image.new('RGB', (rows[0].width, sum(r.height + 14 for r in rows)), (14, 16, 20)); y = 0
for r in rows: sheet.paste(r, (0, y)); y += r.height + 14
sheet.save(os.path.join(OUT, 'hp_gap_follows.png')); print('ok', sheet.size)
