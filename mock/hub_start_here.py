# AetherHub "Start here" page (user, Dec 8 08:42-08:47): opens first the
# first time. 1 Bring your setup over (copy from another character; hidden
# on your very first character), 2 the settings most people change (bars:
# Edit Mode + Align Bars, fade bars when idle, frame size, damage meter,
# chat text size, coordinates under the minimap, AetherPack bags), 3 where
# to find the rest. Drawn on the user's own Hub screenshot (Help & Debug,
# mock/ref_hub_help.png), same scale.
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
FN = lambda n, w='Regular': ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-' + w + '.ttf', n)
GOLD = (255, 176, 0); BLUE = (77, 166, 255); WHITE = (235, 235, 235); DIM = (154, 160, 170)
BG = (13, 13, 13); NAVBG = (13, 13, 13); SEL = (29, 55, 74); BTN = (4, 8, 16); HDRBG = (18, 24, 38)
base = Image.open(R + 'mock/ref_hub_help.png').convert('RGB')

def btn(d, x, y, text, w=None, red=False):
    f = FN(19); tw = f.getlength(text); w = w or int(tw + 38)
    d.rounded_rectangle([x, y, x + w, y + 32], radius=6, fill=BTN, outline=(222, 72, 72) if red else BLUE, width=2)
    d.text((x + w / 2, y + 16), text, font=f, fill=WHITE, anchor='mm'); return x + w

def header(d, y, text):
    d.rectangle([292, y, 1088, y + 32], fill=HDRBG)
    d.line([292, y + 32, 1088, y + 32], fill=GOLD, width=2)
    d.text((299, y + 16), text, font=FN(19, 'SemiBold'), fill=GOLD, anchor='lm')
    return y + 46

def check(d, x, y, text, on=True):
    d.rounded_rectangle([x, y, x + 22, y + 22], radius=4, fill=BTN, outline=BLUE, width=2)
    if on: d.line([(x + 5, y + 11), (x + 10, y + 16), (x + 18, y + 6)], fill=GOLD, width=3)
    d.text((x + 34, y + 11), text, font=FN(19), fill=WHITE, anchor='lm')

def slider(d, x, y, text, frac, val):
    d.text((x, y + 2), text, font=FN(19), fill=WHITE, anchor='la')
    tx = x + 430; tw = 280
    d.rounded_rectangle([tx, y + 10, tx + tw, y + 16], radius=3, fill=(30, 40, 60))
    d.rounded_rectangle([tx, y + 10, tx + tw * frac, y + 16], radius=3, fill=BLUE)
    cx = tx + tw * frac
    d.ellipse([cx - 9, y + 4, cx + 9, y + 22], fill=GOLD)
    d.text((tx + tw + 18, y + 13), val, font=FN(18), fill=DIM, anchor='lm')

def nav(d):
    d.rectangle([37, 76, 264, 1088], fill=NAVBG)
    items = [("Start here", "First steps, copy a setup"), ("Your Character", "Class, professions"),
             ("Action Bar Area", "Bars, Chat, Meter, Macros"), ("Unit Frames", "Frames"),
             ("Map & Waypoints", "Coords, Pathfinder"), ("Quests & Mobs", "Ledger, Marks"),
             ("Bags & Items", "Pack, ItemID"), ("Window Look", "Skins, minimap"), ("Help & Debug", "Versions, reports")]
    y = 92
    for i, (a, b) in enumerate(items):
        if i == 0:
            d.rectangle([40, y - 8, 262, y + 46], fill=SEL); d.rectangle([40, y - 8, 44, y + 46], fill=GOLD)
        d.text((55, y + 4), a, font=FN(20), fill=GOLD if i == 0 else WHITE)
        d.text((55, y + 26), b, font=FN(16), fill=DIM)
        y += 58.5

def page(first_char):
    im = base.copy(); d = ImageDraw.Draw(im)
    nav(d)
    d.rectangle([280, 72, 1100, 1092], fill=BG)              # clear the content area
    y = 86
    if first_char:
        d.text((299, y), "Welcome to Aether. These are the settings most people change first;", font=FN(18), fill=WHITE)
        d.text((299, y + 24), "everything else is on the pages at the left.", font=FN(18), fill=WHITE)
        y += 64
    else:
        y = header(d, y, "Bring your setup over")
        d.text((299, y), "Already set up another character? Copy its settings.", font=FN(19), fill=WHITE); y += 40
        d.text((299, y + 16), "Copy from:", font=FN(19), fill=WHITE, anchor='lm')
        d.rounded_rectangle([414, y, 698, y + 32], radius=6, fill=BTN, outline=BLUE, width=2)
        d.text((556, y + 16), "Jay (level 43 Hunter)  v", font=FN(19), fill=WHITE, anchor='mm')
        btn(d, 712, y, "Copy Settings...")
        y += 46
        d.text((299, y), "Copies bars, frames, chat, map, and bag settings. Class and profession", font=FN(17), fill=DIM)
        d.text((299, y + 22), "choices stay with each character.", font=FN(17), fill=DIM)
        y += 62
    y = header(d, y, "The settings most people change")
    d.text((299, y + 16), "Your bars:", font=FN(19), fill=WHITE, anchor='lm')
    x = btn(d, 414, y, "Open Edit Mode"); btn(d, x + 12, y, "Align Bars...")
    d.text((299, y + 40), "Move and size them in Edit Mode; Align Bars snaps them neatly into place.", font=FN(17), fill=DIM)
    y += 80
    slider(d, 299, y, "Fade bars when you're not fighting", 0.35, "35%"); y += 44
    slider(d, 299, y, "Frame size", 0.5, "100%"); y += 44
    check(d, 299, y, "Show the damage meter"); y += 40
    slider(d, 299, y, "Chat text size", 0.4, "14"); y += 44
    check(d, 299, y, "Your coordinates under the minimap"); y += 40
    check(d, 299, y, "Open AetherPack instead of Blizzard's bags"); y += 52
    y = header(d, y, "Where to find the rest")
    for a, b in [("Bars, chat, the damage meter, and macros", "Action Bar Area"), ("Your, party and target frames", "Unit Frames"),
                 ("Map, waypoints, and NPC pins", "Map & Waypoints"), ("Quest route, tracker, and rare mobs", "Quests & Mobs"),
                 ("Bags, locks, and item marks", "Bags & Items"), ("Window and minimap look", "Window Look")]:
        d.text((299, y), a + ":", font=FN(18), fill=WHITE)
        d.text((299 + FN(18).getlength(a + ": "), y), b, font=FN(18), fill=BLUE)
        y += 28
    return im

a = page(False); b = page(True)
L = FN(30, 'SemiBold')
out = Image.new('RGB', (a.width * 2 + 60, a.height + 70), (24, 26, 32)); d = ImageDraw.Draw(out)
d.text((20, 18), "A character with others to copy from", font=L, fill=WHITE)
d.text((a.width + 40, 18), "Your very first character", font=L, fill=WHITE)
out.paste(a, (20, 60)); out.paste(b, (a.width + 40, 60))
out.save('/mnt/user-data/outputs/hub_start_here.png')
a.save('/mnt/user-data/outputs/hub_start_here_copy.png'); b.save('/mnt/user-data/outputs/hub_start_here_first.png')
print('ok')
