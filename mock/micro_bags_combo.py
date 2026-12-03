# Round 2 (user Dec 3 10:31): A with the arrow into the target, the portrait
# with the blue edge, and the released bag art shown with the same blue edge.
import sys
from PIL import Image, ImageDraw
import micro_flat as MF
import bags_flat as B
GOLD, WHITE, DIM, BG = MF.GOLD, MF.WHITE, MF.DIM, MF.BG
F = MF.F

msrc = Image.open('/mnt/user-data/uploads/76f61afa-image.png').convert('RGBA')
bsrc = Image.open('/mnt/user-data/uploads/f08841f5-image.png').convert('RGBA')

def micro():
    b = msrc.copy()
    pips = [msrc.crop((176, 10, 190, 26)), msrc.crop((358, 10, 372, 26))]
    b.alpha_composite(MF.portrait(msrc, 33, 44), (20, 18))
    for x, k in zip(MF.XS, MF.ORDER): b.alpha_composite(MF.button(k, 33, 44, 'A'), (x, 18))
    b.alpha_composite(pips[0], (176, 10)); b.alpha_composite(pips[1], (358, 10))
    return b

SLOTS = [51, 108, 164, 220, 277, 334]
MINE = [('mortar', 1), ('bag', 2), ('bag', 2), ('bag', 2), ('quiver', 1), ('backpack', 3)]
def bags(tile):
    B.TILE = tile
    b = bsrc.copy()
    for x0, (k, t) in zip(SLOTS, MINE):
        im = B.draw3(k, t, 46)
        if not tile:   # as released: plain navy square in AetherBars' thin edge
            sq = Image.new('RGBA', (48, 48), (12, 14, 18, 255)); sq.alpha_composite(im, (1, 1)); im = sq
            b.alpha_composite(im, (x0 + 2, 17))
        else:
            b.alpha_composite(im, (x0 + 3, 18))
    return b

# --- alignment pass (user 11:38 "they don't look quite aligned") ---
# even spacing on both bars, and every glyph centered by its real outline
from PIL import Image as _I
def recenter(lay, box):
    bb = lay.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox()
    if not bb: return lay
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    out = _I.new('RGBA', lay.size, (0, 0, 0, 0))
    out.paste(lay, (round(cx - (bb[0] + bb[2]) / 2), round(cy - (bb[1] + bb[3]) / 2))); return out

def mbutton(kind, w, h):
    SS = MF.SS; W, H = w * SS, h * SS
    im = _I.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W - 1, H - 1], 3 * SS, fill=MF.NAVY + (255,), outline=MF.BLUE + (255,), width=SS)
    lay = _I.new('RGBA', (W, H), (0, 0, 0, 0))
    MF.glyph(ImageDraw.Draw(lay), kind, W / 2, H / 2, min(W, H) * .36, MF.PALETTES['A'][kind])
    im.alpha_composite(recenter(lay, (0, 0, W, H)))
    return im.resize((w, h), _I.LANCZOS)

def btile(kind, tier, s):
    keep = B.tile; B.tile = lambda d, n: None
    art = B.draw3(kind, tier, s * 4)          # glyph only, 4x
    B.tile = keep
    n = s * 4
    im = _I.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, n - 1, n - 1], 12, fill=B.NAVY + (255,), outline=B.BLUE + (255,), width=4)
    im.alpha_composite(recenter(art, (0, 0, n, n)))
    return im.resize((s, s), _I.LANCZOS)

MX = [round(20 + i * 36.5) for i in range(11)]
def micro():
    b = msrc.copy()
    b.alpha_composite(_I.new('RGBA', (420, 50), (0, 0, 0, 0)), (18, 16))
    pips = [msrc.crop((176, 10, 190, 26)), msrc.crop((358, 10, 372, 26))]
    b.alpha_composite(MF.portrait(msrc, 33, 44), (MX[0], 18))
    for x, k in zip(MX[1:], MF.ORDER): b.alpha_composite(mbutton(k, 33, 44), (x, 18))
    b.alpha_composite(pips[0], (MX[4] + 9, 10)); b.alpha_composite(pips[1], (MX[9] + 9, 10))
    return b

BX = [round(51 + i * 56.6) for i in range(6)]
def bags(tile):
    b = bsrc.copy()
    for x0, (k, t) in zip(BX, MINE): b.alpha_composite(btile(k, t, 46), (x0 + 3, 17))
    return b

rows = [('Micro menu: even spacing, glyphs centered by their outline', micro()),
        ('Bag bar: even spacing, art centered by its outline, blue edge', bags(True))]
Z = 3
W = 20 + max(r[1].size[0] for r in rows) * Z + 20
H = 60 + sum(34 + r[1].size[1] + 12 + r[1].size[1] * Z + 30 for r in rows)
out = Image.new('RGBA', (W, H), BG + (255,)); d = ImageDraw.Draw(out)
d.text((20, 12), 'Round 3: aligned (actual size, then 3x)', font=F(22, 'SemiBold'), fill=GOLD)
y = 56
for name, b in rows:
    w, h = b.size
    d.text((20, y), name, font=F(19, 'SemiBold'), fill=WHITE)
    out.alpha_composite(b, (20, y + 32))
    out.alpha_composite(b.resize((w * Z, h * Z), Image.LANCZOS), (20, y + 32 + h + 12))
    y += 32 + h + 12 + h * Z + 30
out.crop((0, 0, W, y)).convert('RGB').save('out_micro_bags_r3.png'); print(out.size)
