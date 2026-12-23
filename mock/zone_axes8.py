# Zone level axes, take 8 (user Dec 23 04:04: G and I shields by faction; "the
# shields look a lot better than the axes. Let's try a few more axe ideas").
# Drawn like the shields of quest_shield8.py: thick ink outline, chunky
# shapes, one bold centerpiece, shown a little bigger (28 units, was 24).
#   1 Bold double    2 Big single blade, tilted    3 Crossed pair
#   4 Just the head (04:05: "We're alliance only": the sheets show the Alliance)
# each for the Alliance (gem, navy, gold) and the Horde (skull, iron, hide).
#   python3 mock/zone_axes8.py <shot.png> <outdir>
import sys, os, math
import numpy as np, cv2
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import zone_axes7 as A, quest_shield8 as S
from zone_axes6 import scene, GRAY, GREEN, GOLD, RED, FONT
INK, AG, lin, mix, mul, STEEL, NAVY = S.INK, S.AG, A.lin, A.mix, A.mul, S.STEEL, S.NAVY
FILL = A.FILL; K = 8; BONE = (.95, .90, .77)
UNITS = 28

def ink(c, src, lw=5):
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgb(*INK); c.set_line_width(lw * 2); c.stroke_preserve()
    c.set_source(src) if not isinstance(src, tuple) else c.set_source_rgb(*src); c.fill()
def pts(c, p, sx=1):
    for i, q in enumerate(p):
        q = [v * sx if j % 2 == 0 else v for j, v in enumerate(q)]
        c.move_to(*q) if i == 0 else c.line_to(*q) if len(q) == 2 else c.curve_to(*q)
    c.close_path()
# blades around the socket at (0, 0), right side; the panel sits inside the steel edge
AB = [(26, -40), (46, -34, 56, -18, 57, -5), (63, 0), (57, 5), (56, 18, 46, 34, 26, 40), (32, 26, 24, 14, 4, 13), (4, -13), (24, -14, 32, -26, 26, -40)]
AP = [(8, -7), (26, -8, 37, -16, 38, -27), (45, -20, 48, -10, 48, 0), (48, 10, 45, 20, 38, 27), (37, 16, 26, 8, 8, 7)]
HB = [(20, -44), (38, -42, 50, -34, 54, -22), (47, -20), (58, -12, 62, -2, 62, 8), (53, 6), (54, 14, 50, 20, 46, 24), (41, 21), (38, 32, 30, 40, 18, 45), (28, 28, 22, 15, 4, 13), (4, -13), (22, -13, 28, -28, 20, -44)]
HP = [(8, -7), (25, -8, 34, -18, 33, -32), (42, -26, 47, -12, 47, 0), (46, 12, 41, 24, 33, 31), (35, 18, 25, 8, 8, 7)]

def blade(c, P, horde, sx):
    b, p = (HB, HP) if horde else (AB, AP)
    pts(c, b, sx); ink(c, lin(0, -44, 0, 44, ((0, (.98, .99, 1)), (.45, STEEL), (1, mul(STEEL, .5)))))
    pts(c, p, sx); ink(c, lin(0, -30, 0, 30, ((0, mix(P, (1, 1, 1), .28)), (.4, P), (1, mul(P, .58)))), 1.7)
def haft(c, horde, y0, y1, w=5):
    wrap, metal = ((.44, .26, .14), (.55, .55, .61)) if horde else ((.12, .24, .60), AG)
    c.rectangle(-w, y0, 2 * w, y1 - y0); ink(c, lin(-w, 0, w, 0, ((0, mul(wrap, .9)), (.35, mix(wrap, (1, 1, 1), .3)), (1, mul(wrap, .5)))))
    y = y0 + 6
    while y < y1 - 4: c.move_to(-w, y + 3); c.line_to(w, y - 2); c.set_source_rgb(*mul(wrap, .35)); c.set_line_width(2); c.stroke(); y += 8
    g = lin(-w - 3, 0, w + 3, 0, ((0, mix(metal, (1, 1, 1), .35)), (.5, metal), (1, mul(metal, .5))))
    if horde: pts(c, [(-w - 3, y1 - 4), (w + 3, y1 - 4), (w + 2, y1 + 3), (0, y1 + 14), (-w - 2, y1 + 3)]); ink(c, g)
    else:
        pts(c, [(0, y1 - 6), (w + 4, y1 + 3), (0, y1 + 13), (-w - 4, y1 + 3)]); ink(c, g)
        pts(c, [(0, y1 - 1), (4, y1 + 3), (0, y1 + 8), (-4, y1 + 3)]); c.set_source_rgb(.25, .55, 1); c.fill()
def gem(c, k=1):
    pts(c, [(0, -24 * k), (13 * k, 0), (0, 24 * k), (-13 * k, 0)]); ink(c, lin(-12, -20, 12, 20, ((0, (1, .90, .52)), (.45, AG), (1, (.58, .34, .02)))))
    pts(c, [(0, -14 * k), (7.5 * k, 0), (0, 14 * k), (-7.5 * k, 0)]); c.set_source(lin(-7 * k, 0, 7 * k, 0, ((0, (.70, .88, 1)), (.49, (.28, .55, 1)), (.51, (.10, .28, .80)), (1, (.05, .16, .55))))); c.fill()
def skull(c, k=1, tusks=True):
    c.save(); c.scale(k, k); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if tusks:
        for sx in (1, -1):
            for lw, col in ((14, INK), (6.5, mul(BONE, .88))): c.move_to(sx * 9, -14); c.curve_to(sx * 20, -14, sx * 24, -24, sx * 18, -35); c.set_source_rgb(*col); c.set_line_width(lw); c.stroke()
    pts(c, [(-15, -9), (-10, -19), (0, -22), (10, -19), (15, -9), (12, 3), (7, 7), (6, 19), (-6, 19), (-7, 7), (-12, 3)]); ink(c, lin(0, -22, 0, 19, ((0, (1, .97, .87)), (1, (.70, .59, .43)))), 4.5)
    for sx in (1, -1): pts(c, [(2, -4), (11, -10), (10, 0)], sx); c.set_source_rgb(*INK); c.fill()
    pts(c, [(0, 2), (2.6, 7), (-2.6, 7)]); c.fill()
    for x in (-2.4, 2.4): c.move_to(x, 11); c.line_to(x, 17); c.set_line_width(1.7); c.stroke()
    c.restore()

def axe(look, horde, col):
    N = 128 * K; s = cairo.ImageSurface(cairo.FORMAT_ARGB32, N, N); c = cairo.Context(s); c.scale(K, K); P = FILL[col]
    if look == 1:
        c.translate(64, 50); c.scale(.93, .93); haft(c, horde, 6, 62)
        for sx in (1, -1): blade(c, P, horde, sx)
        if horde: skull(c, .95)
        else:
            pts(c, [(0, -46), (6, -18), (-6, -18)]); ink(c, AG); gem(c)
    elif look == 2:
        c.translate(54, 63); c.rotate(math.radians(-32)); c.scale(.92, .92); haft(c, horde, -34, 60, 5.5)
        pts(c, [(0, -15), (-24, -7), (-31, 6), (-20, 7), (0, 13)]); ink(c, lin(0, -15, 0, 13, ((0, (.95, .96, 1)), (1, mul(STEEL, .55)))))
        c.save(); c.scale(1.02, 1.12); blade(c, P, horde, 1); c.restore()
        c.translate(2, 0); c.rotate(math.radians(32))
        skull(c, .8, False) if horde else gem(c, .85)
    elif look == 4:                              # just the head: the most color in the space
        c.translate(64, 64); c.scale(.93, 1.08)
        for y in (-1, 1): pts(c, [(0, y * 47), (8, y * 16), (-8, y * 16)]); ink(c, AG if not horde else (.6, .6, .66))
        for sx in (1, -1): blade(c, P, horde, sx)
        skull(c, 1) if horde else gem(c, 1.1)
    else:
        for sd in (-1, 1):
            c.save(); c.translate(64, 74); c.scale(sd, 1); c.rotate(math.radians(33)); c.translate(0, -33); c.scale(.60, .60)
            haft(c, horde, -26, 98, 6); c.scale(1.22, 1.25); blade(c, P, horde, 1); c.restore()
        c.translate(64, 76); skull(c, .72, False) if horde else gem(c, .72)
    a = np.frombuffer(s.get_data(), np.uint8).reshape(N, N, 4).astype(np.float32) / 255; al = a[..., 3]
    rgb = np.where(al[..., None] > 1e-4, a[..., [2, 1, 0]] / np.maximum(al[..., None], 1e-4), 0)
    return Image.fromarray((np.dstack([np.clip(rgb, 0, 1), al]) * 255 + .5).astype(np.uint8), 'RGBA')

if __name__ == "__main__":
    shot, clean, spots, s = scene(sys.argv[1]); OUT = sys.argv[2]
    ground, Q, k, w, h = S.ground(clean, s)
    LK = (1, 2, 3, 4); names = {1: "1  Bold double", 2: "2  Big single blade", 3: "3  Crossed pair", 4: "4  Just the head"}
    T = {l: {c: axe(l, False, c) for c in FILL} for l in LK}; SH = S.fit(S.shield("G"), w, h); base = round(UNITS * S.U)
    def put(l):
        p = ground.copy()
        for x, y, c, _ in spots:
            px = base if c != GRAY else round(base * .8); ic = S.fit(T[l][c], px, px); y -= 1
            if any(abs(x - 37 - (qx + S.CX * k)) < 14 and abs(y - 12 - (qy + S.CY * k)) < 14 for qx, qy, _ in Q): x += 5     # beside a shield: a little farther out
            if c == GRAY: ic.putalpha(ic.getchannel('A').point(lambda v: int(v * .65)))
            p.alpha_composite(ic, (int(round(x - px / 2)), int(round(y - px / 2))))
        for x, y, n in Q: x, y = int(round(x)), int(round(y)); p.alpha_composite(SH, (x, y)); S.numbers(p, x, y, k, n)
        return p.convert('RGB')
    M = {l: put(l) for l in LK}; G = 16; bgc = (11, 14, 22); gold = (255, 176, 0)
    g = 230; f = ImageFont.truetype(FONT, 32); B = Image.new('RGB', (4 * g + 5 * G, 4 * (g + 62) + G), bgc); d = ImageDraw.Draw(B)
    bg0 = ground.crop((int(400 * s), int(660 * s), int(400 * s) + 40, int(660 * s) + 40)).resize((g, g))
    for r, l in enumerate(LK):
        y = r * (g + 62); d.text((G, y + 12), names[l], font=f, fill=gold)
        for i, c in enumerate(FILL): bg = bg0.copy(); bg.alpha_composite(S.fit(T[l][c], g - 10, g - 10), (5, 5)); B.paste(bg.convert('RGB'), (G + i * (g + G), y + 56))
    B.save(os.path.join(OUT, 'alliance_axes_close_up.png'))
    def sheet(box, z, cols, name):
        bx = [int(v * s) for v in box]; bw, bh = int((bx[2] - bx[0]) * z), int((bx[3] - bx[1]) * z); f = ImageFont.truetype(FONT, 28); rows = 4 // cols
        I = Image.new('RGB', (cols * bw + (cols + 1) * G, rows * (bh + 56) + G), bgc); d = ImageDraw.Draw(I)
        for i, l in enumerate(LK):
            x, y = G + (i % cols) * (bw + G), (i // cols) * (bh + 56); d.text((x, y + 12), names[l], font=f, fill=gold)
            im = M[l].crop(bx); I.paste(im if z == 1 else im.resize((bw, bh), Image.LANCZOS), (x, y + 52))
        I.save(os.path.join(OUT, name))
    sheet((232, 262, 672, 918), 1, 4, 'alliance_axes_actual_size.png'); sheet((380, 580, 610, 890), 3, 2, 'alliance_axes_map_zoom.png')
