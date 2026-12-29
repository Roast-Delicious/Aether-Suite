# Realistic zone shields for the continent map (user Dec 28 15:41-16:01: a photo-like shield, banner and crossed axes;
# "let's see some mockups"). Our own drawings: every part is a height map, lit from the top left, so metal shines and cloth
# folds. Same layout as zm_shield_* (148 x 168): the flag carries the level color, the shield's middle stays clear.
import math, os, sys, numpy as np, cv2, cairocffi as C
W, H, S = 148, 168, int(os.environ.get('ZR_S', 8))
N, M = W * S, H * S
YY, XX = np.mgrid[0:M, 0:N].astype(np.float32); XX /= S; YY /= S
rng = np.random.default_rng(7)
def noise(cell, seed=0, sx=1, sy=1, octs=4):
    r = np.random.default_rng(seed); out = np.zeros((M, N), np.float32); a = 1; t = 0
    for o in range(octs):
        c = cell / 2 ** o; g = r.random((max(2, int(H / (c * sy))) + 2, max(2, int(W / (c * sx))) + 2)).astype(np.float32)
        out += a * cv2.resize(g, (N, M), interpolation=cv2.INTER_CUBIC); t += a; a *= .5
    return out / t
def draw(fn):
    s = C.ImageSurface(C.FORMAT_A8, N, M); c = C.Context(s); c.scale(S, S); c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_cap(C.LINE_CAP_ROUND); fn(c); s.flush()
    return np.frombuffer(bytes(s.get_data()), np.uint8).reshape(M, s.get_stride())[:, :N].astype(np.float32) / 255
def dist(m): return cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5).astype(np.float32) / S
def blur(a, r): return cv2.GaussianBlur(a, (0, 0), r * S)
def dome(d, r): t = np.clip(d / r, 0, 1); return r * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1))
def col(*v): return np.float32(v)[None, None] / 255
def env(rx, ry):                                            # what metal mirrors: bright sky, dark horizon, warm ground
    u = -ry * .85 - rx * .5
    return .40 + .80 * np.clip((u - .02) / .75, 0, 1) ** 1.2 + .55 * np.exp(-((u - .42) / .10) ** 2) + .22 * np.exp(-((u + .55) / .22) ** 2)
def shade(h, alb, metal, gloss=40, spec=.5, soft=.12):
    h = blur(h, soft); gy, gx = np.gradient(h, 1 / S); l = 1 / np.sqrt(gx * gx + gy * gy + 1); nx, ny, nz = -gx * l, -gy * l, l
    L = np.float32((-.48, -.62, .62)); L /= np.linalg.norm(L); dif = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    hv = L + np.float32((0, 0, 1)); hv /= np.linalg.norm(hv); sp = np.clip(nx * hv[0] + ny * hv[1] + nz * hv[2], 0, 1) ** gloss
    e = env(2 * nz * nx, 2 * nz * ny); ao = np.clip(1 - (blur(h, 2.2) - h) * .22, .45, 1.15)[..., None]
    m = metal if np.isscalar(metal) else metal[..., None]
    lit = alb * ((1 - m) * (.30 + .85 * dif)[..., None] + m * (.25 * dif + e * .95)[..., None]) * ao
    return lit + (sp * spec)[..., None] * (m * alb + (1 - m) * .6)
class Pic:
    def __init__(s): s.rgb = np.zeros((M, N, 3), np.float32); s.a = np.zeros((M, N), np.float32)
    def put(s, rgb, m, shadow=.75, off=(1.2, 2.0), r=1.6):
        if shadow:                                          # what it throws on the parts under it
            sh = blur(cv2.warpAffine(m, np.float32([[1, 0, off[0] * S], [0, 1, off[1] * S]]), (N, M)), r) * shadow; s.rgb *= (1 - sh * (1 - m))[..., None]
        k = m[..., None]; s.rgb = s.rgb * (1 - k) + np.clip(rgb, 0, 1.25) * k; s.a = s.a * (1 - m) + m
def scratches(mask, n, seed, lo=3, hi=14):
    r = np.random.default_rng(seed)
    def fn(c):
        for _ in range(n):
            x, y, a, L = r.uniform(30, 118), r.uniform(15, 125), r.uniform(-1.2, .3), r.uniform(lo, hi); c.set_line_width(r.uniform(.12, .5)); c.move_to(x, y); c.line_to(x + math.cos(a) * L, y + math.sin(a) * L); c.stroke()
    return draw(fn) * mask
STEEL, IRON, BRASS, WOOD, LEATHER = col(196, 203, 212), col(120, 122, 128), col(226, 172, 74), col(122, 80, 46), col(92, 58, 36)
def steel(h, base, seed, rust=.5):
    n = noise(26, seed); f = noise(3, seed + 1); alb = base * (.72 + .5 * n)[..., None] * (.9 + .2 * f)[..., None]
    ru = np.clip((noise(16, seed + 2) - .56) * 7, 0, 1) * rust; return alb * (1 - ru[..., None]) + col(116, 66, 36) * (.6 + .6 * f)[..., None] * ru[..., None], 1 - ru * .8
# ---------- axes
def axe(p, flip, horde):
    ax, ay, bx, by = 35, 130, 113, 19; L = math.hypot(bx - ax, by - ay); th = math.atan2(bx - ax, ay - by)
    def at(c):
        if flip: c.translate(W, 0); c.scale(-1, 1)
        c.translate(bx, by); c.rotate(th)
    def shaft(c): at(c); c.set_line_width(5.4); c.move_to(0, -7); c.line_to(0, L - 3); c.stroke()
    m = draw(shaft); h = dome(dist(m), 2.7) * 1.1; g = noise(5, 11, .5, 3)
    alb = WOOD * (.55 + .9 * g)[..., None] * (.75 if horde else 1); p.put(shade(h + g * .5, alb, 0., 18, .22), m)
    def wrap(c):
        at(c); c.set_line_width(2.1)
        for i in range(7): y = L - 34 + i * 3.1; c.move_to(-3.1, y + 1.2); c.line_to(3.1, y - 1.2); c.stroke()
    m = draw(wrap); p.put(shade(dome(dist(m), 1.1) * 1.4, (LEATHER if not horde else col(110, 34, 26)) * 1.15, 0., 14, .2), m, .5, (.4, .6), .5)
    def cap(c): at(c); c.set_line_width(7.6); c.move_to(0, L - 5); c.line_to(0, L - 1); c.stroke()
    m = draw(cap); a, me = steel(0, BRASS if not horde else IRON, 31, .2); p.put(shade(dome(dist(m), 3.6), a, me, 40, .6), m, .5)
    def blade(c):
        at(c)
        if horde:                                           # jagged, a hook on its beard
            c.move_to(1.5, -7); c.curve_to(8, -8, 13, -14, 17, -21); c.curve_to(24, -13, 27.5, -3, 26, 9); c.line_to(22.5, 6.5); c.line_to(22, 13.5); c.line_to(17.5, 10); c.line_to(14, 17); c.curve_to(13, 10, 8, 6.5, 1.5, 7)
        else: c.move_to(1.5, -6.5); c.curve_to(9, -7, 13.5, -13, 16.5, -20.5); c.curve_to(27.5, -9, 28, 8, 17.5, 21); c.curve_to(14.5, 12, 9.5, 6.5, 1.5, 6.5)
        c.close_path(); c.fill(); c.move_to(-1.5, -5.5); c.curve_to(-6, -6, -9, -8.5, -13.5, -8.5 if not horde else -12); c.curve_to(-11, -2, -7, 3.5, -1.5, 4.5); c.close_path(); c.fill()
    m = draw(blade); d = dist(m); h = np.minimum(d, 3.4) * .62 + np.clip(d - 3.4, 0, .5) * -1.2; a, me = steel(0, STEEL if not horde else IRON * 1.12, 41 + flip, .45 if not horde else .75)
    edge = np.clip(1 - d / 1.3, 0, 1)[..., None]; a = a * (1 - edge * .6) + col(236, 240, 246) * edge * .6; sc = scratches(m, 40, 5 + flip); p.put(shade(h - sc * .35, a * (1 + sc * .3)[..., None], me, 60, .8), m)
    def sock(c): at(c); c.rectangle(-4.4, -8, 8.8, 15.5); c.fill()
    m = draw(sock); a, me = steel(0, IRON if horde else BRASS, 51, .25); p.put(shade(dome(dist(m), 3) * .9, a, me, 40, .6), m, .5, (.5, .8), .6)
    def riv(c):
        at(c)
        for y in (-5, 4.4): c.arc(0, y, 1.25, 0, 7); c.fill()
    m = draw(riv); p.put(shade(dome(dist(m), 1.25) * 1.3, STEEL, 1., 40, .8), m, .5, (.2, .4), .3)
# ---------- the flag
def flag(p, tint, horde, fly, wind=None, layer=None):      # layer: 'cloth' or 'trim', for the game's two sheets
                       # wind: 0..1 round the loop
    x0, x1, y0 = 50, 98, 78
    def shape(c):
        if fly:                                             # it blows out to the right
            c.move_to(56, 80); c.line_to(96, 76); c.curve_to(106, 92, 122, 84, 141, 97)
            if horde:
                for q in ((133, 103), (142, 109), (129, 114), (139, 121), (128, 126), (135, 137)): c.line_to(*q)
            else: c.curve_to(134, 112, 138, 124, 132, 139)
            c.curve_to(116, 128, 106, 141, 90, 136); c.curve_to(72, 130, 60, 112, 56, 80)
        elif horde:
            c.move_to(x0, y0); c.line_to(x1, y0); c.curve_to(97, 110, 101, 130, 98, 152); pts = [(93, 143), (89, 158), (84, 147), (78, 165), (73, 150), (67, 161), (62, 146), (57, 156), (51, 144)]
            for q in pts: c.line_to(*q)
            c.curve_to(48, 128, 52, 110, x0, y0)
        else: c.move_to(x0, y0); c.line_to(x1, y0); c.curve_to(97, 112, 101, 128, 99, 146); c.curve_to(90, 150, 82, 157, 74, 160); c.curve_to(66, 157, 58, 150, 49, 146); c.curve_to(47, 128, 51, 112, x0, y0)
        c.close_path(); c.fill()
    if not horde:                                           # tassels
        r = np.random.default_rng(3)
        def tas(c):
            c.set_line_width(.75); pts = [tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * e + t ** 3 * f - .6 for a, b, e, f in ((141, 134, 138, 132), (97, 112, 124, 139))) for t in np.linspace(.03, .97, 10)] if fly else [(50 + 48 * t, 146 + 14 * (1 - abs(2 * t - 1)) ** .9) for t in np.linspace(.03, .97, 13)]
            for x, y in pts:
                for _ in range(6): dx, dy = ((4.6, r.uniform(-.6, 2.4)) if fly else (r.uniform(-1.3, 1.3), 5.5)); c.move_to(x, y); c.line_to(x + dx, y + dy); c.stroke()
        m = draw(tas) * (layer != 'cloth'); p.put(shade(dome(dist(m), .5) + noise(1.2, 9), BRASS * .95, .35, 20, .4), m)
    m = draw(shape); q = (YY - 80) / 80
    if fly: u = XX * .8 + YY * .55; h = 3.0 * np.sin(u * .30 + .6 * np.sin(YY * .06)) * np.clip((XX - 66) / 40, .15, 1) + 1.4 * np.sin(u * .62 + 1.3) * np.clip((XX - 60) / 60, 0, 1)
    else: u = XX - 74; h = (2.5 * np.sin(u * .33 + .7 * np.sin(YY * .05)) + 1.1 * np.sin(u * .71 + 1 + YY * .03)) * np.clip(q + .35, .3, 1.15)
    if wind is not None: h = h + (1.9 * np.sin(YY * .17 + u * .06 - 4 * math.pi * wind) + .9 * np.sin(YY * .09 - u * .16 - 2 * math.pi * wind)) * np.clip(q + .1, 0, 1)
    weave = .5 + .25 * np.sin(XX * 2 * math.pi / .8) + .25 * np.sin(YY * 2 * math.pi / .8); n = noise(18, 21); d = dist(m)
    alb = np.float32(tint)[None, None] / 255 * (.62 + .55 * n)[..., None] * (.88 + .2 * weave)[..., None]
    trim = np.exp(-((d - 3.6) / .75) ** 4) if not horde else 0 * d; t2 = np.exp(-((d - 5.6) / .3) ** 4) if not horde else 0 * d; k = np.clip(trim + t2 * .8, 0, 1)[..., None] * (layer != 'cloth')
    if layer == 'trim': m = m * k[..., 0]; k = k * 0 + 1
    gold = BRASS if sum(tint) < 520 or tint[2] > 120 else col(120, 74, 16); alb = alb * (1 - k) + gold * (.8 + .4 * weave)[..., None] * k
    dirt = np.clip((noise(20, 23) - .5) * 3, 0, 1) * np.clip(q, 0, 1) * (.65 if horde else .35); alb = alb * (1 - dirt[..., None] * .7)
    if horde:                                               # three claw marks
        def claw(c):
            ox, oy = (28, -10) if fly else (0, 0)       # bold, wide apart, a point at each end (user Dec 28 19:58; thin ones read as an "a" on the map)
            for x, y0, y1 in ((67, 111, 139), (79, 109, 144), (91, 111, 139)): x += ox; y0 += oy; y1 += oy; ym = (y0 + y1) / 2; c.move_to(x + 2, y0); c.curve_to(x + 3.2, ym - 4, x + .8, ym + 6, x - 8, y1); c.curve_to(x - 5.2, ym + 4, x - 3.4, ym - 4, x + 2, y0); c.close_path(); c.fill()
        cl = draw(claw); alb = alb * (1 - cl[..., None] * .86)
    p.put(shade(h * .8 + weave * .06, alb, .04, 10, .10), m, .7)
# ---------- the shield
def shield(p, horde, paint):
    def face(k):
        def fn(c):
            c.translate(74, 62); c.scale(k, k); c.translate(-74, -62)
            if horde: c.move_to(74, 26); c.curve_to(88, 26, 100, 29, 106, 35); c.curve_to(110, 60, 104, 86, 74, 106); c.curve_to(44, 86, 38, 60, 42, 35); c.curve_to(48, 29, 60, 26, 74, 26)
            else: c.move_to(74, 23); c.curve_to(84, 30, 95, 33, 107, 33); c.curve_to(110, 62, 103, 88, 74, 107); c.curve_to(45, 88, 38, 62, 41, 33); c.curve_to(53, 33, 64, 30, 74, 23)
            c.close_path(); c.fill()
        return fn
    if horde:
        def spikes(c):
            for s in (-1, 1):
                for y, L in ((50, 12), (69, 11), (86, 10)):
                    x = 74 + s * (34 if y == 50 else 31.5 if y == 69 else 22.5); c.move_to(x - s * 2, y - 3.6); c.line_to(x + s * L * .72, y + 2.5); c.line_to(x - s * 2, y + 4.4); c.close_path(); c.fill()
        m = draw(spikes); a, me = steel(0, STEEL * .85, 61, .3); p.put(shade(dist(m) * 1.1, a, me, 50, .8), m)
    m = draw(face(1)); d = dist(m); rim = 5.0
    bulge = 9 * np.clip(1 - ((XX - 74) / 40) ** 2 - ((YY - 62) / 52) ** 2, 0, 1); ridge = np.where(d < rim, 1.9 * np.clip(np.sin(np.clip(d / rim, 0, 1) * math.pi), 0, 1) ** .6, 0)
    h = bulge * .62 + ridge; inner = np.clip((d - rim) * 3, 0, 1)
    ribs = 0 * d
    if not horde:                                           # a raised middle line and chevron, like today's
        ribs = np.exp(-((XX - 74) / 1.0) ** 4) * inner * (YY < 76); v = YY - 76 + np.abs(XX - 74) * -.0 - (np.abs(XX - 74)) * .42; ribs = np.maximum(ribs, np.exp(-(v / 1.1) ** 4) * inner)
    h = h + ribs * .9 * (0 if paint == 'plain' else 1)
    if paint:                                               # painted: navy enamel, or old boards under hide
        f = noise(4, 71); base = (col(26, 50, 122) if not horde else col(88, 40, 24)) * (.75 + .5 * noise(22, 72))[..., None]
        if horde: pl = np.abs(((XX - 74) / 10.4 + .5) % 1 - .5); g = noise(5, 73, .4, 4); base = base * (.6 + .8 * g)[..., None] * (1 - .7 * np.exp(-((.5 - pl) / .05) ** 2))[..., None]; h = h + g * .5 - np.exp(-((.5 - pl) / .05) ** 2) * .8
        st, sm = steel(0, STEEL * .85, 74, .4); chip = np.clip((noise(9, 75) + .35 * np.clip(1 - (d - rim) / 7, 0, 1) - .73) * 14, 0, 1) if not horde else 0 * d; c3 = chip[..., None]; fa = base * (1 - c3) + st * c3; fm = .30 * (not horde) * (1 - chip) + chip * sm; h = h - chip * .12
    else: fa, fm = steel(0, (STEEL * .92 if not horde else IRON * .95), 76, .35 if not horde else .8)
    ra, rm = steel(0, BRASS if (paint and not horde) else (IRON * 1.15 if horde else STEEL * .8), 77, .15 if not horde else .55)
    k = inner[..., None]; alb = ra * (1 - k) + fa * k; met = rm * (1 - inner) + fm * inner
    if not horde: rk = ribs[..., None]; alb = alb * (1 - rk) + BRASS * rk; met = met * (1 - ribs) + ribs
    sc = scratches(m, 30, 81 + horde) * inner * .55; dents = np.clip((noise(7, 83) - .6) * 4, 0, 1) * inner
    p.put(shade(h - sc * .4 - dents * .5, alb * (1 + sc * .15)[..., None], met, 46, .75), m, .85, (1.6, 2.8), 2.4)
    def rivets(c):
        for x, y in ((57, 32.4), (91, 32.4), (43.6, 45), (104.4, 45), (43.4, 62), (104.6, 62), (49, 78), (99, 78), (59, 92), (89, 92)): c.arc(x, y - (1.5 if horde and y < 35 else 0), 1.5 if not horde else 1.9, 0, 7); c.fill()
    m = draw(rivets); p.put(shade(dome(dist(m), 1.8) * 1.4, BRASS * 1.1 if not horde else STEEL, 1., 40, .9), m, .6, (.3, .5), .4)
    if horde: skull(p)
    else: gem(p)
def gem(p):
    def setg(k):
        def fn(c): c.translate(74, 24); c.scale(k, k); c.move_to(0, -13.5); c.line_to(7.6, 0); c.line_to(0, 13.5); c.line_to(-7.6, 0); c.close_path(); c.fill()
        return fn
    m = draw(setg(1)); a, me = steel(0, BRASS, 91, .05); p.put(shade(np.minimum(dist(m), 1.6) * 1.1, a, me, 40, .8), m)
    m = draw(setg(.68)); dx, dy = (XX - 74) / 5.2, (YY - 24) / 9.2; fac = np.where(dx < 0, np.where(dy < 0, 1.25, .62), np.where(dy < 0, .85, .42)); p.put(col(70, 150, 255) * (fac + .9 * np.exp(-((dx + .28) ** 2 + (dy + .3) ** 2) / .03))[..., None], m, .4, (.2, .4), .4)
def skull(p):
    BONE = col(226, 208, 172)
    for s in (-1, 1):
        def horn(c):
            r = 0; c.move_to(74 + s * 6, 24); c.curve_to(74 + s * 20, 27, 74 + s * 27, 16, 74 + s * 21, 3); c.curve_to(74 + s * 20, 13, 74 + s * 14, 17, 74 + s * 6, 15.5); c.close_path(); c.fill()
        m = draw(horn); g = noise(3, 95); p.put(shade(dome(dist(m), 3.6) * 1.1 + g * .4, BONE * (.5 + .5 * np.clip((XX - 74) * s / 14, 0, 1.1))[..., None] * (.8 + .4 * g)[..., None], 0., 24, .35), m)
    def head(c): c.save(); c.translate(74, 20); c.scale(1, .95); c.arc(0, 0, 9, 0, 7); c.fill(); c.restore(); c.move_to(67.5, 23); c.line_to(80.5, 23); c.line_to(79, 34.5); c.line_to(69, 34.5); c.close_path(); c.fill()
    m = draw(head); n = noise(5, 97); h = dome(dist(m), 7) * .95
    def holes(c):
        for s in (-1, 1): c.save(); c.translate(74 + s * 3.9, 21.5); c.rotate(s * .35); c.scale(1.25, 1); c.arc(0, 0, 2.3, 0, 7); c.fill(); c.restore()
        c.move_to(74, 25); c.line_to(75.8, 28.8); c.line_to(72.2, 28.8); c.close_path(); c.fill(); c.set_line_width(.6)
        for x in (71.4, 74, 76.6): c.move_to(x, 31); c.line_to(x, 34.5); c.stroke()
    e = draw(holes); p.put(shade(h - blur(e, .3) * 2.5, BONE * (.72 + .45 * n)[..., None] * (1 - .92 * e)[..., None], 0., 24, .35), m)
LEVEL = dict(green=(38, 168, 62), gold=(236, 166, 14), red=(196, 30, 30), gray=(140, 142, 150))
def make(kind, horde, level):
    p = Pic(); tint = LEVEL[level]; axe(p, False, horde); axe(p, True, horde); flag(p, tint, horde, kind == 3); shield(p, horde, kind == 2)
    rgb = np.clip(p.rgb, 0, None); rgb = np.where(rgb > .8, .8 + .2 * np.tanh((rgb - .8) / .2), rgb) ** .92
    out = np.dstack([np.clip(rgb, 0, 1), np.clip(p.a, 0, 1)]); out[..., :3] *= out[..., 3:]; return out    # premultiplied
def fit(im, k):                                             # to k times the art's own size, plus a dark edge so it holds on the map
    w, h = max(1, round(W * k)), max(1, round(H * k)); return cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)

def main(shot, out):
    from PIL import Image, ImageDraw, ImageFont
    F = os.path.dirname(os.path.realpath(__file__)) + '/../AetherHub/Media/Fonts/FiraSans-'
    font = lambda w, z: ImageFont.truetype(F + w + '.ttf', z)
    today = {}
    for hd in (0, 1):
        for lv in LEVEL:
            t = np.asarray(Image.open(os.path.dirname(F) + '/../zm_shield_%s_%s.tga' % ('ah'[hd], lv)).convert('RGBA').crop((0, 0, W, H))).astype(np.float32) / 255; t = t.copy(); t[..., :3] *= t[..., 3:]; today[hd, lv] = t
    art = {(k, hd, lv): make(k, bool(hd), lv) for k in (1, 2, 3) for hd in (0, 1) for lv in LEVEL}
    def paste(bg, im, x, y, k, mark=None):
        i = cv2.resize(im, (round(W * k), round(H * k)), interpolation=cv2.INTER_AREA if im.shape[1] > W * k else cv2.INTER_CUBIC); h, w = i.shape[:2]
        if im.shape[0] > H:                                 # a soft dark edge, so it stands off the parchment
            a = np.pad(i[..., 3], 4); g = cv2.GaussianBlur(cv2.dilate(a, np.ones((3, 3))), (0, 0), max(.8, k * 1.4)) * .55; r = bg[y - 4:y + h + 4, x - 4:x + w + 4]; r *= (1 - g)[..., None]
        r = bg[y:y + h, x:x + w]; r[:] = r * (1 - i[..., 3:]) + i[..., :3]
        if mark:
            P = Image.fromarray((np.clip(bg, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(P); z = max(9, round(50 * k)); d.text((x + 74 * k, y + 62 * k), mark[0], mark[1], font('Bold', z), anchor='mm', stroke_width=max(1, round(3 * k)), stroke_fill=(12, 10, 8)); bg[:] = np.asarray(P).astype(np.float32) / 255
    GOLD, GREEN = (255, 176, 0), (40, 215, 85)
    names = {1: '1  Worn steel', 2: '2  Painted', 3: '3  Flag in the wind'}
    im = Image.new('RGB', (1500, 1130), (10, 18, 32)); d = ImageDraw.Draw(im); big = np.asarray(im).astype(np.float32) / 255; big = big.copy()
    for c, k in enumerate((1, 2, 3)):
        for hd in (0, 1):
            y, x = 60 + hd * 530, 20 + c * 495; big[y:y + 515, x:x + 470] = np.float32((.47, .40, .27)) * (1 - .25 * np.hypot(*np.meshgrid(np.linspace(-1, 1, 470), np.linspace(-1, 1, 515))))[..., None]
            paste(big, art[k, hd, ('green', 'red', 'gold')[c] if not hd else ('red', 'green', 'gray')[c]], x + 12, y + 8, 3.0, ('!', GOLD) if (c + hd) % 2 == 0 else ('?', GREEN))
    im = Image.fromarray((np.clip(big, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for c, k in enumerate((1, 2, 3)): d.text((255 + c * 495, 32), names[k], GOLD, font('SemiBold', 28), anchor='mm')
    im.save(out + '/zone_shields_closeup.png')
    par = np.asarray(Image.open(shot).convert('RGB').crop((330, 420, 480, 560)).resize((900, 840), Image.BICUBIC)).astype(np.float32) / 255
    par = np.vstack([par, par[::-1]])[:1040]; U = 25.1 / 73                                         # his screen: the shield is about 25 px tall
    bg = np.hstack([par, par[:, ::-1]])[:, :1240].copy(); rows = [('Today', None, 1), (names[1], 1, 1), (names[2], 2, 1), (names[3], 3, 1), (names[1] + ', 40% bigger', 1, 1.4), (names[2] + ', 40% bigger', 2, 1.4), (names[3] + ', 40% bigger', 3, 1.4)]
    marks = [('!', GOLD), ('?', GREEN), None, ('?', GOLD)]; y = 20; lab = []
    for name, k, z in rows:
        lab.append((name, y + int(H * U * z / 2)))
        for hd in (0, 1):
            for i, lv in enumerate(LEVEL): paste(bg, today[hd, lv] if k is None else art[k, hd, lv], 320 + hd * 460 + i * 105, y, U * z, marks[i])
        y += int(H * U * z) + 26
    P = Image.fromarray((np.clip(bg[:y], 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(P)
    for n, yy in lab: d.text((20, yy), n, (20, 14, 8), font('SemiBold', 21), anchor='lm')
    P.save(out + '/zone_shields_real_size.png')
if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
