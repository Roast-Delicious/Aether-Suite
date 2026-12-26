# The friendly badge in green and black, the way the neutral coin is gold and
# black (user, Dec 26 04:52: "green doesn't [read well] because of the white
# hands"). python3 friendly_badge.py <Dec 25 19:24 screenshot> <out dir> <his picture>
import os
H3 = os.path.dirname(os.path.realpath(__file__)); exec(open(H3 + '/disposition_mix.py').read().split("CW, RH, LX")[0])
GR, GRL, GRD, DK = (.22, .86, .32), (.72, 1, .74), (.05, .40, .12), (.03, .10, .05)
def rim(c, gold=False, s1=.17):
    m, l, k = (RIM, RIML, RIMD) if gold else (GR, GRL, GRD)
    solid(c, shield, m, 1.5); c.save(); shield(c); c.clip(); g = K.LinearGradient(0, 0, 0, 18); g.add_color_stop_rgb(0, *l); g.add_color_stop_rgb(.35, *m); g.add_color_stop_rgb(1, *k); c.set_source(g); c.paint(); c.restore(); shield(c, s1); ink(c, DK); c.fill()
def shake(c, col=GR, lite=GRL):
    for x, q in ((3.5, 1), (14.5, -1)): path(c, [(x, 5.5), (x + 1.7 * q, 5.3), (x + 1.7 * q, 9.9), (x, 9.3)]); ink(c, lite); c.fill()
    path(c, [(5.8, 6.0), (8.6, 5.1), (12.2, 6.0), (12.2, 9.2), (10.5, 11.7), (8.6, 12.3), (5.8, 9.5)]); ink(c, col); c.fill(); line(c, [(7.0, 8.4), (9.3, 7.0), (12.0, 9.5)], .9, DK); line(c, [(8.1, 11.2), (9.6, 9.7)], .7, DK)
def g1(c, m, k): rim(c); shake(c)
def g2(c, m, k): rim(c, True); shake(c)
def g3(c, m, k):                                         # an open hand: peace
    rim(c)
    for a, b in (((6.3, 8.6), (6.1, 5.6)), ((8.1, 8), (8.0, 4.5)), ((9.9, 8), (10.0, 4.5)), ((11.7, 8.6), (11.9, 5.6))): line(c, [a, b], 1.25, GR)
    line(c, [(6.4, 11.0), (4.6, 8.9)], 1.35, GR); path(c, [(5.7, 8.2), (12.3, 8.2), (12.2, 11.2), (10.7, 13.4), (7.6, 13.4), (6.0, 11.4)]); ink(c, GR); c.fill()
def g4(c, m, k):                                         # an olive branch
    rim(c); line(c, [(6.0, 13.0), (8.2, 9.6), (12.0, 4.6)], 1.0, GRL)
    for x, y, a in ((6.4, 9.6, -2.35), (9.6, 11.1, .0), (7.7, 7.2, -2.25), (11.5, 8.4, .05), (9.6, 4.9, -2.1), (12.6, 5.6, .15)): c.save(); c.translate(x, y); c.rotate(a + .55); c.scale(2.25, 1.05); c.arc(0, 0, 1, 0, 7); c.restore(); ink(c, GR); c.fill()
neutral, hostile = D_, sets[1][2]; opts = [('Last one', 'white hands', D_), ('G1', 'green and black', own(g1, 20)), ('G2', 'green and black, gold rim', own(g2, 20)), ('G3', 'an open hand', own(g3, 20)), ('G4', 'an olive branch', own(g4, 20))]
RH, LX = 122, 290; im = Image.new('RGB', (LX + 960, 60 + len(opts) * RH + 6), (22, 25, 31)); d = ImageDraw.Draw(im)
for x, t in ((LX, 'Actual size'), (LX + 350, 'Zoomed in'), (LX + 510, 'Next to the other two, actual size and zoomed')): d.text((x, 16), t, font=F(21, 'Medium'), fill=GOLD)
for r, (n, s, fn) in enumerate(opts):
    y = 56 + r * RH; d.text((22, y + 28), n, font=F(24, 'Medium'), fill=(255, 255, 255)); d.text((22, y + 60), s, font=F(18), fill=(200, 204, 212)); im.paste(cell2(fn('friendly', 20), 'Some friendly NPC', WHITE).crop((52, 12, 376, 124)), (LX, y)); z = fn('friendly', 96); im.paste(z, (LX + 350, y + 8), z)
    d.rectangle((LX + 510, y + 8, LX + 950, y + 104), fill=(13, 14, 15))
    for i, (g, m) in enumerate(((fn, 'friendly'), (neutral, 'neutral'), (hostile, 'hostile'))): z = g(m, 20); im.paste(z, (LX + 528 + i * 34, y + 46), z); z = g(m, 80); im.paste(z, (LX + 650 + i * 98, y + 16), z)
im.save(sys.argv[2] + '/friendly_badge.png')
