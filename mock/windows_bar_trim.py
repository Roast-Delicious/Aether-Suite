# Windows in the action-bar look (user Dec 15 08:12: "our windows, like pack,
# character, talents, skills, vendor ... don't really match the action bars.
# I like how the action bars look"). Same Backpack window four ways:
# Now (style A windows) vs A/B/C taken from AetherBars' trim.
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
sys.path.insert(0, '/home/claude/aether-suite/mock')
import skins_lib as S
FD = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-'
def F(n, w='Regular'): return ImageFont.truetype(FD + w + '.ttf', n)
GOLD = (255, 176, 0); BLUE = (77, 179, 255); NAVY = (19, 40, 74); PANEL = (12, 14, 19)
SOCK = (13, 13, 13); WHITE = (235, 238, 245); DIM = (150, 156, 170)
M = 2                                  # bar trim pixel unit on the user's screen
BARS = Image.open('/home/claude/mk/bars.png').convert('RGBA')
SHOT = Image.open('/mnt/user-data/uploads/b41e1604-image.png').convert('RGBA')
# real icons from the user's bars
ICX = [10, 66, 122, 463, 519, 575, 631]
ICONS = [BARS.crop((x + 3, 100, x + 37, 134)) for x in ICX]   # bottom-left: no key number
ICONS += [BARS.crop((993, 88, 1027, 122)), BARS.crop((1047, 88, 1081, 122))]   # top-left: no count

def bg(w, h, ox, oy):
    return SHOT.crop((ox, oy, ox + w, oy + h)).filter(ImageFilter.GaussianBlur(2))

def text(d, xy, s, n, c, w='Regular', anchor='la', shadow=True):
    if shadow: d.text((xy[0] + 1, xy[1] + 1), s, font=F(n, w), fill=(0, 0, 0, 220), anchor=anchor)
    d.text(xy, s, font=F(n, w), fill=c + (255,), anchor=anchor)

def trim(im, box, fill=PANEL, alpha=255, corners=True):
    """AetherBars' panel: fill, blue outer line, soft glow, inner line, gold L corners."""
    x0, y0, x1, y1 = box
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rectangle(box, fill=fill + (alpha,))
    for inset, w, a in ((-3 * M, 3 * M, 30), (0, M, 255), (3 * M, M, 77)):
        for k in range(w):
            i = inset + k
            d.rectangle([x0 + i, y0 + i, x1 - i, y1 - i], outline=BLUE + (a,))
    if corners:
        for cx, cy, ix, iy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
            def r(ax, ay, bx, by, a=255):
                d.rectangle([min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)], fill=GOLD + (a,))
            r(cx, cy, cx + ix * 13, cy + iy * 2)           # as measured on your bars
            r(cx, cy, cx + ix * 2, cy + iy * 13)
            fx, fy = cx + ix * 5, cy + iy * 5
            r(fx, fy, fx + ix * 7, fy, 230)
            r(fx, fy, fx, fy + iy * 7, 230)
    im.alpha_composite(L)

def socket(im, d, x, y, s, icon=None, count=None):
    d.rectangle([x, y, x + s - 1, y + s - 1], fill=SOCK + (255,), outline=BLUE + (150,))
    if icon is not None:
        im.alpha_composite(icon.resize((s - 2, s - 2), Image.LANCZOS), (x + 1, y + 1))
    if count: text(d, (x + s - 4, y + s - 3), str(count), 15, WHITE, 'SemiBold', 'rd')

def sqbutton(d, box, label, size=15):
    d.rectangle(box, fill=NAVY + (255,), outline=BLUE + (255,))
    text(d, ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), label, size, WHITE, 'SemiBold', 'mm')

def close(d, x, y, s=24):
    d.rectangle([x, y, x + s, y + s], fill=NAVY + (255,), outline=BLUE + (255,))
    k = 6; cx, cy = x + s / 2, y + s / 2
    d.line([cx - k, cy - k, cx + k, cy + k], fill=WHITE, width=2); d.line([cx - k, cy + k, cx + k, cy - k], fill=WHITE, width=2)

COLS, ROWS, SZ, GAP = 7, 4, 50, 4
ITEMS = {0: (0, None), 1: (1, None), 2: (2, None), 5: (5, 2), 6: (6, 5), 8: (7, 156), 9: (8, 10), 11: (3, None), 12: (4, None)}
W, H = 470, 338

def grid(im, d, gx, gy):
    for i in range(COLS * ROWS):
        x = gx + (i % COLS) * (SZ + GAP); y = gy + (i // COLS) * (SZ + GAP)
        it = ITEMS.get(i)
        socket(im, d, x, y, SZ, ICONS[it[0]] if it else None, it[1] if it else None)

def money(d, x, y):
    for k, (v, c) in enumerate((("12", GOLD), ("47", (205, 212, 225)), ("80", (215, 130, 70)))):
        text(d, (x + k * 52, y), v, 16, WHITE, 'SemiBold', 'lm')
        d.ellipse([x + k * 52 + 24, y - 6, x + k * 52 + 36, y + 6], fill=c + (255,))

def opt_now():
    im = bg(W + 80, H + 80, 900, 300); cv = S.Canvas(im); S.U = 1.42
    cv.window((40, 40, 40 + W, 40 + H), "Backpack", chevrons=True, strip=24, chev3d=True)
    cv.close(40 + W - 20, 40 + 18)
    d = cv.d
    big = Image.new('RGBA', cv.im.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(big)
    SS = S.SS
    for i in range(COLS * ROWS):
        x = 52 + (i % COLS) * (SZ + GAP); y = 92 + (i // COLS) * (SZ + GAP)
        X, Y = x * SS, y * SS
        dd.rounded_rectangle([X, Y, X + SZ * SS, Y + SZ * SS], 4 * SS, fill=NAVY + (255,), outline=BLUE + (255,), width=SS)
        it = ITEMS.get(i)
        if it: big.alpha_composite(ICONS[it[0]].resize(((SZ - 6) * SS, (SZ - 6) * SS), Image.LANCZOS), (X + 3 * SS, Y + 3 * SS))
    cv.over(big)
    cv.button((52, 40 + H - 46, 152, 40 + H - 16), "Sort")
    cv.button((160, 40 + H - 46, 260, 40 + H - 16), "Lock")
    out = cv.done(); d = ImageDraw.Draw(out, 'RGBA')
    money(d, 300, 40 + H - 31)
    for i in range(COLS * ROWS):
        it = ITEMS.get(i)
        if it and it[1]:
            x = 52 + (i % COLS) * (SZ + GAP); y = 92 + (i // COLS) * (SZ + GAP)
            text(d, (x + SZ - 5, y + SZ - 4), str(it[1]), 15, WHITE, 'SemiBold', 'rd')
    return out.convert('RGBA')

def opt(kind):
    im = bg(W + 80, H + 80, 900, 300)
    x0, y0, x1, y1 = 40, 40, 40 + W, 40 + H
    trim(im, (x0, y0, x1, y1))
    d = ImageDraw.Draw(im, 'RGBA')
    if kind == 'B':                       # square navy title strip, gold underline
        d.rectangle([x0 + 4 * M, y0 + 4 * M, x1 - 4 * M, y0 + 36], fill=NAVY + (255,))
        d.line([x0 + 10 * M + 4, y0 + 36, x1 - 10 * M - 4, y0 + 36], fill=GOLD + (220,), width=1)
        text(d, ((x0 + x1) / 2, y0 + 22), "Backpack", 19, GOLD, 'SemiBold', 'mm')
    else:                                 # title on the panel, thin blue divider
        text(d, (x0 + 18, y0 + 22), "Backpack", 19, GOLD, 'SemiBold', 'lm')
        d.line([x0 + 4 * M + 6, y0 + 40, x1 - 4 * M - 6, y0 + 40], fill=BLUE + (90,), width=1)
    close(d, x1 - 36, y0 + 10)
    gx, gy = x0 + 13, y0 + 54
    if kind == 'C':                       # sections as their own small bar panels
        gw = COLS * (SZ + GAP) - GAP; gh = ROWS * (SZ + GAP) - GAP
        trim(im, (gx - 7, gy - 7, x1 - 13, gy + gh + 6), fill=(8, 9, 12))
        trim(im, (gx - 7, y1 - 54, x1 - 13, y1 - 12), fill=(8, 9, 12))
        d = ImageDraw.Draw(im, 'RGBA')
    grid(im, d, gx, gy)
    sqbutton(d, (x0 + 14, y1 - 46, x0 + 106, y1 - 18), "Sort")
    sqbutton(d, (x0 + 114, y1 - 46, x0 + 206, y1 - 18), "Lock")
    money(d, x0 + 262, y1 - 32)
    return im

def caption(im, t1, t2):
    out = Image.new('RGBA', (im.width, im.height + 92), (16, 18, 24, 255)); d = ImageDraw.Draw(out)
    d.text((16, 10), t1, font=F(26, 'SemiBold'), fill=GOLD)
    y = 46
    for line in t2.split('\n'):
        d.text((16, y), line, font=F(17), fill=(200, 205, 215)); y += 22
    out.alpha_composite(im, (0, 92)); return out

panels = [
    caption(opt_now(), "Now", "Rounded, glow, navy title strip,\nchevrons, rounded navy slots"),
    caption(opt('A'), "A  Bar trim", "Square panel, thin blue lines, gold\ncorners, slots like empty bar buttons"),
    caption(opt('B'), "B  Bar trim + title strip", "A, plus a square navy title strip\nwith the gold underline"),
    caption(opt('C'), "C  Bar trim, sections", "A, with the slots and buttons in\ntheir own panels, like bar blocks"),
]
pw = panels[0].width; ph = panels[0].height
top = Image.new('RGBA', (pw * 4 + 50, 0))
ref_h = BARS.height + 52
out = Image.new('RGBA', (pw * 4 + 50, ref_h + ph + 20), (10, 11, 14, 255)); d = ImageDraw.Draw(out)
d.text((16, 10), "Your action bars (from your screenshot):", font=F(24, 'SemiBold'), fill=GOLD)
out.alpha_composite(BARS, (16, 46))
for i, p in enumerate(panels):
    out.alpha_composite(p, (10 + i * (pw + 10), ref_h + 10))
out.convert('RGB').save('/home/claude/mk/windows_bar_trim.png')
print(out.size)
