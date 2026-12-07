# AetherMacros "New From Spell..." mockup on the user's macro window (Dec 7).
# Usage: python3 -I macro_picker.py <shot.png> <outdir>
import sys
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]
F = '/home/claude/aether-suite/AetherHub/Media/Fonts/'
def font(w, s): return ImageFont.truetype(F + 'FiraSans-' + w + '.ttf', s)
NAVY, NAVY2, BLUE, EDGE = (22, 38, 74), (12, 20, 40), (77, 166, 255), (60, 130, 220)
GOLD, WHITE, GRAY, DARK = (255, 176, 0), (240, 240, 245), (150, 155, 170), (8, 10, 18)
shot = Image.open(src).convert('RGBA')
SW, SH = shot.size

def button(d, box, text, f=None, gold=False, red=False):
    d.rounded_rectangle(box, radius=7, fill=NAVY, outline=(GOLD if gold else (150, 60, 60) if red else EDGE), width=2)
    f = f or font('SemiBold', 21)
    d.text(((box[0]+box[2])/2, (box[1]+box[3])/2), text, font=f, fill=WHITE, anchor='mm')

def icon(x0, y0):
    return shot.crop((x0, y0, x0 + 62, y0 + 62))
ICONS = {"Aimed Shot": icon(43, 185), "Serpent Sting": icon(408, 185), "Arcane Shot": icon(43, 185),
         "Hunter's Mark": icon(408, 185), "Concussive Shot": icon(43, 185), "Raptor Strike": icon(408, 185)}

def panel(img, x0, y0, x1, y1):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, y0, x1, y1], radius=12, fill=(10, 14, 26), outline=BLUE, width=3)
    d.rounded_rectangle([x0+5, y0+5, x1-5, y1-5], radius=9, outline=(40, 80, 140), width=1)
    d.rectangle([x0+8, y0+10, x1-8, y0+48], fill=NAVY)
    d.line([x0+8, y0+48, x1-8, y0+48], fill=GOLD, width=2)
    d.text(((x0+x1)/2, y0+29), "New From Spell", font=font('SemiBold', 22), fill=GOLD, anchor='mm')
    # search
    d.rounded_rectangle([x0+20, y0+62, x1-20, y0+96], radius=7, fill=DARK, outline=(50, 70, 110), width=1)
    d.text((x0+34, y0+79), "Search your spells", font=font('Regular', 18), fill=GRAY, anchor='lm')
    # list
    y = y0 + 108
    for i, name in enumerate(["Aimed Shot", "Arcane Shot", "Concussive Shot", "Hunter's Mark", "Serpent Sting"]):
        sel = i == 0
        d.rounded_rectangle([x0+20, y, x1-34, y+46], radius=6, fill=(NAVY if sel else (14, 18, 32)), outline=(GOLD if sel else (30, 40, 64)), width=2 if sel else 1)
        ic = ICONS[name].resize((38, 38), Image.LANCZOS); img.alpha_composite(ic, (x0+26, y+4))
        d.text((x0+74, y+23), name, font=font('SemiBold', 19), fill=(GOLD if sel else WHITE), anchor='lm')
        d.text((x1-44, y+23), ["Rank 2", "Rank 3", "Rank 1", "Rank 1", "Rank 2"][i], font=font('Regular', 15), fill=GRAY, anchor='rm')
        y += 52
    d.rounded_rectangle([x1-28, y0+108, x1-22, y-6], radius=3, fill=(30, 40, 64))
    d.rounded_rectangle([x1-28, y0+108, x1-22, y0+170], radius=3, fill=BLUE)
    # recipes
    y += 8
    d.text((x0+20, y), "Recipe", font=font('SemiBold', 19), fill=WHITE)
    y += 30
    rec = [("Plain cast", "always your highest rank", True, True),
           ("Keep Auto Shot on", "fires Auto Shot after it", False, True),
           ("Stop current cast first", "for instant spells", False, False),
           ("Mouseover, else target", "", False, True),
           ("Send pet + cast", "", False, True)]
    for name, hint, on, ok in rec:
        c = (x0+32, y+12)
        d.ellipse([c[0]-9, c[1]-9, c[0]+9, c[1]+9], outline=(GOLD if on else EDGE), width=2, fill=DARK)
        if on: d.ellipse([c[0]-4, c[1]-4, c[0]+4, c[1]+4], fill=GOLD)
        d.text((x0+50, y+12), name, font=font('Regular', 18), fill=(WHITE if ok else (95, 100, 115)), anchor='lm')
        if hint: d.text((x1-22, y+12), hint, font=font('Regular', 14), fill=GRAY, anchor='rm')
        y += 32
    # preview
    y += 6
    d.text((x0+20, y), "Preview (you can edit)", font=font('SemiBold', 19), fill=WHITE)
    y += 30
    d.rounded_rectangle([x0+20, y, x1-20, y+92], radius=7, fill=DARK, outline=(130, 100, 40), width=2)
    for k, ln in enumerate(["#showtooltip", "/cast Aimed Shot"]):
        d.text((x0+32, y+16+k*24), ln, font=font('Regular', 18), fill=WHITE, anchor='lm')
    d.text((x1-30, y+80), "29/255", font=font('Regular', 14), fill=GRAY, anchor='rm')
    y += 104
    # save choices
    for k, (lab, on) in enumerate([("General", True), ("Character", False)]):
        cx = x0 + 32 + k * 140
        d.ellipse([cx-9, y+3, cx+9, y+21], outline=(GOLD if on else EDGE), width=2, fill=DARK)
        if on: d.ellipse([cx-4, y+8, cx+4, y+16], fill=GOLD)
        d.text((cx+16, y+12), lab, font=font('Regular', 18), fill=WHITE, anchor='lm')
    y += 36
    bw = (x1 - x0 - 52) // 2
    button(d, [x0+20, y, x0+20+bw, y+38], "Create", gold=False)
    button(d, [x1-20-bw, y, x1-20, y+38], "Create + Pick Up")
    return y + 38

def base(extra):
    img = Image.new('RGBA', (SW + extra, SH), (40, 34, 20, 255))
    img.alpha_composite(shot, (0, 0)); return img

def cover_gap(d):
    d.rectangle([170, 796, 336, 838], fill=(12, 16, 30))

# Option 1: a button in the bottom row's empty gap
o1 = base(470); d = ImageDraw.Draw(o1); cover_gap(d)
button(d, [172, 799, 334, 835], "From Spell...", font("SemiBold", 20))
panel(o1, SW + 12, 60, SW + 455, 868)
# Option 2: "New..." asks: Blank or From Spell
o2 = base(470); d = ImageDraw.Draw(o2)
d.rectangle([341, 797, 487, 837], fill=(12, 16, 30))
button(d, [343, 799, 485, 835], "New...")
d.rounded_rectangle([343, 700, 520, 794], radius=8, fill=(10, 14, 26), outline=BLUE, width=2)
d.text((358, 724), "Blank Macro", font=font('Regular', 19), fill=WHITE, anchor='lm')
d.rounded_rectangle([350, 748, 512, 786], radius=6, fill=NAVY, outline=GOLD, width=2)
d.text((362, 767), "From Spell...", font=font('SemiBold', 19), fill=GOLD, anchor='lm')
panel(o2, SW + 12, 60, SW + 455, 868)

lab = 44
sheet = Image.new('RGB', (o1.width * 2 + 42, SH + lab), (24, 26, 32)); dr = ImageDraw.Draw(sheet)
for i, (t, im) in enumerate([("1  Button in the empty spot (my pick)", o1), ("2  'New...' asks: blank or from a spell", o2)]):
    x = 14 + i * (o1.width + 14)
    sheet.paste(im.convert('RGB'), (x, lab)); dr.text((x + 4, 8), t, font=font('Bold', 26), fill=(235, 235, 240))
sheet.save(f'{out}/macro_picker.png')
o1.convert('RGB').save(f'{out}/macro_picker_1.png'); print('ok')
