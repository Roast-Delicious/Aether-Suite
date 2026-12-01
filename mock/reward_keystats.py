# Reward card with key-stat scoring (user, Dec 1 04:55: option B "and
# introduce some logic related to key stats"). Real items from the user's
# screenshots (Dec 1 05:32-05:35 Collecting Memories; 05:01 Gershala).
# Hunter weights: High 1.0 (Agility, crit, hit), Medium 0.5 (Attack Power,
# Stamina), Low 0.2 (Strength, Intellect), Spirit 0, armor 0.02 a point.
# Enchants on your own item count (you'd lose them).
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FB = '../AetherHub/Media/Fonts/FiraSans-Bold.ttf'; FS = '../AetherHub/Media/Fonts/FiraSans-SemiBold.ttf'
FR = '../AetherHub/Media/Fonts/FiraSans-Regular.ttf'
GOLD, BLUE, WHITE, GRAY, DIM = (255, 176, 0), (77, 166, 255), (240, 240, 240), (160, 166, 178), (110, 116, 130)
GREEN_Q, UP, DOWN = (30, 255, 0), (90, 220, 110), (235, 90, 90)
W = (('Agility', 1.0), ('Attack Power', 0.5), ('Stamina', 0.5), ('Strength', 0.2), ('Intellect', 0.2), ('Spirit', 0.0))
def score(st):
    return sum(st.get(k, 0) * w for k, w in W) + st.get('Armor', 0) * 0.02
def pct(new, old): return round((score(new) - score(old)) / score(old) * 100)

def icon(name):
    im = Image.open('/tmp/i_%s.png' % name).convert('RGBA')
    return im.crop((3, 3, im.size[0] - 3, im.size[1] - 3)).resize((34, 34), Image.LANCZOS)

def card(title, money_xp, rows, footer, best=None):
    f = {k: ImageFont.truetype(p, s) for k, p, s in (('t', FS, 18), ('n', FS, 15), ('s', FR, 13), ('l', FR, 14), ('b', FB, 11))}
    Wd, ROW = 380, 58
    H = 44 + 22 * len(money_xp) + 26 + ROW * len(rows) + (34 if footer else 10)
    im = Image.new('RGBA', (Wd + 40, H + 40), (0, 0, 0, 0))
    glow = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(glow).rectangle((20, 20, 20 + Wd, 20 + H), fill=BLUE + (90,))
    im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(im); X, Y = 20, 20
    d.rectangle((X, Y, X + Wd, Y + H), fill=(14, 26, 48, 245), outline=BLUE + (230,))
    d.text((X + 14, Y + 11), title, font=f['t'], fill=GOLD)
    d.line((X + 14, Y + 36, X + Wd - 14, Y + 36), fill=GOLD + (200,))
    y = Y + 44
    for k, v, col in money_xp:
        d.text((X + 14, y), k, font=f['l'], fill=GRAY); d.text((X + Wd - 14, y), v, font=f['l'], fill=col, anchor='ra'); y += 22
    d.text((X + 14, y + 2), 'Choose one', font=f['n'], fill=GOLD); y += 26
    for r in rows:
        dim = r.get('dim')
        if best == r['name']:
            d.rectangle((X + 8, y - 5, X + Wd - 8, y + ROW - 3), outline=GOLD + (255,), width=2)
            tag = 'BEST FOR YOU'; tw = d.textlength(tag, font=f['b'])
            d.rounded_rectangle((X + Wd - 22 - tw, y - 2, X + Wd - 12, y + 14), 3, fill=GOLD)
            d.text((X + Wd - 17 - tw, y), tag, font=f['b'], fill=(14, 26, 48))
        ic = icon(r['icon'])
        if dim:
            a = ic.split()[3].point(lambda v: v * 0.45); ic.putalpha(a)
        im.alpha_composite(ic, (X + 14, y + 2))
        d = ImageDraw.Draw(im)
        d.text((X + 56, y), r['name'], font=f['n'], fill=GREEN_Q if not dim else (60, 120, 50))
        d.text((X + 56, y + 20), r['line'], font=f['s'], fill=GRAY if not dim else DIM)
        if 'verdict' in r:
            col = UP if r['verdict'].endswith('better') else DOWN if r['verdict'].endswith('worse') else DIM
            d.text((X + Wd - 14, y + 20), r['verdict'], font=f['s'], fill=col, anchor='ra')
        if 'note' in r:
            d.text((X + 56, y + 36), r['note'], font=f['s'], fill=DIM)
        y += ROW
    if footer:
        d.line((X + 14, y - 4, X + Wd - 14, y - 4), fill=(40, 60, 90))
        d.text((X + 14, y + 4), footer, font=f['s'], fill=BLUE)
    return im

# Collecting Memories (Westfall): nothing beats Soup's gear
gloves_new = {'Strength': 3, 'Agility': 2, 'Armor': 46}
gloves_old = {'Strength': 6, 'Agility': 6, 'Stamina': 3, 'Attack Power': 4, 'Armor': 61 + 16}
belt_new = {'Stamina': 2, 'Intellect': 3, 'Armor': 18}
belt_old = {'Attack Power': 18, 'Armor': 50}
a = card('Collecting Memories', [('Experience', '1,100 XP', BLUE)], [
    {'icon': 'boots', 'name': "Tunneler's Boots", 'line': 'Feet · Mail · +3 Sta, +2 Spi', 'dim': True,
     'verdict': "can't wear", 'note': 'Hunters wear mail from level 40'},
    {'icon': 'gloves', 'name': 'Dusty Mining Gloves', 'line': 'Hands · +3 Str, +2 Agi',
     'verdict': '%d%% worse' % -pct(gloves_new, gloves_old), 'note': 'You\'d lose 4 Agi and your enchant'},
    {'icon': 'waist', 'name': "Worn Miner's Waistcord", 'line': 'Waist · Cloth · +2 Sta, +3 Int',
     'verdict': '%d%% worse' % -pct(belt_new, belt_old), 'note': "You'd lose +18 Attack Power, Defias set 2/5"},
], 'Nothing here beats your gear: take the one that sells best.')

# Gershala (Auberdine): Staghide Armguards is an upgrade
stag_new = {'Agility': 3, 'Stamina': 3, 'Armor': 38}
stag_old = {'Agility': 2, 'Stamina': 2, 'Armor': 34}
b = card('Gershala Nightwhisper\'s quest', [('Experience', '2,400 XP', BLUE), ('Money', '35 s', WHITE)], [
    {'icon': 'beetle', 'name': 'Beetle Clasps', 'line': 'Wrist · stats not seen yet', 'dim': True,
     'verdict': 'checking…', 'note': 'Filled in once the game sends the item'},
    {'icon': 'stag', 'name': 'Staghide Armguards', 'line': 'Wrist · Leather · +3 Agi, +3 Sta',
     'verdict': '%d%% better' % pct(stag_new, stag_old), 'note': '+1 Agi, +1 Sta, +4 Armor'},
], None, best='Staghide Armguards')

out = Image.new('RGBA', (a.size[0] + b.size[0] + 10, max(a.size[1], b.size[1])), (8, 12, 22, 255))
out.alpha_composite(a, (0, 0)); out.alpha_composite(b, (a.size[0] + 10, 0))
out.save('out_reward_keystats.png')
print(pct(gloves_new, gloves_old), pct(belt_new, belt_old), pct(stag_new, stag_old))
