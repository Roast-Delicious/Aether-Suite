# Every exit on a zone's map, trip or not (user Dec 30 13:07 "yes, let's see it").
# The user's own map (12:49), the real gate art at its size in game (36 units = 52 px
# there), the exits Ledger knows. Usage: python3 -I mock/all_exits.py map.png out.png
import sys, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'; M = R + 'AetherHub/Media/'
src = Image.open(sys.argv[1]).convert('RGB'); s = src.size[0] / 2420
X0, Y0, X1, Y1 = [v * s for v in (25, 260, 1013, 918)]
P = lambda x, y: (X0 + (X1 - X0) * x / 100, Y0 + (Y1 - Y0) * y / 100)
a = np.array(src); mk = np.zeros(a.shape[:2], np.uint8); q = P(23.13, 38.6); cv2.circle(mk, (int(q[0]), int(q[1])), int(24 * s), 255, -1)
a = cv2.inpaint(a, mk, 7, cv2.INPAINT_TELEA)                 # the trip's star: no trip here
CLEAN = Image.fromarray(a)
def art(n, f):
    g = Image.open(M + n + '.tga').convert('RGBA'); w, h = g.size[0] // 8, g.size[1] // 16
    return g.crop((f % 8 * w, f // 8 * h, f % 8 * w + w, f // 8 * h + h))
def eyes():                                                  # the frame where they're widest open
    c = art('gate', 0); best = max(range(128), key=lambda f: np.abs(np.asarray(art('gate_eyes', f), float) - np.asarray(art('gate', f), float)).sum()); return best
E_ = eyes(); GATE, CALM, ORG, TB = art('gate_eyes', E_), art('gate', E_), art('gate_orgrimmar', E_), art('gate_thunder', E_)
# zone, x, y, which way out (degrees, 0 = right, 90 = up)
EX = [('Ashenvale', 48.27, 4.14, 90), ('Orgrimmar', 65.67, 0, 90), ('Durotar', 63.04, 19.34, 20), ('Stonetalon Mountains', 34.14, 27.76, 180),
      ('Mulgore', 41.7, 58.8, 180), ('Dustwallow Marsh', 50.21, 78.43, 0), ('Thousand Needles', 44.27, 91.99, 270)]
F = lambda n, w='Medium': ImageFont.truetype(M + 'Fonts/FiraSans-%s.ttf' % w, int(n))
GOLD, BLUE = (255, 176, 0), (77, 166, 255)
def put(im, g, x, y, z, dim=1.0):
    g = g.resize((z, z), Image.LANCZOS)
    if dim < 1: b = np.asarray(g).astype(float); m = b[..., :3].mean(2, keepdims=True); b[..., :3] = (b[..., :3] * .55 + m * .45) * .92; b[..., 3] *= dim; g = Image.fromarray(b.astype(np.uint8))
    px, py = P(x, y); r = z / 2; px = min(max(px, X0 + r), X1 - r); py = min(max(py, Y0 + r), Y1 - r)
    im.paste(g, (int(px - r), int(py - r)), g); return px, py
def chev(d, x, y, ang, z):
    c, n = math.cos(math.radians(ang)), -math.sin(math.radians(ang)); u, v = -n, c
    for off in (-.28, .22):
        for col, w in (((10, 14, 24), z * .34), (GOLD, z * .17)):
            pts = [(x + c * (off - .22) * z + u * t * z * .5, y + n * (off - .22) * z + v * t * z * .5) for t in (-1, 1)]; tip = (x + c * (off + .22) * z, y + n * (off + .22) * z)
            if col != GOLD or True: d.line([pts[0], tip, pts[1]], fill=col, width=max(1, int(w)), joint='curve')
def A():
    im = CLEAN.copy()
    for n, x, y, _ in EX: put(im, ORG if n == 'Orgrimmar' else GATE, x, y, 52)
    return im
def B(trip=False):
    im = (src if trip else CLEAN).copy()
    for n, x, y, _ in EX:
        if trip and n.startswith('Stone'): continue
        put(im, ORG if n == 'Orgrimmar' else CALM, x, y, 34, .82)
    if trip:
        d = ImageDraw.Draw(im); y_, e = P(51.3, 33.3), P(34.14, 27.76); L = math.dist(y_, e); k = int(L / 9)
        for i in range(1, k - 3, 2): d.line([tuple(y_[j] + (e[j] - y_[j]) * i / k for j in (0, 1)), tuple(y_[j] + (e[j] - y_[j]) * (i + 1) / k for j in (0, 1))], fill=BLUE, width=4)
        put(im, GATE, 34.14, 27.76, 52)
    return im
def C():
    im = CLEAN.copy().convert('RGB'); S4 = 3; o = Image.new('RGBA', (im.size[0], im.size[1]), (0, 0, 0, 0)); big = o.resize((int((X1 + 10) * S4), int((Y1 + 10) * S4))); d = ImageDraw.Draw(big)
    f = F(17 * S4)
    for n, x, y, g in EX:
        px, py = P(x, y); py = min(max(py, Y0 + 16), Y1 - 16); chev(d, px * S4, py * S4, g, 24 * S4)
        w = d.textlength(n, font=f) / S4; c = round(math.cos(math.radians(g)))
        tx, ty = {1: (px + 20, py - 12), -1: (px - 20 - w - 12, py - 12), 0: (px + 18, py - 12)}[c]
        d.rounded_rectangle((tx * S4, ty * S4, (tx + w + 12) * S4, (ty + 24) * S4), 4 * S4, fill=(10, 20, 40, 225), outline=(77, 166, 255, 200), width=S4)
        d.text(((tx + 6) * S4, (ty + 1.5) * S4), n, font=f, fill=GOLD)
    big = big.resize((big.size[0] // S4, big.size[1] // S4), Image.LANCZOS); im.paste(big, (0, 0), big); return im
box = [int(v) for v in (X0, Y0, X1, Y1)]; W, H = box[2] - box[0], box[3] - box[1]; CAP = 74
out = Image.new('RGB', (2 * W + 60, 2 * (H + CAP) + 40), (18, 21, 28)); d = ImageDraw.Draw(out)
for i, (im, t, u) in enumerate([(A(), 'A   Full gates', "Every exit gets the gate your trips use"), (B(), 'B   Quiet gates', "Smaller and dimmer; hover for the zone's name"),
        (C(), 'C   Signs', 'Flat gold chevrons with the zone names'), (B(True), 'B, with a trip running', 'Only your exit is full size and awake')]):
    x, y = 20 + (i % 2) * (W + 20), 16 + (i // 2) * (H + CAP + 4); out.paste(im.crop(box), (x, y)); d.text((x + 4, y + H + 6), t, font=F(28, 'Bold'), fill=GOLD); d.text((x + 4 + d.textlength(t, font=F(28, 'Bold')) + 22, y + H + 12), u, font=F(22, 'Regular'), fill=(215, 219, 226))
out.save(sys.argv[2])
