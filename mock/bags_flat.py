# Flat bag-slot art mockup (user Dec 3 08:25): different art per bag type and size.
import math, sys
from PIL import Image, ImageDraw, ImageFont
FD = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-'
def F(n, w='Regular'): return ImageFont.truetype(FD + w + '.ttf', n)

NAVY = (19, 40, 74); BLUE = (77, 166, 255); GOLD = (255, 176, 0)
WHITE = (240, 244, 250); DIM = (150, 165, 190); BG = (14, 18, 26)
TYPE_COL = {
    'bag': GOLD, 'herb': (34, 230, 80), 'enchant': (178, 120, 255),
    'engineer': (150, 200, 230), 'soul': (220, 70, 220), 'mining': (230, 120, 60),
    'quiver': GOLD, 'ammo': GOLD, 'backpack': GOLD,
}
TIERS = ['Small 6-10', 'Medium 12-14', 'Large 16-18', 'Big 20+']
SS = 8
TILE = True   # mockups: navy tile with a blue edge; game art (tools/gen_bag_art.py): plain navy square

def tile(d, n):
    if TILE: d.rounded_rectangle([0, 0, n - 1, n - 1], 3 * SS, fill=NAVY + (255,), outline=BLUE + (255,), width=SS)
    else: d.rectangle([0, 0, n - 1, n - 1], fill=NAVY + (255,))

# ---------- emblems (type marks) ----------
def emblem(d, kind, cx, cy, e, C):
    if kind == 'herb':        # leaf
        d.ellipse([cx - e * .55, cy - e, cx + e * .55, cy + e * .8], fill=C)
        d.line([cx, cy - e * .7, cx, cy + e * 1.1], fill=NAVY, width=max(1, int(e * .16)))
    elif kind == 'enchant':   # four-point sparkle
        pts = []
        for i in range(8):
            a = math.pi / 4 * i - math.pi / 2; rr = e if i % 2 == 0 else e * .3
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
        d.polygon(pts, fill=C)
    elif kind == 'engineer':  # gear
        for i in range(8):
            a = math.pi / 4 * i
            x, y = cx + math.cos(a) * e * .8, cy + math.sin(a) * e * .8
            d.ellipse([x - e * .22, y - e * .22, x + e * .22, y + e * .22], fill=C)
        d.ellipse([cx - e * .75, cy - e * .75, cx + e * .75, cy + e * .75], fill=C)
        d.ellipse([cx - e * .3, cy - e * .3, cx + e * .3, cy + e * .3], fill=NAVY)
    elif kind == 'soul':      # soul shard (gem)
        d.polygon([(cx, cy - e), (cx + e * .65, cy - e * .2), (cx, cy + e), (cx - e * .65, cy - e * .2)], fill=C)
        d.polygon([(cx, cy - e), (cx + e * .65, cy - e * .2), (cx, cy - e * .05)], fill=WHITE)
    elif kind == 'mining':    # pick
        d.line([cx - e * .6, cy + e * .9, cx + e * .45, cy - e * .55], fill=C, width=max(2, int(e * .28)))
        d.arc([cx - e * .5, cy - e * 1.1, cx + e * 1.2, cy + e * .4], 200, 340, fill=C, width=max(2, int(e * .3)))

# ---------- bag silhouettes by size tier ----------
def bag(d, tier, cx, cy, r, C, line=False):
    W = max(2, int(r * .09))
    def rr(box, rad, **k):
        if line: d.rounded_rectangle(box, rad, outline=C, width=W)
        else: d.rounded_rectangle(box, rad, fill=C, **k)
    def cut(xy, w):  # navy detail line (or gold in line art)
        d.line(xy, fill=(C if line else NAVY), width=max(1, int(r * w)))
    if tier == 0:   # drawstring pouch
        if line:
            d.ellipse([cx - r * .75, cy - r * .2, cx + r * .75, cy + r * .9], outline=C, width=W)
            d.polygon([(cx - r * .6, cy - r * .8), (cx + r * .6, cy - r * .8), (cx + r * .28, cy - r * .3), (cx - r * .28, cy - r * .3)], outline=C, width=W)
        else:
            d.ellipse([cx - r * .75, cy - r * .2, cx + r * .75, cy + r * .9], fill=C)
            d.polygon([(cx - r * .6, cy - r * .8), (cx + r * .6, cy - r * .8), (cx + r * .3, cy - r * .2), (cx - r * .3, cy - r * .2)], fill=C)
        cut([cx - r * .38, cy - r * .3, cx + r * .38, cy - r * .3], .12)
        return (cx, cy + r * .35)
    if tier == 1:   # satchel with handle
        d.arc([cx - r * .42, cy - r * .95, cx + r * .42, cy - r * .2], 180, 360, fill=C, width=max(2, int(r * .14)))
        rr([cx - r * .9, cy - r * .5, cx + r * .9, cy + r * .8], r * .22)
        cut([cx - r * .9, cy + r * .02, cx + r * .9, cy + r * .02], .08)
        if line: d.rectangle([cx - r * .14, cy - r * .02, cx + r * .14, cy + r * .2], outline=C, width=W)
        else: d.rectangle([cx - r * .14, cy - r * .02, cx + r * .14, cy + r * .2], fill=NAVY)
        return (cx, cy + r * .15)
    if tier == 2:   # tall bag, rounded flap, side pocket
        rr([cx - r * .78, cy - r * .7, cx + r * .78, cy + r * .9], r * .3)
        d.arc([cx - r * .78, cy - r * 1.25, cx + r * .78, cy + r * .25], 0, 180, fill=(C if line else NAVY), width=max(1, int(r * .1)))
        if line: d.ellipse([cx - r * .1, cy + r * .1, cx + r * .1, cy + r * .3], outline=C, width=W)
        else: d.ellipse([cx - r * .1, cy + r * .1, cx + r * .1, cy + r * .3], fill=NAVY)
        return (cx, cy + r * .1)
    # tier 3: rucksack with top roll and straps
    rr([cx - r * .85, cy - r * .6, cx + r * .85, cy + r * .95], r * .32)
    rr([cx - r * .7, cy - r * .95, cx + r * .7, cy - r * .55], r * .2)
    cut([cx - r * .7, cy - r * .55, cx + r * .7, cy - r * .55], .08)
    for s in (-1, 1): cut([cx + s * r * .42, cy - r * .55, cx + s * r * .42, cy + r * .2], .12)
    if line: d.rounded_rectangle([cx - r * .55, cy + r * .25, cx + r * .55, cy + r * .82], r * .12, outline=C, width=W)
    else: d.rounded_rectangle([cx - r * .55, cy + r * .25, cx + r * .55, cy + r * .82], r * .12, outline=NAVY, width=max(1, int(r * .08)))
    return (cx, cy + r * .175)

def quiver(im, tier, cx, cy, r, C, line=False):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    W = max(2, int(r * .09))
    L = r * (1.15 + .12 * tier)
    box = [cx - r * .34, cy - L * .55, cx + r * .34, cy + L * .8]
    if line: d.rounded_rectangle(box, r * .3, outline=C, width=W)
    else: d.rounded_rectangle(box, r * .3, fill=C)
    d.line([cx - r * .34, cy - L * .3, cx + r * .34, cy - L * .3], fill=(C if line else NAVY), width=max(1, int(r * .08)))
    n = tier + 1
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * r * .2
        top = cy - L * .55 - r * .55
        d.line([x, cy - L * .5, x, top + r * .2], fill=WHITE, width=max(1, int(r * .06)))
        d.polygon([(x, top), (x - r * .12, top + r * .32), (x, top + r * .22), (x + r * .12, top + r * .32)], fill=WHITE)
    lay = lay.rotate(-22, center=(cx, cy), resample=Image.BICUBIC)
    im.alpha_composite(lay)

def ammo(d, tier, cx, cy, r, C, line=False):
    n = tier + 2
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * r * .3
        d.rounded_rectangle([x - r * .1, cy - r * .85, x + r * .1, cy - r * .2], r * .1, fill=WHITE)
    bag(d, 0, cx, cy + r * .1, r * .95, C, line)

def draw(kind, tier, s, style, sel=False):
    n = s * SS; im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    tile(d, n)
    C = TYPE_COL[kind]
    cx, cy, r = n / 2, n / 2 + n * .02, n * .34
    special = kind in ('herb', 'enchant', 'engineer', 'soul', 'mining')
    if style == 'B':    # one shape, emblem big for specials, slot count
        if special: emblem(d, kind, cx, cy - n * .06, n * .3, C)
        elif kind == 'quiver': quiver(im, 1, cx, cy - n * .04, n * .3, C)
        elif kind == 'ammo': ammo(d, 1, cx, cy - n * .02, n * .28, C)
        else: bag(d, 3 if kind == 'backpack' else 1, cx, cy - n * .06, n * .3, C)
        cnt = [10, 14, 16, 20][tier] if kind != 'backpack' else 16
        f = F(int(n * .34), 'Bold'); t = str(cnt)
        d.text((n - n * .08, n - n * .05), t, font=f, fill=WHITE, anchor='rd', stroke_width=int(n * .04), stroke_fill=(0, 0, 0))
    else:
        line = style == 'C'
        body = GOLD if style == 'A' and special else C
        if style == 'A' and special: body = C
        if kind == 'quiver': quiver(im, tier, cx, cy, r, C, line)
        elif kind == 'ammo': ammo(d, tier, cx, cy, r, C, line)
        else:
            t = 3 if kind == 'backpack' else tier
            anchor = bag(d, t, cx, cy, r, body, line)
            if special:
                e = r * .32
                ex, ey = anchor
                if style == 'A':
                    d.ellipse([ex - e * 1.35, ey - e * 1.35, ex + e * 1.35, ey + e * 1.35], fill=NAVY)
                    emblem(d, kind, ex, ey, e, WHITE)
                else:
                    emblem(d, kind, ex, ey, e, C)
    return im.resize((s, s), Image.LANCZOS)


# ---------- round 2 (user 08:58): gold bags, colored marks with a thin navy edge ----------
from PIL import ImageFilter
MARK_COL = {'herb': (34, 230, 80), 'enchant': (214, 222, 236), 'engineer': (120, 190, 240),
            'soul': (225, 215, 255), 'mining': (200, 210, 225), 'reagentR': GOLD, 'flask': (77, 166, 255)}

def mark2(d, kind, cx, cy, e, C):
    if kind == 'herb':        # leaf with a stem and center vein
        lay_pts = []
        for i in range(41):
            t = i / 40 * math.pi
            lay_pts.append((cx + math.sin(t) * e * .55, cy - e * .95 + (1 - math.cos(t)) / 2 * e * 1.7))
        lay_pts += [(cx - math.sin(t) * e * .55, cy - e * .95 + (1 - math.cos(t)) / 2 * e * 1.7) for t in [j / 40 * math.pi for j in range(40, -1, -1)]]
        d.polygon(lay_pts, fill=C)
        d.line([cx, cy - e * .6, cx, cy + e * 1.05], fill=NAVY, width=max(1, int(e * .14)))
    elif kind == 'enchant':   # three sparkles
        for (dx, dy, k) in ((-.32, .2, .78), (.48, -.42, .52), (.5, .55, .36)):
            pts = []
            for i in range(8):
                a = math.pi / 4 * i - math.pi / 2; rr = e * k if i % 2 == 0 else e * k * .28
                pts.append((cx + dx * e + math.cos(a) * rr, cy + dy * e + math.sin(a) * rr))
            d.polygon(pts, fill=C)
    elif kind == 'soul':      # little ghost
        w, top, bot = e * .7, cy - e * .95, cy + e * .85
        d.pieslice([cx - w, top, cx + w, top + w * 2], 180, 360, fill=C)
        d.rectangle([cx - w, top + w, cx + w, bot - e * .2], fill=C)
        n = 3; sw = 2 * w / n
        for i in range(n):
            x0 = cx - w + i * sw
            d.polygon([(x0, bot - e * .25), (x0 + sw, bot - e * .25), (x0 + sw / 2, bot)], fill=C)
        for s in (-1, 1):
            d.ellipse([cx + s * w * .38 - e * .13, top + w * .75, cx + s * w * .38 + e * .13, top + w * .75 + e * .3], fill=NAVY)
    elif kind == 'reagentR':  # the Pack's reagent badge: deep navy disc, gold ring, gold R
        d.ellipse([cx - e, cy - e, cx + e, cy + e], fill=(18, 36, 82), outline=GOLD, width=max(1, int(e * .16)))
        d.text((cx, cy + e * .04), 'R', font=F(int(e * 1.35), 'Bold'), fill=GOLD, anchor='mm')
    elif kind == 'flask':     # round flask: pale glass, blue reagent
        w = max(1, int(e * .14))
        d.rectangle([cx - e * .22, cy - e * 1.0, cx + e * .22, cy - e * .3], fill=(225, 235, 248))
        d.rectangle([cx - e * .32, cy - e * 1.08, cx + e * .32, cy - e * .9], fill=(225, 235, 248))
        d.ellipse([cx - e * .8, cy - e * .55, cx + e * .8, cy + e * 1.05], fill=(225, 235, 248))
        d.chord([cx - e * .62, cy - e * .37, cx + e * .62, cy + e * .87], 10, 170, fill=C)
        d.ellipse([cx - e * .45, cy - e * .3, cx - e * .2, cy - e * .05], fill=(255, 255, 255))
    elif kind == 'mining':
        A = math.radians(40)
        def P(x, y): return (cx + (x * math.cos(A) - y * math.sin(A)) * e, cy + (x * math.sin(A) + y * math.cos(A)) * e)
        d.polygon([P(-.11, -.55), P(.11, -.55), P(.11, 1.0), P(-.11, 1.0)], fill=(150, 95, 55))
        head = [P(-1.0, -.35), P(-.55, -.72), P(0, -.85), P(.55, -.72), P(1.0, -.35), P(.5, -.52), P(0, -.58), P(-.5, -.52)]
        d.polygon(head, fill=C)
    else:
        emblem(d, kind, cx, cy, e, C)

def recenter(lay, about):
    # move the drawn mark so the middle of its real outline sits on 'about'
    bb = lay.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox()
    if not bb or about is None: return lay
    dx = round(about[0] - (bb[0] + bb[2]) / 2); dy = round(about[1] - (bb[1] + bb[3]) / 2)
    out = Image.new('RGBA', lay.size, (0, 0, 0, 0)); out.paste(lay, (dx, dy)); return out

def edged(im, fn, edge, rot=0, about=None):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); fn(ImageDraw.Draw(lay))
    if rot: lay = lay.rotate(rot, center=about, resample=Image.BICUBIC)
    lay = recenter(lay, about)
    a = lay.split()[3]
    rim = Image.new('RGBA', im.size, NAVY + (255,)); rim.putalpha(a.filter(ImageFilter.MaxFilter(edge)))
    im.alpha_composite(rim); im.alpha_composite(lay)

def bullet(d, x, y, L, Wd):
    d.rounded_rectangle([x - Wd / 2, y - L * .5, x + Wd / 2, y + L * .5], Wd * .25, fill=(150, 156, 166))
    d.pieslice([x - Wd / 2, y - L * .5 - Wd * .55, x + Wd / 2, y - L * .5 + Wd * .55], 180, 360, fill=(190, 195, 204))
    d.line([x - Wd / 2, y + L * .3, x + Wd / 2, y + L * .3], fill=(96, 102, 114), width=max(1, int(Wd * .18)))

def draw2(kind, tier, s):
    n = s * SS; im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    tile(d, n)
    cx, cy, r = n / 2, n / 2 + n * .02, n * .34
    E = max(3, int(n * .045)) | 1
    if kind == 'quiver':
        quiver(im, tier, cx, cy, r, GOLD); return im.resize((s, s), Image.LANCZOS)
    if kind == 'ammo':
        bag(d, 0, cx, cy, r, GOLD)
        k = tier + 1; Wd = r * (.16 if k <= 2 else .135); L = Wd * 3.3
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        bx, by = cx, cy + r * .35
        for i in range(k):
            bullet(ld, bx + (i - (k - 1) / 2) * Wd * 1.85, by + Wd * .2, L, Wd)
        lay = lay.rotate(-40, center=(bx, by), resample=Image.BICUBIC)
        lay = recenter(lay, (bx, by))
        a = lay.split()[3]
        rim = Image.new('RGBA', im.size, NAVY + (255,)); rim.putalpha(a.filter(ImageFilter.MaxFilter(E)))
        im.alpha_composite(rim); im.alpha_composite(lay)
        return im.resize((s, s), Image.LANCZOS)
    t = 3 if kind == 'backpack' else tier
    ex, ey = bag(d, t, cx, cy, r, GOLD)
    if kind in MARK_COL:
        e = r * (.44 if t else .4)
        edged(im, lambda dd: mark2(dd, kind, ex, ey, e, MARK_COL[kind]), E, -40 if kind == 'herb' else 0, (ex, ey))
    return im.resize((s, s), Image.LANCZOS)

def run2():
    src = Image.open('/mnt/user-data/uploads/f08841f5-image.png').convert('RGBA')
    SLOTS = [51, 108, 164, 220, 277, 334]
    MINE = [('reagentR', 1), ('bag', 1), ('bag', 1), ('bag', 1), ('quiver', 1), ('backpack', 3)]
    b = src.copy()
    for x0, (k, t) in zip(SLOTS, MINE): b.alpha_composite(draw2(k, t, 46), (x0 + 3, 18))
    KINDS = [('bag', 'Bag'), ('reagentR', 'Reagent, R'), ('flask', 'Reagent, flask'), ('herb', 'Herb'), ('enchant', 'Enchanting'),
             ('engineer', 'Engineering'), ('mining', 'Mining'), ('soul', 'Soul'), ('quiver', 'Quiver'), ('ammo', 'Ammo pouch')]
    S = 92; G = 22; X0 = 220
    w = max(X0 + 4 * (S + G) + 140, 20 + 385 * 3 + 20)
    top = 60 + 73 + 20 + 73 * 3 + 30
    h = top + 60 + len(KINDS) * (S + 14) + S + 30
    sh = Image.new('RGBA', (w, h), BG + (255,)); d = ImageDraw.Draw(sh)
    d.text((20, 12), 'A, round 5: silver sparkles, reagent bag (R or flask)', font=F(22, 'SemiBold'), fill=GOLD)
    sh.alpha_composite(b, (20, 60)); sh.alpha_composite(b.resize((385 * 3, 73 * 3), Image.LANCZOS), (20, 60 + 73 + 20))
    for j, t in enumerate(TIERS): d.text((X0 + j * (S + G) + S / 2, top + 20), t, font=F(15), fill=DIM, anchor='ma')
    d.text((X0 + 4 * (S + G) + 10, top + 20), 'in game', font=F(14), fill=DIM)
    for i, (k, nm) in enumerate(KINDS + [('backpack', 'Backpack')]):
        yy = top + 50 + i * (S + 14)
        d.text((X0 - 20, yy + S / 2), nm, font=F(18), fill=WHITE, anchor='rm')
        for j in range(1 if k == 'backpack' else 4):
            sh.alpha_composite(draw2(k, j, S), (X0 + j * (S + G), yy))
        sh.alpha_composite(draw2(k, 1, 31), (X0 + 4 * (S + G) + 10, yy))
    sh.convert('RGB').save('out_bags_round5.png'); print(sh.size)

# ---------- round 6 (user 09:28): size = number of bags; alchemy; new reagent marks ----------
MARK_COL.update({'alchemy': (165, 90, 235), 'mortar': (200, 206, 216), 'crate': (190, 130, 80)})
TIERS6 = ['6 slots', '8-10', '12-18', '20+']

def mark3(d, kind, cx, cy, e, C):
    if kind == 'alchemy':     # round potion bottle, purple liquid, cork
        g = (225, 235, 248)
        d.rectangle([cx - e * .22, cy - e * .95, cx + e * .22, cy - e * .3], fill=g)
        d.rectangle([cx - e * .2, cy - e * 1.12, cx + e * .2, cy - e * .9], fill=(170, 120, 75))
        d.ellipse([cx - e * .8, cy - e * .55, cx + e * .8, cy + e * 1.05], fill=g)
        d.chord([cx - e * .64, cy - e * .39, cx + e * .64, cy + e * .89], 0, 180, fill=C)
        d.rectangle([cx - e * .64, cy + e * .18, cx + e * .64, cy + e * .26], fill=C)
        d.ellipse([cx - e * .46, cy - e * .32, cx - e * .2, cy - e * .06], fill=(255, 255, 255))
    elif kind == 'mortar':    # mortar and pestle, stone gray
        d.line([cx + e * .05, cy + e * .05, cx + e * .75, cy - e * .9], fill=(150, 156, 168), width=max(2, int(e * .28)))
        d.ellipse([cx + e * .58, cy - e * 1.05, cx + e * .92, cy - e * .72], fill=(150, 156, 168))
        d.chord([cx - e * .95, cy - e * .55, cx + e * .95, cy + e * .95], 0, 180, fill=C)
        d.rectangle([cx - e * 1.0, cy + e * .08, cx + e * 1.0, cy + e * .26], fill=C)
        d.rectangle([cx - e * .4, cy + e * .85, cx + e * .4, cy + e * 1.0], fill=C)
    elif kind == 'crate':     # wooden crate
        d.rectangle([cx - e * .9, cy - e * .9, cx + e * .9, cy + e * .9], fill=C)
        k = max(1, int(e * .14))
        d.rectangle([cx - e * .9, cy - e * .9, cx + e * .9, cy + e * .9], outline=(110, 70, 40), width=k * 2)
        d.line([cx - e * .9, cy + e * .9, cx + e * .9, cy - e * .9], fill=(110, 70, 40), width=k * 2)
        d.line([cx - e * .9, cy - e * .05, cx + e * .9, cy - e * .05], fill=(110, 70, 40), width=k)
    else:
        mark2(d, kind, cx, cy, e, C)

def draw3(kind, tier, s):
    if kind in ('quiver', 'ammo'): return draw2(kind, tier, s)
    n = s * SS; im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    tile(d, n)
    E = max(3, int(n * .045)) | 1
    if kind == 'backpack':
        bag(d, 3, n / 2, n / 2 + n * .02, n * .34, GOLD); return im.resize((s, s), Image.LANCZOS)
    k = tier + 1
    rb = n * .34 * [.95, .8, .74, .68][k - 1]
    sx, sy = rb * .4, rb * .3
    # group box for satchel extents (-.9..+.9 x, -.95..+.8 y), front bag at bottom-left
    x0, x1 = -.9 * rb, (k - 1) * sx + .9 * rb
    y0, y1 = -(k - 1) * sy - .95 * rb, .8 * rb
    ox, oy = n / 2 - (x0 + x1) / 2, n / 2 - (y0 + y1) / 2
    for i in range(k - 1, -1, -1):
        bx, by = ox + i * sx, oy - i * sy
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ex, ey = bag(ld, 1, bx, by, rb, GOLD)
        a = lay.split()[3]
        rim = Image.new('RGBA', im.size, NAVY + (255,)); rim.putalpha(a.filter(ImageFilter.MaxFilter(E)))
        im.alpha_composite(rim); im.alpha_composite(lay)
        if i == 0 and kind in MARK_COL:
            e = rb * .5
            edged(im, lambda dd: mark3(dd, kind, ex, ey, e, MARK_COL[kind]), E, -40 if kind == 'herb' else 0, (ex, ey))
    return im.resize((s, s), Image.LANCZOS)

def run3():
    src = Image.open('/mnt/user-data/uploads/f08841f5-image.png').convert('RGBA')
    SLOTS = [51, 108, 164, 220, 277, 334]
    MINE = [('mortar', 1), ('bag', 2), ('bag', 2), ('bag', 2), ('quiver', 1), ('backpack', 3)]
    b = src.copy()
    for x0, (k, t) in zip(SLOTS, MINE): b.alpha_composite(draw3(k, t, 46), (x0 + 3, 18))
    KINDS = [('bag', 'Bag'), ('mortar', 'Reagent: mortar'), ('crate', 'Reagent: crate'), ('alchemy', 'Alchemy'),
             ('herb', 'Herb'), ('enchant', 'Enchanting'), ('engineer', 'Engineering'), ('mining', 'Mining'),
             ('soul', 'Soul'), ('quiver', 'Quiver'), ('ammo', 'Ammo pouch')]
    S = 92; G = 22; X0 = 230
    w = max(X0 + 4 * (S + G) + 140, 20 + 385 * 3 + 20)
    top = 60 + 73 + 20 + 73 * 3 + 30
    h = top + 60 + (len(KINDS) + 1) * (S + 14) + 20
    sh = Image.new('RGBA', (w, h), BG + (255,)); d = ImageDraw.Draw(sh)
    d.text((20, 12), 'Round 6: size = number of bags; alchemy; two reagent marks', font=F(22, 'SemiBold'), fill=GOLD)
    sh.alpha_composite(b, (20, 60)); sh.alpha_composite(b.resize((385 * 3, 73 * 3), Image.LANCZOS), (20, 60 + 73 + 20))
    for j, t in enumerate(TIERS6): d.text((X0 + j * (S + G) + S / 2, top + 20), t, font=F(15), fill=DIM, anchor='ma')
    d.text((X0 + 4 * (S + G) + 10, top + 20), 'in game', font=F(14), fill=DIM)
    for i, (k, nm) in enumerate(KINDS + [('backpack', 'Backpack')]):
        yy = top + 50 + i * (S + 14)
        d.text((X0 - 20, yy + S / 2), nm, font=F(18), fill=WHITE, anchor='rm')
        for j in range(1 if k == 'backpack' else 4):
            sh.alpha_composite(draw3(k, j, S), (X0 + j * (S + G), yy))
        sh.alpha_composite(draw3(k, 2, 31), (X0 + 4 * (S + G) + 10, yy))
    sh.convert('RGB').save('out_bags_round6.png'); print(sh.size)

if __name__ == '__main__' and 'r3' in sys.argv:
    run3()
elif __name__ == '__main__' and 'r2' in sys.argv:
    run2()
elif __name__ == '__main__':
    src = Image.open('/mnt/user-data/uploads/f08841f5-image.png').convert('RGBA')
    # user's bar: wing toggle, green (herb?) bag, 3 brown bags, red quiver, backpack
    SLOTS = [51, 108, 164, 220, 277, 334]
    MINE = [('herb', 1), ('bag', 1), ('bag', 1), ('bag', 1), ('quiver', 1), ('backpack', 3)]
    def bar(style):
        b = src.copy()
        for x0, (k, t) in zip(SLOTS, MINE):
            b.alpha_composite(draw(k, t, 46, style), (x0 + 3, 18))
        return b
    names = {'A': 'A  Solid flat (recommended): shape = size, color + badge = type',
             'B': 'B  One shape + slot count; special bags show their mark',
             'C': 'C  Gold line art: shape = size, line color + mark = type'}
    Z = 3
    W = 1610
    rows = [('Now', src)] + [(names[s], bar(s)) for s in 'ABC']
    H = 40 + len(rows) * (73 * Z + 120) + 40
    out = Image.new('RGBA', (W, H), BG + (255,)); d = ImageDraw.Draw(out)
    d.text((20, 12), 'Flat bag art on your bag bar: actual size (left) and 3x', font=F(24, 'SemiBold'), fill=GOLD)
    y = 60
    for name, b in rows:
        d.text((20, y), name, font=F(19, 'SemiBold'), fill=WHITE)
        out.alpha_composite(b, (20, y + 34))
        out.alpha_composite(b.resize((385 * Z, 73 * Z), Image.LANCZOS), (430, y + 34))
        y += 73 * Z + 80
    out = out.crop((0, 0, W, y + 10))
    out.convert('RGB').save('out_bags_bar.png'); print(out.size)

    # type x size sheet, one per style
    KINDS = [('bag', 'Bag'), ('herb', 'Herb'), ('enchant', 'Enchanting'), ('engineer', 'Engineering'),
             ('mining', 'Mining'), ('soul', 'Soul'), ('quiver', 'Quiver'), ('ammo', 'Ammo pouch')]
    S = 92; G = 22
    for style in 'ABC':
        w = 200 + 4 * (S + G) + 120
        h = 80 + len(KINDS) * (S + 14) + 140
        sh = Image.new('RGBA', (w, h), BG + (255,)); d = ImageDraw.Draw(sh)
        d.text((20, 12), names[style], font=F(20, 'SemiBold'), fill=GOLD)
        for j, t in enumerate(TIERS):
            d.text((200 + j * (S + G) + S / 2, 52), t, font=F(15), fill=DIM, anchor='ma')
        for i, (k, nm) in enumerate(KINDS):
            yy = 80 + i * (S + 14)
            d.text((180, yy + S / 2), nm, font=F(18), fill=WHITE, anchor='rm')
            for j in range(4):
                sh.alpha_composite(draw(k, j, S, style), (200 + j * (S + G), yy))
                sh.alpha_composite(draw(k, j, 31, style), (200 + 4 * (S + G) + 10 + j * 0, yy)) if j == 1 else None
        yy = 80 + len(KINDS) * (S + 14)
        d.text((180, yy + S / 2), 'Backpack', font=F(18), fill=WHITE, anchor='rm')
        sh.alpha_composite(draw('backpack', 3, S, style), (200, yy))
        d.text((200 + 4 * (S + G) + 10, 60), 'in game', font=F(14), fill=DIM)
        sh.convert('RGB').save(f'out_bags_sheet_{style}.png'); print(style, sh.size)
