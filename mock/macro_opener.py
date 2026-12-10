# AetherMacros "Opener first on each target" recipe mockup (Dec 10).
# Two ways to pick the opener: A) chips under the recipe, B) a dropdown.
# Usage: python3 -I macro_opener.py <outdir>
import sys
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]
F = '/home/claude/aether-suite/AetherHub/Media/Fonts/'
def font(w, s): return ImageFont.truetype(F + 'FiraSans-' + w + '.ttf', s)
NAVY, BLUE, EDGE = (22, 38, 74), (77, 166, 255), (60, 130, 220)
GOLD, WHITE, GRAY, DARK = (255, 176, 0), (240, 240, 245), (150, 155, 170), (8, 10, 18)
COL = {"Corruption": (70, 150, 60), "Curse of Agony": (120, 60, 140), "Drain Life": (150, 40, 50),
       "Immolate": (200, 90, 30), "Shadow Bolt": (90, 60, 170)}

def ico(img, x, y, s, c):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x, y, x+s, y+s], radius=5, fill=c, outline=(20, 20, 30), width=2)
    d.ellipse([x+s*0.28, y+s*0.28, x+s*0.72, y+s*0.72], fill=tuple(min(255, v+70) for v in c))

def radio(d, cx, cy, on, ok=True):
    d.ellipse([cx-9, cy-9, cx+9, cy+9], outline=(GOLD if on else EDGE), width=2, fill=DARK)
    if on: d.ellipse([cx-4, cy-4, cx+4, cy+4], fill=GOLD)

def button(d, box, text, gold=False):
    d.rounded_rectangle(box, radius=7, fill=NAVY, outline=(GOLD if gold else EDGE), width=2)
    d.text(((box[0]+box[2])/2, (box[1]+box[3])/2), text, font=font('SemiBold', 20), fill=WHITE, anchor='mm')

def panel(mode, W=470, H=1010):
    img = Image.new('RGBA', (W, H), (30, 26, 18, 255))
    d = ImageDraw.Draw(img); x0, y0, x1 = 8, 8, W - 8
    d.rounded_rectangle([x0, y0, x1, H-8], radius=12, fill=(10, 14, 26), outline=BLUE, width=3)
    d.rectangle([x0+8, y0+10, x1-8, y0+48], fill=NAVY); d.line([x0+8, y0+48, x1-8, y0+48], fill=GOLD, width=2)
    d.text(((x0+x1)/2, y0+29), "New From Spell", font=font('SemiBold', 22), fill=GOLD, anchor='mm')
    d.rounded_rectangle([x0+20, y0+62, x1-20, y0+96], radius=7, fill=DARK, outline=(50, 70, 110), width=1)
    d.text((x0+34, y0+79), "Search your spells", font=font('Regular', 18), fill=GRAY, anchor='lm')
    y = y0 + 108
    for i, (name, rk) in enumerate([("Corruption", "Rank 3"), ("Curse of Agony", "Rank 2"), ("Drain Life", "Rank 2"), ("Immolate", "Rank 4")]):
        sel = i == 0
        d.rounded_rectangle([x0+20, y, x1-34, y+46], radius=6, fill=(NAVY if sel else (14, 18, 32)), outline=(GOLD if sel else (30, 40, 64)), width=2 if sel else 1)
        ico(img, x0+26, y+4, 38, COL[name])
        d.text((x0+74, y+23), name, font=font('SemiBold', 19), fill=(GOLD if sel else WHITE), anchor='lm')
        d.text((x1-44, y+23), rk, font=font('Regular', 15), fill=GRAY, anchor='rm')
        y += 52
    d.rounded_rectangle([x1-28, y0+108, x1-22, y-6], radius=3, fill=(30, 40, 64))
    d.rounded_rectangle([x1-28, y0+108, x1-22, y0+160], radius=3, fill=BLUE)
    y += 8; d.text((x0+20, y), "Recipe", font=font('SemiBold', 19), fill=WHITE); y += 30
    rec = [("Plain cast", "always your highest rank", False), ("Opener first on each target", "NEW", True),
           ("Then keep wanding", "instant spells", False), ("Mouseover, else target", "", False), ("Send pet + cast", "", False)]
    for name, hint, on in rec:
        radio(d, x0+32, y+12, on)
        d.text((x0+50, y+12), name, font=font('SemiBold' if on else 'Regular', 18), fill=(GOLD if on else WHITE), anchor='lm')
        if hint == "NEW":
            d.rounded_rectangle([x1-66, y+1, x1-22, y+23], radius=5, fill=(30, 60, 110), outline=BLUE)
            d.text((x1-44, y+12), "new", font=font('SemiBold', 14), fill=WHITE, anchor='mm')
        elif hint: d.text((x1-22, y+12), hint, font=font('Regular', 14), fill=GRAY, anchor='rm')
        y += 32
        if on:
            d.text((x0+50, y+4), "Once per target, then your main spell", font=font('Regular', 15), fill=GRAY, anchor='lm'); y += 26
            if mode == "A":
                d.line([x0+38, y-4, x0+38, y+138], fill=(50, 80, 130), width=2)
                d.text((x0+50, y+8), "Opener:", font=font('SemiBold', 16), fill=WHITE, anchor='lm'); y += 24
                ops = [("Curse of the Elements", True), ("Curse of Agony", False), ("Curse of Weakness", False),
                       ("Curse of Recklessness", False), ("Curse of Shadow", False), ("Immolate", False)]
                cw = (x1 - 22 - (x0+50) - 8) // 2
                for k, (nm, sel) in enumerate(ops):
                    cx = x0 + 50 + (k % 2) * (cw + 8); cy = y + (k // 2) * 34
                    d.rounded_rectangle([cx, cy, cx+cw, cy+28], radius=6, fill=(NAVY if sel else (14, 18, 32)), outline=(GOLD if sel else (40, 56, 90)), width=2 if sel else 1)
                    d.text((cx+cw/2, cy+14), nm, font=font('SemiBold' if sel else 'Regular', 14), fill=(GOLD if sel else WHITE), anchor='mm')
                y += 3 * 34 + 10
            else:
                d.text((x0+50, y+14), "Opener:", font=font('SemiBold', 16), fill=WHITE, anchor='lm')
                d.rounded_rectangle([x0+120, y, x1-22, y+30], radius=6, fill=DARK, outline=GOLD, width=2)
                d.text((x0+132, y+15), "Curse of the Elements", font=font('SemiBold', 16), fill=GOLD, anchor='lm')
                d.polygon([(x1-44, y+11), (x1-32, y+11), (x1-38, y+19)], fill=GOLD)
                y += 42
    y += 6; d.text((x0+20, y), "Preview (you can edit)", font=font('SemiBold', 19), fill=WHITE); y += 30
    lines = ["#showtooltip Corruption", "/castsequence reset=target Curse of the", "   Elements, null", "/cast Corruption"]
    d.rounded_rectangle([x0+20, y, x1-20, y+122], radius=7, fill=DARK, outline=(130, 100, 40), width=2)
    for k, ln in enumerate(lines):
        d.text((x0+32, y+16+k*24), ln, font=font('Regular', 17), fill=WHITE, anchor='lm')
    d.text((x1-30, y+110), "91/255", font=font('Regular', 14), fill=GRAY, anchor='rm')
    y += 134
    for k, (lab, on) in enumerate([("General", False), ("Character", True)]):
        cx = x0 + 32 + k * 140; radio(d, cx, y+12, on)
        d.text((cx+16, y+12), lab, font=font('Regular', 18), fill=WHITE, anchor='lm')
    y += 36; bw = (x1 - x0 - 52) // 2
    button(d, [x0+20, y, x0+20+bw, y+38], "Create"); button(d, [x1-20-bw, y, x1-20, y+38], "Create + Pick Up")
    return img.crop((0, 0, W, y + 58))

a, b = panel("A"), panel("B")
lab = 46; H = max(a.height, b.height) + lab
sheet = Image.new('RGB', (a.width + b.width + 42, H), (24, 26, 32)); dr = ImageDraw.Draw(sheet)
for i, (t, im) in enumerate([("A  Opener buttons (my pick)", a), ("B  Opener dropdown", b)]):
    x = 14 + i * (a.width + 14)
    sheet.paste(im.convert('RGB'), (x, lab)); dr.text((x + 4, 10), t, font=font('Bold', 24), fill=(235, 235, 240))
sheet.save(f'{out}/macro_opener.png'); print('ok')
