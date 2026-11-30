# Window buttons, look B (gold coins) with other ring colors (user, Nov 30
# 13:31: "what would B look like with navy rings"). Same drawing as
# winbtn_fun.py; the ring is the only change. Hover still fills gold.
exec(open('winbtn_fun.py').read().split("LOOKS = [")[0])
def coin(im, kind, cx, cy, hover, ring):
    R, W = 22, 44
    L = Image.new('RGBA', (W * S, W * S), (0, 0, 0, 0)); d = ImageDraw.Draw(L); c = W * S / 2
    fill, rg, gl = (GOLD, GOLD, DEEP) if hover else (NAVY, ring, GOLD)
    d.ellipse((c - 15 * S, c - 15 * S, c + 15 * S, c + 15 * S), fill=fill + (255,), outline=rg + (255,), width=int(1.8 * S))
    glyph(d, kind, c, c, 11 * S, gl + (255,), 2.8 * S)
    paste_layer(im, L, (int(cx - R), int(cy - R), int(cx + R), int(cy + R)))
RINGS = [("B   Gold rings (as shown before)", GOLD), ("B1  Dark navy rings", DEEP), ("B2  Navy-blue rings", (40, 80, 150))]
crop = (640, 36, 900, 96); Z = 3
cw, ch = crop[2] - crop[0], crop[3] - crop[1]
lab = ImageFont.truetype(FONT, 22); small = ImageFont.truetype(FONT, 16)
row_h = ch * Z + 70
sheet = Image.new('RGB', (cw * Z * 2 + 60, len(RINGS) * row_h + 50), (24, 26, 32)); sd = ImageDraw.Draw(sheet)
sd.text((20, 12), "At rest (left) and with the mouse on close (right), 3x zoom", font=small, fill=(200, 204, 212))
y = 44
strip = Image.new('RGB', (cw + 40, len(RINGS) * (ch + 30) + 20), (24, 26, 32)); s2 = ImageDraw.Draw(strip); yy = 10
for name, ring in RINGS:
    sd.text((20, y), name, font=lab, fill=(230, 232, 238))
    for col, hover in enumerate((False, True)):
        im = clean.copy()
        for cx, cy, kind in CENTERS: coin(im, kind, cx, cy, hover and kind == "close", ring)
        sheet.paste(im.crop(crop).resize((cw * Z, ch * Z), Image.LANCZOS), (20 + col * (cw * Z + 20), y + 30))
        if col == 0:
            s2.text((6, yy), name.split()[0], font=small, fill=(230, 232, 238)); strip.paste(im.crop(crop), (34, yy)); yy += ch + 30
    y += row_h
sheet.save('out_winbtn_coins.png'); strip.save('out_winbtn_coins_actual.png')
print("ok")
