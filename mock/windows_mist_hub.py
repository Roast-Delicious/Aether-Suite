# Mist and the Hub's text (user Dec 15 11:24: "text in Pack was fine. however,
# text in the hub, and similar text, was not"). Now vs soft plates behind each
# block of text vs a solid reading pane (the mist stays in the margins).
import textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
src = open('/home/claude/aether-suite/mock/windows_mist_text.py').read().split("def pack(kind):")[0]
exec(src)
HW, HH = 640, 470
def hub(kind):
    im = bg(HW + 80, HH + 60, 650, 850)
    box = (40, 30, 40 + HW, 30 + HH); x0, y0, x1, y1 = box
    im.alpha_composite(MISTF(x1 - x0 + 1, y1 - y0 + 1), (x0, y0))
    lines(im, box, a_mul=FADE, gold_a=255 * 0.5)
    strip(im, x0 + 1, y0 + 1, x1 - 1, y0 + 30, 'inset')
    d = ImageDraw.Draw(im)
    text(d, (x0 + 14, y0 + 16), "AETHER HUB", 17, (77, 166, 255), 'SemiBold', 'lm')
    # sidebar: page buttons (solid)
    pages = ["Start Here", "Bars & Frames", "Bags & Items", "Quests & Mobs", "Window Look", "Help & Debug"]
    for i, p in enumerate(pages):
        by = y0 + 46 + i * 34
        d.rectangle([x0 + 12, by, x0 + 150, by + 28], fill=(NAVY if i == 4 else (16, 30, 52)) + (255,), outline=BLUE + (120,))
        text(d, (x0 + 22, by + 14), p, 14, GOLD if i == 4 else WHITE, 'SemiBold', 'lm')
    cx0, cx1 = x0 + 166, x1 - 14
    # content
    items = [('band', "Every window"),
             ('label', "Mist in the windows"),
             ('para', "A faint cool haze in every solid window, Aether's and Blizzard's. Drifting: it moves very slowly, only while a window is open. Still: the same haze, holding still. Off: plain dark windows."),
             ('band', "Blizzard's windows"),
             ('check', "Restyle Blizzard's windows (needs a reload)"),
             ('para', "Character, Reputation, Friends, Talents, the world map, and the rest: the Aether frame, navy buttons, gold checks, and Aether gold."),
             ('para', "List windows (macros, icons, quest log, friends, Group Finder) have a blue corner grip: drag it to see more, right-click it for normal size. Text never gets bigger.")]
    y = y0 + 46; blocks = []; draws = []
    for kindi, t in items:
        if kindi == 'band':
            draws.append(('band', cx0, y, t)); blocks.append((cx0, y, cx1, y + 22)); y += 32
        elif kindi == 'label':
            draws.append(('text', cx0 + 4, y, t, 15, WHITE, 'SemiBold')); bb = (cx0, y - 2, cx0 + 180, y + 20)
            draws.append(('buttons', cx0 + 4, y + 26)); blocks.append(bb); y += 60
        elif kindi == 'check':
            draws.append(('check', cx0 + 4, y, t)); blocks.append((cx0, y - 2, cx0 + 360, y + 22)); y += 32
        else:
            ls = textwrap.wrap(t, 62)
            for k, l in enumerate(ls): draws.append(('text', cx0 + 4, y + k * 19, l, 14, DIM, 'Regular'))
            blocks.append((cx0, y - 3, cx1, y + len(ls) * 19 + 2)); y += len(ls) * 19 + 14
    if kind == 'pane':
        d.rectangle([cx0 - 6, y0 + 38, cx1 + 4, y1 - 12], fill=PANEL + (255,), outline=BLUE + (60,))
    elif kind == 'plates':
        plate = Image.new('L', im.size, 0); dp = ImageDraw.Draw(plate)
        for b in blocks: dp.rectangle([b[0] - 6, b[1] - 5, b[2] + 6, b[3] + 5], fill=255)
        plate = plate.filter(ImageFilter.GaussianBlur(5)).point(lambda v: min(255, int(v * 1.6)))
        body = Image.new('RGBA', im.size, PANEL + (255,)); body.putalpha(plate); im.alpha_composite(body)
    d = ImageDraw.Draw(im)
    for dr in draws:
        if dr[0] == 'band':
            _, bx, by, t = dr
            for k in range(cx1 - bx):
                a = int(240 * max(0.15, 1 - k / (cx1 - bx) * 1.1))
                d.line([bx + k, by, bx + k, by + 22], fill=NAVY + (a,))
            text(d, (bx + 8, by + 11), t, 15, GOLD, 'SemiBold', 'lm')
        elif dr[0] == 'text':
            _, tx, ty, t, n, c, w = dr; text(d, (tx, ty), t, n, c, w, 'la')
        elif dr[0] == 'buttons':
            _, bx, by = dr
            for k, (lab, on) in enumerate((("Drifting", True), ("Still", False), ("Off", False))):
                d.rectangle([bx + k * 92, by, bx + k * 92 + 84, by + 22], fill=(NAVY if on else (16, 30, 52)) + (255,), outline=BLUE + (140,))
                text(d, (bx + k * 92 + 42, by + 11), lab, 13, GOLD if on else WHITE, 'SemiBold', 'mm')
        elif dr[0] == 'check':
            _, bx, by, t = dr
            d.rectangle([bx, by, bx + 18, by + 18], fill=(8, 12, 22, 255), outline=BLUE + (255,))
            d.line([bx + 4, by + 9, bx + 8, by + 13], fill=GOLD, width=3); d.line([bx + 8, by + 13, bx + 15, by + 4], fill=GOLD, width=3)
            text(d, (bx + 28, by + 9), t, 15, WHITE, 'Regular', 'lm')
    return im
opts = [('now', "Now", "The mist runs behind the settings text"),
        ('plates', "Soft plates", "A soft dark plate behind each block of\ntext; the mist flows between them"),
        ('pane', "Reading pane", "The settings side is solid; the mist\nstays in the margins and the sidebar")]
ps = [caption(hub(k), t, s) for k, t, s in opts]
pw, ph = ps[0].width, ps[0].height
out = Image.new('RGBA', (pw * 3 + 40, ph + 20), (10, 11, 14, 255))
for i, p in enumerate(ps): out.alpha_composite(p, (10 + i * (pw + 10), 10))
out.convert('RGB').save('/home/claude/mk/mist_hub_text.png'); print(out.size)
