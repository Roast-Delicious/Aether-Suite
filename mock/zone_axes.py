# Zone level as a small colored axe on each zone (user Dec 7 08:06: "a small
# indicator, maybe an axe, colored according to the zone level. gray, green,
# gold, red"). Three axe styles; hover shows the numbers.
# Usage: python3 -I zone_axes.py <shot.png> <outdir>
import sys, math
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/aether-suite/mock')
src, out = sys.argv[1], sys.argv[2]
ns = {}
exec(open('/home/claude/aether-suite/mock/zone_levels.py').read().split("base = Image.open")[0].replace("src, out = sys.argv[1], sys.argv[2]", ""), ns)
Z, pos, font, L = ns['Z'], ns['pos'], ns['font'], ns['L']
GRAY, GREEN, GOLD, RED = (150, 150, 160), (60, 220, 90), (255, 176, 0), (255, 72, 72)
def color(lo, hi):
    if hi < L: return GRAY        # outleveled
    if lo <= L: return GREEN       # your level
    if lo <= L + 4: return GOLD     # a little above you
    return RED                      # too high
CROP = ns['CROP']
S = 8   # supersample

def axe_mask(n, crossed=False):
    a = Image.new('L', (n, n), 0); d = ImageDraw.Draw(a)
    def one(flip):
        X = (lambda v: n - v) if flip else (lambda v: v)
        # handle: bottom-left to top-right
        hw = n * 0.065
        x0, y0, x1, y1 = 0.16 * n, 0.88 * n, 0.70 * n, 0.22 * n
        dx, dy = x1 - x0, y1 - y0; L_ = math.hypot(dx, dy); px, py = -dy / L_ * hw, dx / L_ * hw
        d.polygon([(X(x0 + px), y0 + py), (X(x0 - px), y0 - py), (X(x1 - px), y1 - py), (X(x1 + px), y1 + py)], fill=255)
        # blade: a broad fan on the handle's top, cutting edge to the upper left
        cx, cy, r = 0.62 * n, 0.30 * n, 0.36 * n
        pts = [(X(cx + 0.06 * n), cy + 0.08 * n)]
        for t in range(0, 31):
            ang = math.radians(-200 + t * 4)      # from left round to up
            pts.append((X(cx + r * math.cos(ang)), cy + r * math.sin(ang)))
        pts.append((X(cx + 0.12 * n), cy - 0.02 * n))
        d.polygon(pts, fill=255)
    one(False)
    if crossed: one(True)
    return a

def battle_axe(n):
    a = Image.new('L', (n, n), 0); d = ImageDraw.Draw(a)
    hw = n * 0.055
    d.rectangle([n / 2 - hw, n * 0.10, n / 2 + hw, n * 0.96], fill=255)        # handle
    d.ellipse([n / 2 - hw * 1.6, n * 0.04, n / 2 + hw * 1.6, n * 0.04 + hw * 3.2], fill=255)  # top knob
    for k in (-1, 1):                                                          # two blades
        pts = [(n / 2, n * 0.20), (n / 2 + k * n * 0.16, n * 0.15)]
        for t in range(0, 21):                                                 # curved cutting edge
            ang = math.radians(-60 + t * 6)
            pts.append((n / 2 + k * (n * 0.20 + n * 0.26 * math.cos(ang)), n * 0.36 + n * 0.30 * math.sin(ang)))
        pts += [(n / 2 + k * n * 0.16, n * 0.58), (n / 2, n * 0.50)]
        d.polygon(pts, fill=255)
    return a

def icon(size, style, col):
    N = size * S
    m = battle_axe(N) if style in ("single", "disc") else axe_mask(N, crossed=(style == "crossed"))
    out_ = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    if style == "disc":
        d = ImageDraw.Draw(out_)
        d.ellipse([0, 0, N - 1, N - 1], fill=(12, 20, 40, 240), outline=(77, 166, 255, 255), width=S)
        m = m.resize((int(N * 0.72), int(N * 0.72)))
        off = (N - m.size[0]) // 2
        fill = Image.new('RGBA', m.size, col + (255,)); out_.paste(fill, (off, off), m)
    else:
        # dark outline for any map color
        from PIL import ImageFilter
        ol = m.filter(ImageFilter.MaxFilter(S * 2 + 1))
        out_.paste(Image.new('RGBA', (N, N), (10, 12, 18, 235)), (0, 0), ol)
        out_.paste(Image.new('RGBA', (N, N), col + (255,)), (0, 0), m)
    return out_.resize((size, size), Image.LANCZOS)

base = Image.open(src).convert('RGBA').crop(CROP)
SHIELDS = [(517, 437), (583, 452), (459, 540), (448, 600), (566, 563)]   # quest shields on the crop (by eye)
def place(n):
    x, y = pos(n)
    # nudge away from a quest shield
    for sx, sy in SHIELDS:
        if math.hypot(x - sx, y - sy) < 26:
            ang = math.atan2(y - sy, x - sx) if (x, y) != (sx, sy) else 0
            x, y = sx + math.cos(ang) * 28, sy + math.sin(ang) * 28
    return x, y

def render(style, size, hover=True):
    im = base.copy()
    for n, (cx, cy, lo, hi) in Z.items():
        x, y = place(n); ic = icon(size, style, color(lo, hi))
        im.alpha_composite(ic, (int(x - size / 2), int(y - size / 2)))
    if hover:
        d = ImageDraw.Draw(im, 'RGBA'); x, y = place('Redridge Mountains')
        d.rounded_rectangle([x + 14, y - 8, x + 204, y + 50], radius=6, fill=(10, 14, 26, 240), outline=(77, 166, 255, 255), width=2)
        d.text((x + 26, y + 2), "Redridge Mountains", font=font('SemiBold', 15), fill=(255, 255, 255))
        d.text((x + 26, y + 24), "Levels 15–25", font=font('SemiBold', 14), fill=GREEN)
        d.text((x + 118, y + 24), "(you: 16)", font=font('Regular', 13), fill=(200, 200, 210))
    return im

OPTS = [("A  Battle axe, dark outline (my pick)", render("single", 18)),
        ("B  Crossed hatchets", render("crossed", 20, False)),
        ("C  Battle axe in a small navy disc", render("disc", 18, False))]
cw, ch = OPTS[0][1].size; lab = 40
zoomW = 300
sheet = Image.new('RGB', (cw * 3 + 56, ch + lab + 20 + zoomW + 20), (24, 26, 32)); dr = ImageDraw.Draw(sheet)
for i, (t, im) in enumerate(OPTS):
    x = 14 + i * (cw + 14)
    dr.text((x + 4, 8), t, font=font('Bold', 24), fill=(235, 235, 240))
    sheet.paste(im.convert('RGB'), (x, lab))
    z = im.crop((380, 360, 680, 660)).resize((zoomW * 2, zoomW * 2), Image.LANCZOS).resize((zoomW, zoomW))
    z = im.crop((420, 420, 620, 620)).resize((zoomW, zoomW), Image.LANCZOS)
    sheet.paste(z.convert('RGB'), (x, lab + ch + 20))
# legend
lx = 14 + 3 * 0; ly = lab + ch + 20
for i, (c, t) in enumerate([(GRAY, "Gray: you've outleveled it"), (GREEN, "Green: your level"), (GOLD, "Gold: starts 1-4 levels above you"), (RED, "Red: 5+ levels above you")]):
    x = 14 + zoomW + 30; y = ly + 20 + i * 40
    sheet.paste(icon(28, "single", c).convert('RGB'), (x, y), icon(28, "single", c))
    dr.text((x + 40, y + 2), t, font=font('SemiBold', 22), fill=(235, 235, 240))
sheet.save(out + '/zone_axes.png'); print(sheet.size)
