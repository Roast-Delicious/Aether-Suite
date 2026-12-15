# B3 title strip: flat vs inset vs embossed (user Dec 15 08:52 "Can the header
# bar be inset/embossed?"). Note: suite direction since Nov 30 is flat art;
# these keep it to 1-2 px light/shadow lines and a gentle gradient.
import numpy as np
from PIL import Image, ImageDraw
src = open('/home/claude/aether-suite/mock/windows_b3_char_vendor.py').read().split('a, b = character(), vendor()')[0]
exec(src)
NAVY_D = (12, 26, 50); NAVY_L = (30, 58, 100)

def strip(im, x0, y0, x1, y1, kind):
    d = ImageDraw.Draw(im, 'RGBA')
    h = y1 - y0
    if kind == 'flat':
        d.rectangle([x0, y0, x1, y1], fill=NAVY + (255,))
    else:
        top, bot = (NAVY_D, NAVY_L) if kind.startswith('inset') else (NAVY_L, NAVY_D)
        if kind.endswith('soft'): top = tuple((a + b) // 2 for a, b in zip(top, NAVY)); bot = tuple((a + b) // 2 for a, b in zip(bot, NAVY))
        for k in range(h + 1):
            t = k / h; c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
            d.line([x0, y0 + k, x1, y0 + k], fill=c + (255,))
        if kind.startswith('inset'):
            d.line([x0, y0, x1, y0], fill=(0, 0, 0, 200)); d.line([x0, y0 + 1, x1, y0 + 1], fill=(0, 0, 0, 90))
            d.line([x0, y0, x0, y1], fill=(0, 0, 0, 150))
            d.line([x0, y1, x1, y1], fill=(90, 140, 200, 110)); d.line([x1, y0, x1, y1], fill=(90, 140, 200, 70))
        else:
            d.line([x0, y0, x1, y0], fill=(140, 190, 255, 120)); d.line([x0, y0, x0, y1], fill=(140, 190, 255, 70))
            d.line([x0, y1, x1, y1], fill=(0, 0, 0, 200)); d.line([x1, y0, x1, y1], fill=(0, 0, 0, 150))
            sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
            for k in range(1, 5): ds.line([x0 + 2, y1 + k, x1, y1 + k], fill=(0, 0, 0, 120 - k * 25))
            im.alpha_composite(sh)

def header(kind, label, gold=True):
    w, h = 560, 150
    im = bg(w + 80, h + 60, 1500, 900)
    box = (40, 30, 40 + w, 30 + h)
    x0, y0, x1, y1 = box
    im.alpha_composite(MIST(x1 - x0 + 1, y1 - y0 + 1), (x0, y0))
    lines(im, box, a_mul=FADE, gold_a=255 * 0.5)
    strip(im, x0 + 8, y0 + 8, x1 - 8, y0 + 36, kind)
    d = ImageDraw.Draw(im, 'RGBA')
    if gold: d.line([x0 + 14, y0 + 37 + (3 if kind.startswith('emb') else 0), x1 - 14, y0 + 37 + (3 if kind.startswith('emb') else 0)], fill=GOLD + (154,), width=1)
    off = 1 if kind.startswith('inset') else 0
    text(d, ((x0 + x1) / 2, y0 + 22 + off), "Innkeeper Keldamyr", 19, GOLD, 'SemiBold', 'mm')
    close(d, x1 - 38, y0 + 11, 22)
    for i, (name, ic) in enumerate((("Haunch of Meat", 5), ("Refreshing Spring Wa…", 6))):
        cx = x0 + 18 + i * 268; cy = y0 + 62
        slot(im, d, cx, cy, 44, ICONS[ic]); d = ImageDraw.Draw(im, 'RGBA')
        text(d, (cx + 52, cy + 4), name, 15, WHITE, 'SemiBold', 'la')
    big = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    return caption(big, label[0], label[1])

import sys
if len(sys.argv) > 1 and sys.argv[1] == 'nogold':
    ps = [header('inset', ("Inset, with the gold line", "As shown before, for comparison")),
          header('inset', ("Inset, no gold line", "The strip's own edges mark the header")),
          header('inset_soft', ("Inset, softer, no gold line", "Half strength, no gold line"))]
    pw, ph = ps[0].width, ps[0].height
    out = Image.new('RGBA', (pw + 20, ph * 3 + 40), (10, 11, 14, 255))
    ps[1] = header('inset', ("Inset, no gold line", "The strip's own edges mark the header"), gold=False)
    ps[2] = header('inset_soft', ("Inset, softer, no gold line", "Half strength, no gold line"), gold=False)
    for i, p in enumerate(ps): out.alpha_composite(p, (10, 10 + i * (ph + 10)))
    out.convert('RGB').save('/home/claude/mk/windows_header_nogold.png'); print(out.size); sys.exit()
opts = [('flat', ("Flat (as mocked)", "Today's B3 strip")),
        ('inset', ("Inset", "Pressed in: shadow along the top,\nlight along the bottom, title sits 1 px lower")),
        ('emboss', ("Embossed", "Raised: light along the top, shadow\nbelow it, so it sits above the window")),
        ('inset_soft', ("Inset, softer", "Inset at half strength, closer to\nthe flat style")),]
ps = [header(k, l) for k, l in opts]
pw, ph = ps[0].width, ps[0].height
out = Image.new('RGBA', (pw * 2 + 30, ph * 2 + 30), (10, 11, 14, 255))
for i, p in enumerate(ps): out.alpha_composite(p, (10 + (i % 2) * (pw + 10), 10 + (i // 2) * (ph + 10)))
out.convert('RGB').save('/home/claude/mk/windows_header_depth.png'); print(out.size)
