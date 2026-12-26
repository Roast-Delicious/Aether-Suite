# A shape for how a mob feels about you, in place of the gem (user, Dec 26
# 04:38, his sheet "NPC disposition icons": heraldic, minimalist, eyes). Our
# own simple drawings, made for 18 px.
# python3 disposition_icons.py <Dec 25 19:24 screenshot> <out dir>
import sys, os, math, numpy as np, cairocffi as K
H0 = os.path.dirname(os.path.realpath(__file__)); __file__ = H0 + '/target_name_colors.py'
exec(open(__file__).read().split("rows = [(")[0])
GOLD, WHITE, PURP = (255, 176, 0), (232, 232, 236), (186, 104, 255); QC = C['quest']
COL = dict(friendly=((.10, .42, .16), (.27, .82, .35), (.72, 1, .74)), neutral=((.48, .30, .02), (1, .69, 0), (1, .92, .58)), hostile=((.45, .05, .05), (1, .24, .20), (1, .70, .62)))   # dark, main, light
B = 18                                                   # the icon's box, in screen pixels
def ink(c, k, a=1): c.set_source_rgba(*k, a)
def path(c, pts, close=True): c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; close and c.close_path()
def solid(c, draw, m, w=2.2):                            # a dark edge, then the shape
    c.set_line_join(K.LINE_JOIN_ROUND); c.set_line_cap(K.LINE_CAP_ROUND); draw(c); ink(c, (.02, .02, .03)); c.set_line_width(w); c.stroke_preserve(); ink(c, m); c.fill()
def line(c, pts, w, k): path(c, pts, False); ink(c, k); c.set_line_width(w); c.stroke()
def heraldic(c, m, k):
    if m == 'friendly':
        def sh(c, s=0): c.move_to(9, 1.6 + s); c.curve_to(11.5, 3.2 + s * .8, 14, 3.4 + s * .8, 15.8 - s, 3.4 + s * .8); c.curve_to(16 - s, 9, 14.6 - s, 13.6 - s, 9, 16.6 - s); c.curve_to(3.4 + s, 13.6 - s, 2 + s, 9, 2.2 + s, 3.4 + s * .8); c.curve_to(4, 3.4 + s * .8, 6.5, 3.2 + s * .8, 9, 1.6 + s); c.close_path()
        solid(c, sh, k[1]); sh(c, 1.7); ink(c, k[0]); c.fill(); path(c, [(7.9, 5.6), (10.1, 5.6), (10.1, 8), (12.4, 8), (12.4, 10.2), (10.1, 10.2), (10.1, 13), (7.9, 13), (7.9, 10.2), (5.6, 10.2), (5.6, 8), (7.9, 8)]); ink(c, k[2]); c.fill()
    elif m == 'neutral':                                 # scales: a post, a beam, two pans
        for w, col in ((3.6, (.02, .02, .03)), (1.7, k[1])):
            c.set_line_cap(K.LINE_CAP_ROUND); line(c, [(9, 2.6), (9, 15)], w, col); line(c, [(3.6, 4.6), (14.4, 4.6)], w, col); line(c, [(6, 15.6), (12, 15.6)], w, col)
        for x in (3.8, 14.2):
            solid(c, lambda c: path(c, [(x - 3, 9.6), (x + 3, 9.6), (x + 1.7, 12), (x - 1.7, 12)]), k[1], 1.8); line(c, [(x - 2.4, 9.2), (x, 5.2), (x + 2.4, 9.2)], .8, k[2])
    else:                                                # two crossed swords
        for s in (1, -1):
            X = lambda x: 9 + s * (x - 9)
            solid(c, lambda c: path(c, [(X(15.8), 1.8), (X(16.2), 4.2), (X(6.9), 13.2), (X(5.0), 11.3), (X(13.6), 2.2)]), k[1], 2.0); line(c, [(X(14.6), 3.3), (X(7.2), 11)], .8, k[2])
            for w, col in ((3.4, (.02, .02, .03)), (1.8, k[1])): line(c, [(X(3.6), 9.8), (X(8.2), 14.4)], w, col); line(c, [(X(5.4), 12.6), (X(2.9), 15.2)], w, col)
def minimal(c, m, k):
    if m == 'friendly':
        for y, col in ((8.4, k[1]), (3.0, k[2])): solid(c, lambda c: path(c, [(1.6, y), (9, y + 4.9), (16.4, y), (16.4, y + 2.9), (9, y + 8.0), (1.6, y + 2.9)]), col, 1.8)
    elif m == 'neutral':
        solid(c, lambda c: path(c, [(9, 1.8), (16.2, 9), (9, 16.2), (1.8, 9)]), k[1]); path(c, [(9, 5.2), (12.8, 9), (9, 12.8), (5.2, 9)]); ink(c, (.06, .05, .03)); c.fill(); c.rectangle(.8, 7.9, 16.4, 2.2); ink(c, k[2]); c.fill()
    else:
        solid(c, lambda c: path(c, [(1.4, 2.6), (16.6, 2.6), (9, 16.8)]), k[1]); path(c, [(5.5, 5.0), (12.5, 5.0), (9, 11.6)]); ink(c, (.10, .02, .02)); c.fill(); path(c, [(7.5, 5.0), (10.5, 5.0), (9, 8.6)]); ink(c, k[2]); c.fill()
def eye(c, m, k):
    if m == 'friendly':                                  # wide open, round pupil
        def sh(c): c.move_to(.9, 9); c.curve_to(4.6, 2.2, 13.4, 2.2, 17.1, 9); c.curve_to(13.4, 15.8, 4.6, 15.8, .9, 9); c.close_path()
        solid(c, sh, k[2]); c.arc(9, 9, 4.0, 0, 7); ink(c, k[1]); c.fill(); c.arc(9, 9, 2.1, 0, 7); ink(c, (.02, .05, .03)); c.fill(); c.arc(7.8, 7.6, .9, 0, 7); ink(c, (1, 1, 1)); c.fill()
    elif m == 'neutral':                                 # half shut, not bothered
        def sh(c): c.move_to(.9, 8.2); c.curve_to(5, 6.6, 13, 6.6, 17.1, 8.2); c.curve_to(13.4, 14.2, 4.6, 14.2, .9, 8.2); c.close_path()
        solid(c, sh, k[1]); c.save(); sh(c); c.clip(); c.arc(9, 9.2, 2.7, 0, 7); ink(c, (.10, .06, 0)); c.fill(); c.arc(8.1, 8.9, .7, 0, 7); ink(c, k[2]); c.fill(); c.restore(); line(c, [(1.2, 7.5), (5, 5.9), (13, 5.9), (16.8, 7.5)], 1.5, k[2])
    else:                                                # a slit under an angry brow
        def sh(c): c.move_to(1.2, 6.2); c.curve_to(6, 6.6, 12, 8.4, 16.8, 12.2); c.curve_to(12.4, 16.6, 4.4, 15.6, 1.2, 6.2); c.close_path()
        solid(c, sh, k[1]); c.save(); sh(c); c.clip(); c.save(); c.translate(8.4, 10.8); c.scale(1.15, 4.4); c.arc(0, 0, 1, 0, 7); c.restore(); ink(c, (.12, .01, .01)); c.fill(); c.restore(); solid(c, lambda c: path(c, [(.6, 1.8), (17.2, 8.8), (16.6, 11.0), (1.0, 5.4)]), k[2], 1.6)
def gem(c, m, k): solid(c, lambda c: path(c, [(9, 2.6), (15.4, 9), (9, 15.4), (2.6, 9)]), k[1]); path(c, [(9, 2.6), (9, 9), (2.6, 9)]); ink(c, k[2]); c.fill()
def icon(fn, m, n):
    s = K.ImageSurface(K.FORMAT_ARGB32, n, n); c = K.Context(s); c.scale(n / B, n / B); fn(c, m, COL[m]); a = np.frombuffer(bytes(s.get_data()), np.uint8).reshape(n, n, 4).astype(float); al = a[..., 3:]; return Image.fromarray(np.dstack([a[..., 2::-1] / np.maximum(al, 1) * 255, al]).clip(0, 255).astype(np.uint8), 'RGBA')
def cell(fn, m, name, col):
    o = frame(name, col).convert('RGBA'); w = ImageDraw.Draw(o).textlength(name, font=F(17, 'Bold')); i = icon(fn, m, B * 8).resize((B, B), Image.LANCZOS); o.alpha_composite(i, (int(231 - w - 5 - B), 25)); return o.convert('RGB')
if __name__ and len(sys.argv) > 2:
    sets = [('Gem', 'color only', gem), ('A  Heraldic', 'shield, scales, crossed swords', heraldic), ('B  Minimal', 'chevrons, diamond, spike', minimal), ('C  Eyes', 'open, half shut, angry', eye)]; cols = [('friendly', 'Friendly', 'Some friendly NPC', WHITE), ('neutral', 'Neutral', 'Some quest mob', QC), ('hostile', 'Hostile', "Urs'anah", PURP)]
    CW, RH, LX = 440, 132, 300; im = Image.new('RGB', (LX + 3 * CW + 6, 96 + 4 * RH + 6), (22, 25, 31)); d = ImageDraw.Draw(im); d.text((22, 14), 'Actual size on your target frame, zoomed in beside it', font=F(24, 'Medium'), fill=GOLD)
    for i, (m, t, _, _) in enumerate(cols): d.text((LX + i * CW, 56), t, font=F(24, 'Medium'), fill=tuple(int(v * 255) for v in COL[m][1]))
    for r, (n, s, fn) in enumerate(sets):
        y = 92 + r * RH; d.text((22, y + 32), n, font=F(24, 'Medium'), fill=(255, 255, 255)); d.text((22, y + 64), s, font=F(18), fill=(200, 204, 212))
        for i, (m, _, name, col) in enumerate(cols): x = LX + i * CW; im.paste(cell(fn, m, name, col).crop((56, 10, 376, 128)), (x, y)); z = icon(fn, m, 88); im.paste(z, (x + 330, y + 14), z)
    im.save(sys.argv[2] + '/disposition_icons.png')
