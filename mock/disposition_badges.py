# Gold-rimmed badges for how a mob feels about you (user, Dec 26 04:38, his
# second picture: handshake shield, scales coin, swords on a red shield). His
# picture shrunk, for comparison only; D is our own drawing, made for 20 px.
# python3 disposition_badges.py <Dec 25 19:24 screenshot> <out dir> <his picture>
import os, sys
H1 = os.path.dirname(os.path.realpath(__file__)); PIC = sys.argv[3]; _a = sys.argv[:]; sys.argv = _a[:2]
exec(open(H1 + '/disposition_icons.py').read().split("if __name__ and len")[0]); sys.argv = _a
import cv2
RIM, RIMD, RIML, STEEL, STEELD, HAND, HANDD, BLK = (1, .69, 0), (.50, .30, .02), (1, .92, .58), (.86, .89, .94), (.45, .49, .56), (.98, .90, .80), (.62, .48, .38), (.02, .02, .03)
def shield(c, s=0):
    p = lambda x, y: (9 + (x - 9) * (1 - s), 8.8 + (y - 8.8) * (1 - s))
    c.move_to(*p(9, .4)); c.curve_to(*p(11, 2.4), *p(13.6, 2.8), *p(16.4, 2.2)); c.curve_to(*p(15.6, 4.4), *p(15.9, 6.2), *p(17.4, 8)); c.curve_to(*p(16.6, 12.6), *p(13.4, 15.6), *p(9, 17.7)); c.curve_to(*p(4.6, 15.6), *p(1.4, 12.6), *p(.6, 8)); c.curve_to(*p(2.1, 6.2), *p(2.4, 4.4), *p(1.6, 2.2)); c.curve_to(*p(4.4, 2.8), *p(7, 2.4), *p(9, .4)); c.close_path()
def rimmed(c, sh, dark, main):
    solid(c, sh, RIM, 1.6); c.save(); sh(c); c.clip(); g = K.LinearGradient(0, 0, 0, 18); g.add_color_stop_rgb(0, *RIML); g.add_color_stop_rgb(.35, *RIM); g.add_color_stop_rgb(1, *RIMD); c.set_source(g); c.paint(); c.restore()
    sh(c, .20); ink(c, BLK); c.fill(); sh(c, .26); ink(c, main); c.fill(); c.save(); c.rectangle(9, 0, 9, 18); c.clip(); sh(c, .26); ink(c, dark); c.fill(); c.restore()
def coin(c, s=0): c.arc(9, 9, 8.4 * (1 - s), 0, 7); c.close_path()
def badges(c, m, k):
    if m == 'friendly':
        rimmed(c, shield, (.05, .36, .10), (.12, .60, .20))
        for x, s in ((3.7, 1), (14.3, -1)): solid(c, lambda c: path(c, [(x, 6.1), (x + 1.7 * s, 5.7), (x + 1.7 * s, 10.3), (x, 9.9)]), (1, 1, 1), 1.0)
        solid(c, lambda c: path(c, [(5.4, 6.4), (8.6, 5.6), (12.6, 6.4), (12.6, 9.4), (10.8, 11.6), (8.6, 12.2), (5.4, 9.6)]), HAND, 1.0); line(c, [(7.2, 8.4), (9.4, 7.2), (12, 9.6)], .7, HANDD); line(c, [(8.0, 11.4), (9.6, 9.8)], .6, HANDD)
    elif m == 'neutral':
        rimmed(c, coin, (.16, .09, .02), (.20, .12, .03)); G = (1, .80, .22)
        for a, b, w in (((9, 4.0), (9, 13.2), 1.4), ((4.7, 5.8), (13.3, 5.8), 1.3), ((6.7, 13.5), (11.3, 13.5), 1.4)): line(c, [a, b], w, G)
        for x in (5.0, 13.0): path(c, [(x - 2.1, 9.7), (x + 2.1, 9.7), (x + 1.1, 11.3), (x - 1.1, 11.3)]); ink(c, G); c.fill(); line(c, [(x - 1.7, 9.7), (x, 6.2), (x + 1.7, 9.7)], .55, G)
    else:
        c.save(); c.translate(9, 9); c.scale(.92, .92); c.translate(-9, -9); rimmed(c, shield, (.50, .05, .04), (.86, .12, .09)); c.restore()
        for s in (-1, 1):
            X = lambda x: 9 + s * (x - 9)
            solid(c, lambda c: path(c, [(X(17.3), 1.0), (X(16.9), 3.6), (X(7.4), 12.9), (X(5.5), 11.0), (X(14.8), 1.5)]), STEEL, 1.3); path(c, [(X(17.3), 1.0), (X(16.9), 3.6), (X(7.4), 12.9), (X(6.4), 11.9)]); ink(c, STEELD); c.fill()
            for w, q in ((2.9, BLK), (1.6, RIM)): line(c, [(X(4.0), 10.2), (X(8.0), 14.2)], w, q); line(c, [(X(5.2), 13.0), (X(2.4), 15.8)], w, q)
P = Image.open(PIC).convert('RGB'); k = P.width / 1536; A = np.array(P); BOX = dict(friendly=(434, 441, 577, 584), neutral=(697, 443, 838, 584), hostile=(959, 441, 1102, 584))
def his(m, n):
    x0, y0, x1, y1 = [int(v * k) for v in BOX[m]]; a = np.array(Image.open(PIC).convert('RGBA'))[y0:y1, x0:x1].astype(np.float32); a[..., :3] *= a[..., 3:] / 255; t = cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA)
    c = t[..., :3] / np.maximum(t[..., 3:], 1) * 255; return Image.fromarray(np.dstack([c, t[..., 3]]).clip(0, 255).astype(np.uint8), 'RGBA')
def flat(c, sh, dark, main, lite):                       # no gold rim: the color itself, a light edge
    solid(c, sh, lite, 1.7); sh(c, .10); ink(c, main); c.fill(); c.save(); c.rectangle(9, 0, 9, 18); c.clip(); sh(c, .10); ink(c, dark); c.fill(); c.restore()
def bold(c, m, k):
    if m == 'friendly':
        flat(c, shield, (.08, .52, .18), (.15, .70, .27), (.62, 1, .66)); E = (.02, .18, .06)
        for x, q in ((3.3, 1), (14.7, -1)): solid(c, lambda c: path(c, [(x, 5.6), (x + 1.9 * q, 5.3), (x + 1.9 * q, 9.9), (x, 9.4)]), (.72, 1, .76), 1.2)
        solid(c, lambda c: path(c, [(5.6, 6.0), (8.6, 5.2), (12.4, 6.0), (12.4, 9.2), (10.6, 11.6), (8.6, 12.2), (5.6, 9.4)]), (1, 1, 1), 1.2); line(c, [(7.0, 8.3), (9.3, 7.0), (12, 9.4)], .9, E)
    elif m == 'neutral':
        flat(c, coin, (.86, .55, 0), (1, .69, 0), RIML); G = (.16, .09, 0)
        for a, b, w in (((9, 3.8), (9, 13.4), 1.6), ((4.6, 5.7), (13.4, 5.7), 1.5), ((6.6, 13.7), (11.4, 13.7), 1.6)): line(c, [a, b], w, G)
        for x in (4.9, 13.1): path(c, [(x - 2.2, 9.5), (x + 2.2, 9.5), (x + 1.1, 11.4), (x - 1.1, 11.4)]); ink(c, G); c.fill(); line(c, [(x - 1.7, 9.5), (x, 6.0), (x + 1.7, 9.5)], .7, G)
    else:
        flat(c, shield, (.70, .06, .05), (.95, .16, .12), (1, .62, .55))
        for w, q in ((3.0, (.16, .01, .01)), (1.6, (1, 1, 1))):
            for s in (-1, 1): X = lambda x: 9 + s * (x - 9); line(c, [(X(13.4), 4.6), (X(5.6), 12.4)], w, q); line(c, [(X(5.2), 9.6), (X(8.0), 12.6)], w * .8, q)
def cell2(small, name, col): o = frame(name, col).convert('RGBA'); w = ImageDraw.Draw(o).textlength(name, font=F(17, 'Bold')); o.alpha_composite(small, (int(231 - w - 5 - small.width), 34 - small.height // 2)); return o.convert('RGB')
own = lambda fn, z: (lambda m, n: icon(fn, m, n) if n > 40 else icon(fn, m, z * 8).resize((n, n), Image.LANCZOS))
sets = [('Your picture', 'just shrunk to size', his), ('D  Badges', 'our own, drawn for this size', own(badges, 20)), ('E  Bold badges', 'your shapes, color first', own(bold, 20)), ('A  Heraldic', 'no badge behind it', own(heraldic, 20))]; cols = [('friendly', 'Friendly', 'Some friendly NPC', WHITE), ('neutral', 'Neutral', 'Some quest mob', QC), ('hostile', 'Hostile', "Urs'anah", PURP)]
CW, RH, LX = 450, 132, 290; im = Image.new('RGB', (LX + 3 * CW + 6, 96 + 4 * RH + 6), (22, 25, 31)); d = ImageDraw.Draw(im); d.text((22, 14), 'Actual size on your target frame, zoomed in beside it', font=F(24, 'Medium'), fill=GOLD)
for i, (m, t, _, _) in enumerate(cols): d.text((LX + i * CW, 56), t, font=F(24, 'Medium'), fill=tuple(int(v * 255) for v in COL[m][1]))
for r, (n, s, fn) in enumerate(sets):
    y = 92 + r * RH; d.text((22, y + 32), n, font=F(24, 'Medium'), fill=(255, 255, 255)); d.text((22, y + 64), s, font=F(18), fill=(200, 204, 212))
    for i, (m, _, name, col) in enumerate(cols): x = LX + i * CW; im.paste(cell2(fn(m, 20), name, col).crop((52, 10, 376, 128)), (x, y)); z = fn(m, 96); im.paste(z, (x + 334, y + 10), z)
im.save(sys.argv[2] + '/disposition_badges.png')
