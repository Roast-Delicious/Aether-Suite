# Quest rewards on hover in the quest tracker (user, Dec 1 03:24: "I'm
# thinking tracker"). On the user's screenshot (Nov 30 17:01). Item names and
# icons are made-up placeholders.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC = '/mnt/user-data/uploads/952faccb-image.png'
F = '../AetherHub/Media/Fonts/FiraSans-%s.ttf'
def font(w, s): return ImageFont.truetype(F % w, s)
GOLD, BLUE, NAVY, WHITE, GRAY = (255, 176, 0), (77, 166, 255), (14, 26, 48), (235, 235, 235), (160, 166, 178)
GREEN, RARE = (30, 255, 0), (0, 112, 221)
SS = 2
shot = Image.open(SRC).convert('RGBA').crop((1500, 480, 2560, 1180))
ITEMS = [("Rockweaver's Gloves", GREEN, (90, 70, 50)), ("Harbor Watch Sash", GREEN, (60, 90, 120)), ("Menethil Walking Staff", RARE, (110, 80, 40))]

def panel(w, h):
    L = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), 7 * SS, fill=NAVY + (240,), outline=BLUE + (230,), width=SS)
    c = 12 * SS                                     # gold corner brackets
    for (x, y, sx, sy) in ((4, 4, 1, 1), (w - 5, 4, -1, 1), (4, h - 5, 1, -1), (w - 5, h - 5, -1, -1)):
        x, y = x * SS, y * SS
        d.line((x, y, x + sx * c, y), fill=GOLD + (255,), width=SS); d.line((x, y, x, y + sy * c), fill=GOLD + (255,), width=SS)
    return L, d
def icon(d, x, y, col, q, s=26):
    x, y, s = x * SS, y * SS, s * SS
    d.rounded_rectangle((x, y, x + s, y + s), 3 * SS, fill=col + (255,), outline=q + (255,), width=SS)
    d.line((x + s * .25, y + s * .7, x + s * .7, y + s * .25), fill=(230, 220, 200, 180), width=2 * SS)
def coin(d, x, y, col):
    x, y = x * SS, y * SS
    d.ellipse((x, y, x + 9 * SS, y + 9 * SS), fill=col + (255,), outline=(60, 40, 0, 255))
def text(d, x, y, s, f, col, anchor='la'): d.text((x * SS, y * SS), s, font=f, fill=col + (255,), anchor=anchor)

def full_card():
    w, h = 290, 258
    L, d = panel(w, h)
    fT, fB, fS = font('SemiBold', 17 * SS), font('Regular', 14 * SS), font('Regular', 12.5 * SS)
    text(d, 14, 12, "Unrequited Love", fT, GOLD)
    text(d, w - 14, 15, "Level 21", fS, GRAY, 'ra')
    d.line((14 * SS, 36 * SS, (w - 14) * SS, 36 * SS), fill=GOLD + (140,), width=SS)
    text(d, 14, 44, "Experience", fB, GRAY); text(d, w - 14, 44, "1,450 XP", fB, BLUE, 'ra')
    text(d, 14, 64, "Money", fB, GRAY)
    x = w - 14 - 70
    text(d, x, 64, "45", fB, WHITE); coin(d, x + 20, 68, (199, 199, 207)); text(d, x + 34, 64, "20", fB, WHITE); coin(d, x + 54, 68, (184, 115, 51))
    text(d, 14, 90, "Choose one:", fB, GOLD)
    y = 112
    for n, q, c in ITEMS:
        icon(d, 14, y, c, q); text(d, 48, y + 5, n, fB, q); y += 32
    d.line((14 * SS, (y + 2) * SS, (w - 14) * SS, (y + 2) * SS), fill=BLUE + (90,), width=SS)
    text(d, 14, y + 10, "Leads to 2 more quests, up to level 23", fS, BLUE)
    return L.resize((w, h), Image.LANCZOS)

def compact_card():
    w, h = 250, 96
    L, d = panel(w, h)
    fT, fB, fS = font('SemiBold', 15 * SS), font('Regular', 13.5 * SS), font('Regular', 12 * SS)
    text(d, 12, 10, "Rewards", fT, GOLD)
    text(d, w - 12, 12, "1,450 XP", fB, BLUE, 'ra')
    x = 12
    for n, q, c in ITEMS:
        icon(d, x, 38, c, q, 30); x += 38
    text(d, x + 6, 40, "pick one", fS, GRAY)
    text(d, x + 6, 56, "45", fB, WHITE); coin(d, x + 25, 60, (199, 199, 207)); text(d, x + 38, 56, "20", fB, WHITE); coin(d, x + 57, 60, (184, 115, 51))
    text(d, 12, 74, "Leads to 2 more quests", fS, BLUE)
    return L.resize((w, h), Image.LANCZOS)

def inline_rows():
    # under the quest in the tracker itself
    w, h = 372, 44
    L = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), 5 * SS, fill=(10, 20, 40, 200), outline=BLUE + (160,), width=SS)
    fB, fS = font('Regular', 13 * SS), font('Regular', 12 * SS)
    x = 8
    for n, q, c in ITEMS:
        icon(d, x, 8, c, q, 28); x += 34
    text(d, x + 8, 7, "1,450 XP", fB, BLUE)
    text(d, x + 8, 24, "45", fS, WHITE); coin(d, x + 25, 27, (199, 199, 207)); text(d, x + 38, 24, "20", fS, WHITE); coin(d, x + 56, 27, (184, 115, 51))
    text(d, w - 10, 15, "+2 in chain", fS, GOLD, 'ra')
    return L.resize((w, h), Image.LANCZOS)

def hover_mark(im, y):                      # the hovered quest's row: soft blue highlight
    o = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    d.rounded_rectangle((566, y, 980, y + 72), 6, fill=BLUE + (40,), outline=BLUE + (120,))
    return Image.alpha_composite(im, o)

def cursor(im, x, y):
    c = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    pts = [(x, y), (x, y + 22), (x + 6, y + 16), (x + 10, y + 25), (x + 14, y + 23), (x + 10, y + 14), (x + 17, y + 14)]
    d.polygon(pts, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255))
    return Image.alpha_composite(im, c)

out = []
a = hover_mark(shot, 134); card = full_card()
sh = Image.new('RGBA', a.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 140), (262, 142, 262 + card.width, 142 + card.height)); a = Image.alpha_composite(a, sh.filter(ImageFilter.GaussianBlur(8)))
a.alpha_composite(card, (258, 136)); a = cursor(a, 760, 150); out.append(('A  Full card beside the tracker', a))
b = hover_mark(shot, 134); card = compact_card()
b.alpha_composite(card, (300, 136)); b = cursor(b, 760, 150); out.append(('B  Compact card', b))
c = shot.copy()
# make room: push the rows below Unrequited Love down by 50 px
top = c.crop((0, 0, c.width, 212)); rest = c.crop((560, 222, c.width, c.height - 50))
c2 = shot.copy(); c2.paste(rest, (560, 272))
c2.paste(shot.crop((40, 222, 40 + c.width - 560, 272)), (560, 222))      # the gap: plain ground from the left
c2 = hover_mark(c2, 134)
cover = Image.new('RGBA', (c2.width - 560, 50), (0, 0, 0, 0))
c2.alpha_composite(inline_rows(), (598, 225)); c2 = cursor(c2, 760, 150)
out.append(('C  Rows open inside the tracker', c2))
fl = font('SemiBold', 26)
W, H = shot.size
sheet = Image.new('RGB', (W, (H + 50) * 3), (14, 16, 22)); d = ImageDraw.Draw(sheet)
for i, (n, im) in enumerate(out):
    sheet.paste(im.convert('RGB'), (0, i * (H + 50) + 50)); d.text((16, i * (H + 50) + 10), n, font=fl, fill=GOLD)
    im.convert('RGB').save('out_trkrew_%s.png' % n[0])
sheet.save('out_trkrew_compare.png')
print('ok')
