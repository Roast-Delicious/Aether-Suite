# Soloable dungeons (user, Dec 13 07:27: "go with your pick" = B + C, rule "dungeon's top
# level + 15, adjustable in the Hub"): a toast left of the tracker when a dungeon turns
# soloable, and dungeon quests you can solo back in the tracker with a blue "solo" tag.
# Backdrop: the user's own screenshot (refs/continent_src.png, 2560x1600), tracker area
# blurred out, everything drawn at the screenshot's scale; plus a 2x zoom and the Hub rows.
import sys
from PIL import Image, ImageDraw, ImageFilter
from PIL import ImageFont
FD = '/home/claude/brand/AetherHub/Media/Fonts/FiraSans-'
def F(n, w='Regular'): return ImageFont.truetype(FD + w + '.ttf', n)

GOLD = (255, 176, 0); BLUE = (77, 166, 255); TXT = (230, 236, 245); DIM = (154, 163, 181)
GRAY = (150, 150, 150); NAVY = (19, 40, 74); PANEL = (16, 24, 40)

src = Image.open('/home/claude/aether-suite/refs/continent_src.png').convert('RGBA')
box = (1560, 470, 2560, 1080)                     # the right side of the screen, tracker included
bg = src.crop(box).filter(ImageFilter.GaussianBlur(28))
bg = Image.blend(bg, Image.new('RGBA', bg.size, (0, 0, 0, 255)), 0.18)
W, H = bg.size

def shadow_text(im, xy, t, font, fill):
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1), (0, 2)):
        sd.text((xy[0] + dx, xy[1] + dy), t, font=font, fill=(0, 0, 0, 230))
    im.alpha_composite(sh); ImageDraw.Draw(im).text(xy, t, font=font, fill=fill)

def tag(d, x, y, text, s=1):
    f = F(int(12 * s), 'SemiBold'); w = d.textlength(text, font=f)
    d.rounded_rectangle([x, y, x + w + 12 * s, y + 19 * s], radius=4 * s, fill=(12, 28, 52, 235), outline=BLUE, width=max(1, int(1.5 * s)))
    d.text((x + 6 * s, y + 1.5 * s), text, font=f, fill=BLUE)
    return w + 12 * s

def tracker(im, x0, y0):
    d = ImageDraw.Draw(im)
    shadow_text(im, (x0, y0), "Quests", F(19, 'SemiBold'), GOLD)
    d.line([x0, y0 + 28, x0 + 380, y0 + 28], fill=GOLD + (160,), width=2)
    y = y0 + 40
    rows = [("[41] Tremors of the Earth", GOLD, "- 0/1 Burning Blade Medallion", None),
            ("[22] The Defias Brotherhood", GRAY, "- Kill Edwin VanCleef", "solo"),
            ("[20] Oh Brother. . .", GRAY, "- 0/1 Foreman Thistlenettle's Badge", "solo"),
            ("[18] Collecting Memories", GRAY, "- 0/4 Miners' Union Card", "solo")]
    for t, c, o, tg in rows:
        d.ellipse([x0 + 2, y + 1, x0 + 22, y + 21], fill=NAVY + (240,), outline=GOLD, width=2)
        shadow_text(im, (x0 + 32, y), t, F(17, 'SemiBold'), c)
        if tg:
            tag(d, x0 + 38 + d.textlength(t, font=F(17, 'SemiBold')), y + 2, tg)
        shadow_text(im, (x0 + 44, y + 24), o, F(15), TXT)
        y += 56
    # the elite/dungeon counter under the last quest (Ledger 1.24.6); soloable ones aren't in it
    f = F(14)
    x = x0 + 32
    for word, nums in (("Elite", [(GOLD, "1")]), ("Dungeon", [((255, 128, 64), "1")])):
        shadow_text(im, (x, y + 2), word, f, DIM); x += d.textlength(word, font=f) + 6
        for col, n in nums:
            shadow_text(im, (x, y + 2), n, F(14, 'SemiBold'), col); x += d.textlength(n, font=f) + 16
    return y + 30

def toast(s=1):
    w, h = int(300 * s), int(196 * s)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=int(6 * s), fill=PANEL + (238,), outline=BLUE, width=max(1, int(1.5 * s)))
    p = int(12 * s)
    # one flat sword in Aether blue (crossed swords read as a second close button)
    cx, cy, r = p + 8 * s, p + 9 * s, 8 * s
    lw = max(2, int(2 * s))
    d.line([cx - r + 3 * s, cy + r - 3 * s, cx + r, cy - r], fill=BLUE, width=lw)            # blade
    d.line([cx - r + 1 * s, cy + r - 7 * s, cx - r + 7 * s, cy + r - 1 * s], fill=BLUE, width=lw)  # guard
    d.line([cx - r + 3 * s, cy + r - 3 * s, cx - r, cy + r], fill=BLUE, width=lw)            # grip
    d.text((p + 22 * s, p), "Soloable now", font=F(int(14 * s), 'SemiBold'), fill=BLUE)
    xx = w - p - 9 * s
    d.line([xx, p + 3 * s, xx + 8 * s, p + 11 * s], fill=DIM, width=max(1, int(1.5 * s)))
    d.line([xx, p + 11 * s, xx + 8 * s, p + 3 * s], fill=DIM, width=max(1, int(1.5 * s)))
    d.text((p, p + 22 * s), "The Deadmines", font=F(int(18 * s), 'SemiBold'), fill=TXT)
    d.text((p, p + 46 * s), "Levels 17-26  ·  you're 41", font=F(int(13 * s)), fill=DIM)
    d.text((p, p + 70 * s), "3 of your quests are there:", font=F(int(13 * s)), fill=TXT)
    for i, n in enumerate(("The Defias Brotherhood", "Oh Brother. . .", "Collecting Memories")):
        d.text((p + 8 * s, p + (89 + 17 * i) * s), "· " + n, font=F(int(13 * s)), fill=GRAY)
    by = h - p - 24 * s
    for i, (t, edge, col) in enumerate((("Track Quests", GOLD, GOLD), ("Show on Map", (74, 86, 112), (201, 209, 224)))):
        bx = p + i * 130 * s; bw = 120 * s
        d.rounded_rectangle([bx, by, bx + bw, by + 24 * s], radius=int(4 * s), fill=(22, 34, 56, 255), outline=edge, width=max(1, int(1.2 * s)))
        tw = d.textlength(t, font=F(int(13 * s), 'SemiBold'))
        d.text((bx + (bw - tw) / 2, by + 4 * s), t, font=F(int(13 * s), 'SemiBold'), fill=col)
    return im

def tooltip(s=1):
    lines = [("Solo", BLUE, 'SemiBold'), ("You're 15 or more levels above this", TXT, 'Regular'),
             ("dungeon's top level (26), so you can", TXT, 'Regular'), ("likely do it alone.", TXT, 'Regular'),
             ("Change the margin: Hub > Quests & Mobs.", DIM, 'Regular')]
    w, h = int(300 * s), int((24 + 19 * len(lines)) * s)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=int(5 * s), fill=PANEL + (245,), outline=(74, 86, 112), width=max(1, int(s)))
    for i, (t, c, wt) in enumerate(lines):
        d.text((12 * s, (10 + 19 * i) * s), t, font=F(int(13 * s), wt), fill=c)
    return im

# game-size view
game = bg.copy()
tracker(game, 560, 40)
game.alpha_composite(toast(), (230, 40))
tip = tooltip(); game.alpha_composite(tip, (W - tip.width - 30, 330))

# Hub rows (Quests & Mobs tab), game size
def hub(s=1):
    w, h = int(520 * s), int(178 * s)
    im = Image.new('RGBA', (w, h), PANEL + (255,)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], outline=(40, 56, 84))
    p = 14 * s
    d.rounded_rectangle([p, p + 2 * s, p + 16 * s, p + 18 * s], radius=int(3 * s), fill=(22, 34, 56), outline=BLUE, width=max(1, int(1.5 * s)))
    d.line([p + 4 * s, p + 10 * s, p + 7 * s, p + 14 * s, p + 13 * s, p + 6 * s], fill=BLUE, width=max(2, int(2 * s)))
    d.text((p + 26 * s, p), "Tell me when a dungeon gets soloable", font=F(int(14 * s)), fill=TXT)
    d.text((p, p + 34 * s), "Soloable at 15 levels above the dungeon's top level", font=F(int(14 * s)), fill=TXT)
    ty = p + 64 * s
    d.rounded_rectangle([p, ty, w - p, ty + 4 * s], radius=int(2 * s), fill=(40, 56, 84))
    kx = p + (w - 2 * p) * (15 - 5) / (25 - 5)
    d.rounded_rectangle([p, ty, kx, ty + 4 * s], radius=int(2 * s), fill=BLUE)
    d.ellipse([kx - 8 * s, ty - 6 * s, kx + 8 * s, ty + 10 * s], fill=TXT)
    d.text((p, ty + 12 * s), "5", font=F(int(12 * s)), fill=DIM); d.text((w - p - 16 * s, ty + 12 * s), "25", font=F(int(12 * s)), fill=DIM)
    d.text((p, p + 104 * s), "Soloable for you now:", font=F(int(14 * s), 'SemiBold'), fill=BLUE)
    d.text((p, p + 126 * s), "Ragefire Chasm 13-20  ·  Hall of Thanes 13-20  ·  The Deadmines 17-26", font=F(int(13 * s)), fill=TXT)
    bw = 120 * s; bx = w - p - bw
    d.rounded_rectangle([bx, p - 2 * s, bx + bw, p + 22 * s], radius=int(4 * s), fill=(22, 34, 56), outline=(74, 86, 112))
    tw = d.textlength("Show Again", font=F(int(13 * s), 'SemiBold')); d.text((bx + (bw - tw) / 2, p + 2 * s), "Show Again", font=F(int(13 * s), 'SemiBold'), fill=(201, 209, 224))
    return im

t2 = tooltip(1.6)
out = Image.new('RGBA', (max(W + 40, 660 + 520 + 30), H + 64 + 32 + max(392, t2.height + 56 + 178) + 30), (16, 18, 24, 255)); od = ImageDraw.Draw(out)
od.text((20, 8), "Soloable dungeons, on your screen at game size (level 41)", font=F(22, 'SemiBold'), fill=GOLD)
out.alpha_composite(game, (20, 44))
y = H + 64
od.text((20, y), "Zoom 2x: the toast, and the tooltip on a solo tag", font=F(18, 'SemiBold'), fill=DIM)
out.alpha_composite(toast(2), (20, y + 32)); out.alpha_composite(t2, (660, y + 32))
od.text((660, y + 32 + t2.height + 24), "Hub > Quests & Mobs (game size)", font=F(18, 'SemiBold'), fill=DIM)
out.alpha_composite(hub(), (660, y + 64 + t2.height + 24))
out.convert('RGB').save('/home/claude/aether-suite/mock/out_solo_dungeons.png')
print(out.size)
