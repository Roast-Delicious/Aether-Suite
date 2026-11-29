# Hub planner, mockup 1 (Nov 28): how the quest ROUTE shows on the Hub's
# Quests & Mobs page (replaces "Pick a zone"). Four options, drawn at the
# Hub's in-game scale (U px per UI unit) on the user's 23:31 screenshot.
# Example: Soup, level 17, in Ratchet. Numbers are illustrative.
# Run from mock/: python3 route_options.py -> out_route_options.png,
# out_route_A_zoom.png
from PIL import Image, ImageEnhance, ImageDraw
import skins_lib as K
from skins_lib import GOLD, BLUE, NAVY, WHITE, DIM, U, SS

SHOT = '/mnt/user-data/uploads/6c071567-image.png'
PW = 436                       # page column width in UI units (Hub PR - PX + 8)
LIGHT = (190, 196, 210)

ELITE = (215, 140, 255)        # purple, like named mobs in AetherMarks

ROUTE = [
    dict(tag='Now', hub='Ratchet', zone='The Barrens', here=True,
         quests=3, elite=1, ready=1, lv='~0.6 level'),
    dict(tag='Next', hub='Sentinel Hill', zone='Westfall',
         quests=6, elite=0, ready=2, lv='~1.2 levels',
         leg='Boat to Booty Bay, fly to Sentinel Hill', mins='~7 min', cost='1s 80c'),
    dict(tag='Then', hub='Lakeshire', zone='Redridge Mountains',
         quests=8, elite=1, ready=0, lv='~1.5 levels',
         leg='Fly to Lakeshire', mins='~2 min', cost='1s 10c'),
]

def bg(h):
    im = Image.open(SHOT).convert('RGB')
    w = int(PW * U + 40)
    im = im.crop((1250, 150, 1250 + w, 150 + int(h * U + 40)))
    return ImageEnhance.Brightness(im).enhance(0.35)

class Pane:
    def __init__(self, h):
        self.h = h
        self.c = K.Canvas(bg(h))
        self.ox, self.oy = 20, 20
        L, d = self.c.layer()
        d.rounded_rectangle(self.c.P(self.X(-6), self.Y(-6), self.X(PW + 2), self.Y(h - 4)), int(6 * U * SS),
                            fill=(10, 11, 14, 245))
        self.c.over(L)
        self.y = 0
    def X(self, ux): return self.ox + ux * U
    def Y(self, uy): return self.oy + uy * U
    def rect(self, x0, y0, x1, y1, fill=None, outline=None, r=4, a=255, w=1):
        self.c.d.rounded_rectangle(self.c.P(self.X(x0), self.Y(y0), self.X(x1), self.Y(y1)), int(r * U * SS),
                                   fill=(fill + (a,)) if fill else None,
                                   outline=(outline + (255,)) if outline else None, width=w * SS)
    def T(self, ux, uy, s, size, color, w='Regular', anchor='la'):
        self.c.text((self.X(ux), self.Y(uy)), s, size, color, w, anchor)
    def tw(self, s, size, w='Regular'):
        return self.c.d.textlength(s, font=K.F(size, w)) / SS / U
    def band(self, s, right='AetherLedger'):
        self.c.header((self.X(-4), self.Y(self.y), self.X(PW - 8), self.Y(self.y + 20)), s, minus=False)
        self.T(PW - 12, self.y + 10, right, 12.5, (150, 156, 170), 'Regular', 'rm')
        self.y += 28
    def button(self, x, y, label, w=None, h=22, gold=False):
        w = w or self.tw(label, 15, 'SemiBold') + 24
        self.rect(x, y, x + w, y + h, fill=NAVY, outline=GOLD if gold else BLUE, r=5)
        self.T(x + w / 2, y + h / 2, label, 15, GOLD if gold else WHITE, 'SemiBold', 'mm')
        return w
    def summary(self, x, y, s, size=14):
        """quests / elite / ready / levels, elite in its own color"""
        parts = [(f"{s['quests']} quests", LIGHT)]
        if s['elite']: parts.append((f"{s['elite']} elite", ELITE))
        if s['ready']: parts.append((f"{s['ready']} to turn in", BLUE))
        parts.append((s['lv'], LIGHT))
        for i, (t, col) in enumerate(parts):
            if i:
                self.T(x, y, '·', size, DIM, 'Regular', 'lm'); x += self.tw('·', size) + 5
            self.T(x, y, t, size, col, 'Regular', 'lm'); x += self.tw(t, size) + 5
    def done(self): return self.c.done()

# ---------- A: vertical route (stepper) ----------
def option_A():
    p = Pane(232)
    p.band('Your route')
    x0 = 4
    for i, s in enumerate(ROUTE):
        cy = p.y + 10
        if i < len(ROUTE) - 1:                          # line to the next step
            p.rect(x0 + 8, cy + 8, x0 + 10, cy + 62, fill=(46, 104, 160), r=1)
        now = s.get('here')
        p.rect(x0 + 1, cy - 8, x0 + 17, cy + 8, fill=NAVY, outline=GOLD if now else BLUE, r=8, w=2 if now else 1)
        p.T(x0 + 9, cy, str(i + 1), 12.5, GOLD if now else WHITE, 'Bold', 'mm')
        tx = x0 + 26
        p.T(tx, cy, s['tag'] + ':', 15, DIM, 'Regular', 'lm')
        nx = tx + p.tw(s['tag'] + ':', 15) + 6
        p.T(nx, cy, s['hub'], 15.5, GOLD if now else WHITE, 'SemiBold', 'lm')
        zx = nx + p.tw(s['hub'], 15.5, 'SemiBold') + 6
        p.T(zx, cy, s['zone'] + ("  (you're here)" if now else ''), 14, DIM, 'Regular', 'lm')
        p.summary(tx, cy + 19, s)
        if i == 1: p.button(PW - 70, cy - 11, 'Go', w=56)
        if i < len(ROUTE) - 1:
            n = ROUTE[i + 1]
            p.T(tx, cy + 40, '›  ' + n['leg'], 13.5, (140, 170, 210), 'Regular', 'lm')
            lx = tx + p.tw('›  ' + n['leg'], 13.5) + 8
            p.T(lx, cy + 40, n['mins'] + ', ' + n['cost'], 13.5, DIM, 'Regular', 'lm')
        p.y += 62
    p.y -= 4
    p.button(4, p.y, 'Plan Again')
    p.T(PW - 12, p.y + 11, 'Levels are estimates', 12.5, DIM, 'Regular', 'rm')
    return p.done()

# ---------- B: route as a chain of pills, details below ----------
def option_B():
    p = Pane(176)
    p.band('Your route')
    x = 4; sel = 1
    for i, s in enumerate(ROUTE):
        w = p.tw(s['hub'], 15, 'SemiBold') + 26
        on = i == sel
        p.rect(x, p.y, x + w, p.y + 24, fill=NAVY, outline=GOLD if on else BLUE, r=12, w=2 if on else 1)
        p.T(x + w / 2, p.y + 12, s['hub'], 15, GOLD if on else WHITE, 'SemiBold', 'mm')
        x += w
        if i < len(ROUTE) - 1:
            p.c.tri(p.X(x + 10), p.Y(p.y + 12), 4, BLUE, 'right'); x += 20
    p.y += 34
    s = ROUTE[sel]
    p.T(4, p.y + 8, f"{s['tag']}: {s['hub']}, {s['zone']}", 15, WHITE, 'SemiBold', 'lm')
    p.summary(4, p.y + 28, s)
    p.T(4, p.y + 48, s['leg'] + '  ·  ' + s['mins'] + ', ' + s['cost'], 13.5, (140, 170, 210), 'Regular', 'lm')
    p.button(PW - 70, p.y - 2, 'Go', w=56)
    p.y += 66
    p.button(4, p.y, 'Plan Again')
    return p.done()

# ---------- C: today's three rows, one per hub ----------
def option_C():
    p = Pane(176)
    p.band('Your route')
    for i, s in enumerate(ROUTE):
        now = s.get('here'); w = PW - 84
        p.rect(4, p.y, 4 + w, p.y + 36, fill=NAVY, outline=GOLD if i == 0 else BLUE, r=5)
        p.T(12, p.y + 11, f"{s['tag']}: {s['hub']}", 15, GOLD if now else WHITE, 'SemiBold', 'lm')
        p.T(12 + p.tw(f"{s['tag']}: {s['hub']}", 15, 'SemiBold') + 8, p.y + 11, s['zone'], 13.5, DIM, 'Regular', 'lm')
        p.summary(12, p.y + 27, s, 13)
        if not now: p.button(10 + w, p.y + 7, 'Go', w=60)
        p.y += 40
    p.y += 2
    p.T(4, p.y + 8, 'Travel: boat + fly (~7 min, 1s 80c), then fly (~2 min).', 13.5, (140, 170, 210), 'Regular', 'lm')
    return p.done()

# ---------- D: one-line route + details table ----------
def option_D():
    p = Pane(176)
    p.band('Your route')
    x = 4
    for i, s in enumerate(ROUTE):
        p.T(x, p.y + 8, s['hub'], 15.5, GOLD if s.get('here') else WHITE, 'SemiBold', 'lm')
        x += p.tw(s['hub'], 15.5, 'SemiBold') + 6
        if i < len(ROUTE) - 1:
            leg = ' boat + fly ' if i == 0 else ' fly '
            p.T(x, p.y + 8, '→' + leg + '→', 13.5, (140, 170, 210), 'Regular', 'lm')
            x += p.tw('→' + leg + '→', 13.5) + 6
    p.y += 24
    for i, s in enumerate(ROUTE):
        yy = p.y + 10 + i * 20
        p.T(4, yy, s['hub'], 14.5, LIGHT, 'Regular', 'lm')
        p.summary(124, yy, s, 13.5)
    p.y += 68
    p.button(4, p.y, 'Go to Sentinel Hill')
    p.button(170, p.y, 'Plan Again')
    return p.done()

def label(im, s, sub):
    out = Image.new('RGB', (im.width, im.height + 44), (24, 26, 32))
    out.paste(im, (0, 44))
    c =K.Canvas(out.crop((0, 0, out.width, 44)))
    c.text((12, 6), s, 17, GOLD, 'SemiBold')
    c.text((12, 26), sub, 12.5, (175, 180, 192))
    out.paste(c.done(), (0, 0))
    return out

if __name__ == '__main__':
    opts = [(option_A(), 'A  Route steps (recommended)', 'Numbered stops on a line; travel between them; Go on the next stop'),
            (option_B(), 'B  Pill chain', 'Hubs in one row; click one to see its details below'),
            (option_C(), 'C  Rows like today', 'One row per hub with Now / Next / Then; travel in one line'),
            (option_D(), 'D  One-line route', 'Route in a single line, details table, one Go button')]
    ims = [label(*o) for o in opts]
    W = max(i.width for i in ims); g = 14
    col0 = ims[0].height + g + ims[2].height
    col1 = ims[1].height + g + ims[3].height
    sheet = Image.new('RGB', (2 * W + 3 * g, max(col0, col1) + 2 * g), (14, 15, 18))
    sheet.paste(ims[0], (g, g)); sheet.paste(ims[2], (g, g + ims[0].height + g))
    sheet.paste(ims[1], (2 * g + W, g)); sheet.paste(ims[3], (2 * g + W, g + ims[1].height + g))
    sheet.save('out_route_options.png')
    a = opts[0][0]
    a.resize((a.width * 2, a.height * 2), Image.LANCZOS).save('out_route_A_zoom.png')
    print(sheet.size)
