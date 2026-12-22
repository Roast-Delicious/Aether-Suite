# The character window's trim (blue edge line, gold corner brackets) drawn
# under the window's own panes, so the panes cut it off (user Dec 22 08:31:
# "the accents in the character windows are getting cut off. Ideas?").
# Fix: the trim goes on the frame AetherSkins already lifts above the panes
# for the title strip's lines (the crest stays above it). On the user's
# screenshot: now vs fixed, whole window and the four corners at 4x.
#   python3 mock/charwin_trim_on_top.py <outdir>
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FONT = ImageFont.truetype(os.path.join(HERE, '..', 'AetherHub', 'Media', 'Fonts', 'FiraSans-Bold.ttf'), 26)
shot = Image.open(os.path.join(HERE, 'ref', 'shot_1222_0831_charwin.png')).convert('RGBA')
L, T, R, B = 24, 174, 971, 901          # the window's outer edge (its 2-px top line is at 174)
P = 2                                    # one bar unit in this shot's pixels
LINE = (45, 88, 133, 255)
GOLD = (255, 176, 0)


def fixed():
    im = shot.copy()
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    # the blue edge line all round
    d.rectangle([L, T, R - 1, T + P - 1], fill=LINE); d.rectangle([L, B - P, R - 1, B - 1], fill=LINE)
    d.rectangle([L, T, L + P - 1, B - 1], fill=LINE); d.rectangle([R - P, T, R - 1, B - 1], fill=LINE)
    # gold brackets: thick 10x2 / 2x10 at the corner, a fine 6x1 / 1x6 echo 3 in
    for cx, cy, sx, sy in ((L, T, 1, 1), (R, T, -1, 1), (L, B, 1, -1), (R, B, -1, -1)):
        for w, h, ins, a in ((10, 2, 0, 1), (2, 10, 0, 1), (6, 1, 3, 0.9), (1, 6, 3, 0.9)):
            x0 = cx + sx * ins * P; y0 = cy + sy * ins * P
            x1 = x0 + sx * w * P; y1 = y0 + sy * h * P
            d.rectangle([min(x0, x1), min(y0, y1), max(x0, x1) - 1, max(y0, y1) - 1], fill=GOLD + (int(255 * 0.75 * a),))
    im.alpha_composite(ov)
    # the crest stays on top of the trim: put the portrait back
    cx, cy, r = 62, 207, 50
    yy, xx = np.ogrid[:im.height, :im.width]
    m = ((xx - cx) ** 2 + (yy - cy) ** 2) <= r * r
    a = np.asarray(im).copy(); a[m] = np.asarray(shot)[m]
    return Image.fromarray(a)


now, fix = shot, fixed()
rows = []
for lab, im in (("Now: the panes cover the trim", now), ("Fixed: the trim on top (the crest still over it)", fix)):
    win = im.crop((0, 140, 1010, 930)).convert('RGB')
    cs = []
    for (x, y) in ((L, T), (R, T), (L, B), (R, B)):
        c = im.crop((x - 30, y - 30, x + 30, y + 30)).convert('RGB').resize((240, 240), Image.NEAREST)
        cs.append(c)
    t = Image.new('RGB', (win.width + 20 + 2 * 240 + 10, win.height + 44), (14, 16, 20))
    ImageDraw.Draw(t).text((10, 8), lab, font=FONT, fill=(250, 214, 110))
    t.paste(win, (0, 44))
    for i, c in enumerate(cs):
        t.paste(c, (win.width + 20 + (i % 2) * 250, 44 + (i // 2) * 250))
    rows.append(t)
sheet = Image.new('RGB', (rows[0].width, sum(r.height for r in rows) + 10), (14, 16, 20))
sheet.paste(rows[0], (0, 0)); sheet.paste(rows[1], (0, rows[0].height + 10))
sheet.save(os.path.join(OUT, 'charwin_trim.png'))
print('ok', sheet.size)
