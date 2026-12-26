# G3's hand tilted, so it waves instead of saying stop (user, Dec 26 04:54).
# python3 friendly_wave.py <Dec 25 19:24 screenshot> <out dir> <his picture>
import os
H4 = os.path.dirname(os.path.realpath(__file__)); exec(open(H4 + '/friendly_badge.py').read().split("neutral, hostile = D_")[0])
def wave(deg, lines=False, k_=1.0):
    def fn(c, m, k):
        rim(c); c.save(); c.translate(9 - (.5 if lines else 0), 9.1 + (.3 if lines else 0)); c.rotate(math.radians(deg)); c.scale(k_, k_); c.translate(-9, -9.1)
        for a, b in (((6.3, 8.6), (5.6, 5.5)), ((8.1, 8), (7.8, 4.3)), ((9.9, 8), (10.2, 4.3)), ((11.7, 8.6), (12.4, 5.6))): line(c, [a, b], 1.25, GR)     # fingers a little apart
        line(c, [(6.4, 11.2), (4.3, 9.2)], 1.35, GR); path(c, [(5.7, 8.2), (12.3, 8.2), (12.2, 11.2), (10.7, 13.6), (7.6, 13.6), (6.0, 11.4)]); ink(c, GR); c.fill(); c.restore()
        if lines:
            c.set_line_cap(K.LINE_CAP_ROUND)
            for (x0, y0, r, a, b) in ((8.4, 12.6, 7.3, 208, 236), (8.4, 12.6, 7.7, -34, -6)): c.new_path(); c.arc(x0, y0, r, math.radians(a), math.radians(b)); ink(c, GRL); c.set_line_width(1.0); c.stroke()
    return fn
neutral, hostile = D_, sets[1][2]; opts = [('G3', 'straight up', own(g3, 20)), ('W1', 'tilted a little', own(wave(20), 20)), ('W2', 'tilted more', own(wave(35), 20)), ('W3', 'with motion lines', own(wave(24, True, .82), 20))]
'''rest: the same sheet'''
exec("RH, LX = 122, 290" + open(H4 + '/friendly_badge.py').read().split("RH, LX = 122, 290")[1].replace('/friendly_badge.png', '/friendly_wave.png'))
