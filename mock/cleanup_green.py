# Green quests in the cleanup window (user, Dec 4 14:52): green quests that
# lead nowhere, offered for abandoning when the log is nearly full. Two
# layouts: A one list in two sections, B two tabs. Quests and XP are examples.
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
FD = R + 'AetherHub/Media/Fonts/FiraSans-'
def F(n, w='Regular'): return ImageFont.truetype(FD + w + '.ttf', n)
GOLD = (255, 176, 0); BLUE = (77, 166, 255); NAVY = (19, 40, 74); WHITE = (235, 238, 244)
DIM = (140, 146, 160); GRAY = (157, 157, 157); GREEN = (64, 191, 64); BG = (12, 15, 22); WIN = (13, 15, 23)

GRAYQ = [(31, "The Thandol Span"), (32, "Plea to the Alliance")]
GREENQ = [(36, "Bracers of Binding", "~1,450 XP", "Arathi, Hammerfall", "2/5", False),
          (37, "Hints of a New Plague?", "~1,800 XP", "Hillsbrad, Tarren Mill", "0/1", True),
          (36, "Elixir of Agony", "~1,350 XP", "Hillsbrad, Tarren Mill", "4/10", False),
          (37, "Stones of Binding", "~1,700 XP", "Arathi, Stromgarde", "1/3", True)]

def button(d, x, y, w, h, text, col=WHITE):
    d.rectangle([x, y, x + w, y + h], fill=NAVY, outline=BLUE)
    d.text((x + w / 2, y + h / 2), text, font=F(15, 'SemiBold'), fill=col, anchor='mm')

def window(W, H, title):
    im = Image.new('RGBA', (W, H), WIN + (245,)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, H - 1], outline=BLUE, width=2)
    d.rectangle([2, 2, W - 3, 40], fill=NAVY); d.line([(2, 40), (W - 3, 40)], fill=GOLD, width=2)
    d.text((14, 21), 'AetherLedger', font=F(19, 'SemiBold'), fill=BLUE, anchor='lm')
    d.text((14 + d.textlength('AetherLedger  ', font=F(19, 'SemiBold')), 21), title, font=F(19, 'SemiBold'), fill=GOLD, anchor='lm')
    button(d, W - 34, 10, 22, 22, 'x')
    return im, d

def gray_rows(d, x, y, W):
    for lvl, t in GRAYQ:
        d.text((x, y + 11), '[%d] %s' % (lvl, t), font=F(16), fill=GRAY, anchor='lm')
        button(d, W - 104, y, 88, 24, 'Abandon'); y += 32
    return y

def green_rows(d, x, y, W, armed=1):
    for i, (lvl, t, xp, where, prog, reward) in enumerate(GREENQ):
        d.text((x, y + 2), '[%d] %s' % (lvl, t), font=F(16, 'SemiBold'), fill=GREEN)
        if reward:
            tw = d.textlength('[%d] %s' % (lvl, t), font=F(16, 'SemiBold'))
            cx = x + tw + 10
            d.rounded_rectangle([cx, y + 3, cx + 58, y + 21], radius=4, outline=GOLD)
            d.text((cx + 29, y + 12), 'reward', font=F(13, 'SemiBold'), fill=GOLD, anchor='mm')
        d.text((x, y + 25), '%s   ·   turn in: %s   ·   %s' % (xp, where, prog), font=F(14), fill=DIM)
        button(d, W - 104, y + 8, 88, 24, 'Sure?' if i == armed else 'Abandon', GOLD if i == armed else WHITE)
        y += 54
    return y

# ---- A: one window, gray then green
WA, HA = 560, 560
a, d = window(WA, HA, 'quest log cleanup')
d.text((14, 58), 'Quest log 40 / 40', font=F(16, 'SemiBold'), fill=GOLD)
y = 88
d.text((14, y), 'Gray: almost no XP now', font=F(17, 'SemiBold'), fill=WHITE); y += 30
y = gray_rows(d, 14, y, WA) + 8
d.line([(14, y), (WA - 14, y)], fill=(40, 52, 74), width=1); y += 14
d.text((14, y), 'Green, nothing follows it: still some XP', font=F(17, 'SemiBold'), fill=WHITE); y += 30
y = green_rows(d, 14, y, WA)
d.text((14, y + 4), 'Not listed: ready to turn in, dungeon and elite, class and profession quests,', font=F(14), fill=DIM)
d.text((14, y + 24), 'quests nearly done, and ones handed in at a stop on your route.', font=F(14), fill=DIM)
a = a.crop((0, 0, WA, y + 56)); ImageDraw.Draw(a).rectangle([0, 0, a.width - 1, a.height - 1], outline=BLUE, width=2)

# ---- B: two tabs
WB = 560
b, d = window(WB, 470, 'quest log cleanup')
d.text((14, 58), 'Quest log 40 / 40', font=F(16, 'SemiBold'), fill=GOLD)
tabs = [('Gray (2)', False), ('Green (4)', True)]
x = 14
for name, on in tabs:
    w = 120
    d.rectangle([x, 88, x + w, 116], fill=NAVY if on else WIN, outline=BLUE)
    d.text((x + w / 2, 102), name, font=F(16, 'SemiBold'), fill=GOLD if on else WHITE, anchor='mm')
    x += w + 6
d.line([(14, 116), (WB - 14, 116)], fill=BLUE, width=1)
y = 130
d.text((14, y), 'Still some XP, but nothing follows them:', font=F(16), fill=WHITE); y += 30
y = green_rows(d, 14, y, WB)
d.text((14, y + 4), 'Not listed: ready to turn in, dungeon and elite, class and profession quests,', font=F(14), fill=DIM)
d.text((14, y + 24), 'quests nearly done, and ones handed in at a stop on your route.', font=F(14), fill=DIM)
b = b.crop((0, 0, WB, y + 56)); ImageDraw.Draw(b).rectangle([0, 0, b.width - 1, b.height - 1], outline=BLUE, width=2)

out = Image.new('RGB', (WA + WB + 60, max(a.height, b.height) + 120), BG); do = ImageDraw.Draw(out)
do.text((20, 14), 'Green quests in the cleanup window (example quests; XP approximate)', font=F(22, 'SemiBold'), fill=WHITE)
do.text((20, 46), 'Each quest has its own Abandon: the first click asks "Sure?" (shown on one row), a second click drops it.', font=F(15), fill=DIM)
do.text((20, 82), 'A  One list: gray, then green', font=F(18, 'SemiBold'), fill=GOLD)
do.text((WA + 40, 82), 'B  Two tabs', font=F(18, 'SemiBold'), fill=GOLD)
out.paste(a, (20, 112), a); out.paste(b, (WA + 40, 112), b)
out.save(R + 'mock/out_cleanup_green.png'); print(out.size)
