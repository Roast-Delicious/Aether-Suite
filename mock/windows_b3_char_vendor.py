# B3 (faded bar trim + mist in a solid body) on the busy windows: Character
# and vendor (user Dec 15 08:20 "love it. go ahead"; Drifting = default).
import numpy as np
from PIL import Image, ImageDraw
src = open('/home/claude/aether-suite/mock/windows_mist_anim.py').read().split('import os, subprocess')[0]
exec(src)
MIST = make_mist(20)
PORT = SHOT.crop((890, 1150, 990, 1250))      # the player frame portrait
GREEN_T = (30, 255, 0); BLUE_T = (0, 112, 221); GREY_T = (157, 157, 157)

def win(im, box, title, tabs=None, sel=0):
    x0, y0, x1, y1 = box
    im.alpha_composite(MIST(x1 - x0 + 1, y1 - y0 + 1), (x0, y0))
    lines(im, box, a_mul=FADE, gold_a=255 * 0.5)
    d = ImageDraw.Draw(im, 'RGBA')
    d.rectangle([x0 + 8, y0 + 8, x1 - 8, y0 + 36], fill=NAVY + (255,))
    d.line([x0 + 14, y0 + 36, x1 - 14, y0 + 36], fill=GOLD + (154,), width=1)
    text(d, ((x0 + x1) / 2, y0 + 22), title, 19, GOLD, 'SemiBold', 'mm')
    close(d, x1 - 38, y0 + 11, 22)
    if tabs:
        tx = x0 + 14
        for i, t in enumerate(tabs):
            w = 26 + 9 * len(t)
            on = i == sel
            d.rectangle([tx, y1 + 1, tx + w, y1 + 30], fill=(NAVY if on else (14, 22, 38)) + (255,),
                        outline=(GOLD + (180,)) if on else (BLUE + (110,)))
            text(d, (tx + w / 2, y1 + 16), t, 15, GOLD if on else DIM, 'SemiBold', 'mm')
            tx += w + 4
    return d

def slot(im, d, x, y, s, icon=None, q=None):
    d.rectangle([x, y, x + s - 1, y + s - 1], fill=SOCK + (255,), outline=(q or BLUE) + (90 if not q else 200,))
    if icon is not None: im.alpha_composite(icon.resize((s - 2, s - 2), Image.LANCZOS), (x + 1, y + 1))

def character():
    w, h = 640, 616
    im = bg(w + 80, h + 120, 600, 700)
    box = (40, 40, 40 + w, 40 + h)
    d = win(im, box, "Sauce", ["Character", "Reputation", "Skills", "Honor"])
    x0, y0, x1, y1 = box
    # round crest with the portrait (kept round, like the unit frames)
    cx, cy, r = x0 + 30, y0 + 22, 30
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    dl.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NAVY + (255,), outline=BLUE + (255,), width=2)
    im.alpha_composite(L)
    p = PORT.resize((2 * r - 8, 2 * r - 8), Image.LANCZOS); mk = Image.new('L', p.size, 0)
    ImageDraw.Draw(mk).ellipse([0, 0, p.width - 1, p.height - 1], fill=255); p.putalpha(mk)
    im.alpha_composite(p, (cx - r + 4, cy - r + 4))
    d = ImageDraw.Draw(im, 'RGBA')
    text(d, ((x0 + x1) / 2, y0 + 52), "Level 3 Night Elf Hunter", 15, WHITE, 'Regular', 'mm')
    S = 44
    left = [0, None, None, 1, None, None, None, None]
    right = [None, None, None, None, None, 5, None, None]
    for i in range(8):
        y = y0 + 72 + i * (S + 6)
        slot(im, d, x0 + 18, y, S, ICONS[left[i]] if left[i] is not None else None, GREEN_T if left[i] == 1 else None)
        slot(im, d, x1 - 18 - S, y, S, ICONS[right[i]] if right[i] is not None else None)
    # model pane
    mx0, my0, mx1, my1 = x0 + 74, y0 + 72, x1 - 74, y0 + 72 + 8 * (S + 6) - 6
    d.rectangle([mx0, my0, mx1, my1], fill=(8, 10, 14, 255), outline=BLUE + (60,))
    # the game's 3D model sits here; a soft light behind it
    pw_, ph_ = mx1 - mx0, my1 - my0
    yy, xx = np.mgrid[0:ph_, 0:pw_]
    g = np.exp(-(((xx - pw_ / 2) / (pw_ * 0.35)) ** 2 + ((yy - ph_ * 0.45) / (ph_ * 0.45)) ** 2))
    glowp = np.zeros((ph_, pw_, 4), np.uint8); glowp[..., :3] = (40, 70, 110); glowp[..., 3] = (g * 120).astype(np.uint8)
    im.alpha_composite(Image.fromarray(glowp), (mx0, my0))
    dd = ImageDraw.Draw(im, 'RGBA')
    text(dd, ((mx0 + mx1) / 2, (my0 + my1) / 2), "your character (the game's 3D model)", 14, DIM, 'Regular', 'mm', shadow=False)
    d = ImageDraw.Draw(im, 'RGBA')
    # weapons
    for k, ic in enumerate((2, None, 3)):
        slot(im, d, (x0 + x1) // 2 - 76 + k * 52, my1 + 10, S, ICONS[ic] if ic is not None else None)
    # stats strip
    sy = y1 - 60
    d.rectangle([x0 + 18, sy, x1 - 18, y1 - 14], fill=(14, 22, 38, 255), outline=BLUE + (70,))
    stats = [("Strength", "18"), ("Agility", "24"), ("Stamina", "21"), ("Intellect", "19"), ("Armor", "62")]
    for k, (a, b) in enumerate(stats):
        sx = x0 + 34 + k * 118
        text(d, (sx, sy + 13), a, 14, DIM, 'Regular', 'la'); text(d, (sx, sy + 30), b, 15, WHITE, 'SemiBold', 'la')
    return caption(im, "Character", "Round crest kept; square slots and tabs;\nthe mist runs behind everything")

def vendor():
    w, h = 560, 560
    im = bg(w + 80, h + 120, 1500, 900)
    box = (40, 40, 40 + w, 40 + h)
    d = win(im, box, "Innkeeper Keldamyr", ["Merchant", "Buyback"])
    x0, y0, x1, y1 = box
    items = [("Haunch of Meat", 5, "4", WHITE), ("Refreshing Spring Water", 6, "25", WHITE), ("Sharp Arrow", 7, "10", WHITE),
             ("Simple Wood", None, "38", WHITE), ("Recipe: Herb Baked Egg", 4, "40", GREEN_T), ("Light Shot", 8, "10", WHITE),
             ("Moonberry Juice", 3, "1 40", WHITE), ("Bronze Tube", 0, "8 00", BLUE_T), ("Flint and Tinder", 1, "60", WHITE),
             ("Fishing Pole", 2, "23", WHITE)]
    S = 44
    for i, (name, ic, price, col) in enumerate(items):
        cx = x0 + 18 + (i % 2) * 268; cy = y0 + 56 + (i // 2) * 62
        slot(im, d, cx, cy, S, ICONS[ic] if ic is not None else None, col if col != WHITE else None)
        d = ImageDraw.Draw(im, 'RGBA')
        text(d, (cx + S + 8, cy + 4), name if len(name) < 22 else name[:20] + "…", 15, col, 'SemiBold', 'la')
        parts = price.split()
        px = cx + S + 8
        for v, c in zip(parts, ((215, 130, 70),) if len(parts) == 1 else ((205, 212, 225), (215, 130, 70))):
            text(d, (px, cy + 34), v, 14, WHITE, 'Regular', 'lm'); px += 9 * len(v) + 4
            d.ellipse([px, cy + 29, px + 10, cy + 39], fill=c + (255,)); px += 18
    # page buttons
    py = y0 + 56 + 5 * 62 + 4
    text(d, ((x0 + x1) / 2, py + 14), "Page 1 of 2", 15, DIM, 'Regular', 'mm')
    for bx, arrow in ((x0 + 18, "<"), (x1 - 18 - 32, ">")):
        d.rectangle([bx, py, bx + 32, py + 28], fill=(16, 30, 52, 255), outline=BLUE + (120,))
        text(d, (bx + 16, py + 14), arrow, 17, WHITE, 'Bold', 'mm')
    # buyback strip + repair
    by = y1 - 100
    d.rectangle([x0 + 18, by, x1 - 18, y1 - 14], fill=(14, 22, 38, 255), outline=BLUE + (70,))
    slot(im, d, x0 + 30, by + 14, S, ICONS[6])
    d = ImageDraw.Draw(im, 'RGBA')
    text(d, (x0 + 84, by + 20), "Buy back: Tough Jerky", 15, WHITE, 'SemiBold', 'la')
    text(d, (x0 + 84, by + 46), "Last item you sold", 13, DIM, 'Regular', 'la')
    for k, lab in enumerate(("Repair", "Repair All")):
        bx = x1 - 30 - (k + 1) * 104
        d.rectangle([bx, by + 22, bx + 96, by + 52], fill=(16, 30, 52, 255), outline=BLUE + (120,))
        text(d, (bx + 48, by + 37), lab, 15, WHITE, 'SemiBold', 'mm')
    return caption(im, "Vendor", "Item names in quality colors; buyback\nand repair in their own strip")

a, b = character(), vendor()
out = Image.new('RGBA', (a.width + b.width + 30, max(a.height, b.height) + 20), (10, 11, 14, 255))
out.alpha_composite(a, (10, 10)); out.alpha_composite(b, (a.width + 20, 10))
out.convert('RGB').save('/home/claude/mk/windows_b3_char_vendor.png'); print(out.size)
