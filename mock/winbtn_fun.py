# Window buttons, "a bit more fun" (user, Nov 30 13:28). Four looks for the
# close / maximize / minimize buttons, each at rest and on hover, drawn on
# the user's spellbook screenshot (about 1.65 px per UI unit).
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
SRC = '/mnt/user-data/uploads/66f59f0b-image.png'
FONT = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-Bold.ttf'
GOLD, BLUE, NAVY, BAR = (255, 176, 0), (77, 166, 255), (19, 38, 70), (19, 40, 74)
DEEP = (10, 18, 36)
S = 8
CENTERS = [(784, 66, "min"), (826, 66, "max"), (868, 66, "close")]   # a minimize added to show all three
base = Image.open(SRC).convert('RGB')
clean = base.copy()
_d = ImageDraw.Draw(clean)
_d.rectangle((770, 50, 886, 52), fill=(12, 14, 19)); _d.line((770, 53, 886, 53), fill=(32, 60, 90)); _d.rectangle((770, 54, 886, 80), fill=BAR)       # take today's buttons off

def glyph(d, kind, cx, cy, size, color, w, round_=True):
    h = size / 2
    if kind == "close":
        for a, b in (((cx - h, cy - h), (cx + h, cy + h)), ((cx - h, cy + h), (cx + h, cy - h))):
            d.line(a + b, fill=color, width=int(w))
            if round_:
                for p in (a, b): d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=color)
    elif kind == "max":
        d.rounded_rectangle((cx - h, cy - h, cx + h, cy + h), w * 0.9 if round_ else 0, outline=color, width=int(w))
    else:
        y = cy + h * 0.55
        d.rounded_rectangle((cx - h, y - w / 2, cx + h, y + w / 2), w / 2 if round_ else 0, fill=color)

def paste_layer(im, layer, box):
    small = layer.resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS)
    im.paste(small, box[:2], small)

def button(im, look, kind, cx, cy, hover):
    R = 22                                   # canvas half-size, px
    W = 2 * R
    L = Image.new('RGBA', (W * S, W * S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    c = W * S / 2
    if look == "A":       # rounded gem: navy, gold ring, gold rounded glyph; hover = gold glow
        if hover:
            g = Image.new('RGBA', L.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
            gd.rounded_rectangle((c - 17 * S, c - 17 * S, c + 17 * S, c + 17 * S), 8 * S, fill=GOLD + (150,))
            L = Image.alpha_composite(L, g.filter(ImageFilter.GaussianBlur(4 * S))); d = ImageDraw.Draw(L)
        d.rounded_rectangle((c - 15 * S, c - 15 * S, c + 15 * S, c + 15 * S), 7 * S, fill=NAVY + (255,), outline=(GOLD if hover else BLUE) + (255,), width=int(1.6 * S))
        glyph(d, kind, c, c, 13 * S, GOLD + (255,), 3 * S)
    elif look == "B":     # round coins: navy disc, gold ring, gold glyph; hover = disc turns gold, glyph navy
        fill, ring, gl = (GOLD, GOLD, DEEP) if hover else (NAVY, GOLD, GOLD)
        d.ellipse((c - 15 * S, c - 15 * S, c + 15 * S, c + 15 * S), fill=fill + (255,), outline=ring + (255,), width=int(1.6 * S))
        glyph(d, kind, c, c, 11 * S, gl + (255,), 2.8 * S)
    elif look == "C":     # glassy: navy-to-blue gradient, soft top shine, gold glyph; hover = brighter + gold edge
        top, bot = ((40, 90, 160), (16, 34, 66)) if hover else ((30, 64, 118), (12, 24, 48))
        mask = Image.new('L', L.size, 0); ImageDraw.Draw(mask).rounded_rectangle((c - 15 * S, c - 15 * S, c + 15 * S, c + 15 * S), 6 * S, fill=255)
        grad = Image.new('RGBA', L.size)
        gd = ImageDraw.Draw(grad)
        for y in range(L.size[1]):
            t = (y - (c - 15 * S)) / (30 * S); t = min(1, max(0, t))
            gd.line((0, y, L.size[0], y), fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (255,))
        L.paste(grad, (0, 0), mask)
        shine = Image.new('RGBA', L.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(shine)
        sd.rounded_rectangle((c - 13 * S, c - 13.5 * S, c + 13 * S, c - 2 * S), 5 * S, fill=(255, 255, 255, 40))
        L = Image.alpha_composite(L, shine); d = ImageDraw.Draw(L)
        d.rounded_rectangle((c - 15 * S, c - 15 * S, c + 15 * S, c + 15 * S), 6 * S, outline=(GOLD if hover else BLUE) + (255,), width=int(1.4 * S))
        glyph(d, kind, c, c, 12 * S, GOLD + (255,), 3 * S)
    else:                 # D: glyph only, bold gold with a soft shadow; hover = navy rounded pad + gold ring appears
        if hover:
            d.rounded_rectangle((c - 15 * S, c - 15 * S, c + 15 * S, c + 15 * S), 7 * S, fill=NAVY + (255,), outline=GOLD + (255,), width=int(1.4 * S))
        sh = Image.new('RGBA', L.size, (0, 0, 0, 0)); glyph(ImageDraw.Draw(sh), kind, c + 1.2 * S, c + 1.6 * S, 15 * S, (0, 0, 0, 170), 3.6 * S)
        L = Image.alpha_composite(L, sh.filter(ImageFilter.GaussianBlur(1.2 * S))); d = ImageDraw.Draw(L)
        glyph(d, kind, c, c, 15 * S, GOLD + (255,), 3.6 * S)
    paste_layer(im, L, (int(cx - R), int(cy - R), int(cx + R), int(cy + R)))

LOOKS = [("A", "Rounded gem: gold rounded strokes, gold glow on hover"),
         ("B", "Gold coins: round, they flip to gold on hover"),
         ("C", "Glassy: soft shine, gold edge on hover"),
         ("D", "Just the symbols: bold gold, a pad appears on hover")]
crop = (640, 36, 900, 96); Z = 3
cw, ch = (crop[2] - crop[0]), (crop[3] - crop[1])
lab = ImageFont.truetype(FONT, 22); small = ImageFont.truetype(FONT, 16)
row_h = ch * Z + 70
sheet = Image.new('RGB', (cw * Z * 2 + 60, len(LOOKS) * row_h + 60), (24, 26, 32))
sd = ImageDraw.Draw(sheet)
sd.text((20, 12), "Window buttons: at rest (left) and with the mouse on close (right), 3x zoom", font=small, fill=(200, 204, 212))
y = 44
for key, name in LOOKS:
    sd.text((20, y), key + "  " + name, font=lab, fill=(230, 232, 238))
    for col, hover in enumerate((False, True)):
        im = clean.copy()
        for cx, cy, kind in CENTERS: button(im, key, kind, cx, cy, hover and kind == "close")
        z = im.crop(crop).resize((cw * Z, ch * Z), Image.LANCZOS)
        x = 20 + col * (cw * Z + 20)
        sheet.paste(z, (x, y + 30))
        if col == 0: im.save('out_winbtn_fun_%s.png' % key)
    y += row_h
sheet.save('out_winbtn_fun.png')
# actual size strip: all four at 1x
strip = Image.new('RGB', (cw + 40, len(LOOKS) * (ch + 30) + 20), (24, 26, 32)); s2 = ImageDraw.Draw(strip); yy = 10
for key, _ in LOOKS:
    s2.text((10, yy), key, font=small, fill=(230, 232, 238))
    strip.paste(Image.open('out_winbtn_fun_%s.png' % key).crop(crop), (30, yy)); yy += ch + 30
strip.save('out_winbtn_fun_actual.png')
print("ok")
