# Window buttons with the gold symbol only (user Dec 22 08:41: "remove or
# replace the outline around the window control and keep the gold symbols
# only"). On the user's 08:31 screenshot: close (X) and the collapse button.
#   python3 mock/winbtn_glyph_only.py <outdir>
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
F = ImageFont.truetype(os.path.join(HERE, '..', 'AetherHub', 'Media', 'Fonts', 'FiraSans-Bold.ttf'), 24)
shot = np.asarray(Image.open(os.path.join(HERE, 'ref', 'shot_1222_0831_charwin.png')).convert('RGB')).astype(np.float32)
BOXES = {'x': (931, 179, 958, 206, 928), 'col': (575, 218, 609, 252, 571)}   # x0, y0, x1, y1, column to borrow the background from


def gold_mask(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = (r > 140) & (g > 90) & (b < 90) & (r > b + 80)
    mi = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))   # keep the symbol's dark edge
    return np.asarray(mi) > 0, m


def variant(kind):
    im = shot.copy()
    for x0, y0, x1, y1, bx in BOXES.values():
        box = im[y0:y1, x0:x1]
        keep, core = gold_mask(box)
        bg = np.repeat(im[y0:y1, bx:bx + 1], x1 - x0, axis=1)       # the strip behind, row by row
        out = np.where(keep[..., None], box, bg)
        if kind == 'hover':
            glow = Image.fromarray((core * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
            g = (np.asarray(glow).astype(np.float32) / 255 * 1.6).clip(0, 1)[..., None]
            out = out * (1 - 0.5 * g) + np.array([255, 190, 40]) * 0.5 * g
            out = np.where(core[..., None], np.minimum(255, out * 1.25), out)
        im[y0:y1, x0:x1] = out
    return Image.fromarray(im.clip(0, 255).astype(np.uint8))


rows = [("Now: navy box, blue edge", Image.fromarray(shot.astype(np.uint8))),
        ("Gold symbol only", variant('plain')),
        ("Gold symbol only, under the mouse: it lights up with a soft glow", variant('hover'))]
tiles = []
for lab, im in rows:
    a = im.crop((540, 165, 980, 265)).resize((440 * 3, 100 * 3), Image.LANCZOS)
    t = Image.new('RGB', (a.width, a.height + 40), (14, 16, 20)); t.paste(a, (0, 40))
    ImageDraw.Draw(t).text((10, 8), lab, font=F, fill=(250, 214, 110)); tiles.append(t)
act = rows[1][1].crop((0, 140, 1010, 330))
sheet = Image.new('RGB', (tiles[0].width, sum(t.height for t in tiles) + act.height + 50), (14, 16, 20))
y = 0
for t in tiles: sheet.paste(t, (0, y)); y += t.height
ImageDraw.Draw(sheet).text((10, y + 10), "Gold symbol only, actual size", font=F, fill=(180, 180, 180))
sheet.paste(act, (0, y + 45))
sheet.save(os.path.join(OUT, 'winbtn_glyph_only.png')); print('ok', sheet.size)
