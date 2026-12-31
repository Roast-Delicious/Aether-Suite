# Class trainers' glow in the class color (user Dec 31 09:02), on a crop of his
# Orgrimmar map. The blue glow is taken off first by undoing the blend.
# usage: npc_glow_class.py <screenshot 2560x1600> <grid.png> <map.png>
import sys, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.realpath(__file__)) + '/../AetherHub/Media/'
im = np.asarray(Image.open(sys.argv[1]).convert('RGB'), np.float32) / 255
T = np.asarray(Image.open(H + 'wp_glow.tga').convert('RGBA'), np.float32)[..., 3] / 255
BLUE = np.float32((.04, .24, .85)); W = 72.0   # measured off the screenshot
HUNT = (725.5, 402.6)
CLS = [('Druid', (1, .49, .04)), ('Hunter', (.67, .83, .45)), ('Mage', (.25, .78, .92)), ('Paladin', (.96, .55, .73)), ('Priest', (1, 1, 1)),
       ('Rogue', (1, .96, .41)), ('Shaman', (0, .44, .87)), ('Warlock', (.53, .53, .93)), ('Warrior', (.78, .61, .43))]
def tex(x0, y0, w, h, z, cx, cy, s=W):          # the glow's alpha over a crop, z px per screen px
    yy, xx = np.mgrid[0:h * z, 0:w * z].astype(np.float32); k = T.shape[0]
    xx = (xx + .5) / z + x0; yy = (yy + .5) / z + y0
    return cv2.remap(T, ((xx - cx) / s + .5) * k - .5, ((yy - cy) / s + .5) * k - .5, cv2.INTER_LINEAR, borderValue=0)[..., None]
def unglow(a):
    g = a * tex(0, 0, im.shape[1], im.shape[0], 1, *HUNT); return np.clip((im - g * BLUE) / (1 - g), 0, 1)
A = float(os.environ.get('A', .6)); base = unglow(A)
m = np.zeros(im.shape[:2], np.uint8); cv2.circle(m, (int(HUNT[0] * 16), int(HUNT[1] * 16)), int(10.6 * 16), 1, -1, shift=4)
x0, y0, x1, y1 = 640, 330, 820, 480
bare = im.copy(); c = (np.clip(base[y0:y1, x0:x1], 0, 1) * 255).astype(np.uint8)
bare[y0:y1, x0:x1] = cv2.inpaint(c, m[y0:y1, x0:x1], 5, cv2.INPAINT_TELEA).astype(np.float32) / 255
up = lambda a, z: np.clip(cv2.resize(a, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC), 0, 1)
F = lambda n, b='SemiBold': ImageFont.truetype(H + f'Fonts/FiraSans-{b}.ttf', n)
GOLD = (255, 176, 0)
def others(bx, by, w, h, z, out):              # icons next door stay on top of the glow
    for x, y in [(719.2, 380), (752.5, 361), (763.2, 381)]:
        k = np.zeros((h * z, w * z), np.float32); cv2.circle(k, (int((x - bx) * z * 16), int((y - by) * z * 16)), int(9.6 * z * 16), 1, -1, cv2.LINE_AA, 4)
        out[:] = out * (1 - k[..., None]) + up(im[by:by + h, bx:bx + w], z) * k[..., None]
def cell(col, name, kind, bx, by, w, h, z):
    out = up(bare[by:by + h, bx:bx + w], z)
    if kind == 'dark':                          # navy ground first, the color inside it
        g = tex(bx, by, w, h, z, *HUNT, s=W * 1.12); out = out * (1 - .80 * g) + .80 * g * np.float32((.03, .05, .12))
        g = tex(bx, by, w, h, z, *HUNT, s=W * .84); out = out * (1 - .80 * g) + .80 * g * np.float32(col)
    else:
        g = .45 * tex(bx, by, w, h, z, *HUNT); out = out * (1 - g) + g * np.float32(col)
    others(bx, by, w, h, z, out)
    p = Image.fromarray((out * 255 + .5).astype(np.uint8)).convert('RGBA'); S = 4; r = int(9.5 * z * S)
    pin = Image.new('RGBA', (2 * r, 2 * r)); d = ImageDraw.Draw(pin); d.ellipse((0, 0, 2 * r - 1, 2 * r - 1), tuple(int(v * 255) for v in col) + (255,))
    e = int(1.9 * z * S); d.ellipse((e, e, 2 * r - e, 2 * r - e), (15, 18, 26, 255))
    g = Image.open(H + f'class_{name.lower()}.tga').convert('RGBA').resize((int(1.75 * r),) * 2, 1); pin.alpha_composite(g, (r - g.width // 2, r - g.height // 2))
    pin = pin.resize((2 * r // S,) * 2, 1); p.alpha_composite(pin, (int((HUNT[0] - bx) * z) - pin.width // 2, int((HUNT[1] - by) * z) - pin.height // 2)); return p.convert('RGB')
def sheet(kinds, path):
    z, w, h = 5, 76, 70; cw, ch = w * z, h * z; g = 14; L = 46; out = Image.new('RGB', (3 * cw + 4 * g, sum(74 + 3 * (ch + L) for _ in kinds) + 10), (10, 18, 32)); d = ImageDraw.Draw(out); y = 0
    for kind, title in kinds:
        d.text((g, y + 40), title, GOLD, F(34), anchor='lm'); y += 74
        for i, (n, c) in enumerate(CLS):
            x = g + (i % 3) * (cw + g); yy = y + (i // 3) * (ch + L)
            out.paste(cell(c, n, kind, 688, 368, w, h, z), (x, yy)); d.text((x + cw / 2, yy + ch + 20), n, tuple(int(v * 255) for v in c), F(26), anchor='mm')
        y += 3 * (ch + L)
    out.save(path)
sheet([('plain', 'A   Same glow, class color'), ('dark', 'B   Class color with a dark edge')], sys.argv[2])
# Toast's own map: now, A, B. Profession trainers keep the blue.
bx, by, w, h, z = 555, 335, 262, 265, 3; g = 14; out = Image.new('RGB', (w * z + 2 * g, 3 * (h * z + 56) + g), (10, 18, 32)); d = ImageDraw.Draw(out)
now = up(im[by:by + h, bx:bx + w], z)
for i, (k, t) in enumerate(((None, 'Now'), ('plain', 'A   Same glow, class color'), ('dark', 'B   Class color with a dark edge'))):
    y = i * (h * z + 56); d.text((g, y + 29), t, GOLD, F(28), anchor='lm'); p = Image.fromarray((now * 255 + .5).astype(np.uint8))
    if k:
        c = cell(CLS[1][1], 'Hunter', k, 685, 362, 84, 84, z)
        real = Image.fromarray((up(im[362:446, 685:769], z) * 255 + .5).astype(np.uint8)); mk = Image.new('L', real.size); r = 9.6 * z; X, Y = (HUNT[0] - 685) * z, (HUNT[1] - 362) * z
        ImageDraw.Draw(mk).ellipse((X - r, Y - r, X + r, Y + r), 255); c.paste(real, (0, 0), mk); p.paste(c, ((685 - bx) * z, (362 - by) * z))
    out.paste(p, (g, y + 56))
out.save(sys.argv[3])
