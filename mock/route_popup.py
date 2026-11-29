# Hub planner, mockup 2 (Nov 28): the suggestion popup (AetherLedgerNotice)
# offering the route, in the chosen Hub look A (route steps). Three
# options on the user's 23:31 screenshot, at the Hub mock scale (U).
# Run from mock/: python3 route_popup.py -> out_route_popup.png,
# out_route_popup_P1_zoom.png
from PIL import Image, ImageEnhance
import skins_lib as K
from skins_lib import GOLD, BLUE, NAVY, WHITE, DIM, U, SS
from route_options import ROUTE, LIGHT, ELITE

SHOT = '/mnt/user-data/uploads/6c071567-image.png'
PWU = 360                      # popup width, UI units (today's notice is 360)
TRAVEL = (140, 170, 210)

class Pop:
    def __init__(self, hu):
        self.hu = hu
        w, h = int(PWU * U + 120), int(hu * U + 90)
        im = Image.open(SHOT).convert('RGB').crop((1650 - w // 2, 0, 1650 + w // 2, h))
        self.c = K.Canvas(ImageEnhance.Brightness(im).enhance(0.9))
        self.ox, self.oy = 60, 50
        self.c.window((self.X(0), self.Y(0), self.X(PWU), self.Y(hu)), None, strip=24, chevrons='t', chev3d=True)
        self.T(12, 12, 'AetherLedger', 15.5, BLUE, 'SemiBold', 'lm')
        self.T(12 + self.tw('AetherLedger', 15.5, 'SemiBold') + 8, 12, 'Your quest route', 14, DIM, 'Regular', 'lm')
        self.c.close(self.X(PWU - 14), self.Y(12))
    def X(self, ux): return self.ox + ux * U
    def Y(self, uy): return self.oy + uy * U
    def rect(self, x0, y0, x1, y1, fill=None, outline=None, r=4, w=1):
        self.c.d.rounded_rectangle(self.c.P(self.X(x0), self.Y(y0), self.X(x1), self.Y(y1)), int(r * U * SS),
                                   fill=(fill + (255,)) if fill else None,
                                   outline=(outline + (255,)) if outline else None, width=w * SS)
    def T(self, ux, uy, s, size, color, w='Regular', anchor='la'):
        self.c.text((self.X(ux), self.Y(uy)), s, size, color, w, anchor)
    def tw(self, s, size, w='Regular'): return self.c.d.textlength(s, font=K.F(size, w)) / SS / U
    def button(self, x, y, label, w=None, right=False):
        w = w or self.tw(label, 15, 'SemiBold') + 24
        if right: x = x - w
        self.rect(x, y, x + w, y + 22, fill=NAVY, outline=BLUE, r=5)
        self.T(x + w / 2, y + 11, label, 15, WHITE, 'SemiBold', 'mm')
        return x
    def summary(self, x, y, s, size=13.5):
        parts = [(f"{s['quests']} quests", LIGHT)]
        if s['elite']: parts.append((f"{s['elite']} elite", ELITE))
        if s['ready']: parts.append((f"{s['ready']} to turn in", BLUE))
        parts.append((s['lv'], LIGHT))
        for i, (t, col) in enumerate(parts):
            if i: self.T(x, y, '·', size, DIM, 'Regular', 'lm'); x += self.tw('·', size) + 4
            self.T(x, y, t, size, col, 'Regular', 'lm'); x += self.tw(t, size) + 4
    def footer(self):
        y = self.hu - 32
        self.button(12, y, 'Not now')
        x = self.button(PWU - 12, y, 'Go to Sentinel Hill', right=True)
        self.button(x - 6, y, 'Show Route', right=True)
    def done(self): return self.c.done()

def P1():          # mini route steps, like the Hub (recommended)
    p = Pop(184)
    p.T(12, 38, "Ratchet is nearly done for your level. Your route:", 14, WHITE, 'Regular', 'lm')
    y = 60
    for i, s in enumerate(ROUTE):
        now = s.get('here')
        if i < len(ROUTE) - 1: p.rect(19, y + 7, 21, y + 34, fill=(46, 104, 160), r=1)
        p.rect(13, y - 7, 27, y + 7, fill=NAVY, outline=GOLD if now else BLUE, r=7, w=2 if now else 1)
        p.T(20, y, str(i + 1), 11.5, GOLD if now else WHITE, 'Bold', 'mm')
        p.T(34, y, s['hub'], 15, GOLD if now else WHITE, 'SemiBold', 'lm')
        x = 34 + p.tw(s['hub'], 15, 'SemiBold') + 8
        p.summary(x, y, s, 13)
        if i < len(ROUTE) - 1:
            n = ROUTE[i + 1]
            p.T(34, y + 17, '›  ' + n['leg'] + ',  ' + n['mins'], 12.5, TRAVEL, 'Regular', 'lm')
        y += 34
    p.footer()
    return p.done()

def P2():          # next stop only, the rest as a hint
    p = Pop(150)
    p.T(12, 38, "Ratchet is nearly done for your level.", 14, WHITE, 'Regular', 'lm')
    s = ROUTE[1]
    p.T(12, 60, 'Next:', 14, DIM, 'Regular', 'lm')
    p.T(12 + p.tw('Next:', 14) + 6, 60, f"{s['hub']}, {s['zone']}", 15, WHITE, 'SemiBold', 'lm')
    p.summary(12, 79, s)
    p.T(12, 97, '›  ' + s['leg'] + ',  ' + s['mins'] + ', ' + s['cost'], 12.5, TRAVEL, 'Regular', 'lm')
    p.T(PWU - 12, 79, 'then Lakeshire', 13, DIM, 'Regular', 'rm')
    p.footer()
    return p.done()

def P3():          # the route in one line
    p = Pop(120)
    p.T(12, 38, "Ratchet is nearly done for your level. Your route:", 14, WHITE, 'Regular', 'lm')
    x = 12
    for i, s in enumerate(ROUTE):
        p.T(x, 62, s['hub'], 15, GOLD if s.get('here') else WHITE, 'SemiBold', 'lm')
        x += p.tw(s['hub'], 15, 'SemiBold') + 6
        if i < len(ROUTE) - 1:
            leg = '→ boat + fly →' if i == 0 else '→ fly →'
            p.T(x, 62, leg, 13, TRAVEL, 'Regular', 'lm'); x += p.tw(leg, 13) + 6
    p.footer()
    return p.done()

def label(im, s, sub):
    out = Image.new('RGB', (im.width, im.height + 44), (24, 26, 32)); out.paste(im, (0, 44))
    c = K.Canvas(out.crop((0, 0, out.width, 44)))
    c.text((12, 6), s, 17, GOLD, 'SemiBold'); c.text((12, 26), sub, 12.5, (175, 180, 192))
    out.paste(c.done(), (0, 0)); return out

if __name__ == '__main__':
    p1 = P1()
    ims = [label(p1, 'P1  Mini route steps (recommended)', 'Same look as the Hub, one line per stop, travel under each'),
           label(P2(), 'P2  Next stop only', 'Details for the next hub; the rest as "then ..."'),
           label(P3(), 'P3  One-line route', 'Smallest; details stay in the Hub (Show Route)')]
    g = 14; W = sum(i.width for i in ims) + g * 4; H = max(i.height for i in ims) + 2 * g
    sheet = Image.new('RGB', (W, H), (14, 15, 18)); x = g
    for im in ims: sheet.paste(im, (x, g)); x += im.width + g
    sheet.save('out_route_popup.png')
    p1.resize((p1.width * 2, p1.height * 2), Image.LANCZOS).save('out_route_popup_P1_zoom.png')
    print(sheet.size)
