# Zone levels on the continent map (user Dec 7 08:01: "can we include that
# info somewhere on the continent screen? There is not a lot of room with the
# quest shields already there"). Options on the user's screenshot.
# Usage: python3 -I zone_levels.py <shot.png> <outdir>
import sys
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]
F = '/home/claude/aether-suite/AetherHub/Media/Fonts/'
def font(w, s): return ImageFont.truetype(F + 'FiraSans-' + w + '.ttf', s)
L = 16   # the user's level in the screenshot
# Wowhead Forever zone centers (canvas) and levels, placed with a fit to the
# screenshot (the addon itself uses C_Map.GetMapRectOnMap, exact)
Z = {'Alterac Mountains': (37968, 13792, 27, 39), 'Arathi Highlands': (39936, 15616, 30, 40), 'Badlands': (40566, 20786, 36, 45),
     'Blasted Lands': (40176, 25552, 46, 55), 'Tirisfal Glades': (36633, 12098, 5, 12), 'Silverpine Forest': (36080, 14080, 10, 20),
     'Western Plaguelands': (39040, 12480, 46, 57), 'Eastern Plaguelands': (41607, 12168, 54, 59), 'Hillsbrad Foothills': (37888, 14976, 20, 31),
     'The Hinterlands': (40736, 14160, 41, 49), 'Dun Morogh': (38010, 19634, 4, 12), 'Searing Gorge': (38757, 20906, 43, 48),
     'Burning Steppes': (39038, 22023, 50, 59), 'Elwynn Forest': (37568, 23069, 5, 10), 'Deadwind Pass': (39376, 24608, 50, 60),
     'Duskwood': (37872, 24528, 19, 30), 'Loch Modan': (40614, 19527, 10, 18), 'Redridge Mountains': (40032, 23263, 15, 25),
     'Stranglethorn Vale': (38307, 27100, 30, 44), 'Swamp of Sorrows': (40611, 24306, 36, 43), 'Westfall': (36160, 24480, 9, 18),
     'Wetlands': (39735, 17721, 20, 30), 'Riverglades': (41520, 22096, 36, 44)}
AX, BX, AY, BY = 3.5144592e-02, -8.4896842e+02, 2.82526324e-02, -1.69129244e+02
CROP = (20, 250, 1020, 925)
def pos(n): cx, cy = Z[n][0], Z[n][1]; return AX * cx + BX, AY * cy + BY
GOLD, GRAY, ORANGE, RED = (255, 176, 0), (150, 150, 160), (255, 128, 64), (255, 72, 72)
def color(lo, hi):
    if hi < L: return GRAY          # too low
    if lo <= L: return GOLD          # your level
    if lo <= L + 4: return ORANGE     # a bit above you
    return RED                        # too high
NAVY = (12, 20, 40, 225); EDGE = (77, 166, 255, 255)
def pill(d, x, y, text, col, f, pad=4):
    w = d.textlength(text, font=f); h = f.size + 2
    d.rounded_rectangle([x - w / 2 - pad, y - h / 2 - 1, x + w / 2 + pad, y + h / 2 + 1], radius=h / 2, fill=NAVY, outline=(77, 166, 255, 160), width=1)
    d.text((x, y), text, font=f, fill=col, anchor='mm')
base = Image.open(src).convert('RGBA').crop(CROP)
f11 = font('SemiBold', 13)

def opt_hover():
    im = base.copy(); d = ImageDraw.Draw(im, 'RGBA')
    x, y = pos('Redridge Mountains'); x, y = x + 10, y - 6
    # a hover: Blizzard's zone highlight + our level line under the name
    d.rounded_rectangle([x + 14, y - 8, x + 214, y + 50], radius=6, fill=(10, 14, 26, 240), outline=EDGE, width=2)
    d.text((x + 26, y + 2), "Redridge Mountains", font=font('SemiBold', 15), fill=(255, 255, 255))
    d.text((x + 26, y + 24), "Levels 15–25", font=font('SemiBold', 14), fill=GOLD)
    d.text((x + 120, y + 24), "(you: 16)", font=font('Regular', 13), fill=(200, 200, 210))
    d.polygon([(x - 2, y), (x + 8, y + 14), (x + 1, y + 13)], fill=(255, 255, 255))
    return im

def opt_all():
    im = base.copy(); d = ImageDraw.Draw(im, 'RGBA')
    for n, (cx, cy, lo, hi) in Z.items():
        x, y = pos(n); pill(d, x, y + 14, "%d–%d" % (lo, hi), color(lo, hi), f11)
    return im

def opt_near():
    im = base.copy(); d = ImageDraw.Draw(im, 'RGBA')
    for n, (cx, cy, lo, hi) in Z.items():
        if hi >= L and lo <= L + 4:
            x, y = pos(n); pill(d, x, y + 14, "%d–%d" % (lo, hi), color(lo, hi), font('SemiBold', 14), 5)
    return im

def opt_list():
    im = base.copy(); d = ImageDraw.Draw(im, 'RGBA')
    rows = sorted([(lo, hi, n) for n, (cx, cy, lo, hi) in Z.items() if hi >= L and lo <= L + 6])
    x0, y0, w = 14, 675 - 24 - 22 * (len(rows) + 1) - 14, 238
    d.rounded_rectangle([x0, y0, x0 + w, 675 - 22], radius=8, fill=(10, 14, 26, 230), outline=EDGE, width=2)
    d.text((x0 + 12, y0 + 8), "Zones for level %d" % L, font=font('SemiBold', 15), fill=GOLD)
    d.line([x0 + 10, y0 + 30, x0 + w - 10, y0 + 30], fill=(255, 176, 0, 160), width=1)
    for i, (lo, hi, n) in enumerate(rows):
        y = y0 + 40 + i * 22
        d.text((x0 + 12, y), n, font=font('Regular', 14), fill=(235, 235, 240))
        d.text((x0 + w - 12, y), "%d–%d" % (lo, hi), font=font('SemiBold', 14), fill=color(lo, hi), anchor='ra')
    return im

OPTS = [("A  On hover: the zone's levels under its name", opt_hover()),
        ("B  A small level tag on every zone", opt_all()),
        ("C  Tags only on zones near your level (my pick, with A)", opt_near()),
        ("D  A short list in the corner: zones for your level", opt_list())]
cw, ch = OPTS[0][1].size; lab = 40
sheet = Image.new('RGB', (cw * 2 + 42, (ch + lab + 10) * 2 + 14), (24, 26, 32)); dr = ImageDraw.Draw(sheet)
for i, (t, im) in enumerate(OPTS):
    x = 14 + (i % 2) * (cw + 14); y = 10 + (i // 2) * (ch + lab + 10)
    dr.text((x + 4, y + 6), t, font=font('Bold', 24), fill=(235, 235, 240))
    sheet.paste(im.convert('RGB'), (x, y + lab))
sheet.save(out + '/zone_levels.png')
# a zoom of C
z = OPTS[2][1].crop((380, 300, 700, 640)).resize((640, 680), Image.LANCZOS)
z.convert('RGB').save(out + '/zone_levels_zoom.png'); print('ok')
