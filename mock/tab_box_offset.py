# Window tabs: where the navy box sits (cleanup Dec 22; user 07:54 "go ahead
# with mockup"). AetherSkins_Windows ties each row's box to an offset
# measured once from the first tab skinned, but the measurement never worked
# ("local _, ty = text.GetCenter and text:GetCenter()" keeps one value, so ty
# is nil): dy is 0, or -2 when the first tab skinned was the open one.
# Blizzard's tab (PanelTabButtonTemplate, 32 tall, hung from the window's
# bottom 2 px up) puts unselected text at +2 and the open tab's at -3.
#   python3 mock/tab_box_offset.py <outdir>
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FB = os.path.join(HERE, '..', 'AetherHub', 'Media', 'Fonts', 'FiraSans-SemiBold.ttf')
S = 1.55 * 3                       # the user's px per UI unit, x3 zoom
NAVY, DIM_NAVY, GOLD, BLUE, BODY = (19, 40, 74), (14, 22, 38), (245, 176, 0), (77, 166, 255), (9, 13, 22)
TABS = [("Merchant", True), ("Buyback", False)]


def row(dy, label, note):
    W, H = int(300 * S), int(62 * S)
    im = Image.new('RGB', (W, H + 60), (24, 20, 16))
    d = ImageDraw.Draw(im)
    top = 60
    edge = top + int(14 * S)                         # the window's bottom edge
    d.rectangle([0, top, W, edge], fill=BODY)
    d.line([0, edge, W, edge], fill=BLUE, width=max(1, int(S)))
    f = ImageFont.truetype(FB, int(12 * S))
    x = 14 * S
    for name, on in TABS:
        tw = 100 * S
        ty0 = edge - 2 * S                          # the tab hangs 2 px up into the window
        cy = ty0 + 16 * S                            # its center
        h = 12
        b0, b1 = cy - (dy + h / 2 + 7) * S, cy - (dy - h / 2 - 7) * S
        d.rectangle([x + 4 * S, b0, x + tw - 4 * S, b1], fill=NAVY if on else DIM_NAVY,
                    outline=GOLD if on else BLUE, width=max(1, int(S / 1.5)))
        d.text((x + tw / 2, (b0 + b1) / 2), name, font=f, fill=GOLD if on else (170, 180, 195), anchor='mm')
        x += tw + 6 * S
    lf = ImageFont.truetype(FB, 30)
    d.text((10, 8), label, font=lf, fill=(250, 214, 110))
    d.text((10, 40 - 4), note, font=ImageFont.truetype(FB, 20), fill=(190, 190, 190))
    return im


rows = [row(0, "Now, usually (dy 0)", "the box 1 px under the window's edge"),
        row(-2, "Now, sometimes (dy -2)", "if the open tab was the first one styled: 2 px lower, a 3 px gap"),
        row(2, "As first intended (+2, Blizzard's text line)", "the box touches the window's edge"),
        row(0, "Fix: always 0 (my pick)", "same as today's usual look, the same on every window, every time")]
sheet = Image.new('RGB', (rows[0].width, sum(r.height for r in rows) + 10 * len(rows)), (14, 16, 20))
y = 0
for r in rows:
    sheet.paste(r, (0, y)); y += r.height + 10
sheet.save(os.path.join(OUT, 'tab_box_offset.png'))
print('ok', sheet.size)
