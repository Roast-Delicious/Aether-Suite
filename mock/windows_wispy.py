# Option B made "wispy" like the bars (user Dec 15 08:16: "part of what I like
# about the action bar appearance is how wispy it appears due to the
# transparency ... opaque windows must remain opaque"). On the bars the
# lines and gold corners fade with the panel, so gold reads soft bronze and
# blue reads dim, and the world shows through. Four ways to get that with a
# solid window body.
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
src = open('/home/claude/aether-suite/mock/windows_bar_trim.py').read().split('panels = [')[0]
exec(src)
FADE = 0.42                       # how strong the bars' lines read on your screen

def lines(im, box, a_mul=1.0, glow=True, gold_a=255, thick=2):
    x0, y0, x1, y1 = box
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    specs = ((-3, 3, 30), (0, 1, 255), (3, 1, 77)) if glow else ((0, 1, 255), (3, 1, 77))
    for inset, w, a in specs:
        for k in range(w):
            i = inset + k
            d.rectangle([x0 + i, y0 + i, x1 - i, y1 - i], outline=BLUE + (int(a * a_mul),))
    for cx, cy, ix, iy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        def r(ax, ay, bx, by, a):
            d.rectangle([min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)], fill=GOLD + (int(a),))
        r(cx, cy, cx + ix * 13, cy + iy * thick, gold_a); r(cx, cy, cx + ix * thick, cy + iy * 13, gold_a)
        fx, fy = cx + ix * 5, cy + iy * 5
        r(fx, fy, fx + ix * 7, fy, gold_a * 0.9); r(fx, fy, fx, fy + iy * 7, gold_a * 0.9)
    im.alpha_composite(L)

def mist(w, h, seed=3):
    """Opaque body with a faint cool haze drifting through it."""
    rng = np.random.default_rng(seed)
    n = np.zeros((h, w))
    for sc, amp in ((90, 1.0), (40, 0.5), (18, 0.25)):
        small = rng.random((h // sc + 2, w // sc + 2))
        n += amp * np.array(Image.fromarray((small * 255).astype(np.uint8)).resize((w + sc, h + sc), Image.BICUBIC))[:h, :w] / 255
    n = (n - n.min()) / (n.max() - n.min())
    yy = np.linspace(0, 1, h)[:, None]
    haze = np.clip(n * 0.8 + (1 - yy) * 0.35, 0, 1) ** 1.6
    base = np.array(PANEL, float); hi = np.array((34, 52, 74), float)
    rgb = base + (hi - base) * haze[..., None] * 0.55
    out = np.dstack([rgb, np.full((h, w), 255)]).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')

def window(kind):
    im = bg(W + 80, H + 80, 700, 900)
    x0, y0, x1, y1 = 40, 40, 40 + W, 40 + H
    rim = 12 if kind in ('rim', 'both') else 0
    if rim:                                   # see-through band, like a bar panel
        R = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ImageDraw.Draw(R).rectangle([x0, y0, x1, y1], fill=(13, 13, 13, 70))
        im.alpha_composite(R)
    bx0, by0, bx1, by1 = x0 + rim, y0 + rim, x1 - rim, y1 - rim
    if kind in ('mist', 'both'):
        im.alpha_composite(mist(bx1 - bx0 + 1, by1 - by0 + 1), (bx0, by0))
    else:
        ImageDraw.Draw(im).rectangle([bx0, by0, bx1, by1], fill=PANEL + (255,))
    if rim:
        ImageDraw.Draw(im, 'RGBA').rectangle([bx0, by0, bx1, by1], outline=BLUE + (60,))
    faded = kind != 'solid'
    lines(im, (x0, y0, x1, y1), a_mul=FADE if faded else 1.0, gold_a=255 * (0.5 if faded else 1))
    d = ImageDraw.Draw(im, 'RGBA')
    ty0 = by0 + (0 if rim else 8)
    strip_a = 255
    d.rectangle([bx0 + (0 if rim else 8), ty0, bx1 - (0 if rim else 8), ty0 + 28], fill=NAVY + (strip_a,))
    d.line([bx0 + 14, ty0 + 28, bx1 - 14, ty0 + 28], fill=GOLD + (int(220 * (0.7 if faded else 1)),), width=1)
    text(d, ((x0 + x1) / 2, ty0 + 14), "Backpack", 19, GOLD, 'SemiBold', 'mm')
    close(d, bx1 - 30, ty0 + 3, 22)
    gx, gy = bx0 + 6 + (0 if rim else 7), ty0 + 42
    for i in range(COLS * ROWS):
        x = gx + (i % COLS) * (SZ + GAP); y = gy + (i // COLS) * (SZ + GAP)
        it = ITEMS.get(i)
        d.rectangle([x, y, x + SZ - 1, y + SZ - 1], fill=SOCK + (255,), outline=BLUE + (int(150 * (0.6 if faded else 1)),))
        if it:
            im.alpha_composite(ICONS[it[0]].resize((SZ - 2, SZ - 2), Image.LANCZOS), (x + 1, y + 1))
            if it[1]: text(d, (x + SZ - 4, y + SZ - 3), str(it[1]), 15, WHITE, 'SemiBold', 'rd')
    for bx, lab in ((gx, "Sort"), (gx + 100, "Lock")):
        box = (bx, by1 - 40, bx + 92, by1 - 12)
        if faded:   # softer, like the bars' utility buttons
            d.rectangle(box, fill=(16, 30, 52, 255), outline=BLUE + (120,))
            text(d, ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), lab, 15, WHITE, 'SemiBold', 'mm')
        else: sqbutton(d, box, lab)
    money(d, gx + 250, by1 - 26)
    return im

opts = [
    ('solid', "B as shown before", "Solid body, full-strength lines\nand corners"),
    ('faded', "B1  Faded trim", "Solid body; the lines and gold corners\nfaded the way the bars fade them"),
    ('rim', "B2  Wispy rim", "B1, and the frame is a see-through\nband round the solid body"),
    ('mist', "B3  Misty body", "B1, with a faint cool haze drifting\nthrough the solid body"),
    ('both', "B4  Rim + mist", "B2 and B3 together"),
]
ref_h = BARS.height + 52
panels = [caption(window(k), t, s) for k, t, s in opts]
pw, ph = panels[0].width, panels[0].height
out = Image.new('RGBA', (pw * 3 + 40, ref_h + ph * 2 + 30), (10, 11, 14, 255)); d = ImageDraw.Draw(out)
d.text((16, 10), "Your action bars (from your screenshot):", font=F(24, 'SemiBold'), fill=GOLD)
out.alpha_composite(BARS.crop((0, 0, min(BARS.width, pw * 3 + 20), BARS.height)), (16, 46))
for i, p in enumerate(panels):
    out.alpha_composite(p, (10 + (i % 3) * (pw + 10), ref_h + 10 + (i // 3) * (ph + 10)))
# bars zoom in the empty slot
z = BARS.crop((0, 0, 300, 150)).resize((600, 300), Image.LANCZOS)
d.text((10 + 2 * (pw + 10) + 16 + pw + 10 - pw, 0), "", font=F(10))
cap = Image.new('RGBA', (pw, ph), (16, 18, 24, 255)); dc = ImageDraw.Draw(cap)
dc.text((16, 10), "Your bars, up close", font=F(26, 'SemiBold'), fill=GOLD)
dc.text((16, 46), "Gold reads soft bronze, blue reads dim,\nand the world shows through", font=F(17), fill=(200, 205, 215))
cap.alpha_composite(z.resize((pw - 30, int((pw - 30) / 2))), (15, 120))
out.alpha_composite(cap, (10 + 2 * (pw + 10), ref_h + 10 + ph + 10))
out.convert('RGB').save('/home/claude/mk/windows_wispy.png'); print(out.size)
