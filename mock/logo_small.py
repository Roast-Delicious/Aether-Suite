# The Aether button on the minimap looks soft at its real size (user, Nov 30
# 15:55, Auberdine screenshot). Ideas drawn for that size: bolder shapes, fewer
# thin lines. Built on the user's screenshot.
import numpy as np
from PIL import Image, ImageDraw, ImageFont
SRC = '/mnt/user-data/uploads/52a05127-image.png'
FONT = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-Bold.ttf'
GOLD, BLUE, NAVY = (255, 176, 0), (77, 166, 255), (19, 38, 70)
CX, CY, D = 118, 302, 40
base = Image.open(SRC).convert('RGB')
def stroke(d, pts, col, w):
    d.line(pts, fill=col + (255,), width=int(w), joint="curve")
    for p in (pts[0], pts[-1]): d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=col + (255,))
def draw(kind, N):
    S = 16; M = N * S
    L = Image.new('RGBA', (M, M), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    c, r = M / 2, M / 2 * 0.97
    ring = 0.085 if kind != "now" else 0.07
    d.ellipse((c - r, c - r, c + r, c + r), fill=BLUE + (255,))
    ri = r * (1 - ring); d.ellipse((c - ri, c - ri, c + ri, c + ri), fill=NAVY + (255,))
    def orbit(w, front, rx=0.82, ry=0.30, tilt=-22):
        o = Image.new('RGBA', L.size, (0, 0, 0, 0)); od = ImageDraw.Draw(o)
        od.ellipse((c - r * rx, c - r * ry, c + r * rx, c + r * ry), outline=BLUE + (255,), width=int(r * w))
        if front: a = np.asarray(o).copy(); a[:int(c), :, 3] = 0; o = Image.fromarray(a)
        return o.rotate(tilt, resample=Image.BICUBIC, center=(c, c))
    if kind == "now":
        A, cross, aw, ow, orb = 0.48, 0.22, 0.16, 0.06, "full"
    elif kind == "A":      # bold A only
        A, cross, aw, ow, orb = 0.56, 0.26, 0.22, 0, None
    elif kind == "B":      # bold A, a thick swoosh in front (the orbit's near half only)
        A, cross, aw, ow, orb = 0.54, 0.25, 0.21, 0.11, "front"
    else:                  # C: bold A, full orbit but thicker and a little wider
        A, cross, aw, ow, orb = 0.52, 0.24, 0.20, 0.10, "full"
    if orb == "full": L = Image.alpha_composite(L, orbit(ow, False, rx=0.86, ry=0.32)); d = ImageDraw.Draw(L)
    w = r * aw
    stroke(d, [(c - r * A, c + r * 0.52), (c, c - r * 0.54), (c + r * A, c + r * 0.52)], GOLD, w)
    stroke(d, [(c - r * cross, c + r * 0.32), (c, c + r * 0.07), (c + r * cross, c + r * 0.32)], GOLD, w * 0.85)
    if orb: L = Image.alpha_composite(L, orbit(ow, True, rx=0.86 if orb == "full" else 0.88, ry=0.32 if orb == "full" else 0.34))
    return L.convert('RGBa').resize((N, N), Image.LANCZOS).convert('RGBA')
OPTS = [("Now", "now"), ("A  Bold A, no orbit", "A"), ("B  Bold A, swoosh in front", "B"), ("C  Bold A, thicker orbit", "C")]
lab = ImageFont.truetype(FONT, 19); small = ImageFont.truetype(FONT, 15)
crop = (70, 255, 250, 345)
cw, ch = crop[2] - crop[0], crop[3] - crop[1]
COL = 260
sheet = Image.new('RGB', (len(OPTS) * COL + 20, 60 + ch + 16 + 180 + 16 + 160 + 20), (24, 26, 32)); sd = ImageDraw.Draw(sheet)
sd.text((20, 8), "Actual size on your minimap (top), 3x (middle), the art alone (bottom)", font=small, fill=(200, 204, 212))
for i, (name, kind) in enumerate(OPTS):
    x = 20 + i * COL
    im = base.copy()
    if kind != "now":
        ic = draw(kind, D); im.paste(ic, (CX - D // 2, CY - D // 2), ic)
    sd.text((x, 32), name, font=lab, fill=(230, 232, 238))
    sheet.paste(im.crop(crop), (x, 62))
    z = im.crop((CX - 30, CY - 30, CX + 30, CY + 30)).resize((180, 180), Image.LANCZOS)
    sheet.paste(z, (x, 62 + ch + 16))
    big = draw(kind, 160)
    sheet.paste(big, (x + 10, 62 + ch + 16 + 180 + 16), big)
sheet.save('out_logo_small.png'); print("ok")
