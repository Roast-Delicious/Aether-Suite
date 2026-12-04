# User 12:29: navy panels behind the numbers, Aether blue for the in-progress
# number (was navy). Compared with M as released.
from PIL import Image, ImageDraw
import quest_shield_flat as Q
from quest_shield import F, R, ABLUE, NAVY, WHITE, BG, DIM, CROP
from quest_shield_swords import on_map

def marker(panel, prog):
    def fn(h, c):
        Q.PANEL, Q.PROG = panel, prog
        return Q.flat_marker(h, c, False)
    return fn

opts = [('Now', 'As released: blue panels, navy in-progress number', marker(ABLUE, NAVY)),
        ('New', 'Navy panels, blue in-progress number', marker(NAVY, ABLUE))]
H0 = 30
cw, ch = CROP[2] - CROP[0], CROP[3] - CROP[1]
tiles = []
for k, lab, fn in opts:
    m = on_map(H0, fn).crop(CROP)
    t = Image.new('RGB', (cw * 2 + 40 + 260, ch + 50), BG); d = ImageDraw.Draw(t)
    d.text((10, 8), k + '  ' + lab + '  (shield %d px tall)' % H0, font=F(17, 'SemiBold'), fill=WHITE)
    t.paste(m, (10, 44))
    z = m.crop((90, 150, 300, 410)).resize((420, 520), Image.LANCZOS)
    t.paste(z.crop((0, 0, 420, ch)), (cw + 20, 44))
    big = fn(150, (1, 2, 3)); big = big.resize((250, round(big.height * 250 / big.width)), Image.LANCZOS)
    bb = Image.new('RGB', big.size, BG); bb.paste(big, (0, 0), big)
    t.paste(bb, (cw * 2 + 40, 60))
    tiles.append(t)
key = Image.new('RGB', (tiles[0].width, 40), BG)
ImageDraw.Draw(key).text((10, 10), 'Left: actual size on the map  ·  middle: 2x  ·  right: close-up.  Gold = ready, blue = in progress, white = available.',
                         font=F(15), fill=DIM)
out = Image.new('RGB', (tiles[0].width, sum(t.height for t in tiles) + key.height), BG)
out.paste(key, (0, 0)); y = key.height
for t in tiles: out.paste(t, (0, y)); y += t.height
out.save(R + 'mock/out_quest_shield_navy.png'); print(out.size)
