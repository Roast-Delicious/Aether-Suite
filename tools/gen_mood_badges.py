# How your target feels about you, by its name (user, Dec 26 04:26-04:55;
# mocks mock/friendly_wave.py W2, disposition_badges.py D, disposition_mix.py
# F). All our own drawings. mood_friendly / _neutral / _hostile.tga, 32 x 32,
# shown at about 20 px.   python3 tools/gen_mood_badges.py [out dir]
import sys, os, math, numpy as np, cairocffi as K
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.realpath(__file__)), '../AetherHub/Media')
BLK, GOLD = (.02, .02, .03), (1, .69, 0)
def ink(c, k): c.set_source_rgb(*k)
def poly(c, *p): c.new_path(); c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.close_path()
def line(c, p, q, w, k): c.new_path(); c.set_line_cap(K.LINE_CAP_ROUND); c.move_to(*p); c.line_to(*q); ink(c, k); c.set_line_width(w); c.stroke()
def edge(c, w, k): c.set_line_join(K.LINE_JOIN_ROUND); ink(c, BLK); c.set_line_width(w); c.stroke_preserve(); ink(c, k); c.fill()
def shield(c, s=0):                                      # in an 18 x 18 box; s: how far in
    p = lambda x, y: (9 + (x - 9) * (1 - s), 8.8 + (y - 8.8) * (1 - s)); c.new_path(); c.move_to(*p(9, .4))
    for a in (((11, 2.4), (13.6, 2.8), (16.4, 2.2)), ((15.6, 4.4), (15.9, 6.2), (17.4, 8)), ((16.6, 12.6), (13.4, 15.6), (9, 17.7)), ((4.6, 15.6), (1.4, 12.6), (.6, 8)), ((2.1, 6.2), (2.4, 4.4), (1.6, 2.2)), ((4.4, 2.8), (7, 2.4), (9, .4))): c.curve_to(*[v for q in a for v in p(*q)])
    c.close_path()
def coin(c, s=0): c.new_path(); c.arc(9, 9, 8.4 * (1 - s), 0, 7); c.close_path()
def rim(c, shape, lite, main, dark, mid=.35):
    shape(c); edge(c, 1.5, main); c.save(); shape(c); c.clip(); g = K.LinearGradient(0, 0, 0, 18); g.add_color_stop_rgb(0, *lite); g.add_color_stop_rgb(mid, *main); g.add_color_stop_rgb(1, *dark); c.set_source(g); c.paint(); c.restore()
def friendly(c):                                         # an open hand, tilted: a wave (straight up says stop)
    G = (.22, .86, .32); rim(c, shield, (.72, 1, .74), G, (.05, .40, .12)); shield(c, .17); ink(c, (.03, .10, .05)); c.fill(); c.translate(9, 9.1); c.rotate(math.radians(35)); c.translate(-9, -9.1)
    for p, q, w in (((6.3, 8.6), (5.6, 5.5), 1.25), ((8.1, 8), (7.8, 4.3), 1.25), ((9.9, 8), (10.2, 4.3), 1.25), ((11.7, 8.6), (12.4, 5.6), 1.25), ((6.4, 11.2), (4.3, 9.2), 1.35)): line(c, p, q, w, G)
    poly(c, (5.7, 8.2), (12.3, 8.2), (12.2, 11.2), (10.7, 13.6), (7.6, 13.6), (6.0, 11.4)); ink(c, G); c.fill()
def neutral(c):                                          # scales on a dark coin
    G = (1, .80, .22); rim(c, coin, (1, .92, .58), GOLD, (.50, .30, .02)); coin(c, .20); ink(c, BLK); c.fill(); coin(c, .26); ink(c, (.18, .105, .025)); c.fill()
    for p, q, w in (((9, 4.0), (9, 13.2), 1.4), ((4.7, 5.8), (13.3, 5.8), 1.3), ((6.7, 13.5), (11.3, 13.5), 1.4)): line(c, p, q, w, G)
    for x in (5.0, 13.0): poly(c, (x - 2.1, 9.7), (x + 2.1, 9.7), (x + 1.1, 11.3), (x - 1.1, 11.3)); ink(c, G); c.fill(); line(c, (x - 1.7, 9.7), (x, 6.2), .55, G); line(c, (x, 6.2), (x + 1.7, 9.7), .55, G)
def hostile(c):                                          # crossed swords on a red shield, a bronze rim
    rim(c, shield, (1, .74, .30), (.80, .46, .10), (.45, .22, .04), .5); shield(c, .13); ink(c, (.16, .01, .01)); c.fill(); shield(c, .18); ink(c, (.98, .13, .10)); c.fill(); c.save(); c.rectangle(9, 0, 9, 18); c.clip(); shield(c, .18); ink(c, (.76, .06, .05)); c.fill(); c.restore()
    for s in (-1, 1):
        X = lambda x: 9 + s * (x - 9); poly(c, (X(16.9), 1.3), (X(16.4), 3.5), (X(7.2), 12.6), (X(5.8), 11.2), (X(14.8), 1.9)); edge(c, 1.0, (.93, .95, .99)); poly(c, (X(16.9), 1.3), (X(16.4), 3.5), (X(7.2), 12.6), (X(6.5), 11.9)); ink(c, (.55, .59, .67)); c.fill()
        for w, k in ((2.3, BLK), (1.3, (1, .74, .22))): line(c, (X(4.6), 10.6), (X(7.7), 13.7), w, k); line(c, (X(5.4), 12.9), (X(2.9), 15.4), w, k)
def art(fn, n=32, q=8):
    s = K.ImageSurface(K.FORMAT_ARGB32, n * q, n * q); c = K.Context(s); c.scale(n * q / 20, n * q / 20); c.translate(1, 1); fn(c); s.flush()
    a = np.frombuffer(bytes(s.get_data()), np.uint8).reshape(n, q, n, q, 4).astype(float).mean((1, 3)); al = a[..., 3:]; return np.dstack([np.clip(a[..., :3] / np.maximum(al, 1) * 255, 0, 255), al]).round().astype(np.uint8)     # BGRA
if __name__ == '__main__':
    for f in (friendly, neutral, hostile):
        a = art(f); h, w = a.shape[:2]; open(os.path.join(OUT, 'mood_%s.tga' % f.__name__), 'wb').write(bytes([0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, w & 255, w >> 8, h & 255, h >> 8, 32, 8]) + a[::-1].tobytes())
