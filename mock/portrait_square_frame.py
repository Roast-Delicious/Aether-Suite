# The two fixes on the whole player frame (user Dec 15 14:23: "show with
# portrait and rest of frame"), alive and as a ghost. From the user's
# screenshot; crest center and rings measured there (S = 80 units = 53 px
# radius, 1.33 px a unit).
from PIL import Image, ImageDraw, ImageFont
import math
SHOT = Image.open('/mnt/user-data/uploads/8c7fe33f-image.png').convert('RGBA')
GHOST = Image.open('/mnt/user-data/uploads/37af2cb1-image.png').convert('RGBA').crop((150, 128, 222, 200))
FD = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-'
BOX = (860, 1130, 1260, 1275)
CX, CY = 937.7 - BOX[0], 1201.7 - BOX[1]
U = 53 / 40.0
DARK = SHOT.getpixel((int(937.7 - 48), 1201))[:3]
GOLD = (230, 150, 20); BLUE_IN = None
SIDE = 80 / math.sqrt(2) * U
def frame(kind, ghost):
    im = SHOT.crop(BOX).copy()
    if ghost:
        m = GHOST.resize((int(SIDE), int(SIDE)), Image.LANCZOS)
        # the ghost fills the model square; the old rim hole (64 units) shows its edges
        hole_now = 32 * U
        L = Image.new('RGBA', im.size, (0, 0, 0, 0)); L.alpha_composite(m, (int(CX - SIDE / 2), int(CY - SIDE / 2)))
        mask = Image.new('L', im.size, 0); ImageDraw.Draw(mask).ellipse([CX - hole_now, CY - hole_now, CX + hole_now, CY + hole_now], fill=255)
        clear = Image.new('RGBA', im.size, DARK + (255,)); clear.putalpha(mask)
        im.alpha_composite(clear)            # empty hole first (dark)
        L.putalpha(Image.composite(L.split()[3], Image.new('L', im.size, 0), mask))
        im.alpha_composite(L)
    if kind == 'now': return im
    hole = SIDE / 2 - 1 * U
    d = ImageDraw.Draw(im)
    outer = (32.6 if kind == 'A' else 37.5) * U           # A: up to the gold ring; B: up to the blue ring
    ring = Image.new('RGBA', im.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(ring)
    dr.ellipse([CX - outer, CY - outer, CX + outer, CY + outer], fill=DARK + (255,))
    dr.ellipse([CX - hole, CY - hole, CX + hole, CY + hole], fill=(0, 0, 0, 0))
    im.alpha_composite(ring)
    d = ImageDraw.Draw(im)
    if kind == 'B':
        g = hole + 0.6 * U
        d.ellipse([CX - g, CY - g, CX + g, CY + g], outline=GOLD + (255,), width=2)
    # the class medallion and the level badge stay on top
    med = SHOT.crop(BOX).crop((int(CX + 37), int(CY - 19), int(CX + 64), int(CY + 19)))
    im.alpha_composite(med, (int(CX + 37), int(CY - 19)))
    badge = SHOT.crop(BOX).crop((int(CX - 14), int(CY + 34), int(CX + 14), int(CY + 62)))
    im.alpha_composite(badge, (int(CX - 14), int(CY + 34)))
    return im
def cap(im, t):
    im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    out = Image.new('RGBA', (im.width, im.height + 44), (16, 18, 24, 255)); d = ImageDraw.Draw(out)
    d.text((12, 8), t, font=ImageFont.truetype(FD + 'SemiBold.ttf', 24), fill=(255, 176, 0))
    out.alpha_composite(im, (0, 44)); return out
rows = []
for ghost in (False, True):
    rows.append([cap(frame(k, ghost), ("Now" if k == 'now' else ("A: smaller opening" if k == 'A' else "B: gold ring moves in")) + (" (ghost)" if ghost else ""))
                 for k in ('now', 'A', 'B')])
w, h = rows[0][0].width, rows[0][0].height
out = Image.new('RGBA', (w * 3 + 40, h * 2 + 30), (10, 11, 14, 255))
for r, row in enumerate(rows):
    for c, p in enumerate(row): out.alpha_composite(p, (10 + c * (w + 10), 10 + r * (h + 10)))
out.convert('RGB').save('/home/claude/mk/portrait_square_frame.png'); print(out.size, DARK)
