# Dec 22 14:26: "look at how the mana bar follows the circle of the portrait
# frame. the HP bar does not - it should". Both bars stop 3 units short of
# the crest (gapR = R + 3) on the same circle, but the health bar sits level
# with the crest's centre, where that circle runs straight up and down, so
# its end looks straight; the mana bar sits lower, where it curves. Proposal:
# the bars tuck under the ring, so the ring is every bar's end and each one
# follows the circle exactly. On top of mock/target_water_ring.py's crests.
#   python3 mock/bars_under_ring.py <shot> <outdir>
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
SHOT, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
FT = ImageFont.truetype(os.path.join(HERE, '..', 'AetherHub', 'Media', 'Fonts', 'FiraSans-Bold.ttf'), 22)
shot = Image.open(SHOT).convert('RGB')
src = open(os.path.join(HERE, 'target_water_ring.py')).read().split('\nring = crests(shot)')[0]
ns = {'__file__': os.path.join(HERE, 'target_water_ring.py')}; argv = sys.argv; sys.argv = ['x', SHOT, OUT]; exec(src, ns); sys.argv = argv
ring = ns['crests'](shot)
S = 1.369                                   # screen px per frame unit (your crest: R 40 units)
K = 37.5 / 50.6                             # the small crests, of yours
# crest centre, its radius on screen, the side the bars go
CRESTS = [((937.9, 1203.1), 40 * S, +1), ((1621.3, 1204.0), 40 * S, -1),
          ((996.5, 1327.8), 40 * S * K, +1), ((1561.7, 1330.0), 40 * S * K, -1)]

def env(p):                                  # the ground behind the frames (greenish)
    r, g, b = p
    return r > 75 and g > r * 0.95 and b < g * 0.88

def tuck(img):
    a = np.asarray(img).copy()
    for (cx, cy), Rs, side in CRESTS:
        stop = Rs + 3 * S * (1 if Rs > 50 else K) + 4       # past where the bars stopped
        xs = int(round(cx + side * (stop + 3)))             # copy the bars from here
        for y in range(int(cy - Rs), int(cy + Rs) + 1):
            if env(a[y, xs]): continue                      # no bar on this row
            dy = y - cy
            if abs(dy) >= Rs: continue
            edge = cx + side * math.sqrt(Rs * Rs - dy * dy)
            lo, hi = sorted((int(round(edge)), xs))
            for x in range(lo, hi):
                inside = math.hypot(x - cx, y - cy) < Rs - 0.5
                if not inside: a[y, x] = a[y, xs]
    return Image.fromarray(a)

tucked = tuck(ring)
# Dec 22 14:29: the outline between today's sky blue and the ring's light
# tone, matched to the water ring's highlights: (72, 128, 179) (its blue
# pixels' top 5%; the midpoint of the two is (69, 136, 184))
hl = ns['outline'](tucked, (72, 128, 179))
V = [("Now: the bars stop short of the ring", ring), ("Tucked under the ring: the ring is every bar's end", tucked),
     ("...and the outline in the water ring's highlight blue", hl)]
rows = []
for title, v in V:
    real = v.crop((870, 1150, 1690, 1390))
    z1 = v.crop((940, 1160, 1080, 1250)).resize((420, 270), Image.LANCZOS)
    z2 = v.crop((1480, 1160, 1620, 1250)).resize((420, 270), Image.LANCZOS)
    z3 = v.crop((1000, 1290, 1090, 1370)).resize((270, 240), Image.LANCZOS)
    r = Image.new('RGB', (max(real.width, z1.width + z2.width + 10), 40 + real.height + 10 + 270), (14, 16, 20))
    ImageDraw.Draw(r).text((10, 8), title, font=FT, fill=(250, 214, 110))
    r.paste(real, (0, 40)); r.paste(z1, (0, 50 + real.height)); r.paste(z2, (430, 50 + real.height))
    rows.append(r)
sheet = Image.new('RGB', (max(r.width for r in rows), sum(r.height + 14 for r in rows)), (14, 16, 20)); y = 0
for r in rows: sheet.paste(r, (0, y)); y += r.height + 14
sheet.save(os.path.join(OUT, 'bars_under_ring.png')); print('ok', sheet.size)
