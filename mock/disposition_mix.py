# D for friendly and neutral, his picture for hostile with a brighter red
# (user, Dec 26 04:47). F: our own drawing of that hostile badge.
# python3 disposition_mix.py <Dec 25 19:24 screenshot> <out dir> <his picture>
import os
H2 = os.path.dirname(os.path.realpath(__file__)); exec(open(H2 + '/disposition_badges.py').read().split("sets = [('Your picture'")[0])
def redder(i, amt):
    a = np.array(i).astype(np.float32); r, g, b = a[..., 0], a[..., 1], a[..., 2]; w = np.clip((r - 1.7 * np.maximum(g, b)) / 30, 0, 1); a[..., 0] = r * (1 + amt * w); a[..., 1] = g + (34 - g) * .3 * w; a[..., 2] = b + (30 - b) * .3 * w; return Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
def pic(amt): return lambda m, n: redder(his('hostile', n * 4), amt).resize((n, n), Image.LANCZOS)
def swords(c, m, k):                                     # a thin rim, so the red has room; slim blades
    BR = (.80, .46, .10)
    solid(c, shield, BR, 1.4); c.save(); shield(c); c.clip(); g = K.LinearGradient(0, 0, 0, 18); g.add_color_stop_rgb(0, 1, .74, .30); g.add_color_stop_rgb(.5, *BR); g.add_color_stop_rgb(1, .45, .22, .04); c.set_source(g); c.paint(); c.restore()
    shield(c, .13); ink(c, (.16, .01, .01)); c.fill(); shield(c, .18); ink(c, (.96, .13, .10)); c.fill(); c.save(); c.rectangle(9, 0, 9, 18); c.clip(); shield(c, .18); ink(c, (.74, .06, .05)); c.fill(); c.restore()
    for s in (-1, 1):
        X = lambda x: 9 + s * (x - 9)
        solid(c, lambda c: path(c, [(X(16.9), 1.3), (X(16.4), 3.5), (X(7.2), 12.6), (X(5.8), 11.2), (X(14.8), 1.9)]), (.93, .95, .99), 1.0); path(c, [(X(16.9), 1.3), (X(16.4), 3.5), (X(7.2), 12.6), (X(6.5), 11.9)]); ink(c, (.55, .59, .67)); c.fill()
        for w, q in ((2.3, BLK), (1.3, (1, .74, .22))): line(c, [(X(4.6), 10.6), (X(7.7), 13.7)], w, q); line(c, [(X(5.4), 12.9), (X(2.9), 15.4)], w, q)
D_ = own(badges, 20); cols = [('friendly', 'Friendly', 'Some friendly NPC', WHITE), ('neutral', 'Neutral', 'Some quest mob', QC), ('hostile', 'Hostile', "Urs'anah", PURP)]
def lift(i, k): a = np.array(i).astype(np.float32); a[..., :3] *= k; return Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
sets = [('Brighter red', 'the last one', pic(.45)), ('15% brighter', 'the whole badge (04:49)', lambda m, n: lift(pic(.45)(m, n), 1.15))]
CW, RH, LX = 450, 132, 270; im = Image.new('RGB', (LX + 3 * CW + 6, 96 + 2 * RH + 6), (22, 25, 31)); d = ImageDraw.Draw(im); d.text((22, 14), 'Actual size on your target frame, zoomed in beside it', font=F(24, 'Medium'), fill=GOLD)
for i, (m, t, _, _) in enumerate(cols): d.text((LX + i * CW, 56), t, font=F(24, 'Medium'), fill=tuple(int(v * 255) for v in COL[m][1]))
for r, (n, s, fn) in enumerate(sets):
    y = 92 + r * RH; d.text((22, y + 32), n, font=F(24, 'Medium'), fill=(255, 255, 255)); d.text((22, y + 64), s, font=F(18), fill=(200, 204, 212))
    for i, (m, _, name, col) in enumerate(cols): g = fn if m == 'hostile' else D_; x = LX + i * CW; im.paste(cell2(g(m, 20), name, col).crop((52, 10, 376, 128)), (x, y)); z = g(m, 96); im.paste(z, (x + 334, y + 10), z)
im.save(sys.argv[2] + '/disposition_mix_bright.png')
