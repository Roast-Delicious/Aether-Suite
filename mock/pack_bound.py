# AetherPack: soulbound and unusable items (user, Dec 8 04:30: "can soulbound
# items show up with a navy highlight, border or slot, unusable - reddish, so
# forth? Let's see some mockups"). Slots as built: 37 units, a 1-unit frame
# in the quality color (silver for plain) with a fainter line inside it.
# Shown at the user's game size (1.6 px per unit) and 4x. Item art is a
# placeholder (Blizzard's icons show in game).
from PIL import Image, ImageDraw, ImageFont
import numpy as np
def icon(d, kind, x, y, s):
    """Placeholder item art (the same as mock/vendor.py's); Blizzard's icons show in game."""
    cols = {'sack': (196, 170, 120), 'jar': (190, 90, 50), 'flask': (120, 180, 230), 'bread': (200, 140, 70), 'pole': (150, 110, 70),
            'bandage': (230, 225, 210), 'box': (110, 100, 90), 'spool': (220, 210, 180), 'pick': (170, 190, 210)}
    c = cols[kind]; d.rectangle([x, y, x + s, y + s], fill=(40, 34, 30))
    d.ellipse([x + s * .2, y + s * .2, x + s * .8, y + s * .8], fill=c)
    d.ellipse([x + s * .3, y + s * .26, x + s * .5, y + s * .42], fill=tuple(min(255, v + 50) for v in c))
R = '/home/claude/aether-suite/'
F = lambda n, w='SemiBold': ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-' + w + '.ttf', n)
GOLD = (255, 176, 0); NAVY = (18, 40, 84); NAVY_L = (34, 72, 140); RED = (232, 72, 64); SILVER = (199, 204, 214)
Q = {0: SILVER, 1: SILVER, 2: (30, 255, 0), 3: (0, 112, 221), 4: (163, 53, 238)}
BG = (13, 16, 24)
# kind, quality, bound, unusable, label
ITEMS = [('pick', 2, True, False, 'Bound, green'),
         ('box', 3, True, True, 'Bound, can\'t use'),
         ('spool', 2, False, False, 'Not bound'),
         ('jar', 1, True, False, 'Bound, plain'),
         ('flask', 2, False, True, 'Not bound, can\'t use'),
         ('pole', 4, True, False, 'Bound, purple'),
         ('bread', 1, False, False, 'Plain')]
SLOT = 37; GAP = 4

def slot(opt, kind, q, bound, unusable, S):
    s = int(SLOT * S)
    im = Image.new('RGBA', (s, s), BG + (255,)); d = ImageDraw.Draw(im)
    u = S                                    # one UI unit in px
    inset = 0
    if opt == 'B' and (bound or unusable):   # navy (or red) mat around a smaller icon
        mat = (70, 20, 22) if unusable else NAVY
        d.rectangle([0, 0, s - 1, s - 1], fill=mat)
        inset = int(4 * u)
    icon(d, kind, inset, inset, s - 1 - 2 * inset)
    arr = np.asarray(im).astype(np.float32)
    if unusable and opt in ('A', 'C', 'D'):  # red tint over the art
        if opt == 'C':
            arr[..., :3] = arr[..., :3] * 0.6 + np.array(RED) * 0.4
        else:
            arr[..., 1] *= 0.35; arr[..., 2] *= 0.35
    if unusable and opt == 'B':
        a = arr[int(4 * u):s - int(4 * u), int(4 * u):s - int(4 * u)]
        a[..., 1] *= 0.45; a[..., 2] *= 0.45
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    col = Q[q]
    lw = max(1, round(u))
    d.rectangle([0, 0, s - 1, s - 1], outline=col, width=lw)                 # the quality line
    if opt == 'A' and bound:                                                 # navy band inside it
        d.rectangle([lw, lw, s - 1 - lw, s - 1 - lw], outline=NAVY_L, width=int(2.5 * u))
    else:
        inner = tuple(int(c * 0.55 + BG[i] * 0.45) for i, c in enumerate(col))
        d.rectangle([lw, lw, s - 1 - lw, s - 1 - lw], outline=inner, width=lw)
    if opt == 'C' and bound:                                                 # navy corner tab
        t = int(11 * u)
        d.polygon([(lw, s - 1 - lw), (lw + t, s - 1 - lw), (lw, s - 1 - lw - t)], fill=NAVY_L)
        d.line([(lw + t, s - 1 - lw), (lw, s - 1 - lw - t)], fill=GOLD, width=max(1, int(u)))
    if opt == 'D':
        if bound:                                                            # navy bar along the bottom
            d.rectangle([lw, s - 1 - lw - int(4 * u), s - 1 - lw, s - 1 - lw], fill=NAVY_L)
        if unusable:                                                         # and a red X, bottom right
            r = int(5 * u); cx, cy = s - lw - r - int(2 * u), lw + r + int(2 * u)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(60, 14, 14))
            k = int(2.4 * u)
            d.line([(cx - k, cy - k), (cx + k, cy + k)], fill=RED, width=max(1, int(1.4 * u)))
            d.line([(cx - k, cy + k), (cx + k, cy - k)], fill=RED, width=max(1, int(1.4 * u)))
    return im

OPTS = [('today', 'Today'),
        ('A', 'A  Navy band inside the quality frame; can\'t use: art tinted red (my pick)'),
        ('B', 'B  Navy slot (the art sits on a navy mat); can\'t use: red mat'),
        ('C', 'C  Navy corner tab with a gold edge; can\'t use: red wash'),
        ('D', 'D  Navy bar along the bottom; can\'t use: a small red X')]

def row(opt, S):
    s = int(SLOT * S); g = int(GAP * S)
    W = len(ITEMS) * (s + g) + g; H = s + 2 * g
    im = Image.new('RGB', (W, H), BG)
    for i, (k, q, b, u, _) in enumerate(ITEMS):
        im.paste(slot(opt if opt != 'today' else 'X', k, q, b if opt != 'today' else False, u if opt != 'today' else False, S).convert('RGB'), (g + i * (s + g), g))
    return im

def sheet(S, path):
    rows = [(lab, row(o, S)) for o, lab in OPTS]
    s = int(SLOT * S); g = int(GAP * S)
    fs = 14 if S < 3 else 30
    w = max(r.width for _, r in rows) + 40
    lab_h = fs + 12
    legend = int(fs * 1.0) + 8
    h = sum(r.height + lab_h for _, r in rows) + legend + 30
    out = Image.new('RGB', (max(w, 700 if S < 3 else 1400), h), (24, 26, 32)); d = ImageDraw.Draw(out)
    y = 10
    for i, (_, _, _, _, lab) in enumerate(ITEMS):
        d.text((20 + g + i * (s + g) + s // 2, y), lab, font=F(max(9, fs - 4) if S >= 3 else 9, 'Regular'), fill=(200, 205, 215), anchor='ma')
    y += legend
    for lab, r in rows:
        d.text((20, y), lab, font=F(fs), fill=GOLD if 'pick' in lab else (235, 235, 235)); y += lab_h
        out.paste(r, (20, y)); y += r.height + 6
    out.save(path)
sheet(1.6, '/mnt/user-data/outputs/pack_bound_actual.png')
sheet(6.4, '/mnt/user-data/outputs/pack_bound_zoom.png')
print('ok')
