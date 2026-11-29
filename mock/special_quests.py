# Hub, Quests & Mobs (Nov 29): a "Class & profession quests" band under
# Your route, so those quests can be found again after the popup is closed.
# Three options at the Hub's in-game scale on the user's screenshot.
# Example: Soup (17), real quests from our data (no hunter class quest is
# open at 17, so the class group shows its empty line in B).
# Run from mock/: python3 special_quests.py -> out_special_quests.png,
# out_special_A_zoom.png
from PIL import Image
import skins_lib as K
from skins_lib import GOLD, BLUE, NAVY, WHITE, DIM
from route_options import Pane, LIGHT, label

QUESTS = [  # level, name, profession, giver, place
    (18, 'Moonglow Vest', 'Leatherworking', 'Lotherias', 'Darnassus'),
    (16, 'Root Samples', 'Herbalism', 'Mebok Mizzyrix', 'Ratchet, The Barrens'),
    (12, 'Gaffer Jacks', 'Fishing', 'Wizbang Cranktoggle', 'Auberdine, Darkshore'),
    (12, 'Easy Strider Living', 'Cooking', 'Alanndarian Nightsong', 'Auberdine, Darkshore'),
]
PW = 436

def option_A():          # two-line rows, Go on each (recommended)
    p = Pane(232)
    p.band('Class & profession quests')
    for lv, name, prof, giver, place in QUESTS:
        p.T(4, p.y + 8, f'[{lv}]', 15, DIM, 'Regular', 'lm')
        p.T(34, p.y + 8, name, 15.5, WHITE, 'SemiBold', 'lm')
        nx = 34 + p.tw(name, 15.5, 'SemiBold') + 8
        p.T(nx, p.y + 8, prof, 14, BLUE, 'Regular', 'lm')
        p.T(34, p.y + 26, f'{giver}, {place}', 13.5, DIM, 'Regular', 'lm')
        p.button(PW - 70, p.y - 1, 'Go', w=56)
        p.y += 42
    p.T(4, p.y + 4, 'Also in the route window (Show Route Now) and /ledger check.', 12.5, DIM, 'Regular', 'lm')
    return p.done()

def option_B():          # grouped Class / Profession, one line each
    p = Pane(232)
    p.band('Class & profession quests')
    def group(title, rows, empty):
        p.T(4, p.y + 8, title, 14.5, GOLD, 'SemiBold', 'lm')
        tw = p.tw(title, 14.5, 'SemiBold')
        p.rect(4 + tw + 8, p.y + 8, PW - 12, p.y + 9, fill=(46, 104, 160), r=0)
        p.y += 20
        if not rows:
            p.T(14, p.y + 8, empty, 14, DIM, 'Regular', 'lm'); p.y += 22
        for lv, name, prof, giver, place in rows:
            p.T(14, p.y + 10, f'[{lv}] {name}', 15, WHITE, 'Regular', 'lm')
            x = 14 + p.tw(f'[{lv}] {name}', 15) + 8
            p.T(x, p.y + 10, prof + '  ·  ' + place.split(',')[0], 13.5, DIM, 'Regular', 'lm')
            p.button(PW - 62, p.y, 'Go', w=48, h=20)
            p.y += 26
        p.y += 4
    group('Class', [], 'None open for you right now.')
    group('Professions', QUESTS, '')
    return p.done()

def option_C():          # compact list, pick one, one Go
    p = Pane(232)
    p.band('Class & profession quests')
    sel = 1
    for i, (lv, name, prof, giver, place) in enumerate(QUESTS):
        on = i == sel
        p.rect(4, p.y, PW - 12, p.y + 24, fill=NAVY if on else None, outline=GOLD if on else (46, 104, 160), r=5)
        p.T(12, p.y + 12, f'[{lv}] {name}', 15, GOLD if on else WHITE, 'SemiBold' if on else 'Regular', 'lm')
        p.T(PW - 20, p.y + 12, prof, 13.5, BLUE, 'Regular', 'rm')
        p.y += 28
    lv, name, prof, giver, place = QUESTS[sel]
    p.T(4, p.y + 10, f'{giver}, {place}', 14, LIGHT, 'Regular', 'lm')
    p.button(PW - 150, p.y - 1, 'Go to Mebok', w=138)
    return p.done()

if __name__ == '__main__':
    a = option_A()
    ims = [label(a, 'A  Rows with Go (recommended)', 'Name, profession in blue, giver and place under it; Go on each'),
           label(option_B(), 'B  Grouped: Class / Professions', 'One line each; the class group says when none are open'),
           label(option_C(), 'C  Pick one, one Go', 'Compact rows; the giver and Go for the one you select')]
    g = 14; W = sum(i.width for i in ims) + g * 4; H = max(i.height for i in ims) + 2 * g
    sheet = Image.new('RGB', (W, H), (14, 15, 18)); x = g
    for im in ims: sheet.paste(im, (x, g)); x += im.width + g
    sheet.save('out_special_quests.png')
    a.resize((a.width * 2, a.height * 2), Image.LANCZOS).save('out_special_A_zoom.png')
    print(sheet.size)
