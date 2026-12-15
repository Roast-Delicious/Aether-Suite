# Mist around the text, not through it (user Dec 15 11:22: "all text should
# have a background that blocks out the mist. mist should go around the
# text, not through it"). The Pack: today vs a hard plate behind each line
# vs a soft plate (the mist thins out just before the words).
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
src = open('/home/claude/aether-suite/mock/windows_mist_flow.py').read().split("d = '/home/claude/mk/mistflow'")[0]
exec(src)
_h = open('/home/claude/aether-suite/mock/windows_header_depth.py').read()
exec(_h[_h.index('NAVY_D ='):_h.index('def header(')])
MISTF = make_mist(7.0)
_base_m = MISTF
def MISTF(w, h):
    im = _base_m(w, h); a = np.array(im).astype(float)
    a[..., :3] = PANEL + (a[..., :3] - PANEL) * 1.7   # about as strong as your screenshot
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
W2, H2 = 470, 420
def pack(kind):
    im = bg(W2 + 80, H2 + 60, 700, 900)
    box = (40, 30, 40 + W2, 30 + H2); x0, y0, x1, y1 = box
    im.alpha_composite(MISTF(x1 - x0 + 1, y1 - y0 + 1), (x0, y0))
    lines(im, box, a_mul=FADE, gold_a=255 * 0.5)
    strip(im, x0 + 1, y0 + 1, x1 - 1, y0 + 30, 'inset')
    # the texts: (x, y, string, size, color, weight, anchor)
    T = [(x0 + 12, y0 + 16, "AETHER PACK", 17, (77, 166, 255), 'SemiBold', 'lm'),
         (x0 + 12, y0 + 50, "Arrows: 1,256", 16, GOLD, 'SemiBold', 'lm'),
         (x1 - 12, y0 + 50, "buy 1 stack to fill", 14, WHITE, 'Regular', 'rm'),
         (x0 + 12, y0 + 140, "Quest items  3", 16, GOLD, 'SemiBold', 'lm'),
         (x0 + 12, y0 + 230, "Consumables  5", 16, GOLD, 'SemiBold', 'lm'),
         (x0 + 12, y0 + 320, "Junk  2   57", 16, GOLD, 'SemiBold', 'lm'),
         (x0 + 12, y1 - 22, "Bags", 14, DIM, 'Regular', 'lm'),
         (x1 - 12, y1 - 22, "8 free", 14, (34, 230, 80), 'SemiBold', 'rm')]
    d = ImageDraw.Draw(im)
    if kind != 'now':
        plate = Image.new('L', im.size, 0); dp = ImageDraw.Draw(plate)
        for x, y, s, n, c, wgt, anc in T:
            bb = d.textbbox((x, y), s, font=F(n, wgt), anchor=anc)
            pad = 5 if kind == 'hard' else 9
            dp.rectangle([bb[0] - pad, bb[1] - pad + 1, bb[2] + pad, bb[3] + pad - 1], fill=255)
        if kind == 'soft':
            plate = plate.filter(ImageFilter.GaussianBlur(5))
            plate = plate.point(lambda v: min(255, int(v * 1.6)))
        body = Image.new('RGBA', im.size, PANEL + (255,)); body.putalpha(plate)
        # only inside the window body (under the strip it's the strip)
        clip = Image.new('L', im.size, 0); ImageDraw.Draw(clip).rectangle([x0 + 1, y0 + 32, x1 - 1, y1 - 1], fill=255)
        body.putalpha(Image.fromarray(np.minimum(np.array(plate), np.array(clip))))
        im.alpha_composite(body)
        d = ImageDraw.Draw(im)
    # gold divider lines after headings (like the pack)
    for yy in (140, 230, 320):
        hb = d.textbbox((x0 + 12, y0 + yy), "Consumables  5", font=F(16, 'SemiBold'), anchor='lm')
        d.line([x0 + 150, y0 + yy, x1 - 12, y0 + yy], fill=(60, 110, 175, 255), width=1)
    for x, y, s, n, c, wgt, anc in T: text(d, (x, y), s, n, c, wgt, anc)
    for row, (yy, items) in enumerate(((70, [7, 7, 7, 7, 7]), (160, [0, 1, 2]), (250, [3, 4, 5, 6, 8]), (340, [0, 2]))):
        for k, ic in enumerate(items):
            sx, sy = x0 + 12 + k * 54, y0 + yy
            d.rectangle([sx, sy, sx + 49, sy + 49], fill=SOCK + (255,), outline=BLUE + (150,))
            im.alpha_composite(ICONS[ic].resize((48, 48), Image.LANCZOS), (sx + 1, sy + 1))
    return im
opts = [('now', "Now", "The mist runs behind the words"),
        ('hard', "Solid plates", "A dark plate behind each line: the\nmist stops at a clean edge"),
        ('soft', "Soft plates", "The same, with soft edges: the mist\nthins out just before the words")]
ps = [caption(pack(k), t, s) for k, t, s in opts]
pw, ph = ps[0].width, ps[0].height
out = Image.new('RGBA', (pw * 3 + 40, ph + 20), (10, 11, 14, 255))
for i, p in enumerate(ps): out.alpha_composite(p, (10 + i * (pw + 10), 10))
out.convert('RGB').save('/home/claude/mk/mist_around_text.png'); print(out.size)
