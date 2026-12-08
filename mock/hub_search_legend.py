# Hub ideas D (search), E (developer tools switch), F (legend) (user, Dec 8
# 15:40 "boogie"). Drawn on the user's Hub screenshot (mock/ref_hub_start.png,
# 1:1). D1 sidebar search with a results page (pick), D2 title-bar search
# with a drop-down, D3 in place (tabs dim, matches glow). F1 a Legend page
# (pick), F2 a "?" on each band that opens a small card.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = '/home/claude/aether-suite/'
FB = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'; FR = R + 'AetherHub/Media/Fonts/FiraSans-Regular.ttf'
F = lambda s, b=False: ImageFont.truetype(FB if b else FR, s)
GOLD = (255, 176, 0); BLUE = (77, 166, 255); WHITE = (230, 232, 238); DIM = (120, 126, 140); NAVY = (19, 30, 48)
SHOT = Image.open(R + 'mock/ref_hub_start.png').convert('RGB')
HUB = (60, 180, 1178, 1258)
PAGE = (322, 236, 1148, 1258)                 # the page area
SIDE = (80, 236, 308, 1258)

def base(): return SHOT.copy()
def clear(im, box, fill=(17, 15, 13)):
    ImageDraw.Draw(im).rectangle(box, fill=fill)
def band(d, x0, y, x1, text):
    d.rectangle((x0, y, x1, y + 26), fill=NAVY); d.line((x0, y + 27, x1, y + 27), fill=(220, 150, 0), width=1)
    d.text((x0 + 6, y + 13), text, font=F(19, True), fill=GOLD, anchor='lm')
def field(d, box, text, focused=True):
    d.rounded_rectangle(box, radius=4, fill=(18, 34, 60), outline=BLUE if focused else (60, 100, 160), width=1)
    x0, y0, x1, y1 = box; cy = (y0 + y1) // 2
    d.ellipse((x0 + 8, cy - 7, x0 + 20, cy + 5), outline=BLUE, width=2); d.line((x0 + 18, cy + 3, x0 + 23, cy + 8), fill=BLUE, width=2)
    if text: d.text((x0 + 30, cy), text, font=F(17), fill=WHITE, anchor='lm'); d.line((x0 + 30 + F(17).getlength(text) + 2, cy - 9, x0 + 30 + F(17).getlength(text) + 2, cy + 9), fill=WHITE, width=1)
    else: d.text((x0 + 30, cy), "Search settings", font=F(17), fill=DIM, anchor='lm')
RESULTS = [("Fade bars when you're not fighting", "Start here, Action Bar Area"),
           ("Never fade bars in combat", "Action Bar Area"),
           ("Never fade bars under your mouse", "Action Bar Area"),
           ("Frames out of combat (Fading)", "Unit Frames"),
           ("Portraits fade too", "Unit Frames"),
           ("Frames without aggro, in combat", "Unit Frames")]
def hl(d, x, y, text, q, font, col=WHITE):
    # the matching letters in gold
    i = text.lower().find(q)
    if i < 0: d.text((x, y), text, font=font, fill=col); return
    a, b, c = text[:i], text[i:i + len(q)], text[i + len(q):]
    d.text((x, y), a, font=font, fill=col); x += font.getlength(a)
    d.text((x, y), b, font=font, fill=GOLD); x += font.getlength(b)
    d.text((x, y), c, font=font, fill=col)

def D1():
    im = base(); d = ImageDraw.Draw(im)
    # sidebar: the tabs move down for the search field
    tabs = SHOT.crop((80, 262, 308, 790)); clear(im, (80, 238, 308, 840), (13, 13, 13)); im.paste(tabs, (80, 304))
    d = ImageDraw.Draw(im)
    field(d, (88, 252, 302, 284), "fade")
    # page: results
    clear(im, PAGE)
    d.text((338, 252), "Search: fade", font=F(24, True), fill=GOLD)
    d.text((338 + F(24, True).getlength("Search: fade") + 14, 262), "6 settings. Click one to go to it.", font=F(16), fill=DIM)
    y = 300
    for lab, pg in RESULTS:
        d.rounded_rectangle((334, y, 1132, y + 52), radius=4, fill=(20, 26, 38), outline=(40, 60, 92))
        hl(d, 348, y + 6, lab, "fade", F(19))
        d.text((348, y + 30), pg, font=F(15), fill=BLUE)
        d.text((1118, y + 26), "›", font=F(26, True), fill=BLUE, anchor='rm')
        y += 60
    d.text((338, y + 10), "Clicking one opens its page and flashes it gold for a moment.", font=F(16), fill=DIM)
    return im

def D2():
    im = base(); d = ImageDraw.Draw(im)
    field(d, (560, 193, 900, 221), "fade")
    # drop-down under the field
    x0, y0, x1 = 560, 226, 1040
    h = 14 + len(RESULTS) * 44
    d.rounded_rectangle((x0, y0, x1, y0 + h), radius=4, fill=(14, 20, 32), outline=BLUE)
    y = y0 + 8
    for lab, pg in RESULTS:
        hl(d, x0 + 12, y + 2, lab, "fade", F(17))
        d.text((x0 + 12, y + 22), pg, font=F(13), fill=BLUE)
        y += 44
    return im

def D3():
    im = base(); d = ImageDraw.Draw(im)
    field(d, (88, 1210, 302, 1240), "fade")      # at the foot of the sidebar
    # dim the tabs with no match; a gold count on the ones with matches
    tabs = [(262, "Start here", 1), (325, "Your Character", 0), (384, "Action Bar Area", 3), (443, "Unit Frames", 3), (501, "Map & Waypoints", 0),
            (560, "Quests & Mobs", 0), (619, "Bags & Items", 0), (677, "Window Look", 0), (735, "Help & Debug", 0)]
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for y, name, n in tabs:
        if n == 0: od.rectangle((84, y - 4, 304, y + 50), fill=(13, 13, 13, 175))
    im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'); d = ImageDraw.Draw(im)
    for y, name, n in tabs:
        if n: d.ellipse((272, y + 4, 296, y + 28), fill=GOLD); d.text((284, y + 16), str(n), font=F(15, True), fill=(20, 20, 20), anchor='mm')
    # the match on this page glows gold
    glow = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle((334, 620, 812, 690), radius=6, outline=GOLD + (255,), width=3)
    glow2 = glow.filter(ImageFilter.GaussianBlur(4))
    im = Image.alpha_composite(Image.alpha_composite(im.convert('RGBA'), glow2), glow).convert('RGB')
    return im

def mark_slot(d, x, y, kind, s=40):
    d.rectangle((x, y, x + s, y + s), fill=(70, 90, 110)); d.rectangle((x + 6, y + 6, x + s - 6, y + s - 6), fill=(120, 140, 150))
    d.rectangle((x, y, x + s, y + s), outline=(200, 204, 214))
    if kind == 'bound':
        d.rectangle((x + 2, y + 2, x + s - 2, y + s - 2), outline=(8, 10, 16)); d.rectangle((x + 3, y + 3, x + s - 3, y + s - 3), outline=BLUE)
    elif kind == 'red':
        ov = (x, y, x + s, y + s); d.rectangle((x + 1, y + 1, x + s - 1, y + s - 1), fill=(150, 40, 40))
    elif kind == 'lock':
        d.rectangle((x + 1, y + 1, x + s - 1, y + s - 1), fill=(150, 120, 60))
        d.ellipse((x + 3, y + 3, x + 17, y + 17), fill=GOLD); d.rectangle((x + 7, y + 9, x + 13, y + 14), fill=(30, 20, 0))
    elif kind == 'R':
        d.ellipse((x + s - 17, y + 3, x + s - 3, y + 17), fill=(14, 22, 40), outline=GOLD); d.text((x + s - 10, y + 10), "R", font=F(11, True), fill=GOLD, anchor='mm')
    elif kind == 'known':
        d.line((x + s - 16, y + 10, x + s - 11, y + 16, x + s - 3, y + 4), fill=(80, 230, 110), width=3)
    elif kind == 'skill':
        d.text((x + s - 4, y + s - 3), "125", font=F(13, True), fill=(255, 85, 85), anchor='rb')
def shield(d, x, y, col):
    d.polygon([(x, y), (x + 26, y), (x + 26, y + 16), (x + 13, y + 30), (x, y + 16)], fill=col, outline=(20, 20, 30))
LEGEND = [("Bags", [('bound', "Blue inner line: soulbound"), ('red', "Red tint: you can't use it"), ('lock', "Gold padlock and wash: locked, can't be sold (Alt-click)"),
                    ('R', "R badge: it's in your reagent bag"), ('known', "Green check: you already know this recipe"), ('skill', "Red number: your skill is too low for it")]),
          ("Map", [('sg', "Gold shield: quests ready to turn in there"), ('sb', "Blue shield: quests in progress there"), ('sw', "White shield: quests you can pick up there")]),
          ("Quest tracker", [('dots', "Three dots: in progress; click for directions"), ('check', "Check: ready to turn in")])]
def legend_icon(d, x, y, k):
    if k in ('bound', 'red', 'lock', 'R', 'known', 'skill'): mark_slot(d, x, y, k)
    elif k[0] == 's' and len(k) == 2: shield(d, x + 7, y + 5, {'g': GOLD, 'b': BLUE, 'w': WHITE}[k[1]])
    elif k == 'dots':
        d.ellipse((x + 4, y + 4, x + 36, y + 36), outline=GOLD, width=3)
        for i in (-8, 0, 8): d.ellipse((x + 20 + i - 2, y + 18, x + 20 + i + 2, y + 22), fill=WHITE)
    elif k == 'check':
        d.ellipse((x + 4, y + 4, x + 36, y + 36), outline=GOLD, width=3); d.line((x + 12, y + 20, x + 18, y + 27, x + 29, y + 13), fill=GOLD, width=3)

def F1():
    im = base(); d = ImageDraw.Draw(im)
    # a Legend tab between Window Look and Help & Debug
    help_tab = SHOT.crop((80, 735, 308, 790)); clear(im, (80, 730, 308, 860), (13, 13, 13))
    d.rectangle((84, 734, 304, 788), fill=(30, 55, 74)); d.line((86, 736, 86, 786), fill=GOLD, width=3)
    d.text((98, 750), "Legend", font=F(19), fill=GOLD, anchor='lm'); d.text((98, 772), "What the marks mean", font=F(15), fill=DIM, anchor='lm')
    im.paste(help_tab, (80, 793))
    # un-highlight Start here
    st = SHOT.crop((80, 325, 308, 380)); d.rectangle((82, 264, 306, 320), fill=(13, 13, 13))
    d.text((98, 280), "Start here", font=F(19), fill=WHITE, anchor='lm'); d.text((98, 301), "First steps, copy a setup", font=F(15), fill=DIM, anchor='lm')
    clear(im, PAGE)
    d.text((338, 250), "Legend", font=F(26, True), fill=GOLD)
    d.text((440, 262), "What the colors and marks in the Aether addons mean", font=F(16), fill=DIM)
    y = 296
    for title, rows in LEGEND:
        band(d, 334, y, 1132, title); y += 38
        for k, text in rows:
            legend_icon(d, 342, y, k)
            d.text((396, y + 20), text, font=F(18), fill=WHITE, anchor='lm'); y += 50
        y += 6
    return im

def F2():
    im = base(); d = ImageDraw.Draw(im)
    # a "?" at the right end of each band; one open
    for y in (287, 508, 1003):
        d.ellipse((1100, y + 3, 1124, y + 27), fill=(14, 22, 40), outline=GOLD, width=2)
        d.text((1112, y + 15), "?", font=F(16, True), fill=GOLD, anchor='mm')
    x0, y0 = 760, 540; rows = LEGEND[0][1]
    h = 46 + len(rows) * 48
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0 + 6, y0 + 8, x0 + 426, y0 + h + 8), radius=6, fill=(0, 0, 0, 140))
    im = Image.alpha_composite(im.convert('RGBA'), sh.filter(ImageFilter.GaussianBlur(5))).convert('RGB'); d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, y0, x0 + 420, y0 + h), radius=6, fill=(14, 20, 32), outline=BLUE)
    d.text((x0 + 14, y0 + 20), "What the bag marks mean", font=F(18, True), fill=GOLD, anchor='lm')
    y = y0 + 40
    for k, text in rows:
        legend_icon(d, x0 + 12, y, k); d.text((x0 + 62, y + 20), text, font=F(15), fill=WHITE, anchor='lm'); y += 48
    return im

OPTS = [('D1', 'D1  Search at the top of the sidebar, results as a page (my pick)', D1),
        ('D2', 'D2  Search in the title bar, results in a drop-down', D2),
        ('D3', 'D3  Search at the foot of the sidebar: tabs dim, matches glow in place', D3),
        ('F1', 'F1  A Legend page: every mark with its picture (my pick)', F1),
        ('F2', 'F2  A "?" on each band opens a small card', F2)]
if __name__ == '__main__':
    for k, lab, fn in OPTS:
        im = fn().crop(HUB)
        out = Image.new('RGB', (im.width, im.height + 40), (24, 26, 32)); out.paste(im, (0, 40))
        ImageDraw.Draw(out).text((12, 20), lab, font=F(20, True), fill=GOLD if 'pick' in lab else (225, 228, 236), anchor='lm')
        out.save(R + 'mock/out_hub_%s.png' % k)
    for group, keys in (('search', ('D1', 'D2', 'D3')), ('legend', ('F1', 'F2'))):
        ims = [Image.open(R + 'mock/out_hub_%s.png' % k) for k in keys]
        s = 0.5; w, h = int(ims[0].width * s), int(ims[0].height * s)
        sheet = Image.new('RGB', (w * len(ims) + 10 * (len(ims) - 1), h), (24, 26, 32))
        for i, x in enumerate(ims): sheet.paste(x.resize((w, h), Image.LANCZOS), (i * (w + 10), 0))
        sheet.save(R + 'mock/out_hub_%s_sheet.png' % group)
