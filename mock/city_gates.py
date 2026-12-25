# Capital-city gates (user, Dec 25 04:41: "capital-city-specific critters ...
# greenish for undercity, brownish for thunder bluff ... a slightly more
# embellished gate might help too"). Our own critters, one a city, friendly and
# round-eyed; the zone gate's amber slits stay the warning. Gates: G1 the zone
# gate with the city's light, G2 gold trim and a gem, G3 two towers with
# pennants.   python3 city_gates.py <map.png> <out dir> [gif]
import sys, os, math, cv2, numpy as np, cairocffi as C
HERE = os.path.dirname(os.path.realpath(__file__)); MAP, DEST = sys.argv[1:3]; ARGS = sys.argv[3:]
sys.argv = [os.path.join(HERE, '../tools/gen_gate_art.py')]; __file__ = sys.argv[0]; ROOT = HERE
exec(open(sys.argv[0]).read().split("if __name__ ==")[0])
P = R / 32                                              # px per art unit
W, OX, OY = 44, 6, 11; N = int(W * P)                   # the city gate's cell: 44 units, the arch at 6, 11
def surf(n=N):
    b = np.zeros((n, n, 4), np.uint8); s = C.ImageSurface(C.FORMAT_ARGB32, n, n, memoryview(b.reshape(-1))); c = C.Context(s); c.scale(P, P); return b, c
def rgb(c, k, a=1): c.set_source_rgba(k[0], k[1], k[2], a)
def ell(c, x, y, rx, ry, k, a=1, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(max(rx, .01), max(ry, .01)); c.arc(0, 0, 1, 0, 7); c.restore(); rgb(c, k, a); c.fill()
def poly(c, pts, k, a=1, round_=.5):
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path(); rgb(c, k, a); c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_width(round_); c.fill_preserve(); c.stroke()
mix = lambda a, b, f: tuple(x + (y - x) * f for x, y in zip(a, b))
# city: its light, the critter's fur (dark, light), its eyes, its pennant
CITY = dict(
    undercity=dict(name='Undercity', who='a bat', light=(.30, .95, .35), fur=((.30, .42, .27), (.55, .68, .45)), eye=(.62, 1, .35), flag=(.32, .62, .20)),
    thunder=dict(name='Thunder Bluff', who='a calf', light=(.86, .55, .25), fur=((.36, .20, .10), (.62, .38, .20)), eye=(1, .88, .62), flag=(.55, .32, .15)),
    orgrimmar=dict(name='Orgrimmar', who='a wolf pup', light=(1, .25, .14), fur=((.23, .20, .21), (.47, .43, .42)), eye=(1, .72, .52), flag=(.72, .10, .08)),
    stormwind=dict(name='Stormwind', who='a lion cub', light=(.32, .58, 1), fur=((.55, .33, .11), (.93, .70, .34)), eye=(.75, .90, 1), flag=(.13, .30, .72)),
    ironforge=dict(name='Ironforge', who='a badger', light=(1, .55, .12), fur=((.10, .10, .12), (.88, .88, .86)), eye=(1, .82, .45), flag=(.85, .45, .08)),
    darnassus=dict(name='Darnassus', who='an owl', light=(.70, .40, 1), fur=((.30, .25, .42), (.72, .68, .84)), eye=(1, .92, .60), flag=(.45, .22, .70)))
def cfog(t, L):                                         # the zone gate's fog in the city's light
    pu = .88 + .12 * math.sin(t * W1 * 2); lamp = np.exp(-((X / .55) ** 2 + ((Y + .12) / .62) ** 2)) * pu; L255 = np.array(L) * 255
    im = ramp(np.clip(lamp * .62, 0, 1), (0, tuple(L255 * .05 + 3)), (.3, tuple(L255 * .42)), (.62, tuple(L255 * .95)))
    for i, (sp, amt) in enumerate(((.035, .7), (-.055, .9))):
        n = drift(lambda u: tap(F[i], X * .16 + u * sp + i * .4 + .04 * np.sin(Y * 5 + t * W1), Y * .30 + .5 + .03 * math.sin(t * W1 + i)), t); d = np.clip((n - .34) * 2.2, 0, 1) * np.clip((Y + .85 - i * .45) * .75, 0, 1) * amt
        k = np.array(mix(L, (1, 1, 1), .25 + .25 * i))[::-1] * 235; im = im * (1 - d[..., None]) + k.astype(np.float32) * d[..., None] * (.62 + .38 * np.clip(lamp + (Y + 1) * .4, 0, 1))[..., None]
    return im
def critter(c, key, t, blink):                          # in the arch's units; head about (16, 22)
    z = CITY[key]; dk, lt = z['fur']; bob = .28 * math.sin(t * W1 * 2); x, y = 16 + .35 * math.sin(t * W1), 22.2 + bob; ink = mix(dk, (0, 0, 0), .55)
    tw = .12 * max(0, math.sin(t * W1 * 3)) ** 8         # an ear flicks now and then
    ed, ey, er = 2.75, 0, 1.75                          # eyes: half apart, height, radius
    if key == 'undercity':
        for s in (-1, 1): poly(c, [(x + s * 1.2, y - 3), (x + s * (5.6 + tw * 4), y - 7.6), (x + s * 5.4, y - 1)], ink, 1, 1.2); poly(c, [(x + s * 2.2, y - 3), (x + s * (5.2 + tw * 4), y - 6.6), (x + s * 4.9, y - 1.4)], dk); poly(c, [(x + s * 3.0, y - 3.2), (x + s * (4.9 + tw * 4), y - 5.5), (x + s * 4.6, y - 2)], (.50, .42, .38), 1, .2)
        ell(c, x, y + .6, 5.5, 5.0, ink); ell(c, x, y + .6, 4.9, 4.4, dk); ell(c, x, y + 2.2, 3.3, 2.6, lt)
        ell(c, x, y + 2.0, .9, .6, ink); [poly(c, [(x + s * .9, y + 3.4), (x + s * 1.5, y + 3.4), (x + s * 1.2, y + 4.7)], (1, 1, 1), 1, .1) for s in (-1, 1)]
    elif key == 'thunder':
        for s in (-1, 1):
            c.move_to(x + s * 3.0, y - 3.4); c.curve_to(x + s * 5.6, y - 3.8, x + s * 6.2, y - 5.6, x + s * 5.0, y - 7.4); c.set_line_cap(C.LINE_CAP_ROUND); rgb(c, ink); c.set_line_width(2.6); c.stroke_preserve(); rgb(c, (.93, .87, .72)); c.set_line_width(1.6); c.stroke()
            ell(c, x + s * 5.4, y - .9 + tw * 6, 2.3, 1.3, ink, 1, s * .3); ell(c, x + s * 5.3, y - .9 + tw * 6, 1.7, .8, lt, 1, s * .3)
        ell(c, x, y + .6, 5.0, 5.6, ink); ell(c, x, y + .6, 4.4, 5.0, lt); poly(c, [(x - 1.1, y - 4), (x + 1.1, y - 4), (x + .6, y + 2), (x - .6, y + 2)], (.96, .90, .80), 1, .6)
        ell(c, x, y + 4.0, 3.6, 2.5, (.90, .74, .60)); [ell(c, x + s * 1.4, y + 3.7, .55, .7, ink) for s in (-1, 1)]; ey = -.4; ed = 2.6; er = 1.55
    elif key == 'orgrimmar':
        for s in (-1, 1): poly(c, [(x + s * 1.4, y - 3), (x + s * (4.3 + tw * 4), y - 7.8), (x + s * 5.4, y - .8)], ink, 1, 1); poly(c, [(x + s * 1.9, y - 3), (x + s * (4.2 + tw * 4), y - 6.9), (x + s * 4.9, y - 1.2)], dk); poly(c, [(x + s * 2.9, y - 3.4), (x + s * (4.1 + tw * 4), y - 5.8), (x + s * 4.4, y - 2)], (.75, .42, .38), 1, .2)
        poly(c, [(x - 6.0, y + 1.6), (x - 4, y - 3.4), (x + 4, y - 3.4), (x + 6.0, y + 1.6), (x + 2.4, y + 5.6), (x - 2.4, y + 5.6)], ink, 1, 1.4); poly(c, [(x - 5.5, y + 1.5), (x - 3.8, y - 3), (x + 3.8, y - 3), (x + 5.5, y + 1.5), (x + 2.2, y + 5.2), (x - 2.2, y + 5.2)], dk, 1, .8)
        [poly(c, [(x + s * 1.0, y + 1.8), (x + s * 5.2, y + 1.6), (x + s * 2, y + 5)], lt, 1, .5) for s in (-1, 1)]; ell(c, x, y + 3.3, 2.0, 2.0, lt); ell(c, x, y + 2.6, 1.15, .8, (.05, .04, .05))
    elif key == 'stormwind':
        for k in range(12): a = k * math.pi / 6 + .04 * math.sin(t * W1 * 2 + k); ell(c, x + 4.7 * math.cos(a), y + .5 + 4.5 * math.sin(a), 2.2, 2.2, ink)
        for k in range(12): a = k * math.pi / 6 + .04 * math.sin(t * W1 * 2 + k); ell(c, x + 4.6 * math.cos(a), y + .5 + 4.4 * math.sin(a), 1.7, 1.7, dk)
        [(ell(c, x + s * 3.7, y - 3.6 - tw * 4, 1.6, 1.6, dk), ell(c, x + s * 3.7, y - 3.6 - tw * 4, 1.0, 1.0, lt)) for s in (-1, 1)]
        ell(c, x, y + .5, 4.5, 4.4, lt); [ell(c, x + s * 1.05, y + 2.9, 1.4, 1.15, (1, .93, .78)) for s in (-1, 1)]; poly(c, [(x - .8, y + 1.7), (x + .8, y + 1.7), (x, y + 2.5)], (.45, .18, .14), 1, .4); ey = -.4; ed = 2.2; er = 1.5
    elif key == 'ironforge':
        [(ell(c, x + s * 4.2, y - 3.2 - tw * 4, 1.7, 1.7, ink), ell(c, x + s * 4.2, y - 3.2 - tw * 4, 1.0, 1.0, lt)) for s in (-1, 1)]
        ell(c, x, y + .7, 5.7, 5.3, ink); ell(c, x, y + .7, 5.2, 4.8, lt); [ell(c, x + s * 2.7, y - .1, 1.75, 4.2, dk, 1, s * -.22) for s in (-1, 1)]
        ell(c, x, y + 3.6, 1.9, 1.7, lt); ell(c, x, y + 3.0, 1.3, .9, (.05, .04, .05)); ed = 2.65; er = 1.35; ey = -.1
    elif key == 'darnassus':
        for s in (-1, 1): poly(c, [(x + s * 1.6, y - 3.6), (x + s * (5.4 + tw * 3), y - 6.8), (x + s * 5.2, y - 1.6)], ink, 1, .9); poly(c, [(x + s * 2.3, y - 3.4), (x + s * (5.1 + tw * 3), y - 6.0), (x + s * 4.8, y - 1.9)], dk)
        ell(c, x, y + .8, 5.7, 5.5, ink); ell(c, x, y + .8, 5.2, 5.0, dk); [ell(c, x + s * 2.35, y - .2, 2.75, 2.75, lt) for s in (-1, 1)]; ell(c, x, y + 4.6, 2.6, 1.4, mix(dk, lt, .5)); ed = 2.35; ey = -.2; er = 2.0
    look = .28 * math.sin(t * W1)
    for s in (-1, 1):
        ex, eyy = x + s * ed, y + ey; o = max(.10, blink)
        ell(c, ex, eyy, er + .75, (er + .75) * o, z['eye'], .28); ell(c, ex, eyy, er + .22, (er + .22) * o, ink); ell(c, ex, eyy, er, er * o, z['eye'])
        if o > .3: ell(c, ex + look, eyy, er * .56, er * .62 * o, (.04, .04, .06)); ell(c, ex + look - er * .24, eyy - er * .28 * o, er * .24, er * .24 * o, (1, 1, 1))
    if key == 'darnassus': poly(c, [(x - .75, y + 1.0), (x + .75, y + 1.0), (x, y + 2.7)], (1, .72, .25), 1, .4)
def blinkat(t): q = t % 4.2; return 1 - math.exp(-((q - 3.4) / .08) ** 2)
def over(a, b): return b + a * (1 - b[..., 3:] / 255)
def paste(small): a = np.zeros((N, N, 4), np.float32); y, x = int(OY * P), int(OX * P); a[y:y + R, x:x + R] = small; return a
GOLDS = ((.42, .24, .03), (1, .74, .16), (1, .95, .62))
def gold(c, key):                                       # a gold rim, its feet, and a gem in the keystone
    for w, k in ((2.0, (.10, .06, .02)), (1.35, GOLDS[0]), (1.0, GOLDS[1]), (.32, GOLDS[2])):
        o = -.18 if w < .4 else 0
        c.new_path(); c.move_to(16 - 12.6 + o, 29.6); c.line_to(16 - 12.6 + o, 16); c.arc(16 + o, 16 + o, 12.6, math.pi, 2 * math.pi); c.line_to(16 + 12.6 + o, 29.6); rgb(c, k); c.set_line_width(w); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke()
    ell(c, 16, 5.4, 3.4, 3.4, (.10, .06, .02)); ell(c, 16, 5.4, 2.95, 2.95, GOLDS[1]); ell(c, 16, 5.4, 2.1, 2.1, GOLDS[0]); L = CITY[key]['light']; ell(c, 16, 5.4, 1.8, 1.8, mix(L, (0, 0, 0), .25)); ell(c, 16, 5.7, 1.3, 1.2, L); ell(c, 15.4, 4.7, .55, .45, (1, 1, 1), .9)
def towers(c, key, t):                                  # behind the arch, in the cell's units
    z = CITY[key]; rg = np.random.default_rng(4)
    for s in (-1, 1):
        x0 = 22 + s * 15.2; w = 4.6; top, foot = 13, 41
        px, py = x0, top - 11.2; c.set_line_width(1.5); rgb(c, (.08, .06, .04)); c.move_to(px, top); c.line_to(px, py); c.stroke(); c.set_line_width(.8); rgb(c, GOLDS[1]); c.move_to(px, top); c.line_to(px, py); c.stroke(); ell(c, px, py, .9, .9, GOLDS[1])
        d = 1 if s < 0 else -1; d = -1 if s > 0 else 1    # both fly inward, over the arch
        wv = lambda u: .55 * u * math.sin(t * W1 * 4 - u * 4 + (s > 0) * .6)
        def flag(g, k):
            c.move_to(px, py + .5 - g); [c.line_to(px + d * (7.4 + g) * u, py + .5 - g + (2.5 + g) * u * .92 + wv(u)) for u in np.linspace(0, 1, 9)]
            [c.line_to(px + d * (7.4 + g) * u, py + 5.6 + g - (2.6 + g) * u * .92 + wv(u)) for u in np.linspace(1, 0, 9)]; c.close_path(); rgb(c, k); c.fill()
        flag(.45, (.06, .05, .05)); flag(0, z['flag']); c.move_to(px, py + 3); [c.line_to(px + d * 6.2 * u, py + 3 + wv(u)) for u in np.linspace(0, 1, 9)]; rgb(c, mix(z['flag'], (1, 1, 1), .55)); c.set_line_width(.8); c.stroke()
        c.rectangle(x0 - w - .5, top + 2, 2 * w + 1, foot - top - 1.7); rgb(c, (.07, .07, .09)); c.fill()
        g = C.LinearGradient(x0 - w, 0, x0 + w, 0); [g.add_color_stop_rgb(p, *k) for p, k in ((0, (.40, .43, .47)), (.3, (.62, .65, .68)), (1, (.17, .18, .22)))]; c.rectangle(x0 - w, top + 2.4, 2 * w, foot - top - 2.6); c.set_source(g); c.fill()
        rgb(c, (.10, .10, .13), .75); c.set_line_width(.34)
        for i in range(7):
            y = top + 6 + i * 3.6; c.move_to(x0 - w, y); c.line_to(x0 + w, y); c.stroke()
            for xx_ in ((-1.6, 1.8) if i % 2 else (.1,)): c.move_to(x0 + xx_, y); c.line_to(x0 + xx_, min(y + 3.6, foot - .4)); c.stroke()
        for k in (-1, 0, 1): xk = x0 + k * 3.9; c.rectangle(xk - 1.65, top - 1.6, 3.3, 4.4); rgb(c, (.07, .07, .09)); c.fill(); c.rectangle(xk - 1.25, top - 1.2, 2.5, 3.8); c.set_source(g); c.fill()
        c.rectangle(x0 - w - .9, top + 2, 2 * w + 1.8, 2.3); rgb(c, (.07, .07, .09)); c.fill(); c.rectangle(x0 - w - .5, top + 2.4, 2 * w + 1, 1.5); c.set_source(g); c.fill()
        ell(c, x0 + s * .3, top + 10.5, 1.0, 1.9, (.04, .04, .06)); ell(c, x0 + s * .3, top + 10.6, .65, 1.45, z['light'])
_t = {}
def city(key, t, style, who=True):                      # BGRA, premultiplied, N x N
    z = CITY[key]; b = np.zeros((N, N, 4), np.float32)
    if style == 3: s, c = surf(); towers(c, key, t); b = s.astype(np.float32).copy()
    ins = cfog(t, z['light']) * np.clip((yy - 6.5) / 6, .35, 1)[..., None]
    a = np.dstack([np.clip(ins, 0, 255) * HOLE, HOLE * 255])
    if who:
        s, c = surf(R); critter(c, key, t, blinkat(t)); k = s.astype(np.float32); a = over(a, k * HOLE)
        gl = cv2.GaussianBlur(k[..., 3], (0, 0), 12)[..., None] / 255
    a = over(a, FRONT if style != 0 else FRONT)
    if style >= 2: s, c = surf(R); gold(c, key); a = over(a, s.astype(np.float32))
    m, col = spill(t, np.array(mix(z['light'], (1, 1, 1), .45))[::-1] * 235); a = over(a, np.dstack([np.broadcast_to(col, (R, R, 3)), np.full((R, R), 255.)]) * m * .75)
    b = over(b, paste(a)); sh = cv2.GaussianBlur(cv2.dilate(b[..., 3], np.ones((5, 5))), (0, 0), 7) * .8; b[..., 3] = np.maximum(b[..., 3], sh * (1 - b[..., 3] / 255) + b[..., 3]); return np.clip(b, 0, 255)
def zone(t, eyes): return paste(gate(t, eyes).astype(np.float32))
U = 1.085                                               # his screen's px per art unit
def put(img, g, x, y, scale):                           # the arch's middle at x, y
    n = int(round(W * scale)); s = cv2.resize(g, (n, n), interpolation=cv2.INTER_AREA if n < N else cv2.INTER_CUBIC); x0 = int(round(x - (OX + 16) * scale)); y0 = int(round(y - (OY + 16) * scale))
    r = img[y0:y0 + n, x0:x0 + n]; r[:] = np.clip(r * (1 - s[..., 3:] / 255) + s[..., :3], 0, 255)
if __name__ != 'x':
    from PIL import Image, ImageDraw, ImageFont
    MED = os.path.join(ROOT, '../AetherHub/Media/'); f = lambda s, w='Regular': ImageFont.truetype(MED + 'Fonts/FiraSans-%s.ttf' % w, s); BG = (22, 25, 31)
    M = cv2.imread(MAP); GX, GY = 1391, 966; mk = np.zeros(M.shape[:2], np.uint8); cv2.rectangle(mk, (GX - 19, GY - 20), (GX + 19, GY + 18), 255, -1); clean = cv2.inpaint(M, mk, 6, cv2.INPAINT_TELEA)
    pil = lambda a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)[..., ::-1])
    def scene(g, w=420, h=300, zoom=1):
        b = clean.astype(np.float32).copy(); put(b, g, GX, GY, U); c = b[GY - h // 2 - 20:GY + h // 2 - 20, GX - w // 2:GX + w // 2]; return pil(c)
    def big(g, n, bg=(96, 160, 150)): b = np.zeros((n, n, 3), np.float32); b[:] = bg[::-1] if 0 else (92, 168, 160); s = cv2.resize(g, (n, n), interpolation=cv2.INTER_AREA); return pil(b * (1 - s[..., 3:] / 255) + s[..., :3])
    t0 = 1.0
    if 'gif' not in ARGS:
        opts = [('Now', 'the zone gate, empty', zone(t0, False)), ('G1', 'the same gate, green light and a critter', city('undercity', t0, 1)), ('G2', 'plus gold trim and a gem', city('undercity', t0, 2)), ('G3', 'plus two towers with pennants', city('undercity', t0, 3))]
        w = 420; S = Image.new('RGB', (20 + 4 * (w + 16) + 4, 880), BG); d = ImageDraw.Draw(S); d.text((20, 12), 'The gate to Undercity: actual size on your map, then zoomed in', font=f(28, 'Medium'), fill=(255, 176, 0))
        for i, (n, s, g) in enumerate(opts): x = 20 + i * (w + 16); S.paste(scene(g), (x, 60)); S.paste(big(g, w), (x, 372)); d.text((x, 800), n, font=f(28, 'Medium'), fill=(255, 255, 255)); d.text((x, 836), s, font=f(21), fill=(200, 204, 212))
        S.save(DEST + '/city_gates.png')
        cw = 420; S = Image.new('RGB', (20 + 3 * (cw + 16) + 4, 70 + 2 * (cw + 90)), BG); d = ImageDraw.Draw(S); d.text((20, 14), 'One critter for each capital (small one: actual size)', font=f(28, 'Medium'), fill=(255, 176, 0))
        for i, (k, z) in enumerate(CITY.items()):
            x, y = 20 + i % 3 * (cw + 16), 62 + i // 3 * (cw + 90); g = city(k, t0, 3); im = np.array(big(g, cw))[..., ::-1].astype(np.float32).copy(); put(im, g, cw - 34, cw - 26, U); S.paste(pil(im), (x, y)); d.text((x, y + cw + 6), z['name'], font=f(26, 'Medium'), fill=(255, 255, 255)); d.text((x, y + cw + 38), z['who'], font=f(21), fill=(200, 204, 212))
        S.save(DEST + '/city_critters.png')
    else:
        cw, fr = 250, []; NG = 105
        for j in range(NG):
            S = Image.new('RGB', (3 * cw + 40, 2 * cw + 30), BG)
            for i, k in enumerate(CITY): t = j * T / NG + 0; g = city(k, (t + i * .7) % T, 3); S.paste(big(g, cw), (10 + i % 3 * (cw + 10), 10 + i // 3 * (cw + 10)))
            fr.append(S)
        pal = fr[0].quantize(256, method=Image.Quantize.MAXCOVERAGE); fr = [x.quantize(palette=pal, dither=Image.Dither.NONE) for x in fr]
        fr[0].save(DEST + '/city_critters.gif', save_all=True, append_images=fr[1:], duration=80, loop=0)
