# Unit frame marks (user, Dec 1 06:21, mockups mock/elite_frames2.py and
# mock/rare_crown.py): full-color art, drawn around the crest.
#   mark_wings    elite: three flat gold feathers each side, navy edge
#   mark_upright  elite: the upright gold feather at noon (in place of the
#                 old chevron); a rare elite shows the crown there instead
#   mark_crown    rare: gold crown with a curved base on the ring, navy jewel
#   badge_skull   boss: a red badge with a bone-white skull
# The three marks are square, MARK_SCALE x the crest's size, centered on the
# crest (must match AetherFrames.lua); the crest's ring is at radius 1/4 of
# the texture (R = 64 of 256). Colors are baked in (vertex color white).
import math, struct, numpy as np
from PIL import Image, ImageDraw
OUT = '/home/claude/brand/AetherHub/Media/'
GOLD, GOLD_D, NAVY = (255, 176, 0), (196, 128, 0), (14, 26, 48)
JEWEL, JEWEL_HI = (30, 58, 104), (110, 160, 225)
MARK_SCALE = 2.0
N, SS = 256, 4
C, R = (N / 2, N / 2), N / (2 * MARK_SCALE)          # crest center, ring radius
K = R / 54                                           # the mockups were drawn for R = 54

def write_tga(path, im):
    a = np.asarray(im.convert('RGBA'))
    h, w = a.shape[:2]
    bgra = a[::-1][..., [2, 1, 0, 3]]
    hdr = struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8)
    with open(path, 'wb') as fh: fh.write(hdr); fh.write(bgra.tobytes())

def canvas():
    L = Image.new('RGBA', (N * SS, N * SS), (0, 0, 0, 0)); return L, ImageDraw.Draw(L)
def S(pts): return [(x * SS, y * SS) for x, y in pts]
def finish(L): return L.resize((N, N), Image.LANCZOS)

def feather(d, side, ang, length, wdt, col, upright=False):
    length, wdt = length * K, wdt * K
    a = math.radians(ang)
    bx, by = C[0] + side * math.cos(a) * (R - 4 * K), C[1] - math.sin(a) * (R - 4 * K)
    dirA = a if upright else a - math.radians(30)
    left, right = [], []
    for i in range(25):
        t = i / 24
        x = bx + side * (math.cos(dirA) * length * t + 0.18 * length * t * t * math.sin(dirA))
        y = by - (math.sin(dirA) * length * t - 0.18 * length * t * t * math.cos(dirA))
        hw = wdt / 2 * (math.sin(math.pi * min(t * 1.15, 1)) ** 0.8) * (1 - 0.6 * t)
        nx, ny = math.sin(dirA) * side, math.cos(dirA)
        left.append((x - nx * hw, y - ny * hw)); right.append((x + nx * hw, y + ny * hw))
    poly = left + right[::-1]
    d.polygon(S(poly), fill=NAVY + (255,), outline=NAVY + (255,), width=int(2.4 * K * SS))
    cx = sum(x for x, _ in poly) / len(poly); cy = sum(y for _, y in poly) / len(poly)
    d.polygon(S([(cx + (x - cx) * 0.8, cy + (y - cy) * 0.8) for x, y in poly]), fill=col + (255,))

def wings():
    L, d = canvas()
    for side in (-1, 1):
        for ang, length, wdt in ((38, 30, 9), (56, 38, 11), (74, 30, 9)):
            feather(d, side, ang, length, wdt, GOLD)
    return finish(L)

def upright():
    L, d = canvas(); feather(d, 1, 90, 34, 12, GOLD, upright=True); return finish(L)

def crown():
    L, d = canvas()
    x, w, h = C[0], 15 * K, 17 * K
    Rb = R + 0.5 * K
    def arc_y(px, lift=0): return C[1] - math.sqrt(max(Rb ** 2 - (px - C[0]) ** 2, 0)) - lift
    xs = [x - w + 2 * w * i / 30 for i in range(31)]
    bottom = [(px, arc_y(px)) for px in xs]
    tips = [(x - w, h * 0.62), (x - w * 0.5, h * 0.32), (x, h), (x + w * 0.5, h * 0.32), (x + w, h * 0.62)]
    top = [(px, arc_y(px, lift)) for px, lift in tips]
    outline = [bottom[0]] + top + bottom[::-1][:-1]
    band_top = [(px, arc_y(px, 4 * K)) for px in xs]
    balls = [top[0], top[2], top[4]]
    d.polygon(S(outline), fill=NAVY + (255,), outline=NAVY + (255,), width=int(3.2 * K * SS))
    for tx, ty in balls:
        r = 3.8 * K; d.ellipse(S([(tx - r, ty - r), (tx + r, ty + r)]), fill=NAVY + (255,))
    d.polygon(S(outline), fill=GOLD + (255,))
    d.polygon(S(bottom + band_top[::-1]), fill=GOLD_D + (255,))
    for tx, ty in balls:
        r = 2.6 * K; d.ellipse(S([(tx - r, ty - r), (tx + r, ty + r)]), fill=GOLD + (255,))
    jx, jy, r = x, arc_y(x, 2.4 * K), 2.9 * K
    d.ellipse(S([(jx - r - 1.1 * K, jy - r - 1.1 * K), (jx + r + 1.1 * K, jy + r + 1.1 * K)]), fill=NAVY + (255,))
    d.ellipse(S([(jx - r, jy - r), (jx + r, jy + r)]), fill=JEWEL + (255,))
    d.ellipse(S([(jx - r * 0.55, jy - r * 0.75), (jx + r * 0.05, jy - r * 0.15)]), fill=JEWEL_HI + (255,))
    return finish(L)

def skull():          # fills the badge disc (64 x 64)
    M = 64; L = Image.new('RGBA', (M * SS, M * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    c, k = M / 2, M / 29                              # the mockup's badge was 29 across
    RED, BONE = (200, 40, 40, 255), (245, 240, 230, 255)
    def E(x0, y0, x1, y1, f): d.ellipse([v * SS for v in (x0, y0, x1, y1)], fill=f)
    E(0, 0, M, M, RED)
    h = 7 * k; E(c - h, c - h - 2 * k, c + h, c + h - 3 * k, BONE)
    d.rectangle([v * SS for v in (c - 4 * k, c + 2 * k, c + 4 * k, c + 7 * k)], fill=BONE)
    for ex in (-3, 3): E(c + (ex - 2) * k, c - 3 * k, c + (ex + 2) * k, c + 1 * k, RED)
    for tx in (-2, 0, 2):
        d.line([((c + tx * k) * SS, (c + 4 * k) * SS), ((c + tx * k) * SS, (c + 7 * k) * SS)], fill=RED, width=int(k * SS))
    return L.resize((M, M), Image.LANCZOS)

for name, im in (('mark_wings', wings()), ('mark_upright', upright()), ('mark_crown', crown()), ('badge_skull', skull())):
    write_tga(OUT + name + '.tga', im)
    im.save('/tmp/' + name + '.png')
print('ok')
