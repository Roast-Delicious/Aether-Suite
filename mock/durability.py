# Armor (durability) display, redesigned and moved left (user Dec 2 16:19).
# Blizzard's figure sits under the coordinates and zone pills. On the user's
# shot (refs/durability_src.png): head, shoulders, legs, feet and the bow are
# damaged, chest/arms/hands/waist fine. Aether gold is the only yellow, so
# damaged = amber, broken = red.
import numpy as np
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/Aether-Suite/'
FB = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'
src = np.asarray(Image.open(R + 'refs/durability_src.png').convert('RGB')).astype(float)
H, W = src.shape[:2]
# Blizzard's figure out: background from 62 px to the left, feathered;
# the zone pill's rows stay
f = src.copy()
def patch(x0, x1, y0, y1, dx):
    w = np.ones(x1 - x0); r = np.linspace(0, 1, 8); w[:8] = r; w[-8:] = r[::-1]
    f[y0:y1, x0:x1] = f[y0:y1, x0 - dx:x1 - dx] * w[None, :, None] + f[y0:y1, x0:x1] * (1 - w[None, :, None])
patch(236, 346, 94, 106, 112); patch(236, 346, 133, 192, 112)
BASE = Image.fromarray(f.astype(np.uint8)).convert('RGBA')
GOLD, NAVY, BLUE, AMBER, RED = (255, 176, 0), (19, 40, 74), (77, 166, 255), (255, 128, 30), (235, 60, 60)
FINE = (52, 70, 100)
STATE = {'head': 'dmg', 'shoulders': 'dmg', 'chest': 'ok', 'arms': 'ok', 'hands': 'ok', 'waist': 'ok',
         'legs': 'dmg', 'feet': 'dmg', 'weapon': 'dmg'}
def col(part, broken=False):
    st = STATE[part]
    if broken and part in ('feet',): st = 'broken'
    return {'ok': FINE, 'dmg': AMBER, 'broken': RED}[st]
def figure(scale=1.0, broken=False):
    S = 6; w, h = int(44 * scale * S), int(64 * scale * S)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    k = scale * S
    def P(*xy): return [v * k for v in xy]
    parts = [
        ('head', 'e', (15, 1, 25, 11)), ('shoulders', 'e', (4, 11, 15, 19)), ('shoulders', 'e', (25, 11, 36, 19)),
        ('arms', 'r', (4, 19, 9, 29)), ('arms', 'r', (31, 19, 36, 29)),
        ('hands', 'e', (3, 29, 10, 36)), ('hands', 'e', (30, 29, 37, 36)),
        ('chest', 'r', (12, 13, 28, 32)), ('waist', 'r', (13, 32, 27, 36)),
        ('legs', 'r', (13, 37, 19, 54)), ('legs', 'r', (21, 37, 27, 54)),
        ('feet', 'r', (11, 55, 19, 60)), ('feet', 'r', (21, 55, 29, 60)),
    ]
    for part, kind, (x0, y0, x1, y1) in parts:   # dark outline first
        box = P(x0 - 1, y0 - 1, x1 + 1, y1 + 1)
        (d.ellipse if kind == 'e' else lambda b, fill: d.rounded_rectangle(b, 2 * k, fill=fill))(box, fill=(6, 10, 20, 255))
    for part, kind, (x0, y0, x1, y1) in parts:
        c = col(part, broken) + (255,)
        box = P(x0, y0, x1, y1)
        (d.ellipse if kind == 'e' else lambda b, fill: d.rounded_rectangle(b, 1.5 * k, fill=fill))(box, fill=c)
    # the weapon: a slim line beside the right hand
    d.line(P(40, 14, 40, 52), fill=(6, 10, 20, 255), width=int(4 * k)); d.line(P(40, 15, 40, 51), fill=col('weapon', broken) + (255,), width=int(2.2 * k))
    return im.resize((int(44 * scale), int(64 * scale)), Image.LANCZOS)
def pill(text, w, h, textcol):
    S = 6; im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], h * S / 2, fill=GOLD + (255,))
    d.rounded_rectangle([1.6 * S, 1.6 * S, w * S - 1.6 * S, h * S - 1.6 * S], h * S / 2 - 1.6 * S, fill=NAVY + (255,))
    fnt = ImageFont.truetype(FB, 13 * S)
    l, t, r, b = d.textbbox((0, 0), text, font=fnt)
    d.text(((w * S - (r - l)) / 2 - l + 7 * S, (h * S - (b - t)) / 2 - t), text, font=fnt, fill=textcol + (255,))
    # small shield icon on the left
    cx, cy = 13 * S, h * S / 2
    sh = [(cx - 5 * S, cy - 6 * S), (cx + 5 * S, cy - 6 * S), (cx + 5 * S, cy + 0.5 * S), (cx, cy + 6.5 * S), (cx - 5 * S, cy + 0.5 * S)]
    d.polygon(sh, fill=textcol + (255,))
    return im.resize((w, h), Image.LANCZOS)
def disc(text, textcol):
    S = 6; D = 40; im = Image.new('RGBA', (D * S, (D + 16) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, D * S - 1, D * S - 1], fill=GOLD + (255,))
    d.ellipse([2 * S, 2 * S, (D - 2) * S, (D - 2) * S], fill=NAVY + (255,))
    # flat chestplate
    c = D * S / 2
    body = [(c - 9 * S, c - 9 * S), (c - 3 * S, c - 11 * S), (c, c - 8 * S), (c + 3 * S, c - 11 * S), (c + 9 * S, c - 9 * S),
            (c + 8 * S, c + 2 * S), (c + 6 * S, c + 10 * S), (c - 6 * S, c + 10 * S), (c - 8 * S, c + 2 * S)]
    d.polygon(body, fill=textcol + (255,))
    fnt = ImageFont.truetype(FB, 12 * S)
    l, t, r, b = d.textbbox((0, 0), text, font=fnt)
    d.text(((D * S - (r - l)) / 2 - l, D * S + 1 * S - t), text, font=fnt, fill=textcol + (255,), stroke_width=int(1.2 * S), stroke_fill=(6, 10, 20, 255))
    return im.resize((D, D + 16), Image.LANCZOS)
font = ImageFont.truetype(FB, 15)
opts = []
# A: Aether figure, smaller, left of the pills (bottom aligned with the zone pill)
a = BASE.copy(); fig = figure(0.82); a.alpha_composite(fig, (166, 134 - fig.height + 2)); opts.append(('A  Aether figure: amber = damaged, red = broken', a))
# B: a pill left of the zone pill, the worst piece's %
b = BASE.copy(); p = pill('18%', 70, 26, AMBER); b.alpha_composite(p, (130, 107)); opts.append(('B  Pill: your worst piece, 18%', b))
# C: a round badge like the ring's buttons, chestplate + %
c = BASE.copy(); dsc = disc('18%', AMBER); c.alpha_composite(dsc, (152, 74)); opts.append(('C  Round badge like the ring buttons', c))
# D: A with a broken piece (red), to show the colors
dd = BASE.copy(); fig = figure(0.82, broken=True); dd.alpha_composite(fig, (166, 134 - fig.height + 2)); opts.append(('D  Same as A with a broken piece (red feet)', dd))
tiles = []
for lab, im in opts:
    c_ = im.convert('RGB'); z = c_.crop((100, 40, 400, 205)).resize((600, 330), Image.LANCZOS)
    t = Image.new('RGB', (c_.width + z.width + 30, max(c_.height, z.height) + 36), (20, 22, 28))
    t.paste(c_, (10, 30)); t.paste(z, (c_.width + 20, 30))
    ImageDraw.Draw(t).text((10, 6), lab + '   (actual size; 2x)', font=font, fill=(230, 230, 235)); tiles.append(t)
sh = Image.new('RGB', (tiles[0].width, sum(t.height for t in tiles) + 30), (10, 10, 12)); y = 0
for t in tiles: sh.paste(t, (0, y)); y += t.height + 10
sh.save(R + 'mock/out_durability.png'); print(sh.size)
