# AetherPack soulbound band, take 2 (user, Dec 8 07:59: "the inner blue ...
# is very difficult to see on some items. how about blue instead of navy?").
# Today's navy band vs blue ones, on dark and bright art and on every
# quality frame (blue-quality items are the hard case: blue frame, blue
# band). Game size (1.6 px per unit) and 4x; placeholder art.
from PIL import Image, ImageDraw
import numpy as np
import pack_bound as PB
F, GOLD, BG, SLOT, GAP, Q = PB.F, PB.GOLD, PB.BG, PB.SLOT, PB.GAP, PB.Q
NAVY_L = (34, 72, 140); AETHER_BLUE = (77, 166, 255); MID_BLUE = (52, 120, 220); DARK = (8, 10, 16)

def art(d, kind, x, y, s, dark):
    if not dark: return PB.icon(d, kind, x, y, s)
    d.rectangle([x, y, x + s, y + s], fill=(18, 16, 20))
    d.ellipse([x + s * .2, y + s * .2, x + s * .8, y + s * .8], fill=(52, 44, 60))
    d.ellipse([x + s * .3, y + s * .26, x + s * .5, y + s * .42], fill=(80, 72, 96))

# kind, quality, dark art, label
ITEMS = [('box', 1, True, 'Plain, dark art'), ('pick', 2, True, 'Green, dark art'),
         ('flask', 3, False, 'Blue item'), ('box', 3, True, 'Blue, dark art'),
         ('pole', 4, False, 'Purple'), ('jar', 1, False, 'Plain, bright art')]

def slot(opt, kind, q, dark, S):
    s = int(SLOT * S); u = S
    im = Image.new('RGB', (s, s), BG); d = ImageDraw.Draw(im)
    art(d, kind, 0, 0, s - 1, dark)
    lw = max(1, round(u)); col = Q[q]
    d.rectangle([0, 0, s - 1, s - 1], outline=col, width=lw)
    def band(c, w, at=lw):
        d.rectangle([at, at, s - 1 - at, s - 1 - at], outline=c, width=max(1, int(w * u)))
    if opt == 'today':  band(NAVY_L, 2.5)
    elif opt == 'B1':   band(AETHER_BLUE, 2.5)
    elif opt == 'B2':   band(MID_BLUE, 2.5)
    elif opt == 'B3':   # a dark gap, then a thin Aether-blue line: reads on any art and next to a blue frame
        band(DARK, 1); band(AETHER_BLUE, 1.5, lw + max(1, int(u)))
    elif opt == 'B4':   # Aether blue with a dark line on its inside edge
        band(AETHER_BLUE, 2); band(DARK, 1, lw + max(1, int(2 * u)))
    return im

OPTS = [('today', 'Today: navy band'),
        ('B1', 'B1  Aether blue band'),
        ('B2', 'B2  Mid blue band'),
        ('B3', 'B3  Dark gap, then a thin Aether-blue line (my pick)'),
        ('B4', 'B4  Aether blue band with a dark inner edge')]

def row(opt, S):
    s = int(SLOT * S); g = int(GAP * S)
    im = Image.new('RGB', (len(ITEMS) * (s + g) + g, s + 2 * g), BG)
    for i, (k, q, dk, _) in enumerate(ITEMS):
        im.paste(slot(opt, k, q, dk, S), (g + i * (s + g), g))
    return im

def sheet(S, path):
    rows = [(lab, row(o, S)) for o, lab in OPTS]
    s = int(SLOT * S); g = int(GAP * S); fs = 14 if S < 3 else 30
    h = sum(r.height + fs + 18 for _, r in rows) + fs + 30
    out = Image.new('RGB', (max(max(r.width for _, r in rows) + 40, 600 if S < 3 else 1500), h), (24, 26, 32)); d = ImageDraw.Draw(out)
    y = 10
    for i, it in enumerate(ITEMS):
        d.text((20 + g + i * (s + g) + s // 2, y), it[3], font=F(9 if S < 3 else 22, 'Regular'), fill=(200, 205, 215), anchor='ma')
    y += fs + 12
    for lab, r in rows:
        d.text((20, y), lab, font=F(fs), fill=GOLD if 'pick' in lab else (235, 235, 235)); y += fs + 12
        out.paste(r, (20, y)); y += r.height + 6
    out.save(path)
sheet(1.6, '/mnt/user-data/outputs/pack_bound_blue_actual.png')
sheet(6.4, '/mnt/user-data/outputs/pack_bound_blue_zoom.png')
print('ok')
