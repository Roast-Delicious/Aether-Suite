# Close X on the inset header (user Dec 15 09:03 "can you show the X inset?").
import numpy as np
from PIL import Image, ImageDraw
src = open('/home/claude/aether-suite/mock/windows_header_depth.py').read().split('def header(')[0]
exec(src)

def xbox(im, x, y, s, kind):
    d = ImageDraw.Draw(im, 'RGBA')
    if kind == 'flat':
        d.rectangle([x, y, x + s, y + s], fill=NAVY + (255,), outline=BLUE + (255,))
    else:
        for k in range(s + 1):     # darker at the top, like the strip
            t = k / s; c = tuple(int(NAVY_D[i] * (1 - t) + NAVY[i] * t) for i in range(3))
            d.line([x, y + k, x + s, y + k], fill=c + (255,))
        d.line([x, y, x + s, y], fill=(0, 0, 0, 210)); d.line([x, y, x, y + s], fill=(0, 0, 0, 170))
        d.line([x + 1, y + 1, x + s - 1, y + 1], fill=(0, 0, 0, 90))
        d.line([x, y + s, x + s, y + s], fill=(110, 160, 220, 120)); d.line([x + s, y, x + s, y + s], fill=(110, 160, 220, 90))
        if kind in ('inset_blue', 'engraved', 'engraved_dim') or kind.startswith('groove_'):
            d.rectangle([x - 1, y - 1, x + s + 1, y + s + 1], outline=BLUE + (150,))
    k = 6; cx, cy = x + s / 2, y + s / 2          # dead center of the box
    def X(dx, dy, c, w=2):
        d.line([cx - k + dx, cy - k + dy, cx + k + dx, cy + k + dy], fill=c, width=w)
        d.line([cx - k + dx, cy + k + dy, cx + k + dx, cy - k + dy], fill=c, width=w)
    if kind.startswith('groove_'):               # a lit groove: darker along the top of each
        base = {'groove_gold': (150, 104, 10), 'groove_gold_lt': (205, 145, 20),          # stroke, lighter
                'groove_blue': (40, 100, 170), 'groove_blue_lt': (70, 150, 235)}[kind]    # along the bottom
        dark = tuple(int(c * 0.35) for c in base); lite = tuple(min(255, int(c * 1.25 + 40)) for c in base)
        X(0, -1, dark + (255,)); X(0, 1, lite + (200,), 1); X(0, 0, base + (255,), 2)
        X(0, -1, dark + (200,), 1)
    elif kind.startswith('engraved'):              # the X cut into the box: darker than the box,
        X(0, 1, (120, 170, 230, 170) if kind == 'engraved' else (150, 190, 240, 200))   # light catching its lower edge
        X(0, 0, (2, 6, 14, 255) if kind == 'engraved' else (34, 50, 78, 255))
    else: X(0, 0, WHITE)

def head(kind, t1, t2):
    w, h = 560, 70
    im = bg(w + 80, h + 50, 1500, 900)
    box = (40, 25, 40 + w, 25 + h); x0, y0, x1, y1 = box
    im.alpha_composite(MIST(x1 - x0 + 1, y1 - y0 + 1), (x0, y0))
    lines(im, box, a_mul=FADE, gold_a=255 * 0.5)
    strip(im, x0 + 8, y0 + 8, x1 - 8, y0 + 36, 'inset')
    d = ImageDraw.Draw(im, 'RGBA')
    text(d, ((x0 + x1) / 2, y0 + 23), "Innkeeper Keldamyr", 19, GOLD, 'SemiBold', 'mm')
    xbox(im, x1 - 38, y0 + 11, 22, kind)
    big = im.crop((x1 - 230, 0, x1 + 40, im.height)).resize((270 * 3, im.height * 3), Image.LANCZOS)
    return caption(big, t1, t2)

import sys
if len(sys.argv) > 1 and sys.argv[1] == 'v3':
    ps = [head('groove_gold', "Gold, deeper", "A gold X cut in: darker along the\ntop of each stroke, lit along the bottom"),
          head('groove_gold_lt', "Gold, lighter", "Brighter gold, the same cut"),
          head('groove_blue', "Blue, deeper", "The Aether blue, cut in"),
          head('groove_blue_lt', "Blue, lighter", "Brighter blue, the same cut")]
    pw, ph = ps[0].width, ps[0].height
    out = Image.new('RGBA', (pw * 2 + 30, ph * 2 + 30), (10, 11, 14, 255))
    for i, p in enumerate(ps): out.alpha_composite(p, (10 + (i % 2) * (pw + 10), 10 + (i // 2) * (ph + 10)))
    out.convert('RGB').save('/home/claude/mk/windows_close_colors.png'); print(out.size); sys.exit()
if len(sys.argv) > 1:
    ps = [head('inset_blue', "Inset box, plain X", "As shown before"),
          head('engraved', "X cut in, dark", "The X is darker than the box, with\nlight catching the lower edge"),
          head('engraved_dim', "X cut in, shallower", "A lighter X and a brighter edge:\na shallower cut, easier to see")]
    pw, ph = ps[0].width, ps[0].height
    out = Image.new('RGBA', (pw * 3 + 40, ph + 20), (10, 11, 14, 255))
    for i, p in enumerate(ps): out.alpha_composite(p, (10 + i * (pw + 10), 10))
    out.convert('RGB').save('/home/claude/mk/windows_close_engraved.png'); print(out.size); sys.exit()
ps = [head('flat', "As mocked", "Square navy box, bright blue edge"),
      head('inset', "Inset", "Pressed in like the header: shadow\ntop and left, light bottom and right"),
      head('inset_blue', "Inset + faint blue edge", "Inset, with a dim blue outline\nso it still reads as a button")]
pw, ph = ps[0].width, ps[0].height
out = Image.new('RGBA', (pw * 3 + 40, ph + 20), (10, 11, 14, 255))
for i, p in enumerate(ps): out.alpha_composite(p, (10 + i * (pw + 10), 10))
out.convert('RGB').save('/home/claude/mk/windows_close_inset.png'); print(out.size)
