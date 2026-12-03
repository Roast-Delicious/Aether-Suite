# Weapon type designs on the male troll (user Dec 3 02:24: "show me other
# weapon type design, e.g. staff"). Flat shapes drawn at the figure's hands,
# sized to the figure; each becomes its slot's piece (main hand, off hand,
# ranged) with the same gray outline and flame rules as the armor.
import sys, math; sys.argv = ['x']; sys.path.insert(0, '/home/claude/models')
import numpy as np, cv2, pickle
from PIL import Image, ImageDraw
import figs
S, Wp, Hp = figs.S, figs.Wp, figs.Hp
BODYP = ['head', 'shoulders', 'chest', 'waist', 'legs', 'feet', 'wrists', 'hands']
class Fig:
    def __init__(s, figset):
        MS, _ = figset; s.MS = {k: MS[k] for k in BODYP}
        s.BODY = np.clip(sum(s.MS.values()), 0, 1)
        ys, xs = np.where(s.BODY > 0.5); s.top, s.bot = ys.min(), ys.max(); s.h = s.bot - s.top; s.cx = Wp / 2
        hy, hx = np.where(s.MS['hands'] > 0.5)
        r = hx < s.cx; s.R = (hx[r].mean(), hy[r].mean()); s.L = (hx[~r].mean(), hy[~r].mean())
def canvas():
    im = Image.new('L', (Wp, Hp), 0); return im, ImageDraw.Draw(im)
def bar(d, p0, p1, w):
    (x0, y0), (x1, y1) = p0, p1; L = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / L * w / 2, (x1 - x0) / L * w / 2
    d.polygon([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], fill=255)
def done(im): return np.clip(cv2.GaussianBlur(np.asarray(im, np.float32) / 255, (0, 0), 0.2 * S), 0, 1)
# ---- main hand / two-hand (right hand, viewer's left) ----
def staff(f):
    im, d = canvas(); x, y = f.R; h = f.h; w = 0.018 * h
    bar(d, (x + 0.02 * h, y - 0.62 * h), (x - 0.03 * h, y + 0.30 * h), w)
    tx, ty = x + 0.02 * h, y - 0.62 * h
    d.ellipse([tx - 0.035 * h, ty - 0.075 * h, tx + 0.035 * h, ty - 0.005 * h], fill=255)            # crystal
    for sgn in (-1, 1):                                                                                  # prongs cradling it
        d.polygon([(tx + sgn * 0.012 * h, ty + 0.01 * h), (tx + sgn * 0.05 * h, ty - 0.05 * h), (tx + sgn * 0.03 * h, ty - 0.09 * h), (tx + sgn * 0.035 * h, ty - 0.04 * h)], fill=255)
    return done(im)
def polearm(f):
    im, d = canvas(); x, y = f.R; h = f.h; w = 0.016 * h
    tx, ty = x + 0.02 * h, y - 0.72 * h
    bar(d, (tx, ty), (x - 0.03 * h, y + 0.28 * h), w)
    d.polygon([(tx - 0.012 * h, ty + 0.02 * h), (tx, ty - 0.10 * h), (tx + 0.012 * h, ty + 0.02 * h)], fill=255)        # spike
    d.polygon([(tx - 0.005 * h, ty + 0.03 * h), (tx - 0.10 * h, ty + 0.0 * h), (tx - 0.085 * h, ty + 0.09 * h), (tx - 0.005 * h, ty + 0.11 * h)], fill=255)  # blade, outward
    d.polygon([(tx + 0.005 * h, ty + 0.05 * h), (tx + 0.04 * h, ty + 0.07 * h), (tx + 0.005 * h, ty + 0.09 * h)], fill=255)    # back hook
    return done(im)
def sword2h(f):
    im, d = canvas(); x, y = f.R; h = f.h
    bar(d, (x, y - 0.07 * h), (x, y + 0.03 * h), 0.022 * h)                                  # grip
    bar(d, (x - 0.07 * h, y + 0.035 * h), (x + 0.07 * h, y + 0.035 * h), 0.022 * h)            # guard
    bw = 0.05 * h; L = 0.40 * h
    d.polygon([(x - bw / 2, y + 0.045 * h), (x + bw / 2, y + 0.045 * h), (x + bw / 2, y + L), (x, y + L + 0.06 * h), (x - bw / 2, y + L)], fill=255)
    d.ellipse([x - 0.018 * h, y - 0.1 * h, x + 0.018 * h, y - 0.064 * h], fill=255)            # pommel
    return done(im)
def axe2h(f):
    im, d = canvas(); x, y = f.R; h = f.h; tx, ty = x + 0.02 * h, y - 0.46 * h
    bar(d, (tx, ty - 0.04 * h), (x - 0.02 * h, y + 0.2 * h), 0.02 * h)
    for sgn in (-1, 1):   # double-bit head
        d.polygon([(tx, ty - 0.05 * h), (tx + sgn * 0.11 * h, ty - 0.11 * h), (tx + sgn * 0.13 * h, ty + 0.01 * h), (tx + sgn * 0.11 * h, ty + 0.11 * h), (tx, ty + 0.06 * h)], fill=255)
    return done(im)
def mace2h(f):
    im, d = canvas(); x, y = f.R; h = f.h; tx, ty = x + 0.02 * h, y - 0.46 * h
    bar(d, (tx, ty), (x - 0.02 * h, y + 0.2 * h), 0.022 * h)
    r = 0.06 * h; d.ellipse([tx - r, ty - r * 1.1, tx + r, ty + r * 0.9], fill=255)
    for k in range(8):    # flanges
        a = k * math.pi / 4; d.polygon([(tx + math.cos(a) * r * 0.6, ty + math.sin(a) * r * 0.6 - 0.1 * r), (tx + math.cos(a + 0.18) * r * 1.5, ty + math.sin(a + 0.18) * r * 1.5 - 0.1 * r), (tx + math.cos(a - 0.18) * r * 1.5, ty + math.sin(a - 0.18) * r * 1.5 - 0.1 * r)], fill=255)
    return done(im)
def sword1h(f):
    im, d = canvas(); x, y = f.R; h = f.h; L = 0.36 * h; w = 0.03 * h
    bar(d, (x, y - 0.06 * h), (x, y + 0.03 * h), 0.016 * h)                                     # grip (user Dec 3 02:29)
    d.ellipse([x - 0.014 * h, y - 0.088 * h, x + 0.014 * h, y - 0.06 * h], fill=255)            # pommel
    bar(d, (x - 0.045 * h, y + 0.03 * h), (x + 0.045 * h, y + 0.03 * h), 0.016 * h)
    d.polygon([(x - w / 2, y + 0.035 * h), (x + w / 2, y + 0.035 * h), (x + w / 2, y + L), (x, y + L + 0.04 * h), (x - w / 2, y + L)], fill=255)
    return done(im)
def axe1h(f):
    im, d = canvas(); x, y = f.R; h = f.h; ex, ey = x - 0.02 * h, y + 0.30 * h
    bar(d, (x, y - 0.02 * h), (ex, ey), 0.018 * h)
    d.polygon([(ex + 0.005 * h, ey - 0.09 * h), (ex - 0.10 * h, ey - 0.12 * h), (ex - 0.12 * h, ey - 0.035 * h), (ex - 0.09 * h, ey + 0.03 * h), (ex + 0.005 * h, ey - 0.01 * h)], fill=255)
    return done(im)
def mace1h(f):
    im, d = canvas(); x, y = f.R; h = f.h; ex, ey = x - 0.015 * h, y + 0.28 * h
    bar(d, (x, y - 0.02 * h), (ex, ey), 0.018 * h)
    r = 0.045 * h; d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=255)
    for k in range(6):
        a = k * math.pi / 3; d.polygon([(ex + math.cos(a) * r * 0.5, ey + math.sin(a) * r * 0.5), (ex + math.cos(a + 0.2) * r * 1.45, ey + math.sin(a + 0.2) * r * 1.45), (ex + math.cos(a - 0.2) * r * 1.45, ey + math.sin(a - 0.2) * r * 1.45)], fill=255)
    return done(im)
def dagger1h(f):
    im, d = canvas(); x, y = f.R; h = f.h; L = 0.24 * h; w = 0.034 * h
    bar(d, (x, y - 0.045 * h), (x, y + 0.03 * h), 0.014 * h)
    d.ellipse([x - 0.012 * h, y - 0.068 * h, x + 0.012 * h, y - 0.044 * h], fill=255)
    bar(d, (x - 0.035 * h, y + 0.03 * h), (x + 0.035 * h, y + 0.03 * h), 0.014 * h)
    d.polygon([(x - w / 2, y + 0.035 * h), (x + w / 2, y + 0.035 * h), (x, y + L)], fill=255)
    return done(im)
def fist(f, side='R'):
    im, d = canvas(); x, y = getattr(f, side); h = f.h
    for k in (-1, 0, 1):    # three claws down past the knuckles
        bx = x + k * 0.022 * h; d.polygon([(bx - 0.008 * h, y + 0.02 * h), (bx + 0.008 * h, y + 0.02 * h), (bx + k * 0.02 * h, y + 0.16 * h)], fill=255)
    bar(d, (x - 0.04 * h, y + 0.02 * h), (x + 0.04 * h, y + 0.02 * h), 0.02 * h)
    return done(im)
# ---- off hand (left hand, viewer's right) ----
def shield(f):
    im, d = canvas(); x, y = f.L; h = f.h; cx_, cy_ = x + 0.025 * h, y - 0.11 * h; W, H = 0.10 * h, 0.15 * h
    d.polygon([(cx_ - W, cy_ - H * 0.9), (cx_ + W, cy_ - H * 0.9), (cx_ + W * 0.95, cy_ + H * 0.2), (cx_, cy_ + H), (cx_ - W * 0.95, cy_ + H * 0.2)], fill=255)
    return done(im)
def dagger_off(f):
    im, d = canvas(); x, y = f.L; h = f.h; dl = 0.24 * h; a = math.radians(-12); ux, uy = math.sin(a), -math.cos(a); w = 0.024 * h
    bx, by = x + 0.03 * h, y; tx, ty = bx + ux * dl, by + uy * dl
    d.polygon([(bx - uy * w / 2, by + ux * w / 2), (tx, ty), (bx + uy * w / 2, by - ux * w / 2)], fill=255)
    bar(d, (bx - 0.035 * h, by + 0.008 * h), (bx + 0.035 * h, by - 0.008 * h), 0.014 * h)
    return done(im)
def tome(f):
    im, d = canvas(); x, y = f.L; h = f.h; cx_, cy_ = x + 0.01 * h, y + 0.02 * h
    d.polygon([(cx_ - 0.05 * h, cy_ - 0.065 * h), (cx_ + 0.05 * h, cy_ - 0.06 * h), (cx_ + 0.055 * h, cy_ + 0.065 * h), (cx_ - 0.045 * h, cy_ + 0.07 * h)], fill=255)
    return done(im)
def orb(f):
    im, d = canvas(); x, y = f.L; h = f.h; cx_, cy_ = x + 0.045 * h, y - 0.03 * h; r = 0.055 * h
    d.ellipse([cx_ - r, cy_ - r, cx_ + r, cy_ + r], fill=255); return done(im)
# ---- ranged ----
def bow(f):
    im = np.zeros((Hp, Wp), np.uint8); h = f.h * 0.92; w = max(f.h * 0.022, 1.3 * S); cx = f.cx; top = f.top
    P0 = np.array([cx + h * 0.28, top - h * 0.02]); P1 = np.array([cx - h * 0.30, top + h * 0.86]); C = (P0 + P1) / 2 + np.array([h * 0.22, h * 0.10])
    for u in np.linspace(0, 1, 120):
        p = (1 - u) ** 2 * P0 + 2 * (1 - u) * u * C + u * u * P1; r = w * (0.7 + 0.9 * math.sin(math.pi * u) ** 0.6)
        cv2.circle(im, (int(p[0]), int(p[1])), int(max(2, r)), 255, -1)
    cv2.line(im, tuple(P0.astype(int)), tuple(P1.astype(int)), 255, max(1, int(w * 0.25)))
    return done(Image.fromarray(im)) * (f.BODY < 0.5)
def crossbow(f):
    im, d = canvas(); h = f.h; cx, top = f.cx, f.top
    s0, s1 = (cx + 0.26 * h, top + 0.05 * h), (cx - 0.22 * h, top + 0.55 * h)
    bar(d, s0, s1, 0.03 * h)                                                    # stock, slung across the back
    px, py = cx + 0.22 * h, top + 0.09 * h                                      # prod near the top end
    bar(d, (px - 0.13 * h, py - 0.11 * h), (px + 0.13 * h, py + 0.11 * h), 0.022 * h)
    d.line([(px - 0.13 * h, py - 0.11 * h), (px - 0.02 * h, py + 0.02 * h), (px + 0.13 * h, py + 0.11 * h)], fill=255, width=max(1, int(0.006 * h)))
    return done(im) * (f.BODY < 0.5)
def gun(f):
    im, d = canvas(); h = f.h; cx, top = f.cx, f.top
    bar(d, (cx + 0.24 * h, top - 0.06 * h), (cx - 0.16 * h, top + 0.50 * h), 0.022 * h)          # barrel
    bar(d, (cx - 0.13 * h, top + 0.45 * h), (cx - 0.23 * h, top + 0.62 * h), 0.05 * h)           # stock
    bar(d, (cx + 0.235 * h, top - 0.05 * h), (cx + 0.25 * h, top - 0.07 * h), 0.03 * h)         # muzzle
    return done(im) * (f.BODY < 0.5)
def wand(f):
    im, d = canvas(); h = f.h; x, y = f.cx + 0.11 * h, f.top + 0.47 * h      # tucked in the belt, left hip
    bar(d, (x, y), (x + 0.03 * h, y + 0.17 * h), 0.016 * h)
    d.ellipse([x - 0.016 * h, y - 0.022 * h, x + 0.016 * h, y + 0.01 * h], fill=255)
    return done(im)
def thrown(f):
    im, d = canvas(); h = f.h
    for k, (x, y) in enumerate(((f.cx + 0.10 * h, f.top + 0.47 * h), (f.cx + 0.135 * h, f.top + 0.48 * h))):   # two hatchets at the hip
        bar(d, (x, y), (x + 0.01 * h, y + 0.13 * h), 0.012 * h)
        d.polygon([(x - 0.004 * h, y - 0.005 * h), (x + 0.05 * h, y - 0.02 * h), (x + 0.055 * h, y + 0.03 * h), (x + 0.004 * h, y + 0.035 * h)], fill=255)
    return done(im)
