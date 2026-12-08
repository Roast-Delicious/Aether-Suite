# AetherPack: a shade for items you locked (user, Dec 8 04:39-04:40: "I like
# the gold padlock, but shading would help too"), next to the soulbound look
# they picked (A: navy band inside the quality frame). Game size (1.6 px per
# unit) and 4x; placeholder art.
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import pack_bound as PB
R = '/home/claude/aether-suite/'
F = PB.F; GOLD = PB.GOLD; BG = PB.BG; SLOT = PB.SLOT; GAP = PB.GAP
LOCK = Image.open(R + 'mock/out_pack_lockbadge_tex.png').convert('RGBA')
# kind, quality, bound, locked, label
ITEMS = [('jar', 1, True, True, 'Locked, bound'),
         ('pick', 2, True, True, 'Locked, bound green'),
         ('spool', 2, False, True, 'Locked, not bound'),
         ('pole', 4, True, False, 'Bound only'),
         ('bread', 1, False, False, 'Plain')]

def slot(opt, kind, q, bound, locked, S):
    im = PB.slot('A', kind, q, bound, False, S)          # the picked soulbound look
    s = im.width; u = S
    if locked and opt != 'today':
        arr = np.asarray(im).astype(np.float32)
        lw = max(1, round(u)); band = int(2.5 * u) + lw if bound else lw * 2
        inner = arr[band:s - band, band:s - band]
        if opt == 'L1':      # soft gold wash over the art
            inner[..., :3] = inner[..., :3] * 0.78 + np.array(GOLD) * 0.22
        elif opt == 'L2':    # art dimmed a little
            inner[..., :3] = inner[..., :3] * 0.6
        elif opt == 'L3':    # gold glow in from the edges
            h, w = inner.shape[:2]
            yy, xx = np.mgrid[0:h, 0:w]
            e = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) / (7 * u)
            a = (np.clip(1 - e, 0, 1) ** 1.6 * 0.55)[..., None]
            inner[..., :3] = inner[..., :3] * (1 - a) + np.array(GOLD) * a
        im = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
        if opt == 'L4':      # a thin gold line just inside (inside the navy band if bound)
            d = ImageDraw.Draw(im)
            d.rectangle([band, band, s - 1 - band, s - 1 - band], outline=GOLD, width=max(1, int(u)))
    if locked:               # the padlock, top left (as built: 13 units at +2,-2)
        b = int(13 * u); o = int(2 * u)
        im.alpha_composite(LOCK.resize((b, b), Image.LANCZOS), (o, o))
    return im

OPTS = [('today', 'Today: padlock only'),
        ('L1', 'L1  Soft gold wash over the art (my pick)'),
        ('L2', 'L2  Art dimmed a little'),
        ('L3', 'L3  Gold glow in from the edges'),
        ('L4', 'L4  A thin gold line just inside the frame')]

def row(opt, S):
    s = int(SLOT * S); g = int(GAP * S)
    im = Image.new('RGB', (len(ITEMS) * (s + g) + g, s + 2 * g), BG)
    for i, (k, q, b, l, _) in enumerate(ITEMS):
        im.paste(slot(opt, k, q, b, l, S).convert('RGB'), (g + i * (s + g), g))
    return im

def sheet(S, path):
    rows = [(lab, row(o, S)) for o, lab in OPTS]
    s = int(SLOT * S); g = int(GAP * S)
    fs = 14 if S < 3 else 30
    h = sum(r.height + fs + 18 for _, r in rows) + fs + 30
    out = Image.new('RGB', (max(max(r.width for _, r in rows) + 40, 560 if S < 3 else 1250), h), (24, 26, 32)); d = ImageDraw.Draw(out)
    y = 10
    for i, it in enumerate(ITEMS):
        d.text((20 + g + i * (s + g) + s // 2, y), it[4], font=F(9 if S < 3 else 24, 'Regular'), fill=(200, 205, 215), anchor='ma')
    y += fs + 12
    for lab, r in rows:
        d.text((20, y), lab, font=F(fs), fill=GOLD if 'pick' in lab else (235, 235, 235)); y += fs + 12
        out.paste(r, (20, y)); y += r.height + 6
    out.save(path)
sheet(1.6, '/mnt/user-data/outputs/pack_lockshade_actual.png')
sheet(6.4, '/mnt/user-data/outputs/pack_lockshade_zoom.png')
print('ok')
