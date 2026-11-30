# Hub sidebar tabs moved down to clear the corner crest (user, Nov 30 16:52,
# on a v1.24.0 screenshot). Edits the screenshot: A +24 px, B +36 px.
import math, sys
from PIL import Image
SRC = sys.argv[1]
orig = Image.open(SRC).convert('RGB')
BG, HL, GOLD = (13, 13, 13), (29, 55, 74), (255, 176, 0)
CX, CY, R = 97.5, 75, 48
col = [orig.getpixel((250, y)) for y in range(108, 125)]
HTOP = 108 + next(i for i, p in enumerate(col) if p == HL or (p[2] > 60 and p[0] < 40))
notch = [y for y in range(100, 200) if orig.getpixel((90, y)) == GOLD]
NT, NB = HTOP + (167 - notch[-1]), notch[-1]   # top of the notch is shaded by the crest
print('highlight top', HTOP, 'notch', NT, NB)

# 1. the tabs with the crest taken off them, and the first "A" restored
src = orig.copy(); px = src.load()
for y in range(100, 140):
    for x in range(84, 160):
        if math.hypot(x - CX, y - CY) > R + 8: continue          # crest, its ring and its shadow
        p = px[x, y]
        if 89 <= x <= 91 and NT <= y <= NB: px[x, y] = GOLD
        elif x >= 92 and HTOP <= y <= 167:
            if p[2] >= p[0] or x < 102: px[x, y] = HL               # keep the gold text, clear the rest
        elif y >= 108: px[x, y] = BG
src.paste(orig.crop((204, 119, 217, 137)), (102, 119))     # the "A" of "Area" as "Action"'s A

def shifted(D):
    out = orig.copy()
    tabs = src.crop((84, HTOP - 2, 316, 515))
    out.paste(Image.new('RGB', (232, 515 + D - (HTOP - 2)), BG), (84, HTOP - 2))
    out.paste(tabs, (84, HTOP - 2 + D))
    # crest back on top, from the original
    mask = Image.new('L', orig.size, 0); m = mask.load()
    for y in range(20, 140):
        for x in range(40, 160):
            if math.hypot(x - CX, y - CY) <= R: m[x, y] = 255
    out.paste(orig, (0, 0), mask)
    # the sidebar box's top edge sits under the crest in the original too: keep it
    return out

for name, D in (('A', 24), ('B', 36)):
    im = shifted(D); im.save(f'out_tabs_down_{name}.png')
    im.crop((30, 20, 560, 330)).resize((1060, 620), Image.LANCZOS).save(f'out_tabs_down_{name}_zoom.png')
print('ok')
