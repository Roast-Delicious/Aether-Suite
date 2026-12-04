# Zone exits in directions (user Dec 4 13:15): "I'm running through the
# Wetlands to the Badlands. I don't know where the exit is, or what map I
# should go to next." Mockup: the directions list the zones in order with
# each exit; the waypoint sits on the exit you're heading for and jumps to
# the next when you cross. Crossing spots here are APPROXIMATE (no
# published coordinates found; the build would use checked ones).
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = '/home/claude/aether-suite/'
FD = R + 'AetherHub/Media/Fonts/FiraSans-'
def F(n, w='Regular'): return ImageFont.truetype(FD + w + '.ttf', n)
GOLD = (255, 176, 0); BLUE = (77, 166, 255); NAVY = (19, 40, 74); WHITE = (240, 243, 248)
DIM = (150, 156, 171); GREEN = (115, 230, 128); BG = (12, 15, 22)
MEDIA = R + 'AetherHub/Media/'

def tint(name, col, size):
    im = Image.open(MEDIA + name + '.tga').convert('RGBA').resize((size, size), Image.LANCZOS)
    a = np.asarray(im)[..., 3]
    out = np.zeros((size, size, 4), np.uint8); out[..., :3] = col; out[..., 3] = a
    return Image.fromarray(out, 'RGBA')

def star_pin(size, glow=True):
    im = Image.new('RGBA', (size * 3, size * 3), (0, 0, 0, 0))
    if glow:
        g = tint('wp_glow', GOLD, size * 3); im.alpha_composite(g)
    for n, c in (('wp_disc', NAVY), ('wp_ring', GOLD), ('wp_star', GOLD)):
        im.alpha_composite(tint(n, c, size), (size, size))
    return im

def exit_pin(size, n, active):
    im = Image.new('RGBA', (size * 3, size * 3), (0, 0, 0, 0))
    if active: im.alpha_composite(tint('wp_glow', GOLD, size * 3))
    im.alpha_composite(tint('wp_disc', NAVY, size), (size, size))
    im.alpha_composite(tint('wp_ring', GOLD if active else BLUE, size), (size, size))
    d = ImageDraw.Draw(im)
    d.text((size * 1.5, size * 1.5), str(n), font=F(int(size * 0.62), 'Bold'), fill=GOLD if active else BLUE, anchor='mm')
    return im

def put(base, pin, x, y):
    base.alpha_composite(pin, (int(x - pin.width / 2), int(y - pin.height / 2)))

def dashed(d, pts, col, w, dash=10, gap=7):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5; t = 0
        while t < L:
            a, b = t / L, min(t + dash, L) / L
            d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=col, width=w)
            t += dash + gap

# ---- the continent map (the user's own screenshot), the Khaz Modan part, 2x
SRC = Image.open('/mnt/user-data/uploads/b4afbbc1-image.png').convert('RGBA')
BOX = (470, 395, 720, 640)          # Wetlands down to the Badlands
S = 2.4
mp = SRC.crop(BOX).resize((int((BOX[2] - BOX[0]) * S), int((BOX[3] - BOX[1]) * S)), Image.LANCZOS)
def P(x, y): return ((x - BOX[0]) * S, (y - BOX[1]) * S)     # screenshot px -> map panel px
YOU = P(570, 448)                   # you, in the Wetlands
EXIT1 = P(588, 489)                 # Dun Algaz: Wetlands -> Loch Modan (approx.)
EXIT2 = P(613, 552)                 # south of the loch: Loch Modan -> Badlands (approx.)
DEST = P(590, 590)                  # Kargath, Gorrik (approx. on the continent)
d = ImageDraw.Draw(mp)
dashed(d, [YOU, EXIT1], GOLD, 5)
dashed(d, [EXIT1, (EXIT1[0] + 30, EXIT1[1] + 60), EXIT2], BLUE, 4)
dashed(d, [EXIT2, DEST], BLUE, 4)
put(mp, exit_pin(34, 1, True), *EXIT1)
put(mp, exit_pin(28, 2, False), *EXIT2)
put(mp, star_pin(30, False), *DEST)
# zone names
for name, (x, y) in (('Wetlands', P(545, 420)), ('Loch Modan', P(650, 505)), ('Badlands', P(640, 605)), ('Dun Morogh', P(515, 510))):
    d.text((x, y), name, font=F(22, 'SemiBold'), fill=WHITE, anchor='mm', stroke_width=3, stroke_fill=(30, 22, 10))
# you: a simple gold arrow (the game's own arrow is under it)
d.text((YOU[0] + 18, YOU[1] - 26), 'You', font=F(18, 'Bold'), fill=GOLD, stroke_width=3, stroke_fill=(30, 22, 10))
# frame
panel = Image.new('RGBA', (mp.width + 4, mp.height + 4), BLUE + (255,)); panel.alpha_composite(mp, (2, 2))

# ---- the directions window (Aether look)
W, H = 560, 300
win = Image.new('RGBA', (W, H), (13, 16, 23, 240)); dw = ImageDraw.Draw(win)
dw.rectangle([0, 0, W - 1, H - 1], outline=BLUE, width=2)
dw.rectangle([2, 2, W - 3, 44], fill=NAVY)
dw.line([(2, 44), (W - 3, 44)], fill=GOLD, width=2)
dw.text((16, 23), 'To Gorrik (Badlands)', font=F(22, 'SemiBold'), fill=GOLD, anchor='lm')
dw.rectangle([W - 40, 10, W - 14, 36], outline=BLUE, width=2); dw.text((W - 27, 23), 'x', font=F(18, 'Bold'), fill=WHITE, anchor='mm')
rows = [('done', 'Leave Undercity, through the Arathi Highlands', None),
        ('now', 'Wetlands: south through Dun Algaz', 'into Loch Modan   (exit 1 on your map)   ~2 min'),
        ('next', 'Loch Modan: past the loch, south', 'into the Badlands   (exit 2 on your map)   ~3 min'),
        ('next', 'Badlands: walk to Gorrik', 'Kargath   (4, 45)   ~1 min')]
y = 62
for kind, a, b in rows:
    if kind == 'done':
        dw.line([(18, y + 11), (24, y + 17), (34, y + 4)], fill=GREEN, width=3); col, col2 = DIM, DIM
    elif kind == 'now':
        dw.text((18, y + 9), '›', font=F(30, 'Bold'), fill=GOLD, anchor='lm'); col, col2 = GOLD, WHITE
    else:
        col, col2 = WHITE, DIM
    dw.text((44, y), a, font=F(19, 'SemiBold' if kind == 'now' else 'Regular'), fill=col)
    if b: dw.text((44, y + 25), b, font=F(16), fill=col2)
    y += 58 if b else 40
dw.text((16, H - 22), 'The waypoint is on exit 1. Cross into Loch Modan and it moves to exit 2.', font=F(15), fill=DIM, anchor='lm')

# ---- sheet
out = Image.new('RGB', (panel.width + W + 60, max(panel.height, H) + 110), BG)
do = ImageDraw.Draw(out)
do.text((20, 14), 'Directions with zone exits: running from the Wetlands to the Badlands', font=F(24, 'SemiBold'), fill=WHITE)
do.text((20, 48), 'Gold dashes: the leg you’re on, to exit 1 (glowing).  Blue: the legs after it.  Star: where you’re going.  '
        'Exit spots in this mockup are approximate.', font=F(16), fill=DIM)
out.paste(panel, (20, 84), panel)
out.paste(win, (panel.width + 40, 84), win)
out.save(R + 'mock/out_zone_exits.png'); print(out.size)
