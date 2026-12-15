# Soft-edged reading pane (user Dec 15 11:26: "combine soft and reading pane.
# Let's make it a pane but give it soft edges. Prep vendor and quest window
# mockups as well"). The content side is solid, its edges fade into the mist;
# the mist stays in the margins and between the windows' parts.
import textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
src = open('/home/claude/aether-suite/mock/windows_mist_hub.py').read().split("opts = [")[0]
exec(src)
FEATHER = 9

def softpane(im, rect):
    """Solid window-color pane over rect, its edges fading out over FEATHER px."""
    x0, y0, x1, y1 = rect
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).rectangle([x0 + FEATHER // 2, y0 + FEATHER // 2, x1 - FEATHER // 2, y1 - FEATHER // 2], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(FEATHER / 2))
    p = Image.new('RGBA', im.size, PANEL + (255,)); p.putalpha(m); im.alpha_composite(p)

# ---- Hub: re-use hub() but with the soft pane in place of 'pane'
_hub = hub
def hub_soft():
    im = bg(HW + 80, HH + 60, 650, 850)
    return None

src2 = open('/home/claude/aether-suite/mock/windows_mist_hub.py').read()
src2 = src2[src2.index('def hub(kind):'):src2.index('opts = [')]
src2 = src2.replace("""    if kind == 'pane':
        d.rectangle([cx0 - 6, y0 + 38, cx1 + 4, y1 - 12], fill=PANEL + (255,), outline=BLUE + (60,))""",
"""    if kind == 'pane':
        d.rectangle([cx0 - 6, y0 + 38, cx1 + 4, y1 - 12], fill=PANEL + (255,), outline=BLUE + (60,))
    elif kind == 'softpane':
        softpane(im, (cx0 - 12, y0 + 36, cx1 + 8, y1 - 8))""")
exec(src2)

# ---- Vendor
GREEN_T = (30, 255, 0); BLUE_T = (0, 112, 221)
def vendor(kind):
    w, h = 560, 470
    im = bg(w + 80, h + 60, 1500, 900)
    box = (40, 30, 40 + w, 30 + h); x0, y0, x1, y1 = box
    im.alpha_composite(MISTF(x1 - x0 + 1, y1 - y0 + 1), (x0, y0))
    lines(im, box, a_mul=FADE, gold_a=255 * 0.5)
    strip(im, x0 + 1, y0 + 1, x1 - 1, y0 + 30, 'inset')
    if kind == 'softpane':
        softpane(im, (x0 + 8, y0 + 40, x1 - 8, y0 + 360))
        softpane(im, (x0 + 8, y1 - 92, x1 - 8, y1 - 8))
    d = ImageDraw.Draw(im)
    text(d, ((x0 + x1) / 2, y0 + 16), "Aldia", 17, GOLD, 'SemiBold', 'mm')
    items = [("Small Brown Pouch", 0, "5s", WHITE), ("Refreshing Spring Water", 6, "25c", WHITE), ("Brown Leather Satchel", 1, "25s", WHITE),
             ("Rough Arrow", 7, "10c", WHITE), ("Light Shot", 8, "10c", WHITE), ("Small Throwing Knife", 3, "42c", WHITE),
             ("Crude Throwing Axe", 4, "42c", WHITE), ("Balanced Throwing Dagger", 5, "2s 99c", GREEN_T),
             ("Weighted Throwing Axe", 2, "2s 99c", BLUE_T), ("Simple Wood", None, "38c", WHITE)]
    for i, (name, ic, price, col) in enumerate(items):
        cx = x0 + 18 + (i % 2) * 268; cy = y0 + 48 + (i // 2) * 60
        d.rectangle([cx, cy, cx + 43, cy + 43], fill=SOCK + (255,), outline=(col if col != WHITE else BLUE) + (150,))
        if ic is not None: im.alpha_composite(ICONS[ic].resize((42, 42), Image.LANCZOS), (cx + 1, cy + 1))
        d = ImageDraw.Draw(im)
        text(d, (cx + 52, cy + 4), name if len(name) < 22 else name[:20] + "…", 15, col, 'SemiBold', 'la')
        text(d, (cx + 52, cy + 26), price, 14, WHITE, 'Regular', 'la')
    text(d, ((x0 + x1) / 2, y0 + 352), "Page 1 of 2", 14, DIM, 'Regular', 'mm')
    by = y1 - 84
    d.rectangle([x0 + 18, by + 10, x0 + 61, by + 53], fill=SOCK + (255,), outline=BLUE + (150,))
    im.alpha_composite(ICONS[6].resize((42, 42), Image.LANCZOS), (x0 + 19, by + 11)); d = ImageDraw.Draw(im)
    text(d, (x0 + 72, by + 16), "Buy back: Tough Jerky", 15, WHITE, 'SemiBold', 'la')
    text(d, (x0 + 72, by + 38), "Last item you sold", 13, DIM, 'Regular', 'la')
    for k, lab in enumerate(("Repair", "Repair All")):
        bx = x1 - 26 - (k + 1) * 100
        d.rectangle([bx, by + 18, bx + 92, by + 46], fill=(16, 30, 52, 255), outline=BLUE + (140,))
        text(d, (bx + 46, by + 32), lab, 14, WHITE, 'SemiBold', 'mm')
    return im

# ---- Quest window
def quest(kind):
    w, h = 470, 560
    im = bg(w + 80, h + 60, 300, 700)
    box = (40, 30, 40 + w, 30 + h); x0, y0, x1, y1 = box
    im.alpha_composite(MISTF(x1 - x0 + 1, y1 - y0 + 1), (x0, y0))
    lines(im, box, a_mul=FADE, gold_a=255 * 0.5)
    strip(im, x0 + 1, y0 + 1, x1 - 1, y0 + 30, 'inset')
    if kind == 'softpane':
        softpane(im, (x0 + 8, y0 + 40, x1 - 8, y1 - 52))
    d = ImageDraw.Draw(im)
    text(d, ((x0 + x1) / 2, y0 + 16), "Iverron", 17, GOLD, 'SemiBold', 'mm')
    y = y0 + 52
    text(d, (x0 + 20, y), "A Good Friend", 19, GOLD, 'SemiBold', 'la'); y += 34
    body = ("Iverron was my friend, and he went to investigate the spiders in the cave to the north. "
            "He hasn't come back, and I fear the worst. Please, find him and bring him home safe.")
    for l in textwrap.wrap(body, 52): text(d, (x0 + 20, y), l, 15, WHITE, 'Regular', 'la'); y += 22
    y += 14
    text(d, (x0 + 20, y), "Quest Objectives", 17, GOLD, 'SemiBold', 'la'); y += 30
    for l in textwrap.wrap("Find Iverron by the cave to the north of Shadowglen.", 52):
        text(d, (x0 + 20, y), l, 15, WHITE, 'Regular', 'la'); y += 22
    y += 14
    text(d, (x0 + 20, y), "Rewards", 17, GOLD, 'SemiBold', 'la'); y += 30
    text(d, (x0 + 20, y), "You will receive:", 15, DIM, 'Regular', 'la'); y += 26
    for k, (name, ic) in enumerate((("Rough Arrow", 7), ("Light Shot", 8))):
        rx = x0 + 20 + k * 214
        d.rectangle([rx, y, rx + 40, y + 40], fill=SOCK + (255,), outline=BLUE + (150,))
        im.alpha_composite(ICONS[ic].resize((39, 39), Image.LANCZOS), (rx + 1, y + 1)); d = ImageDraw.Draw(im)
        text(d, (rx + 50, y + 20), name, 15, WHITE, 'SemiBold', 'lm')
    for k, lab in enumerate(("Accept", "Decline")):
        bx = x0 + 20 if k == 0 else x1 - 120
        d.rectangle([bx, y1 - 40, bx + 100, y1 - 14], fill=(16, 30, 52, 255), outline=BLUE + (140,))
        text(d, (bx + 50, y1 - 27), lab, 14, WHITE, 'SemiBold', 'mm')
    return im

rows = [("Hub", hub), ("Vendor", vendor), ("Quest", quest)]
panels = []
for name, fn in rows:
    a = caption(fn('now'), name + ": now", "The mist runs behind the text")
    b = caption(fn('softpane'), name + ": soft-edged pane", "Solid behind the text; its edges fade\ninto the mist around it")
    panels.append((a, b))
W_ = max(a.width + b.width for a, b in panels) + 30
H_ = sum(max(a.height, b.height) for a, b in panels) + 10 * (len(panels) + 1)
out = Image.new('RGBA', (W_, H_), (10, 11, 14, 255)); y = 10
for a, b in panels:
    out.alpha_composite(a, (10, y)); out.alpha_composite(b, (a.width + 20, y)); y += max(a.height, b.height) + 10
out.convert('RGB').save('/home/claude/mk/mist_softpane_all.png'); print(out.size)
for name, fn in rows:
    fn('softpane').convert('RGB').save('/home/claude/mk/softpane_%s.png' % name.lower())
