# Level and threat badge options, drawn as vector art (user Dec 22 05:09:
# "not crazy about the coin icons with numbers and the threat indicator on
# the right. Open to high res suggestions"). Drawn on the user's own clip
# (04:07, 23 s) with the current coins and threat badge painted out.
#   python3 mock/badges_hires.py <frame.png> <outdir>
import math, sys, os
import numpy as np, cv2, cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', 'AetherHub', 'Media', 'Fonts', 'FiraSans-Bold.ttf')
FRAME, OUT = sys.argv[1], sys.argv[2]
X0, Y0, W, H = 790, 1000, 760, 260            # crop of the user's frame
ZOOM = 3

# measured on the frame (full-frame px)
RINGS = {   # name: (cx, cy, R, level, con color, is target)
    'player': (844.4, 1083.5, 47, 33, None, False),
    'target': (1458.4, 1083.5, 47, 30, (0.25, 0.85, 0.25), True),
    'pet':    (895.9, 1196, 33, 33, None, False),
    'tot':    (1404.3, 1196, 33, 33, None, False),
}
LEVEL_AT = {'player': (844.4, 1130.3), 'target': (1458.4, 1130.7), 'pet': (895.9, 1228.9), 'tot': (1404.3, 1227.8)}
THREAT_AT = (1484.0, 1040.6)
GOLD = (0.96, 0.78, 0.33); GOLD_D = (0.55, 0.38, 0.10); NAVY = (0.035, 0.055, 0.10); BLUE = (0.30, 0.62, 0.95)
THREAT = {'low': (0.62, 0.64, 0.68), 'rising': (1.0, 0.82, 0.20), 'pulling': (1.0, 0.50, 0.12), 'tanking': (0.95, 0.16, 0.14)}


def painted_out(frame):
    m = np.zeros(frame.shape[:2], np.uint8)
    for (x, y) in LEVEL_AT.values():
        cv2.circle(m, (int(round(x)), int(round(y))), 14, 255, -1)
    cv2.circle(m, (int(round(THREAT_AT[0])), int(round(THREAT_AT[1]))), 23, 255, -1)
    return cv2.inpaint(frame, m, 6, cv2.INPAINT_TELEA)


class Canvas:
    """cairo for shapes, PIL for the Fira text, at scale s, in crop coords"""
    def __init__(self, base, s):
        self.s = s
        self.base = base
        self.surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, base.width, base.height)
        self.c = cairo.Context(self.surf)
        self.c.scale(s, s); self.c.translate(-X0, -Y0)
        self.text = []

    def label(self, x, y, txt, size, rgb, shadow=True, weight=FONT):
        self.text.append((x, y, txt, size, rgb, shadow, weight))

    def done(self):
        self.surf.flush()
        a = np.ndarray((self.surf.get_height(), self.surf.get_width(), 4), np.uint8, self.surf.get_data()).copy()
        b, g, r, al = [a[..., i].astype(np.float32) for i in range(4)]
        al1 = np.maximum(al, 1) / 255.0
        rgba = np.dstack([r / al1, g / al1, b / al1, al]).clip(0, 255).astype(np.uint8)
        out = Image.alpha_composite(self.base.convert('RGBA'), Image.fromarray(rgba, 'RGBA'))
        d = ImageDraw.Draw(out)
        for (x, y, txt, size, rgb, shadow, weight) in self.text:
            f = ImageFont.truetype(weight, max(6, int(round(size * self.s))))
            px, py = (x - X0) * self.s, (y - Y0) * self.s
            col = tuple(int(v * 255) for v in rgb)
            if shadow:
                d.text((px + 0.6 * self.s, py + 0.8 * self.s), txt, font=f, fill=(0, 0, 0, 200), anchor='mm')
            d.text((px, py), txt, font=f, fill=col, anchor='mm')
        return out.convert('RGB')


def lin(c, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for t, col in stops:
        g.add_color_stop_rgba(t, *(col + (1,) if len(col) == 3 else col))
    return g


def gold_metal(y0, y1):
    return lin(None, 0, y0, 0, y1, [(0, (1.0, 0.93, 0.62)), (0.45, GOLD), (1, GOLD_D)])


# ---------- option A: dark gem with a fine gold bezel -------------------------
def A_level(cv, k, x, y):
    c = cv.c; r = 10.5
    c.arc(x, y + 0.6, r + 1.2, 0, 2 * math.pi); c.set_source_rgba(0, 0, 0, 0.55); c.fill()
    c.arc(x, y, r, 0, 2 * math.pi); c.set_source(gold_metal(y - r, y + r)); c.fill()
    g = cairo.RadialGradient(x - 3, y - 4, 1, x, y, r - 1.6)
    g.add_color_stop_rgb(0, 0.16, 0.22, 0.36); g.add_color_stop_rgb(1, *NAVY)
    c.arc(x, y, r - 1.6, 0, 2 * math.pi); c.set_source(g); c.fill()
    c.arc(x, y - 0.3, r - 2.6, math.pi * 1.1, math.pi * 1.9); c.set_line_width(0.7); c.set_source_rgba(1, 1, 1, 0.18); c.stroke()
    con = RINGS[k][4]
    cv.label(x, y + 0.4, str(RINGS[k][3]), 10.5, con or (1.0, 0.86, 0.45))


def A_threat(cv, pct, state, x, y):
    c = cv.c; r = 13; col = THREAT[state]
    c.arc(x, y + 0.6, r + 1.4, 0, 2 * math.pi); c.set_source_rgba(0, 0, 0, 0.55); c.fill()
    c.arc(x, y, r, 0, 2 * math.pi); c.set_source(gold_metal(y - r, y + r)); c.fill()
    c.arc(x, y, r - 1.7, 0, 2 * math.pi); c.set_source_rgb(*NAVY); c.fill()
    # threat as a ring gauge inside the bezel
    c.set_line_width(2.4); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.arc(x, y, r - 3.4, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.10); c.stroke()
    c.arc(x, y, r - 3.4, -math.pi / 2, -math.pi / 2 + 2 * math.pi * min(pct, 100) / 100); c.set_source_rgb(*col); c.stroke()
    cv.label(x, y + 0.3, str(pct), 8.5 if pct < 100 else 7.6, (1, 1, 1))


# ---------- option B: tab on the ring + threat arc hugging the ring ------------
def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()


def B_level(cv, k, x, y):
    c = cv.c; w, h = 24, 14; y = y - 1
    rrect(c, x - w / 2 - 0.5, y - h / 2 + 0.8, w + 1, h + 1, 5); c.set_source_rgba(0, 0, 0, 0.55); c.fill()
    rrect(c, x - w / 2, y - h / 2, w, h, 4.5); c.set_source(lin(None, 0, y - h / 2, 0, y + h / 2, [(0, (0.10, 0.15, 0.26)), (1, NAVY)])); c.fill()
    rrect(c, x - w / 2 + 0.5, y - h / 2 + 0.5, w - 1, h - 1, 4); c.set_line_width(1.1); c.set_source(gold_metal(y - h / 2, y + h / 2)); c.stroke()
    con = RINGS[k][4]
    cv.label(x, y + 0.3, str(RINGS[k][3]), 9.5, con or (1.0, 0.88, 0.50))


def B_threat(cv, pct, state, ring='target', x=None, y=None):
    c = cv.c; cx, cy, R = RINGS[ring][:3]; col = THREAT[state]
    if x is not None:                                   # legend: a small ring
        cx, cy, R = x - 6, y + 8, 14
        c.arc(cx, cy, R - 2, 0, 2 * math.pi); c.set_source_rgba(0.1, 0.12, 0.16, 1); c.fill()
    rr = R + 4.5; a0, a1 = -math.pi * 0.56, -math.pi * 0.06      # top to the upper right
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_width(4.6); c.arc(cx, cy, rr, a0, a1); c.set_source_rgba(0, 0, 0, 0.6); c.stroke()
    c.set_line_width(3.0); c.arc(cx, cy, rr, a0, a1); c.set_source_rgba(1, 1, 1, 0.12); c.stroke()
    e = a0 + (a1 - a0) * min(pct, 100) / 100
    if pct > 0:
        c.set_line_width(3.0); c.arc(cx, cy, rr, a0, e); c.set_source_rgb(*col); c.stroke()
        if state == 'tanking':
            c.set_line_width(7); c.arc(cx, cy, rr, a0, e); c.set_source_rgba(*col, 0.22); c.stroke()
    tx, ty = cx + (rr + 9) * math.cos(a1 + 0.05), cy + (rr + 9) * math.sin(a1 + 0.05)
    cv.label(tx + 4, ty, '%d%%' % pct, 8.5, col)


# ---------- option C: plaque set into the ring, threat as a halo ----------------
def C_level(cv, k, x, y):
    c = cv.c; cx, cy, R = RINGS[k][:3]; yb = cy + R
    w, h = 22, 12
    c.save()
    rrect(c, cx - w / 2, yb - h / 2, w, h, 6); c.set_source_rgba(0, 0, 0, 0.6); c.set_line_width(3); c.stroke_preserve()
    c.set_source(lin(None, 0, yb - h / 2, 0, yb + h / 2, [(0, (0.12, 0.16, 0.24)), (1, (0.03, 0.04, 0.07))])); c.fill()
    c.restore()
    con = RINGS[k][4]
    cv.label(cx, yb + 0.2, str(RINGS[k][3]), 9, con or GOLD)


def C_threat(cv, pct, state, ring='target', x=None, y=None):
    c = cv.c; col = THREAT[state]
    if x is not None:
        cx, cy, R = x - 6, y + 8, 12
        c.arc(cx, cy, R, 0, 2 * math.pi); c.set_source_rgba(0.1, 0.12, 0.16, 1); c.fill()
    else:
        cx, cy, R = RINGS[ring][:3]
    strength = 0.35 + 0.65 * min(pct, 100) / 100
    for w, a in ((12, 0.10), (8, 0.18), (4.5, 0.35)):
        c.set_line_width(w); c.arc(cx, cy, R + 2.5, 0, 2 * math.pi); c.set_source_rgba(*col, a * strength); c.stroke()
    c.set_line_width(1.6); c.arc(cx, cy, R + 1.2, 0, 2 * math.pi); c.set_source_rgba(*col, 0.9 * strength); c.stroke()
    a = -math.pi * 0.25
    cv.label(cx + (R + 12) * math.cos(a) + 2, cy + (R + 12) * math.sin(a) - 2, str(pct), 9, col)


# ---------- option D: hex crest, threat hex filling like the bars -----------------
def hexpath(c, x, y, r, rot=0):
    for i in range(6):
        a = rot + math.pi / 6 + i * math.pi / 3
        (c.move_to if i == 0 else c.line_to)(x + r * math.cos(a), y + r * math.sin(a))
    c.close_path()


def D_level(cv, k, x, y):
    c = cv.c; r = 11.5
    hexpath(c, x, y + 0.8, r + 1.2); c.set_source_rgba(0, 0, 0, 0.55); c.fill()
    hexpath(c, x, y, r); c.set_source(lin(None, 0, y - r, 0, y + r, [(0, (0.55, 0.78, 1.0)), (0.5, BLUE), (1, (0.08, 0.22, 0.45))])); c.fill()
    hexpath(c, x, y, r - 1.8); c.set_source(lin(None, 0, y - r, 0, y + r, [(0, (0.13, 0.17, 0.27)), (1, NAVY)])); c.fill()
    con = RINGS[k][4]
    cv.label(x, y + 0.4, str(RINGS[k][3]), 10, con or (1.0, 0.86, 0.45))


def D_threat(cv, pct, state, x, y):
    c = cv.c; r = 13.5; col = THREAT[state]
    hexpath(c, x, y + 0.8, r + 1.2); c.set_source_rgba(0, 0, 0, 0.55); c.fill()
    hexpath(c, x, y, r); c.set_source(lin(None, 0, y - r, 0, y + r, [(0, (0.55, 0.78, 1.0)), (0.5, BLUE), (1, (0.08, 0.22, 0.45))])); c.fill()
    hexpath(c, x, y, r - 1.8); c.set_source_rgb(*NAVY); c.fill()
    c.save(); hexpath(c, x, y, r - 1.8); c.clip()
    top = y + (r - 1.8) - 2 * (r - 1.8) * min(pct, 100) / 100
    c.rectangle(x - r, top, 2 * r, 2 * r); c.set_source(lin(None, 0, top, 0, y + r, [(0, tuple(min(1, v * 1.25) for v in col)), (1, tuple(v * 0.45 for v in col))])); c.fill()
    c.move_to(x - r, top); c.line_to(x + r, top); c.set_line_width(0.8); c.set_source_rgba(1, 1, 1, 0.55); c.stroke()
    c.restore()
    cv.label(x, y + 0.3, str(pct), 8.6 if pct < 100 else 7.8, (1, 1, 1))


# Option D with the tanking red taken from the blood (user 05:24: "can the
# red match the color of blood?"). D1: the blood's own colors, sampled from
# liq_blood_full.tga (body ~(62,7,5), lit edge up to (255,28,24)). D2: the
# blood art itself inside the hex (the same texture the health bar uses).
BLOOD_TGA = os.path.join(HERE, '..', 'AetherHub', 'Media', 'liq_blood_full.tga')


def blood_fill(c, x, y, r, top, mode):
    if mode == 'colors':
        g = lin(None, 0, top, 0, y + r, [(0, (0.62, 0.07, 0.06)), (0.18, (0.40, 0.04, 0.03)), (1, (0.16, 0.02, 0.015))])
        c.rectangle(x - r, top, 2 * r, 2 * r); c.set_source(g); c.fill()
    else:
        im = Image.open(BLOOD_TGA).convert('RGBA').crop((40, 0, 104, 16)).resize((64, 32), Image.BICUBIC)
        a = np.asarray(im).copy(); a[..., 3] = 255
        bgra = np.ascontiguousarray(a[..., [2, 1, 0, 3]])
        src = cairo.ImageSurface.create_for_data(bytearray(bgra.tobytes()), cairo.FORMAT_ARGB32, 64, 32, 64 * 4)
        c.save(); c.translate(x - r, top); c.scale(2 * r / 64, (y + r - top) / 32 if y + r > top else 1)
        c.set_source_surface(src, 0, 0); c.get_source().set_filter(cairo.FILTER_BEST); c.paint(); c.restore()
    c.move_to(x - r, top); c.line_to(x + r, top); c.set_line_width(0.9); c.set_source_rgba(1.0, 0.11, 0.09, 0.95); c.stroke()


def Dblood_threat(mode):
    def th(cv, pct, state, x, y):
        if state != 'tanking':
            return D_threat(cv, pct, state, x, y)
        c = cv.c; r = 13.5
        hexpath(c, x, y + 0.8, r + 1.2); c.set_source_rgba(0, 0, 0, 0.55); c.fill()
        hexpath(c, x, y, r); c.set_source(lin(None, 0, y - r, 0, y + r, [(0, (0.55, 0.78, 1.0)), (0.5, BLUE), (1, (0.08, 0.22, 0.45))])); c.fill()
        hexpath(c, x, y, r - 1.8); c.set_source_rgb(*NAVY); c.fill()
        c.save(); hexpath(c, x, y, r - 1.8); c.clip()
        top = y + (r - 1.8) - 2 * (r - 1.8) * min(pct, 100) / 100 + 1.2
        blood_fill(c, x, y, r, top, mode)
        c.restore()
        cv.label(x, y + 0.3, str(pct), 8.6 if pct < 100 else 7.8, (1, 1, 1))
    return th


# E (user 05:55: "can the border of the threat icon match the mob circle?
# should the level icon match the circle as well?"): D1, with the target's
# level hex and threat hex rimmed in the ring's own color (the mob's con
# color, measured green on the clip ~(74,213,69)). The level number goes
# gold like everyone else's, since the rim now carries the color.
CON = {'gray': (0.62, 0.62, 0.62), 'green': (0.29, 0.84, 0.27), 'yellow': (1.0, 0.9, 0.15),
       'orange': (1.0, 0.55, 0.20), 'red': (1.0, 0.20, 0.16)}


def rim_of(col):
    hi = tuple(v + (1 - v) * 0.5 for v in col); lo = tuple(v * 0.32 for v in col)
    return lambda y0, y1: lin(None, 0, y0, 0, y1, [(0, hi), (0.5, col), (1, lo)])


def hexbadge(cv, x, y, r, rim):
    c = cv.c
    hexpath(c, x, y + 0.8, r + 1.2); c.set_source_rgba(0, 0, 0, 0.55); c.fill()
    hexpath(c, x, y, r); c.set_source(rim(y - r, y + r)); c.fill()
    hexpath(c, x, y, r - 1.8); c.set_source(lin(None, 0, y - r, 0, y + r, [(0, (0.13, 0.17, 0.27)), (1, NAVY)])); c.fill()


BLUE_RIM = lambda y0, y1: lin(None, 0, y0, 0, y1, [(0, (0.55, 0.78, 1.0)), (0.5, BLUE), (1, (0.08, 0.22, 0.45))])
E_CON = {'col': CON['green']}


def E_level(cv, k, x, y, con=None):
    col = con or (E_CON['col'] if RINGS[k][5] else None)
    hexbadge(cv, x, y, 11.5, rim_of(col) if col else BLUE_RIM)
    cv.label(x, y + 0.4, str(RINGS[k][3]), 10, (1.0, 0.86, 0.45))


def E_threat(cv, pct, state, x, y, con=None):
    c = cv.c; r = 13.5; col = THREAT[state]
    hexbadge(cv, x, y, r, rim_of(con or E_CON['col']))
    c.save(); hexpath(c, x, y, r - 1.8); c.clip()
    top = y + (r - 1.8) - 2 * (r - 1.8) * min(pct, 100) / 100 + 1.2
    if state == 'tanking':
        blood_fill(c, x, y, r, top, 'colors')
    else:
        c.rectangle(x - r, top, 2 * r, 2 * r); c.set_source(lin(None, 0, top, 0, y + r, [(0, tuple(min(1, v * 1.25) for v in col)), (1, tuple(v * 0.45 for v in col))])); c.fill()
        c.move_to(x - r, top); c.line_to(x + r, top); c.set_line_width(0.8); c.set_source_rgba(1, 1, 1, 0.55); c.stroke()
    c.restore()
    cv.label(x, y + 0.3, str(pct), 8.6 if pct < 100 else 7.8, (1, 1, 1))


def con_strip(s):
    """the target at each con color: ring, level hex, threat hex (100)"""
    global X0, Y0
    bg = Image.new('RGB', (330 * s, 90 * s), (22, 26, 22))
    keep = X0, Y0; X0, Y0 = 0, 0
    cv = Canvas(bg, s); c = cv.c
    for i, (nm, col) in enumerate(CON.items()):
        cx, cy, R = 34 + i * 64, 42, 24
        c.arc(cx, cy, R - 3, 0, 2 * math.pi); c.set_source_rgb(0.08, 0.10, 0.14); c.fill()
        c.arc(cx, cy, R, 0, 2 * math.pi); c.set_line_width(2.2); c.set_source_rgb(*col); c.stroke()
        RINGS['_'] = (cx, cy, R, 30, col, True)
        E_level(cv, '_', cx, cy + R, con=col)
        E_threat(cv, 100, 'tanking', cx + R * 0.55, cy - R * 0.85, con=col)
    out = cv.done(); X0, Y0 = keep
    return out


OPTIONS = {
    'A': ('Gem: navy face, fine gold bezel; threat as a gauge ring in the gem', A_level, A_threat, 'badge'),
    'B': ('Tab: level on a small tab; threat as an arc hugging the ring', B_level, B_threat, 'arc'),
    'C': ('Set in: level plaque in the ring; threat as a glow round the ring', C_level, C_threat, 'arc'),
    'D': ('Hex crest: blue-rimmed hex; threat hex fills like the bars', D_level, D_threat, 'badge'),
    'D1': ('Hex, tanking red in the blood\'s own colors', D_level, Dblood_threat('colors'), 'badge'),
    'D2': ('Hex, tanking fill is the blood art itself', D_level, Dblood_threat('art'), 'badge'),
    'E': ('Hex, blood red, target rims in the ring\'s color', E_level, E_threat, 'badge'),
}
STATES = [(42, 'low'), (80, 'rising'), (96, 'pulling'), (100, 'tanking')]


def render(base_full, key, s):
    name, lv, th, kind = OPTIONS[key]
    crop = base_full.crop((X0, Y0, X0 + W, Y0 + H))
    if s != 1:
        crop = crop.resize((W * s, H * s), Image.LANCZOS)
    cv = Canvas(crop, s)
    if kind == 'arc':
        th(cv, 100, 'tanking')
    else:
        th(cv, 100, 'tanking', *THREAT_AT)
    for k, (x, y) in LEVEL_AT.items():
        lv(cv, k, x, y)
    return cv.done()


def legend(key, s):
    name, lv, th, kind = OPTIONS[key]
    bg = Image.new('RGB', (250 * s, 46 * s), (22, 26, 22))
    global X0, Y0
    keep = X0, Y0; X0, Y0 = 0, 0
    cv = Canvas(bg, s)
    for i, (p, st) in enumerate(STATES):
        th(cv, p, st, x=26 + i * 58, y=20)
    out = cv.done(); X0, Y0 = keep
    return out


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    fr = cv2.imread(FRAME)
    base = Image.fromarray(painted_out(fr)[:, :, ::-1])
    cur = Image.fromarray(fr[:, :, ::-1])
    hdr = ImageFont.truetype(FONT, 26)
    for key in OPTIONS:
        z = render(base, key, ZOOM); a = render(base, key, 1); lg = legend(key, ZOOM)
        sheet = Image.new('RGB', (z.width, 50 + z.height + 20 + max(a.height, lg.height) + 20), (14, 16, 20))
        d = ImageDraw.Draw(sheet)
        d.text((16, 10), '%s  %s' % (key, OPTIONS[key][0]), font=hdr, fill=(250, 214, 110))
        sheet.paste(z, (0, 50))
        y = 50 + z.height + 20
        sheet.paste(a, (16, y)); sheet.paste(lg, (z.width - lg.width - 16, y))
        f2 = ImageFont.truetype(FONT, 18)
        d.text((16, y - 18), 'actual size', font=f2, fill=(180, 180, 180))
        d.text((z.width - lg.width - 16, y - 18), 'threat: 42 / 80 / 96 / 100 (3x)', font=f2, fill=(180, 180, 180))
        if key == 'E':
            cs = con_strip(ZOOM)
            ext = Image.new('RGB', (sheet.width, sheet.height + cs.height + 40), (14, 16, 20))
            ext.paste(sheet, (0, 0)); ext.paste(cs, (16, sheet.height + 30))
            ImageDraw.Draw(ext).text((16, sheet.height + 6), 'the target at each con color: gray / green / yellow / orange / red (3x)', font=f2, fill=(180, 180, 180))
            sheet = ext
        sheet.save(os.path.join(OUT, 'badges_%s.png' % key))
    cur.crop((X0, Y0, X0 + W, Y0 + H)).resize((W * ZOOM, H * ZOOM), Image.LANCZOS).save(os.path.join(OUT, 'badges_now.png'))
    print('ok')
