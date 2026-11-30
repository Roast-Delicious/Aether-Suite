# Flat ring with chevrons on GOLD coins, blue chevrons (user, Nov 30 14:58:
# "blue chevrons on yellow background like in the last option"). Same
# scene as flat_ring_chev.py (option C, colors swapped).
exec(open('flat_ring_chev.py').read().split("OPTS = [")[0])
CHEVBLUE = (24, 52, 110)
def gold_coin(im, dirn, cx, cy, size):
    B = size * 2.0
    L = layer(B, B); d = ImageDraw.Draw(L); c = B * S / 2
    r = size * 0.78 * S
    d.ellipse((c - r, c - r, c + r, c + r), fill=GOLD + (255,), outline=(214, 140, 0, 255), width=int(size * 0.06 * S))
    chev_shape(d, c, c + size * 0.05 * S, size * 0.62 * S, CHEVBLUE + (255,), size * 0.15 * S)
    L = L.rotate(ROT[dirn], resample=Image.BICUBIC)
    put(im, L, cx, cy, B, B)
m = mm_clean.copy(); flat_ring(m)
for dirn, cx, cy in CHEVS: gold_coin(m, dirn, cx, cy, 22)
s = sb_clean.copy(); gold_coin(s, "up", 456, 39, 22)
sbc = (400, 14, 520, 74)
lab = ImageFont.truetype(FONT, 22)
tile = m.resize((m.width * 2, m.height * 2), Image.LANCZOS)
win = s.crop(sbc).resize(((sbc[2] - sbc[0]) * 4, (sbc[3] - sbc[1]) * 4), Image.LANCZOS)
sheet = Image.new('RGB', (tile.width + win.width + 60, tile.height + 60), (24, 26, 32))
d = ImageDraw.Draw(sheet)
d.text((20, 14), "C2  Blue chevrons on gold coins (minimap 2x, window top 4x)", font=lab, fill=(230, 232, 238))
sheet.paste(tile, (20, 46)); sheet.paste(win, (tile.width + 40, 46))
sheet.save('out_flat_chev_goldcoin.png'); print("ok")
