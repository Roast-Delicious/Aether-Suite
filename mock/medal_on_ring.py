# User Dec 22 13:46: "what if we centered both the class and pet happiness
# indicators on their respective sides of the black/threat ring, not the
# outer edge of the circle?" The medallion sits at R-1 (the crest's outer
# edge, over the bar's start); here it slides in to the middle of the ring
# band (between the gold face line and the outer edge), on your frame, your
# pet's, the target's and the target-of-target's. Measured on the user's
# 13:40 screenshot (2560x1600; self targeted). B: the same, 15% smaller.
#   python3 mock/medal_on_ring.py <shot> <outdir>
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
SHOT, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
FT = ImageFont.truetype(os.path.join(HERE, '..', 'AetherHub', 'Media', 'Fonts', 'FiraSans-Bold.ttf'), 26)
im = Image.open(SHOT).convert('RGB')
# crest centre, face (gold) radius, outer radius, medallion centre, medallion radius, side (+1 right, -1 left)
CRESTS = [((937.9, 1203.1), 43.4, 50.6, (991.3, 1205.0), 12.5, +1),    # you
          ((1621.3, 1204.0), 36.8, 49.5, (1568.0, 1203.8), 12.5, -1),  # target (you, mirrored)
          ((996.5, 1327.8), 30.1, 37.5, (1036.0, 1328.0), 10.0, +1),   # Johnson
          ((1561.7, 1330.0), 26.3, 34.6, (1524.0, 1328.0), 9.8, -1)]   # target of target


def move(a, crest, scale):
    (cx, cy), rf, ro, (mx, my), r, side = crest
    src = Image.fromarray(a)
    cut = int(math.ceil(r + 2))
    disc = src.crop((int(mx - r), int(my - r), int(mx + r) + 1, int(my + r) + 1))
    # fill the old spot: inside the crest, its own ring turned 35 deg (away
    # from the bars); outside, the bar's frame carried in from further out
    rot = np.asarray(src.rotate(35 * side, center=(cx, cy), resample=Image.BICUBIC))
    for y in range(int(my - cut), int(my + cut) + 1):
        for x in range(int(mx - cut), int(mx + cut) + 1):
            if (x - mx) ** 2 + (y - my) ** 2 > cut * cut: continue
            if math.hypot(x - cx, y - cy) <= ro + 1.5: a[y, x] = rot[y, x]
            else: a[y, x] = a[y, int(mx + side * (cut + 2))]
    d = (rf + ro) / 2                                   # the middle of the ring band
    nx, ny = cx + side * d, my
    rr = r * scale
    dz = disc.resize((int(round(2 * rr)) + 1,) * 2, Image.LANCZOS)
    mk = Image.new('L', dz.size, 0); ImageDraw.Draw(mk).ellipse([0, 0, dz.width - 1, dz.height - 1], fill=255)
    out = Image.fromarray(a); out.paste(dz, (int(round(nx - dz.width / 2)), int(round(ny - dz.height / 2))), mk)
    a[:] = np.asarray(out)


def variant(scale):
    a = np.asarray(im).copy()
    for c in CRESTS: move(a, c, scale)
    return Image.fromarray(a)


V = [("Now: on the outer edge, over the bars' start", im),
     ("A: centred on the ring", variant(1.0)),
     ("B: centred on the ring, 15% smaller", variant(0.85))]
Z = 2
box = (870, 1150, 1690, 1390)                           # all four frames, real size
zb = [(885, 1150, 1045, 1258), (1515, 1150, 1675, 1258), (955, 1286, 1075, 1372), (1490, 1286, 1610, 1372)]
rows = []
for title, v in V:
    real = v.crop(box)
    zs = [v.crop(b).resize(((b[2] - b[0]) * Z, (b[3] - b[1]) * Z), Image.LANCZOS) for b in zb]
    zw = sum(z.width for z in zs) + 30
    w = max(real.width, zw)
    r = Image.new('RGB', (w, 44 + real.height + 10 + max(z.height for z in zs)), (14, 16, 20))
    ImageDraw.Draw(r).text((10, 8), title, font=FT, fill=(250, 214, 110))
    r.paste(real, (0, 44)); x = 0
    for z in zs: r.paste(z, (x, 54 + real.height)); x += z.width + 10
    rows.append(r)
W = max(r.width for r in rows)
sheet = Image.new('RGB', (W, sum(r.height + 18 for r in rows)), (14, 16, 20)); y = 0
for r in rows: sheet.paste(r, (0, y)); y += r.height + 18
sheet.save(os.path.join(OUT, 'medal_on_ring.png')); print('ok', sheet.size)
