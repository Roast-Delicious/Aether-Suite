# Zone level axes, round 2 (user Dec 7 08:39: likes A; "make the green a bit
# darker" and "a bit more definition to the axe, it's very plain"). Flat
# art (standing rule), three ways to add detail. Usage: python3 -I zone_axes2.py <shot.png> <outdir>
import sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, out = sys.argv[1], sys.argv[2]
ns = {}
exec(open('/home/claude/aether-suite/mock/zone_levels.py').read().split("base = Image.open")[0].replace("src, out = sys.argv[1], sys.argv[2]", ""), ns)
Z, pos, font, L, CROP = ns['Z'], ns['pos'], ns['font'], ns['L'], ns['CROP']
GRAY, GREEN, GOLD, RED = (150, 150, 160), (36, 168, 72), (255, 176, 0), (230, 64, 64)    # green darker (was 60,220,90)
def color(lo, hi):
    if hi < L: return GRAY
    if lo <= L: return GREEN
    if lo <= L + 4: return GOLD
    return RED
def shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
def lighten(c, k): return tuple(int(v + (255 - v) * k) for v in c)
S = 12
HANDLE = (58, 44, 34)       # dark wood
RIM = (12, 14, 20)

def blade_poly(n, k, inset=0.0):
    # one blade of a double-bit axe; inset shrinks it toward the handle (for the inner tone)
    pts = [(n / 2, n * (0.21 + inset * 0.3)), (n / 2 + k * n * (0.16 - inset * 0.05), n * (0.15 + inset * 0.6))]
    for t in range(0, 21):
        ang = math.radians(-60 + t * 6)
        r = 1 - inset
        pts.append((n / 2 + k * (n * 0.20 + n * 0.26 * r * math.cos(ang)), n * 0.36 + n * 0.30 * r * math.sin(ang)))
    pts += [(n / 2 + k * n * (0.16 - inset * 0.05), n * (0.58 - inset * 0.6)), (n / 2, n * (0.50 - inset * 0.3))]
    return pts

def draw_axe(size, col, style):
    n = size * S
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    sil = Image.new('L', (n, n), 0); ds = ImageDraw.Draw(sil)
    hw = n * 0.06
    ds.rectangle([n / 2 - hw, n * 0.10, n / 2 + hw, n * 0.96], fill=255)
    ds.ellipse([n / 2 - hw * 1.7, n * 0.03, n / 2 + hw * 1.7, n * 0.03 + hw * 3.4], fill=255)
    for k in (-1, 1): ds.polygon(blade_poly(n, k), fill=255)
    # outline: the whole silhouette grown a little, dark
    ol = sil.filter(ImageFilter.MaxFilter(S * 2 + 1))
    im.paste(Image.new('RGBA', (n, n), RIM + (240,)), (0, 0), ol)
    d = ImageDraw.Draw(im)
    # handle: dark wood, with grip wraps on two styles
    hcol = HANDLE if style != "mono" else shade(col, 0.55)
    d.rectangle([n / 2 - hw, n * 0.10, n / 2 + hw, n * 0.96], fill=hcol + (255,))
    if style in ("wrap", "full"):
        for y in (0.70, 0.78, 0.86):
            d.rectangle([n / 2 - hw * 1.15, n * y, n / 2 + hw * 1.15, n * (y + 0.035)], fill=shade(col, 0.75) + (255,))
    # blades: the level color, with a darker core (flat two-tone) and a light cutting edge
    for k in (-1, 1):
        d.polygon(blade_poly(n, k), fill=col + (255,))
        if style in ("tone", "full"):
            d.polygon(blade_poly(n, k, inset=0.28), fill=shade(col, 0.72) + (255,))
        # the sharpened edge: a thin light band along the curve
        edge = []
        for t in range(0, 21):
            ang = math.radians(-60 + t * 6)
            edge.append((n / 2 + k * (n * 0.20 + n * 0.26 * math.cos(ang)), n * 0.36 + n * 0.30 * math.sin(ang)))
        d.line(edge, fill=lighten(col, 0.55) + (255,), width=max(2, int(n * 0.045)), joint="curve")
    # the head's socket: a small dark band where blades meet the handle
    d.rectangle([n / 2 - hw * 1.5, n * 0.27, n / 2 + hw * 1.5, n * 0.44], fill=shade(col, 0.5) + (255,))
    d.rectangle([n / 2 - hw * 1.5, n * 0.27, n / 2 + hw * 1.5, n * 0.44], outline=RIM + (255,), width=max(1, S // 2))
    return im.resize((size, size), Image.LANCZOS)

base = Image.open(src).convert('RGBA').crop(CROP)
SHIELDS = [(517, 437), (583, 452), (459, 540), (448, 600), (566, 563)]
def place(nm):
    x, y = pos(nm)
    for sx, sy in SHIELDS:
        if math.hypot(x - sx, y - sy) < 26:
            ang = math.atan2(y - sy, x - sx)
            x, y = sx + math.cos(ang) * 28, sy + math.sin(ang) * 28
    return x, y
def render(style, size=20):
    im = base.copy()
    for nm, (cx, cy, lo, hi) in Z.items():
        x, y = place(nm); ic = draw_axe(size, color(lo, hi), style)
        im.alpha_composite(ic, (int(x - size / 2), int(y - size / 2)))
    return im

OPTS = [("A1  Cutting edge + dark wood handle", "edge"), ("A2  + two-tone blades (my pick)", "tone"), ("A3  + two-tone + grip wraps", "full")]
cw, ch = 470, 380      # map crop around the shields
lab = 40; big = 150
sheet = Image.new('RGB', (14 + 3 * (cw + 14), lab + ch + 20 + big + 70), (24, 26, 32)); dr = ImageDraw.Draw(sheet)
for i, (t, st) in enumerate(OPTS):
    x = 14 + i * (cw + 14)
    dr.text((x + 4, 8), t, font=font('Bold', 24), fill=(235, 235, 240))
    m = render(st).crop((300, 250, 300 + cw, 250 + ch))
    sheet.paste(m.convert('RGB'), (x, lab))
    # the four colors, big, to show the detail
    for j, c in enumerate((GRAY, GREEN, GOLD, RED)):
        ic = draw_axe(big, c, st)
        bg = Image.new('RGBA', (big, big), (60, 50, 35, 255)); bg.alpha_composite(ic)
        sheet.paste(bg.convert('RGB').resize((big * 3 // 4, big * 3 // 4)), (x + j * (big * 3 // 4 + 6), lab + ch + 20))
        dr.text((x + j * (big * 3 // 4 + 6) + 4, lab + ch + 20 + big * 3 // 4 + 6), ("Gray", "Green", "Gold", "Red")[j], font=font('SemiBold', 18), fill=(220, 220, 225))
sheet.save(out + '/zone_axes2.png'); print(sheet.size)
