# General tooltip restyle + new spot (user, Dec 1 04:00): tooltip overlaps the
# tracker reward card; recolor it and move it to the empty space left of the
# meter, above the XP bar. On the user's screenshot (Dec 1 03:57).
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC = '/mnt/user-data/uploads/5011bbc8-image.png'
F = '../AetherHub/Media/Fonts/FiraSans-%s.ttf'
def font(w, s): return ImageFont.truetype(F % w, s)
GOLD, BLUE, NAVY, WHITE, GRAY = (255, 176, 0), (77, 166, 255), (14, 26, 48), (235, 235, 235), (160, 166, 178)
HP = (30, 200, 60)
LINES = [("Level 30 Human (Player)", None), ("Warlock", (135, 136, 238)), ("Alliance", None)]

K = 3960 / 2420     # the screenshot is 3960 wide; coordinates below are read at 2420
def tip(style, name="Dotu Now", k=1.0):
    big = tip1(style, name)
    return big.resize((round(big.width * k / 2), round(big.height * k / 2)), Image.LANCZOS), round(14 * k)

def tip1(style, name):
    S = 2
    W, H = 232 * S, 128 * S
    pad = 14 * S
    L = Image.new('RGBA', (W + 2 * pad, H + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    box = (pad, pad, pad + W - 1, pad + H - 13 * S)
    bg = {'A': NAVY + (242,), 'B': NAVY + (242,), 'C': (12, 13, 18, 228), 'D': NAVY + (242,)}[style]
    edge = {'A': BLUE, 'B': GOLD, 'C': BLUE, 'D': BLUE}[style]
    if style in 'AD':     # soft blue glow like the reward card
        g = Image.new('RGBA', L.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle(box, 6 * S, outline=BLUE + (200,), width=4 * S)
        L.alpha_composite(g.filter(ImageFilter.GaussianBlur(5 * S)))
    d.rounded_rectangle(box, 6 * S, fill=bg, outline=edge + (235,), width=S)
    x, y = pad + 12 * S, pad + 9 * S
    ncol = GOLD if style in 'AD' else WHITE
    if style == 'D':
        d.rounded_rectangle((box[0] + 1, box[1] + 1, box[2] - 1, box[1] + 34 * S), 5 * S, fill=(28, 52, 92, 255))
    d.text((x, y), name, font=font('SemiBold', 19 * S), fill=ncol + (255,)); y += 30 * S
    if style == 'A':
        d.line((x, y - 2 * S, box[2] - 12 * S, y - 2 * S), fill=GOLD + (140,), width=S)
    y += 3 * S
    for t, c in LINES:
        d.text((x, y), t, font=font('Regular', 15 * S), fill=(c or (GRAY if style != 'C' else (200, 200, 205))) + (255,)); y += 19 * S
    # health bar under the box, like the game's
    by = box[3] + 4 * S
    d.rectangle((box[0], by, box[2], by + 5 * S), fill=(10, 10, 12, 230))
    d.rectangle((box[0] + S, by + S, box[2] - S, by + 4 * S), fill=HP + (255,))
    return L

shot = np.asarray(Image.open(SRC).convert('RGB')).copy()
def k(v): return round(v * K)
# take the old tooltip out (it sat at 1728-1957 x 705-822)
mask = np.zeros(shot.shape[:2], np.uint8); mask[k(700):k(826), k(1722):k(1958)] = 255                       # keep the tracker's edge
clean = cv2.inpaint(shot, mask, 9, cv2.INPAINT_TELEA)
clean = Image.fromarray(clean).convert('RGBA')

f = font('SemiBold', 26); fs = font('Regular', 17)
cards = []
names = {'A': 'A  Match the reward card', 'B': 'B  Navy, gold edge', 'C': 'C  Dark glass, blue edge', 'D': 'D  Blue name band'}
for st in 'ABCD':
    t, pad = tip(st, k=K)
    c = Image.new('RGBA', (990, 900), (18, 18, 22, 255)); d = ImageDraw.Draw(c)
    d.text((14, 10), names[st], font=f, fill=(GOLD if st != 'B' else GOLD) + (255,))
    bg = clean.crop((k(1690), k(1150), k(1690) + 470, k(1150) + 300))
    bg.alpha_composite(t, (10, 4))
    c.paste(bg, (14, 50)); d.text((500, 60), "actual size", font=fs, fill=(150, 150, 150, 255))
    z = t.resize((t.width * 2, t.height * 2), Image.LANCZOS)
    c.alpha_composite(z.crop((0, 0, min(z.width, 970), z.height)), (4, 360))
    d.text((500, 90), "zoom x2 below", font=fs, fill=(150, 150, 150, 255))
    cards.append(c)
sheet = Image.new('RGBA', (2 * 990 + 30, 2 * 900 + 30), (10, 10, 12, 255))
for i, c in enumerate(cards): sheet.alpha_composite(c, (10 + (i % 2) * 1000, 10 + (i // 2) * 910))
sheet.convert('RGB').save('out_tooltip_styles.png')

# new spot: bottom right corner of the tooltip just left of the meter, above the XP bar
scr = clean.copy(); t, pad = tip('A', k=K)
right, bottom = k(1928), k(1318)
scr.alpha_composite(t, (right - t.width + pad, bottom - t.height + pad))
d = ImageDraw.Draw(scr)
scr.convert('RGB').resize((2420, 1512), Image.LANCZOS).save('out_tooltip_spot.png')
scr.crop((k(1500), k(450), k(2420), k(1512))).convert('RGB').save('out_tooltip_spot_zoom.png')
print('ok')
