# The Aether logo (user, Nov 30 15:00-15:01): the minimap button still
# borrows a Blizzard spell icon. Original flat designs in Aether navy, gold
# and blue; each shown big, at the minimap button's size on the user's
# minimap (from the 07:57 video, flat ring of option A), and as a Hub title
# icon.
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
exec(open('flat_ring_chev.py').read().split("OPTS = [")[0])
NAVYD = (12, 22, 44)
def base_disc(d, c, r, ring=BLUE, fill=NAVY, w=0.07):
    d.ellipse((c - r, c - r, c + r, c + r), fill=ring + (255,))
    ri = r * (1 - w)
    d.ellipse((c - ri, c - ri, c + ri, c + ri), fill=fill + (255,))
def stroke(d, pts, col, w):
    d.line(pts, fill=col + (255,), width=int(w), joint="curve")
    for p in (pts[0], pts[-1]): d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=col + (255,))

def logo(kind, N=512):
    L = Image.new('RGBA', (N * 2, N * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    c, r = N, N * 0.96
    if kind == "A":      # chevron A: a tall gold chevron is the A, a small one its crossbar
        base_disc(d, c, r)
        w = r * 0.16
        stroke(d, [(c - r * 0.48, c + r * 0.50), (c, c - r * 0.52), (c + r * 0.48, c + r * 0.50)], GOLD, w)
        stroke(d, [(c - r * 0.22, c + r * 0.30), (c, c + r * 0.06), (c + r * 0.22, c + r * 0.30)], GOLD, w * 0.85)
    elif kind == "B":    # chevron and orbit: the double chevron with a thin blue orbit around it
        base_disc(d, c, r)
        o = Image.new('RGBA', L.size, (0, 0, 0, 0)); od = ImageDraw.Draw(o)
        od.ellipse((c - r * 0.80, c - r * 0.30, c + r * 0.80, c + r * 0.30), outline=BLUE + (255,), width=int(r * 0.06))
        o = o.rotate(-22, resample=Image.BICUBIC, center=(c, c))
        L = Image.alpha_composite(L, o); d = ImageDraw.Draw(L)
        w = r * 0.13
        for oy in (-0.16, 0.16):
            stroke(d, [(c - r * 0.36, c + r * (oy + 0.17)), (c, c + r * (oy - 0.17)), (c + r * 0.36, c + r * (oy + 0.17))], GOLD, w)
    elif kind == "C":    # aether spark: a four-point gold star and a small sparkle
        base_disc(d, c, r)
        def star(cx, cy, R, k=0.22):
            pts = []
            for i in range(8):
                a = -math.pi / 2 + i * math.pi / 4
                rr = R if i % 2 == 0 else R * k
                pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
            d.polygon(pts, fill=GOLD + (255,))
        star(c - r * 0.06, c + r * 0.04, r * 0.62)
        star(c + r * 0.40, c - r * 0.40, r * 0.20)
    else:                # D: gold ring, navy center, blue chevron A (the A in Aether blue, gold frame)
        base_disc(d, c, r, ring=GOLD, w=0.08)
        w = r * 0.16
        stroke(d, [(c - r * 0.48, c + r * 0.50), (c, c - r * 0.52), (c + r * 0.48, c + r * 0.50)], BLUE, w)
        stroke(d, [(c - r * 0.22, c + r * 0.30), (c, c + r * 0.06), (c + r * 0.22, c + r * 0.30)], GOLD, w * 0.85)
    return L.convert('RGBa').resize((N, N), Image.LANCZOS).convert('RGBA')

OPTS = [("A", "Chevron A"), ("B", "Chevron and orbit"), ("C", "Aether spark"), ("D", "Gold ring, blue A")]
lab = ImageFont.truetype(FONT, 24); small = ImageFont.truetype(FONT, 17)
ORB = (112, 307)          # the minimap button's spot on the ring
ctx_crop = (40, 230, 200, 380)
sheet = Image.new('RGB', (len(OPTS) * 330 + 20, 760), (24, 26, 32)); sd = ImageDraw.Draw(sheet)
sd.text((20, 10), "Big (top), on your minimap at the button's real size (middle, then 3x), and as the Hub's title icon (bottom)", font=small, fill=(200, 204, 212))
for i, (k, name) in enumerate(OPTS):
    x = 20 + i * 330
    big = logo(k, 512)
    sd.text((x, 40), k + "  " + name, font=lab, fill=(230, 232, 238))
    sheet.paste(big.resize((230, 230), Image.LANCZOS), (x + 40, 76), big.resize((230, 230), Image.LANCZOS))
    m = mm_clean.copy(); flat_ring(m)
    for dirn, cx, cy in CHEVS: chevron(m, "double", dirn, cx, cy, 22)
    ic = big.resize((36, 36), Image.LANCZOS)
    mask = Image.new('L', m.size, 0); ImageDraw.Draw(mask).ellipse((ORB[0] - 20, ORB[1] - 20, ORB[0] + 20, ORB[1] + 20), fill=255)
    m.paste(Image.new('RGB', m.size, (0, 0, 0)), (0, 0), Image.new('L', m.size, 0))
    m.paste(ic, (ORB[0] - 18, ORB[1] - 18), ic)
    m.save('out_logo_mm_%s.png' % k)
    real = m.crop(ctx_crop)
    sheet.paste(real, (x, 320))
    sheet.paste(real.resize((real.width * 3 // 2 * 2 // 2, real.height * 3 // 2 * 2 // 2)).resize((real.width * 2 - 20, real.height * 2 - 20), Image.LANCZOS), (x + real.width - 150 + 160 - 160, 320 + real.height + 10)) if False else None
    sheet.paste(m.crop((ORB[0] - 30, ORB[1] - 30, ORB[0] + 30, ORB[1] + 30)).resize((150, 150), Image.LANCZOS), (x + 170, 320))
    # title bar icon: on the Hub's navy title strip, beside "AETHER HUB"
    bar = Image.new('RGB', (300, 44), (19, 40, 74)); bd = ImageDraw.Draw(bar)
    ti = big.resize((30, 30), Image.LANCZOS); bar.paste(ti, (8, 7), ti)
    bd.text((46, 11), "AETHER HUB", font=ImageFont.truetype(FONT, 20), fill=(77, 166, 255))
    sheet.paste(bar, (x, 500))
    sheet.paste(bar.resize((300, 44)), (x, 500))
sheet = sheet.crop((0, 0, sheet.width, 560))
sheet.save('out_aether_logo.png'); print("ok")
