# Capital gates again, in the current gate's own mood (user, Dec 25 04:47:
# "do you remember the gate we have currently? These are cute. I don't do
# cute"). A black shape against the city's light, only its eyes showing.
# D1 the gate itself; D2 iron spikes and a burning keystone; D3 buttresses of
# the same stone with fires.   python3 city_gates_dark.py <map.png> <out dir> [gif]
import os, sys
A = sys.argv[:]; HERE0 = os.path.dirname(os.path.realpath(__file__))
exec(open(HERE0 + '/city_gates.py').read().split("if __name__ != 'x'")[0]); DEST = A[2]; ROOT = HERE0
from PIL import Image, ImageDraw, ImageFont
# light; eyes; eye half-gap, height, width, height, slant (+ = angry), y
D = dict(undercity=('Undercity', 'a bat', (.22, .90, .30), (.70, 1, .35), 1.9, 1.25, .62, .30), thunder=('Thunder Bluff', 'a bull', (.80, .46, .18), (1, .78, .42), 2.5, 1.05, .58, .34), orgrimmar=('Orgrimmar', 'a wolf', (.95, .16, .08), (1, .42, .14), 2.0, 1.30, .52, .42), stormwind=('Stormwind', 'a lion', (.20, .46, 1), (.72, .90, 1), 2.1, 1.20, .60, .30), ironforge=('Ironforge', 'a bear', (1, .46, .08), (1, .84, .45), 1.8, .90, .60, .18), darnassus=('Darnassus', 'an owl', (.58, .28, 1), (.90, .80, 1), 2.2, 1.45, 1.10, .30))
def beast(c, key, t):                                   # its outline, filled black; head about (16, 21.5)
    x, y = 16 + .3 * math.sin(t * W1), 21.6 + .22 * math.sin(t * W1 * 2); k = (.012, .012, .02); S = (-1, 1); p = lambda *q: poly(c, [(x + a, y + b) for a, b in q], k, 1, .5)
    body = lambda w, top: p((-w, 9), (-w, top + 2.4), (-w * .62, top), (w * .62, top), (w, top + 2.4), (w, 9))
    if key == 'undercity': ell(c, x, y + .4, 3.7, 3.9, k); [p((s * .6, -2.6), (s * 3.9, -7.6), (s * 3.7, .6)) for s in S]; [p((s * 1, 4), (s * 5.2, 1.6), (s * 7.6, 5.4), (s * 7.6, 9), (-s, 9), (-s, 4)) for s in S]
    if key == 'thunder':
        ell(c, x, y + .8, 4.1, 5.0, k); body(7.4, 3.2)
        for s in S: c.move_to(x + s * 2.4, y - 2.8); c.curve_to(x + s * 6.6, y - 2.6, x + s * 7.0, y - 5.0, x + s * 5.4, y - 8.0); c.curve_to(x + s * 5.8, y - 5.2, x + s * 4.4, y - 4.6, x + s * 1.6, y - 4.4); c.close_path(); rgb(c, k); c.fill(); p((s * 3, -1.6), (s * 6.0, -1.2), (s * 3.4, .6))
    if key == 'orgrimmar': p((-4.6, -1.4), (-3.4, -3.4), (3.4, -3.4), (4.6, -1.4), (4.9, 1.6), (2.0, 5.6), (-2.0, 5.6), (-4.9, 1.6)); [p((s * .9, -3), (s * 3.7, -7.8), (s * 4.7, -1.2)) for s in S]; body(6.8, 3.4)
    if key == 'stormwind':
        for i in range(11):                              # a heavy mane, locks hanging down
            q = (i - 5) / 5; a = -math.pi / 2 + q * 2.25; sw = .12 * math.sin(t * W1 * 2 + i); bx, by = 4.2 * math.cos(a), .4 + 4.2 * math.sin(a); l = 2.9 + .5 * (i % 2)
            c.move_to(x + bx + 1.5 * math.sin(a), y + by - 1.5 * math.cos(a)); c.curve_to(x + bx + l * math.cos(a) + 1.2 * math.sin(a), y + by + l * math.sin(a) - 1.2 * math.cos(a), x + bx + l * math.cos(a) + q * 1.0 + sw, y + by + l * math.sin(a) + .8, x + bx + l * 1.1 * math.cos(a) + q * 1.3 + sw, y + by + l * math.sin(a) + 2.2); c.curve_to(x + bx + 1.6 * math.cos(a), y + by + 1.6 * math.sin(a) + 1.4, x + bx - 1.5 * math.sin(a), y + by + 1.5 * math.cos(a), x + bx - 1.5 * math.sin(a), y + by + 1.5 * math.cos(a)); c.close_path(); rgb(c, k); c.fill()
        ell(c, x, y + .8, 5.6, 5.4, k); body(7.2, 2.6)
    if key == 'ironforge': ell(c, x, y + .4, 4.7, 4.6, k); [ell(c, x + s * 3.7, y - 3.3, 1.75, 1.75, k) for s in S]; body(7.4, 1.6)
    if key == 'darnassus': ell(c, x, y + .2, 4.9, 4.5, k); [p((s * .8, -3.6), (s * 5.0, -7.0), (s * 4.8, -.8)) for s in S]; ell(c, x, y + 6, 5.8, 5.4, k)
    return x, y
def eyes(im, x, y, key, t):                             # im: BGR floats, over the opening only
    n, _, L, e, gap, w, h, sl = D[key]; w, h = w * 1.22, h * 1.35; gap *= 1.08; o = blinkat(t); gx, gy = xx - x, yy - (y - .3); C_ = np.array(e)[::-1] * 255
    for s in (-1, 1):
        u, v = gx - s * gap, gy - s * 0; v = v + s * u * sl
        hh = max(.02, h * o); lid = 1 - (np.abs(u) / w) ** 2.0; d = np.abs(v) / hh; core = np.clip((lid - d) * 4, 0, 1) if key != 'darnassus' else np.clip((1 - np.hypot(u / w, v / (w * max(.02, o)))) * 4, 0, 1)
        glow = np.exp(-((u / (w * 1.15)) ** 2 + (v / (h * 1.5 + .25)) ** 2)) * o; im = im + glow[..., None] * C_ * .34; im = im * (1 - core[..., None]) + (C_ * .85 + 200 * np.exp(-((u / (w * .6)) ** 2 + (v / (h * .8)) ** 2))[..., None]) * core[..., None]
        pup = np.exp(-(((u) / (.17 if key != 'darnassus' else .62)) ** 2 + (v / (h * 1.1 if key != 'darnassus' else .62)) ** 2) ** 2) * (o > .4); im = im * (1 - .8 * pup[..., None] * core[..., None])
    return im
def tint(front, L):                                     # the stone's own light, turned from blue to the city's
    f = front.copy(); a = f[..., 3:]; blue = np.clip(f[..., 0] - np.maximum(f[..., 1], f[..., 2]) * 1.02, 0, 255)[..., None]; f[..., :3] = np.clip(f[..., :3] - blue * np.array((1, .55, .2)) + blue * np.array(L)[::-1] * 1.7, 0, 255); return f
TF = {k: tint(FRONT, v[2]) for k, v in D.items()}
def flame(b, key, cx, foot, t, ph, size=1):             # on the N x N cell, BGRA premultiplied
    L = np.array(D[key][2]); gy, gx = np.mgrid[:N, :N] / P; h = (foot - gy) / (6.2 * size); sway = .5 * np.sin(t * W1 * 5 + ph + gy * .9) * np.clip(h, 0, 1)
    n = tap(F[1], gx * .055 + ph, ((gy * .06 + (t / T) * 4) % 1) * .98); w = 1.9 * size * np.clip(1 - h, 0, 1) ** .8 * np.clip(h * 6 + .35, 0, 1); d = (w - np.abs(gx - cx - sway)) / 1.0 + (n - .5) * 1.6 * np.clip(h, 0, 1); a = np.clip(d, 0, 1) * (h > 0) * (h < 1.05)
    hot = np.clip(d * .7 - h * .4, 0, 1)[..., None]; col = (L[::-1] * 255) * (1 - hot) + (L[::-1] * 90 + 165) * hot; gl = np.exp(-(((gx - cx) / 3.4) ** 2 + ((gy - foot + 2) / 3.8) ** 2)) * .5
    b = over(b, np.dstack([L[::-1] * 255 * gl[..., None], gl * 150]).astype(np.float32)); return over(b, np.dstack([col * a[..., None], a * 255]).astype(np.float32))
def spikes(c):                                          # iron, along the crown of the arch, in arch units
    for i, a in enumerate(np.radians([-62, -38, 38, 62])):
        l = 3.4 if abs(a) < .8 else 2.7; bx, by = 16 + 12.4 * math.sin(a), 16 - 12.4 * math.cos(a); tx, ty = 16 + (12.9 + l) * math.sin(a), 16 - (12.9 + l) * math.cos(a); nx, ny = math.cos(a), math.sin(a)
        poly(c, [(bx - nx * 1.0, by - ny * 1.0), (tx, ty), (bx + nx * 1.0, by + ny * 1.0)], (.05, .05, .07), 1, .7); poly(c, [(bx - nx * .75, by - ny * .75), (tx, ty), (bx, by)], (.50, .52, .56), 1, .1); poly(c, [(bx, by), (tx, ty), (bx + nx * .75, by + ny * .75)], (.22, .23, .27), 1, .1)
def dark(key, t, style):
    L = D[key][2]; ins = cfog(t, L) * np.clip((yy - 6.5) / 6, .35, 1)[..., None] * .92
    s, c = surf(R); x, y = beast(c, key, t); k = s.astype(np.float32); k[..., :3] *= 1; ins = ins * (1 - k[..., 3:] / 255 * .97) + k[..., :3]
    low = np.clip((yy - 26) / 4, 0, 1)[..., None] * .55; ins = ins * (1 - low) + cfog(t, L) * low; ins = eyes(ins, x, y, key, t)
    a = np.dstack([np.clip(ins, 0, 255) * HOLE, HOLE * 255]); f = TF[key]; a = over(a, f)
    b = np.zeros((N, N, 4), np.float32)
    if style >= 2: s, c = surf(); c.translate(OX, OY); spikes(c); b = s.astype(np.float32).copy()
    if style == 3:                                      # two blocks of the gate's own leg, set beside it
        i = lambda v: int(round(v * P)); leg = f[i(20.0):i(31), i(2.2):i(9.1)].copy(); lh, lw = leg.shape[:2]; X0 = np.arange(lw) / P + 2.2
        for q, x0 in ((leg, .1), (leg[:, ::-1], 44 - .1 - 6.9)): y0, x1 = i(OY + 20.0), i(x0); b[y0:y0 + lh, x1:x1 + lw] = over(b[y0:y0 + lh, x1:x1 + lw], q)
        s, c = surf()
        for cx in (3.9, 40.1): poly(c, [(cx - 3.1, OY + 18.0), (cx + 3.1, OY + 18.0), (cx + 2.2, OY + 20.6), (cx - 2.2, OY + 20.6)], (.05, .05, .07), 1, .8); poly(c, [(cx - 2.8, OY + 18.3), (cx + .4, OY + 18.3), (cx, OY + 20.2), (cx - 2.0, OY + 20.2)], (.42, .43, .47), 1, .2); poly(c, [(cx + .4, OY + 18.3), (cx + 2.8, OY + 18.3), (cx + 2.0, OY + 20.2), (cx, OY + 20.2)], (.20, .21, .25), 1, .2)
        b = over(b, s.astype(np.float32)); b = flame(b, key, 3.9, OY + 18.3, t, .2); b = flame(b, key, 40.1, OY + 18.3, t, .7)
    b = over(b, paste(a))
    if style >= 2:                                      # the keystone burns
        gy, gx = np.mgrid[:N, :N] / P; ux, uy = gx - OX - 16, gy - OY - 5.8; pu = .85 + .15 * math.sin(t * W1 * 3); dd = np.abs(ux) / 1.25 + np.abs(uy) / 2.0; co = np.clip((1 - dd) * 5, 0, 1); rim = np.clip((1.35 - dd) * 5, 0, 1); gl = np.exp(-((ux / 2.8) ** 2 + (uy / 3.2) ** 2)) * .6 * pu; L_ = np.array(L)[::-1] * 255
        b[..., :3] = b[..., :3] * (1 - rim[..., None] * .9); b[..., :3] = b[..., :3] * (1 - co[..., None]) + (L_ * .75 + 64 * pu) * co[..., None]; b[..., :3] += gl[..., None] * L_ * (b[..., 3:] / 255)
    m, col = spill(t, np.array(mix(L, (1, 1, 1), .30))[::-1] * 215); b = over(b, paste(np.dstack([np.broadcast_to(col, (R, R, 3)), np.full((R, R), 255.)]) * m * .8))
    sh = cv2.GaussianBlur(cv2.dilate(b[..., 3], np.ones((5, 5))), (0, 0), 7) * .8; b[..., 3] = np.maximum(b[..., 3], sh * (1 - b[..., 3] / 255) + b[..., 3]); return np.clip(b, 0, 255)
if __name__ == '__main__' or True:
    MED = os.path.join(ROOT, '../AetherHub/Media/'); f = lambda s, w='Regular': ImageFont.truetype(MED + 'Fonts/FiraSans-%s.ttf' % w, s); BG = (22, 25, 31); pil = lambda a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)[..., ::-1])
    M = cv2.imread(A[1]); GX, GY = 1391, 966; mk = np.zeros(M.shape[:2], np.uint8); cv2.rectangle(mk, (GX - 19, GY - 20), (GX + 19, GY + 18), 255, -1); clean = cv2.inpaint(M, mk, 6, cv2.INPAINT_TELEA)
    def scene(g, w=420, h=300): b = clean.astype(np.float32).copy(); put(b, g, GX, GY, U); return pil(b[GY - h // 2 - 20:GY + h // 2 - 20, GX - w // 2:GX + w // 2])
    def big(g, n): b = np.zeros((n, n, 3), np.float32); b[:] = (92, 168, 160); s = cv2.resize(g, (n, n), interpolation=cv2.INTER_AREA); return pil(b * (1 - s[..., 3:] / 255) + s[..., :3])
    t0 = 1.0
    if 'gif' not in A:
        opts = [('Now', 'a zone above your level', zone(t0, True)), ('D1', 'the same gate, the city\'s light', dark('undercity', t0, 1)), ('D2', 'plus iron spikes, burning keystone', dark('undercity', t0, 2)), ('D3', 'plus buttresses with fires', dark('undercity', t0, 3))]
        w = 420; S = Image.new('RGB', (20 + 4 * (w + 16) + 4, 880), BG); d = ImageDraw.Draw(S); d.text((20, 12), 'The gate to Undercity, dark: actual size on your map, then zoomed in', font=f(28, 'Medium'), fill=(255, 176, 0))
        for i, (n, s, g) in enumerate(opts): x = 20 + i * (w + 16); S.paste(scene(g), (x, 60)); S.paste(big(g, w), (x, 372)); d.text((x, 800), n, font=f(28, 'Medium'), fill=(255, 255, 255)); d.text((x, 836), s, font=f(21), fill=(200, 204, 212))
        S.save(DEST + '/city_gates_dark.png'); cw = 420; S = Image.new('RGB', (20 + 3 * (cw + 16) + 4, 70 + 2 * (cw + 90)), BG); d = ImageDraw.Draw(S); d.text((20, 14), 'What waits in each capital\'s gate (small one: actual size)', font=f(28, 'Medium'), fill=(255, 176, 0))
        for i, (k, z) in enumerate(D.items()): x, y = 20 + i % 3 * (cw + 16), 62 + i // 3 * (cw + 90); g = dark(k, t0, 3); im = np.array(big(g, cw))[..., ::-1].astype(np.float32).copy(); put(im, g, 30, 36, U); S.paste(pil(im), (x, y)); d.text((x, y + cw + 6), z[0], font=f(26, 'Medium'), fill=(255, 255, 255)); d.text((x, y + cw + 38), z[1], font=f(21), fill=(200, 204, 212))
        S.save(DEST + '/city_gates_dark_all.png')
    else:
        cw, fr = 250, []
        for j in range(84):
            S = Image.new('RGB', (3 * cw + 40, 2 * cw + 30), BG)
            for i, k in enumerate(D): S.paste(big(dark(k, (j * .1 + i * .7) % T, 3), cw), (10 + i % 3 * (cw + 10), 10 + i // 3 * (cw + 10)))
            fr.append(S)
        pal = fr[0].quantize(256, method=Image.Quantize.MAXCOVERAGE); fr = [q.quantize(palette=pal, dither=Image.Dither.NONE) for q in fr]; fr[0].save(DEST + '/city_gates_dark.gif', save_all=True, append_images=fr[1:], duration=100, loop=0)
