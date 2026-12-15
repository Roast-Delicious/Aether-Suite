# The close X, brighter gold (user Dec 15 14:44: "Xs are too dark. more of a
# gold color"), on the Pack header from the user's screenshot, real size and 8x.
from PIL import Image, ImageDraw, ImageFont
SHOT = Image.open('/mnt/user-data/uploads/526336c3-image.png').convert('RGBA')
s = SHOT.size[0] / 2419
BOX = (int(2225 * s), int(648 * s), int(2345 * s), int(685 * s))
FD = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-'
SS = 4
def symbol(base, dark_k, dark_w, lite, groove):
    S = 64 * SS; L = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    dark = tuple(int(c * dark_k) for c in base)
    c = S / 2; k = 15 * SS; w = int(5.5 * SS); o = int(1.6 * SS)
    def x(dx, dy, col, width):
        d.line([c - k + dx, c - k + dy, c + k + dx, c + k + dy], fill=col, width=width)
        d.line([c - k + dx, c + k + dy, c + k + dx, c - k + dy], fill=col, width=width)
    if groove: x(0, -o, dark + (255,), w)
    if lite: x(0, o, lite + (200,), int(w * 0.6))
    x(0, 0, base + (255,), w)
    if groove: x(0, -o, dark + (200,), int(w * dark_w))
    return L.resize((64, 64), Image.LANCZOS)
LOOKS = [
    ("Now", symbol((205, 145, 20), 0.35, 0.45, (255, 221, 65), True)),
    ("A: Aether gold, same cut", symbol((255, 176, 0), 0.55, 0.45, (255, 235, 140), True)),
    ("B: Aether gold, faint cut", symbol((255, 186, 30), 0.7, 0.25, (255, 240, 170), True)),
    ("C: plain Aether gold", symbol((255, 176, 0), 1, 0, None, False)),
]
crop = SHOT.crop(BOX)
# the X box: find it (blue square) — measured: x 91..114, y 7..30 in this crop at 2560 wide
bx0, by0, bx1, by1 = 92, 8, 113, 29
fill = crop.getpixel((bx0 + 2, by0 + 2))
tiles = []
for name, sym in LOOKS:
    im = crop.copy()
    if name != "Now":
        ImageDraw.Draw(im).rectangle([bx0 + 1, by0 + 1, bx1 - 1, by1 - 1], fill=fill)
        sz = 16; im.alpha_composite(sym.resize((sz, sz), Image.LANCZOS), ((bx0 + bx1) // 2 - sz // 2 + 1, (by0 + by1) // 2 - sz // 2 + 1))
    big = im.resize((im.width * 6, im.height * 6), Image.NEAREST)
    t = Image.new('RGBA', (big.width + im.width + 30, big.height + 40), (16, 18, 24, 255))
    ImageDraw.Draw(t).text((10, 6), name, font=ImageFont.truetype(FD + 'SemiBold.ttf', 22), fill=(255, 176, 0))
    t.alpha_composite(im, (10, 40 + big.height // 2 - im.height // 2)); t.alpha_composite(big, (im.width + 20, 36))
    tiles.append(t)
W = max(t.width for t in tiles); H = sum(t.height + 8 for t in tiles)
out = Image.new('RGBA', (W + 16, H + 8), (10, 11, 14, 255)); y = 8
for t in tiles: out.alpha_composite(t, (8, y)); y += t.height + 8
out.convert('RGB').save('/home/claude/mk/close_x_gold.png'); print(out.size, crop.size, fill)
