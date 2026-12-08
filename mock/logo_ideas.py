# Aether logo, round 2 (user, Dec 8 15:23): "What would the Aether icon look
# like if we flipped the gold and navy?" and "Letters are not that fun ...
# let's make it eye catching and fun." Flat art, Aether gold the only
# yellow. Each shown big, as the Hub's corner crest and as the minimap
# button, on the user's screenshot (mock/ref_hub_start.png, 1:1).
import math
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
FB = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'
GOLD = (255, 176, 0); NAVY = (20, 38, 72); NAVYD = (12, 22, 44); BLUE = (77, 166, 255); WHITE = (240, 244, 250)
GOLDD = (204, 128, 0)                              # a darker gold for shading (still gold, not a new yellow)
N = 1024                                           # draw big, shrink

def disc(d, fill, ring, rw=0.07):
    c, r = N / 2, N * 0.48
    d.ellipse((c - r, c - r, c + r, c + r), fill=ring)
    ri = r * (1 - rw); d.ellipse((c - ri, c - ri, c + ri, c + ri), fill=fill)
    return c, ri

def orbit(im, color, tilt=-22, rx=0.40, ry=0.15, w=0.03, front=True, cut=None):
    c = N / 2
    o = Image.new('RGBA', im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(o)
    od.ellipse((c - N * rx, c - N * ry, c + N * rx, c + N * ry), outline=color, width=int(N * w))
    if cut is not None:                           # back = the upper half (behind the figure), front = the lower half
        m = Image.new('L', im.size, 0); md = ImageDraw.Draw(m)
        if front: md.rectangle((0, c, N, N), fill=255)
        else: md.rectangle((0, 0, N, c), fill=255)
        a = o.split()[3]; a = Image.composite(a, Image.new('L', im.size, 0), m); o.putalpha(a)
    return o.rotate(tilt, resample=Image.BICUBIC, center=(c, c))

def stroke(d, pts, col, w):
    d.line(pts, fill=col, width=int(w), joint="curve")
    for p in (pts[0], pts[-1]): d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=col)

def today(flip=False):
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fill, fig = (GOLD, NAVY) if flip else (NAVY, GOLD)
    c, r = disc(d, fill, BLUE if not flip else NAVY)
    back = orbit(im, BLUE if not flip else NAVY, cut=True, front=False); im.alpha_composite(back)
    w = r * 0.17
    stroke(d, [(c - r * 0.42, c + r * 0.52), (c, c - r * 0.55), (c + r * 0.42, c + r * 0.52)], fig, w)
    stroke(d, [(c - r * 0.17, c + r * 0.36), (c, c + r * 0.12), (c + r * 0.17, c + r * 0.36)], fig, w * 0.85)
    im.alpha_composite(orbit(im, BLUE if not flip else NAVY, cut=True, front=True))
    return im

def wisp():
    # A: an aether wisp, a friendly little flame spirit with big eyes, riding its orbit
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c, r = disc(d, NAVY, BLUE)
    im.alpha_composite(orbit(im, BLUE, tilt=-18, rx=0.41, ry=0.13, cut=True, front=False))
    d = ImageDraw.Draw(im)
    # body: a round bottom and a curling flame tip, flat gold, a darker gold inner flame
    def flame(cx, cy, s, col):
        pts = []
        for k in range(181):
            t = math.radians(k * 2)
            x = math.sin(t) * s * 0.62
            y = -math.cos(t) * s * 0.62
            if y < 0: y *= 1.0 + 0.9 * (-y / (s * 0.62)) ** 1.6
            x += s * 0.18 * max(0, -y / s) ** 2.2
            pts.append((cx + x, cy + y))
        d.polygon(pts, fill=col)
    flame(c, c + r * 0.12, r * 0.78, GOLD)
    # (no inner flame: it read as a mouth at small sizes)
    # eyes
    for dx in (-0.17, 0.17):
        ex, ey = c + dx * r, c + r * 0.10
        d.ellipse((ex - r * 0.085, ey - r * 0.12, ex + r * 0.085, ey + r * 0.12), fill=NAVYD)
        d.ellipse((ex - r * 0.03 + r * 0.025, ey - r * 0.08, ex + r * 0.03 + r * 0.025, ey - r * 0.02), fill=WHITE)
    # a small smile
    d.arc((c - r * 0.09, c + r * 0.22, c + r * 0.09, c + r * 0.34), 20, 160, fill=NAVYD, width=int(r * 0.03))
    im.alpha_composite(orbit(im, BLUE, tilt=-18, rx=0.41, ry=0.13, cut=True, front=True))
    # two sparks on the orbit
    d = ImageDraw.Draw(im)
    for (sx, sy, sr) in ((0.80, 0.33, 0.035), (0.20, 0.66, 0.025)):
        star(d, N * sx, N * sy, N * sr, WHITE)
    return im

def star(d, x, y, r, col, pts=4, inner=0.32, rot=0):
    p = []
    for k in range(pts * 2):
        a = math.pi * k / pts + rot
        rr = r if k % 2 == 0 else r * inner
        p.append((x + math.sin(a) * rr, y - math.cos(a) * rr))
    d.polygon(p, fill=col)

def comet():
    # B: a gold comet sweeping round a small navy world, its tail along the orbit
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c, r = disc(d, NAVYD, BLUE)
    pr = r * 0.34
    d.ellipse((c - pr, c - pr, c + pr, c + pr), fill=(36, 70, 128))
    d.chord((c - pr, c - pr, c + pr, c + pr), 190, 350, fill=(52, 98, 170))
    d.ellipse((c - pr, c - pr, c + pr, c + pr), outline=BLUE, width=int(r * 0.035))
    rx, ry, tilt = r * 0.80, r * 0.38, math.radians(-25)
    def P(t):
        x, y = math.cos(t) * rx, math.sin(t) * ry
        return (c + x * math.cos(tilt) - y * math.sin(tilt), c + x * math.sin(tilt) + y * math.cos(tilt))
    # orbit behind the world (thin blue), then the tail in front: dots that grow toward the head
    t0, t1 = math.radians(150), math.radians(380)
    for k in range(400):
        t = math.radians(k * 0.9)
        x, y = P(t)
        behind = math.sin(t) < 0 and (x - c) ** 2 + (y - c) ** 2 < pr ** 2
        if not behind: d.ellipse((x - r * 0.012, y - r * 0.012, x + r * 0.012, y + r * 0.012), fill=BLUE)
    steps = 220
    for k in range(steps):
        f = k / (steps - 1)
        t = t0 + (t1 - t0) * f
        x, y = P(t)
        if math.sin(t) < 0 and (x - c) ** 2 + (y - c) ** 2 < (pr * 1.05) ** 2: continue
        w = r * (0.01 + 0.11 * f ** 1.6)
        d.ellipse((x - w, y - w, x + w, y + w), fill=GOLD if f > 0.25 else (255, 196, 80))
    hx, hy = P(t1)
    d.ellipse((hx - r * 0.15, hy - r * 0.15, hx + r * 0.15, hy + r * 0.15), fill=GOLD)
    d.ellipse((hx - r * 0.07, hy - r * 0.09, hx + r * 0.03, hy + r * 0.01), fill=WHITE)
    for (sx, sy, sr) in ((0.27, 0.26, 0.03), (0.74, 0.76, 0.022), (0.30, 0.74, 0.018)):
        star(d, N * sx, N * sy, N * sr, WHITE)
    return im

def crystal():
    # C: a floating aether crystal, faceted, with its orbit and a glint
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c, r = disc(d, NAVY, BLUE)
    im.alpha_composite(orbit(im, BLUE, tilt=-14, rx=0.40, ry=0.12, cut=True, front=False))
    d = ImageDraw.Draw(im)
    top, mid, bot, wd = c - r * 0.70, c - r * 0.12, c + r * 0.72, r * 0.36
    L, Rt = (c - wd, mid), (c + wd, mid)
    d.polygon([(c, top), L, (c, bot)], fill=GOLD)
    d.polygon([(c, top), Rt, (c, bot)], fill=GOLDD)
    d.polygon([(c, top), (c - wd * 0.45, mid), (c, mid + r * 0.12), (c + wd * 0.45, mid)], fill=(255, 210, 110))
    d.line([L, (c, mid + r * 0.12), Rt], fill=NAVYD, width=int(r * 0.025))
    d.line([(c, top), (c, bot)], fill=NAVYD, width=int(r * 0.02))
    im.alpha_composite(orbit(im, BLUE, tilt=-14, rx=0.40, ry=0.12, cut=True, front=True))
    d = ImageDraw.Draw(im)
    star(d, c - r * 0.20, c - r * 0.42, r * 0.10, WHITE)
    star(d, c + r * 0.62, c + r * 0.46, r * 0.06, WHITE)
    return im

def compass():
    # D: a gold compass star (the suite helps you find your way), the orbit as its ring
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c, r = disc(d, NAVY, BLUE)
    d.ellipse((c - r * 0.80, c - r * 0.80, c + r * 0.80, c + r * 0.80), outline=BLUE, width=int(r * 0.03))
    star(d, c, c, r * 0.58, GOLDD, pts=4, inner=0.24, rot=math.pi / 4)
    star(d, c, c, r * 0.80, GOLD, pts=4, inner=0.22)
    # the long points' shaded halves
    for a in range(4):
        t = math.pi / 2 * a
        p0 = (c, c); p1 = (c + math.sin(t) * r * 0.80, c - math.cos(t) * r * 0.80)
        p2 = (c + math.sin(t + math.pi / 4) * r * 0.176, c - math.cos(t + math.pi / 4) * r * 0.176)
        d.polygon([p0, p1, p2], fill=GOLDD)
    d.ellipse((c - r * 0.09, c - r * 0.09, c + r * 0.09, c + r * 0.09), fill=NAVYD)
    d.ellipse((c - r * 0.045, c - r * 0.045, c + r * 0.045, c + r * 0.045), fill=BLUE)
    return im

OPTS = [('flip', "Today's A, gold and navy flipped", lambda: today(True)),
        ('A', 'A  Wisp: a little aether flame spirit (my pick)', wisp),
        ('B', 'B  Comet round a small world', comet),
        ('C', 'C  Floating aether crystal', crystal),
        ('D', 'D  Compass star', compass)]
SHOT = Image.open(R + 'mock/ref_hub_start.png').convert('RGBA')
# measured on the shot: the Hub crest (center, diameter) and the minimap button
CREST = ((92, 208), 92); MMB = ((1588, 281), 42)
def place(base, logo, center, size):
    l = logo.resize((size, size), Image.LANCZOS)
    # cover what's there with the same-size disc, then the new logo
    m = Image.new('L', (size + 6, size + 6), 0); ImageDraw.Draw(m).ellipse((0, 0, size + 5, size + 5), fill=255)
    patch = base.crop((center[0] - size // 2 - 3, center[1] - size // 2 - 3, center[0] + size // 2 + 3, center[1] + size // 2 + 3))
    base.alpha_composite(l, (center[0] - size // 2, center[1] - size // 2))
    return base
if __name__ == '__main__':
    F = lambda s: ImageFont.truetype(FB, s)
    logos = [(k, lab, fn()) for k, lab, fn in OPTS]
    logos.insert(0, ('today', 'Today', today(False)))
    # big sheet
    S = 260
    sheet = Image.new('RGB', (len(logos) * (S + 30) + 30, S + 90), (24, 26, 32)); d = ImageDraw.Draw(sheet)
    for i, (k, lab, lg) in enumerate(logos):
        x = 30 + i * (S + 30)
        sheet.paste(lg.resize((S, S), Image.LANCZOS), (x, 20), lg.resize((S, S), Image.LANCZOS))
        d.text((x + S // 2, S + 40), lab.split('  ')[0] if '  ' in lab else lab, font=F(20), fill=GOLD if 'pick' in lab else (225, 228, 236), anchor='mm')
        d.text((x + S // 2, S + 66), lab.split('  ')[1].replace(' (my pick)', '') if '  ' in lab else '', font=F(15), fill=(180, 186, 198), anchor='mm')
    sheet.save(R + 'mock/out_logo_ideas_big.png')
    # in place at real size: the Hub crest and the minimap button, side by side per option
    crop_hub = (40, 150, 330, 270); crop_mm = (1540, 230, 1640, 330)
    rows = []
    for k, lab, lg in logos:
        b = SHOT.copy()
        # wipe today's crest and button first (navy discs of the same size), then the new logo
        for (cx, cy), sz in (CREST, MMB):
            ImageDraw.Draw(b).ellipse((cx - sz // 2 - 1, cy - sz // 2 - 1, cx + sz // 2 + 1, cy + sz // 2 + 1), fill=(20, 24, 34, 255))
        place(b, lg, CREST[0], CREST[1]); place(b, lg, MMB[0], MMB[1])
        hub = b.crop(crop_hub); mm = b.crop(crop_mm)
        rows.append((lab, hub, mm))
    W = 30 + (crop_hub[2] - crop_hub[0]) + 30 + (crop_mm[2] - crop_mm[0]) + 30
    H = len(rows) * (120 + 40) + 20
    z = Image.new('RGB', (W * 2 + 40, H), (24, 26, 32)); d = ImageDraw.Draw(z)
    for i, (lab, hub, mm) in enumerate(rows):
        y = 20 + i * 160
        d.text((30, y), lab, font=F(16), fill=GOLD if 'pick' in lab else (225, 228, 236))
        z.paste(hub.convert('RGB'), (30, y + 26)); z.paste(mm.convert('RGB'), (30 + hub.width + 30, y + 36))
        # 2x zoom beside
        hz = hub.resize((hub.width * 2, hub.height * 2), Image.LANCZOS)
        z.paste(hz.crop((0, 0, 380, 130)).convert('RGB'), (W + 20, y + 22))
        mz = mm.resize((mm.width * 2, mm.height * 2), Image.LANCZOS).crop((50, 50, 150, 150))
        z.paste(mz.convert('RGB'), (W + 20 + 390, y + 22))
    z.save(R + 'mock/out_logo_ideas_inplace.png')
