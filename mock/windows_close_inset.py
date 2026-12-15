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
        if kind == 'inset_blue':
            d.rectangle([x - 1, y - 1, x + s + 1, y + s + 1], outline=BLUE + (150,))
    k = 6; cx, cy = x + s / 2, y + s / 2 + (1 if kind != 'flat' else 0)
    d.line([cx - k, cy - k, cx + k, cy + k], fill=WHITE, width=2); d.line([cx - k, cy + k, cx + k, cy - k], fill=WHITE, width=2)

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

ps = [head('flat', "As mocked", "Square navy box, bright blue edge"),
      head('inset', "Inset", "Pressed in like the header: shadow\ntop and left, light bottom and right"),
      head('inset_blue', "Inset + faint blue edge", "Inset, with a dim blue outline\nso it still reads as a button")]
pw, ph = ps[0].width, ps[0].height
out = Image.new('RGBA', (pw * 3 + 40, ph + 20), (10, 11, 14, 255))
for i, p in enumerate(ps): out.alpha_composite(p, (10 + i * (pw + 10), 10))
out.convert('RGB').save('/home/claude/mk/windows_close_inset.png'); print(out.size)
