# New recipes at your trainer (user Dec 28 04:09: "Mockup the recipe
# reminder"), over his 02:55 clip at 2 s. Recipes, costs, and the trainer's
# spot are examples. A Ledger's usual window, B a small card that fades,
# C lines under the tracker that stay until you've trained.
# usage: recipe_reminder.py <frame.png 2304x1440> <out dir>
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.realpath(__file__)); MED = HERE + '/../AetherHub/Media/'; U = 1440 / 1066; Z = 2; K = U * Z
GOLD, BLUE, WHITE, GRAY, DIM, NAVY = (255, 176, 0), (77, 166, 255), (255, 255, 255), (199, 199, 199), (150, 156, 171), (19, 40, 74)
full = Image.open(sys.argv[1]).convert('RGB')
# C sits where the directions window starts, so it's shown with no trip on
# (clean grass over the faded window). In game that window moves down.
moved = full.copy(); D = (1586, 1034, 2166, 1238); g = full.crop((1190, 824, 1190 + D[2] - D[0], 824 + D[3] - D[1])); m = Image.new('L', g.size, 0)
ImageDraw.Draw(m).rectangle([12, 10, m.width - 5, m.height - 12], fill=255); moved.paste(g, D[:2], m.filter(ImageFilter.GaussianBlur(5)))
f = lambda n, w='Regular': ImageFont.truetype(MED + 'Fonts/FiraSans-%s.ttf' % w, round(n * K))
class Scene:                                              # x, y in UI units from the crop's corner
    def __init__(s, x, y, w, h, src=None): s.at = (x, y, w, h); s.im = (src or full).crop((x, y, x + w, y + h)).resize((w * Z, h * Z), Image.LANCZOS).convert('RGBA')
    def lay(s, fn):
        l = Image.new('RGBA', s.im.size); fn(ImageDraw.Draw(l)); s.im = Image.alpha_composite(s.im, l)
    def box(s, x, y, w, h, fill, edge=None): s.lay(lambda d: d.rectangle([x * K, y * K, (x + w) * K, (y + h) * K], fill=fill, outline=edge, width=2))
    def t(s, x, y, txt, c=GRAY, n=11, w='Regular', a='la'):
        ft = f(n, w); s.lay(lambda d: d.text((x * K + 2, y * K + 2), txt, font=ft, fill=(0, 0, 0, 220), anchor=a)); s.lay(lambda d: d.text((x * K, y * K), txt, font=ft, fill=c + (255,), anchor=a)); return ft.getlength(txt) / K
    def glyph(s, x, y, z, col=GOLD):                      # the suite's own tailoring glyph
        g = Image.open(MED + 'pr_tailoring.tga').convert('RGBA').resize((round(z * K),) * 2, Image.LANCZOS); c = Image.new('RGBA', g.size, col + (255,)); c.putalpha(g.getchannel('A')); s.im.alpha_composite(c, (round(x * K), round(y * K)))
    def tile(s, x, y, z): s.box(x, y, z, z, NAVY + (245,), BLUE + (230,)); s.glyph(x + z * .12, y + z * .12, z * .76)
    def panel(s, x, y, w, h, title=None):
        sh = Image.new('RGBA', s.im.size); ImageDraw.Draw(sh).rectangle([(x - 2) * K, (y - 2) * K, (x + w + 2) * K, (y + h + 3) * K], fill=(0, 0, 0, 150)); s.im = Image.alpha_composite(s.im, sh.filter(ImageFilter.GaussianBlur(8)))
        s.box(x, y, w, h, (12, 15, 23, 250), (50, 100, 150, 255))
        if title: s.box(x + 1, y + 1, w - 2, 21, (18, 36, 66, 255)); s.t(x + 9, y + 11, title, GOLD, 12, 'SemiBold', 'lm'); s.x(x + w - 12, y + 11)
        def cor(d):
            for cx, dx in ((x, 1), (x + w, -1)):
                for cy, dy in ((y, 1), (y + h, -1)): d.line([(cx * K, (cy + dy * 10) * K), (cx * K, cy * K), ((cx + dx * 10) * K, cy * K)], fill=GOLD + (190,), width=4)
        s.lay(cor)
    def x(s, x, y): s.lay(lambda d: [d.line([((x - 3) * K, (y - 3 * k) * K), ((x + 3) * K, (y + 3 * k) * K)], fill=GOLD + (255,), width=4) for k in (1, -1)])
    def btn(s, x, y, w, txt, h=20): s.box(x, y, w, h, (20, 40, 78, 255), BLUE + (210,)); s.t(x + w / 2, y + h / 2, txt, GOLD, 11, 'SemiBold', 'mm')
    def line(s, x, y, w):
        n = round(w * K); a = np.sin(np.linspace(0, np.pi, n)) ** .7 * 255; g = np.zeros((3, n, 4), np.uint8); g[..., :3] = GOLD; g[..., 3] = a; s.im.alpha_composite(Image.fromarray(g), (round(x * K), round(y * K)))
def cost(s, x, y, sv, a='ra'): w = f(10.5).getlength(sv + 's') / K; s.t(x, y, sv + 's', (206, 220, 240), 10.5, a=a)
R = (('Handstitched Linen Britches', '2'), ('Barbaric Linen Vest', '3'))
WHO = 'Josef Gregorian, Undercity'
def A():
    s = Scene(872, 170, 560, 300); x, y, w = 12, 8, 390; s.panel(x, y, w, 148, 'AetherLedger')
    s.tile(x + 10, y + 31, 30); s.t(x + 50, y + 30, 'Tailoring 70: 2 new recipes at your trainer', WHITE, 12.5, 'SemiBold'); s.t(x + 50, y + 47, 'Nearest: ' + WHO, DIM, 10.5)
    for i, (n, c) in enumerate(R): s.t(x + 50, y + 68 + i * 17, n, GRAY, 11.5); cost(s, x + w - 14, y + 68 + i * 17, c)
    s.btn(x + 12, y + 118, 80, 'Not now'); s.btn(x + w - 142, y + 118, 130, 'Go to Trainer'); return s
def B():
    s = Scene(872, 170, 560, 300); x, y, w = 62, 8, 290; s.panel(x, y, w, 52)
    s.tile(x + 9, y + 10, 32); s.t(x + 50, y + 9, '2 new Tailoring recipes', WHITE, 12.5, 'SemiBold'); s.t(x + 50, y + 28, WHO, DIM, 10.5); s.btn(x + w - 66, y + 16, 42, 'Go'); s.x(x + w - 11, y + 10); s.t(x + w / 2, y + 62, '(fades by itself after 12 seconds)', DIM, 10, a='ma'); return s
def C(hover):
    X0, Y0 = (1500, 900) if hover else (1770, 900); s = Scene(X0, Y0, 700 if hover else 534, 300, moved); ux = lambda px: (px - X0) / U; uy = lambda py: (py - Y0) / U
    y = uy(1018); s.line(ux(1840), y, 236); ty = y + 9; s.tile(ux(1802), ty, 20)
    s.t(ux(1839), ty - 1, 'Tailoring: 2 new recipes', BLUE, 12.3, 'SemiBold'); s.t(ux(1839), ty + 15, '- at ' + WHO, GRAY, 11.6)
    if hover:
        w = 205; x = ux(1802) - w - 6; yy = ty - 42; s.panel(x, yy, w, 92); s.t(x + 9, yy + 7, 'New at your trainer', GOLD, 12, 'SemiBold')
        for i, (n, c) in enumerate(R): s.t(x + 9, yy + 27 + i * 16, n, WHITE, 11); cost(s, x + w - 9, yy + 27 + i * 16, c)
        s.t(x + 9, yy + 62, 'Click: directions to the trainer', BLUE, 10.3); s.t(x + 9, yy + 75, 'Right-click: hide until the next ones', DIM, 10.3)
    return s
if __name__ == '__main__':
    P = [("A  Ledger's usual window: stays until you close it", A()), ('B  Small card at the top: fades by itself', B()), ('C  Under your quests: stays until you train', C(False)), ('C  ...pointing at it', C(True))]
    cols = [P[0], P[1]], [P[2], P[3]]; W = max(sum(q[1].im.width for q in r) for r in cols) + 60; H = 2 * (600 + 66) + 20; S = Image.new('RGB', (W, H + 40 + 300 + 20), (16, 20, 26)); d = ImageDraw.Draw(S); y = 10; hf = ImageFont.truetype(MED + 'Fonts/FiraSans-SemiBold.ttf', 32)
    for r in cols:
        x = 20
        for n, s in r: d.text((x, y + 6), n, font=hf, fill=(240, 240, 240)); S.paste(s.im.convert('RGB'), (x, y + 54)); x += s.im.width + 20
        y += 666
    d.text((20, y), 'Actual size:  A,  B,  C', font=ImageFont.truetype(MED + 'Fonts/FiraSans-SemiBold.ttf', 24), fill=(200, 200, 200)); x = 20
    for _, s in P[:3]: q = s.im.convert('RGB').resize((s.im.width // Z, s.im.height // Z), Image.LANCZOS); S.paste(q, (x, y + 38)); x += q.width + 20
    S.save(sys.argv[2] + '/recipe_reminder_options.png')
