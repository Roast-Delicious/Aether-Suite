# Mail icon A with the colors flipped (user, Nov 30 08:08): navy envelope,
# gold edges and folds. Two takes. Built on the 08:05 screenshot.
exec(open('mail_flat.py').read().split("OPTS = [")[0])
def flipped(im, flap_fill):
    w, h = 44, 30
    L = layer(w, h); d = ImageDraw.Draw(L)
    lw = 1.6 * S; r = h * S * 0.14
    x0, y0, x1, y1 = lw / 2, lw / 2, w * S - 1 - lw / 2, h * S - 1 - lw / 2
    d.rounded_rectangle((x0, y0, x1, y1), r, fill=NAVY, outline=GOLD, width=int(lw))
    bw, bh = x1 - x0, y1 - y0
    d.line((x0 + r * 0.5, y1 - r * 0.5, x0 + bw * 0.40, y0 + bh * 0.54), fill=GOLD, width=int(lw * 0.8))
    d.line((x1 - r * 0.5, y1 - r * 0.5, x0 + bw * 0.60, y0 + bh * 0.54), fill=GOLD, width=int(lw * 0.8))
    tri = [(x0 + lw * 0.6, y0 + lw * 0.6), (x1 - lw * 0.6, y0 + lw * 0.6), (x0 + bw / 2, y0 + bh * 0.62)]
    if flap_fill: d.polygon(tri, fill=GOLD)
    else: d.line(tri[:2] + [tri[2], tri[0]], fill=GOLD, width=int(lw), joint="curve")
    im.paste(down(L, w, h), (PILL_X - w - 6, int(MID - h / 2)), down(L, w, h))
OPTS = [("A  Gold envelope (as before)", opt_a), ("A1  Navy envelope, gold edges and folds", lambda im: flipped(im, False)),
        ("A2  Navy envelope, gold flap", lambda im: flipped(im, True))]
lab = ImageFont.truetype(FONT, 18)
crop = (0, 40, 366, 144); Z = 3
cw, ch = crop[2] - crop[0], crop[3] - crop[1]
zc = (40, 80, 200, 128); zw, zh = (zc[2] - zc[0]) * Z, (zc[3] - zc[1]) * Z
sheet = Image.new('RGB', (cw + zw + 60, len(OPTS) * (zh + 44) + 50), (24, 26, 32))
sd = ImageDraw.Draw(sheet)
sd.text((20, 12), "Mail icon, A flipped: actual size (left), 3x zoom (right)", font=lab, fill=(230, 232, 238))
y = 46
for name, fn in OPTS:
    im = clean.copy(); fn(im)
    sd.text((20, y), name, font=lab, fill=(230, 232, 238))
    sheet.paste(im.crop(crop), (20, y + 26))
    sheet.paste(im.crop(zc).resize((zw, zh), Image.LANCZOS), (cw + 40, y + 26))
    y += max(ch, zh) + 44
sheet.save('out_mail_flipped.png')
