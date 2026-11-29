# Bank side tab glyph options (user Nov 28 11:16: the bank's chest tab still
# shows Blizzard's icon; other side tabs have flat gold glyphs).
# Usage: python3 -I bank_tab.py <bank_screenshot.png> <outdir>
import sys, math
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1], sys.argv[2]
W, K = 255, 0
GOLD = (255, 176, 0); NAVY = (19, 40, 74); BLUE = (77, 166, 255)


def chest(d, n):                     # A: treasure chest, domed lid
    d.rounded_rectangle([n*.12, n*.46, n*.88, n*.86], radius=n*.05, fill=W)      # body
    d.chord([n*.12, n*.18, n*.88, n*.66], 180, 360, fill=W)                      # dome
    d.rectangle([n*.12, n*.40, n*.88, n*.46], fill=W)
    d.rectangle([n*.12, n*.44, n*.88, n*.49], fill=K)                            # lid seam
    for x in (n*.27, n*.73):                                                     # straps
        d.rectangle([x - n*.035, n*.22, x + n*.035, n*.86], fill=K)
        d.rectangle([x - n*.015, n*.24, x + n*.015, n*.84], fill=W)
    d.rounded_rectangle([n*.42, n*.40, n*.58, n*.60], radius=n*.03, fill=K)      # lock plate
    d.ellipse([n*.47, n*.45, n*.53, n*.51], fill=W)
    d.rectangle([n*.485, n*.50, n*.515, n*.56], fill=W)


def open_chest(d, n):                # B: open chest, coins inside
    d.rounded_rectangle([n*.12, n*.52, n*.88, n*.88], radius=n*.05, fill=W)      # body
    d.polygon([(n*.14, n*.40), (n*.24, n*.14), (n*.86, n*.14), (n*.86, n*.22),
               (n*.30, n*.22), (n*.22, n*.42)], fill=W)                          # lid swung back
    for i, (x, y) in enumerate([(.30, .47), (.46, .44), (.62, .46), (.76, .49), (.38, .38), (.55, .36)]):
        r = n*.085
        d.ellipse([n*x - r, n*y - r, n*x + r, n*y + r], fill=W)
        d.ellipse([n*x - r*.55, n*y - r*.55, n*x + r*.55, n*y + r*.55], outline=K, width=max(2, int(n*.016)))
    d.rectangle([n*.12, n*.55, n*.88, n*.59], fill=K)                            # rim seam
    d.rounded_rectangle([n*.43, n*.58, n*.57, n*.74], radius=n*.03, fill=K)
    d.ellipse([n*.475, n*.62, n*.525, n*.67], fill=W)


def coin_bag(d, n):                  # D: money sack
    d.ellipse([n*.16, n*.34, n*.84, n*.90], fill=W)                             # sack
    d.polygon([(n*.36, n*.38), (n*.30, n*.16), (n*.42, n*.24), (n*.50, n*.12),
               (n*.58, n*.24), (n*.70, n*.16), (n*.64, n*.38)], fill=W)          # gathered top
    d.rectangle([n*.33, n*.33, n*.67, n*.38], fill=K)                            # tie
    c, r = (n*.5, n*.63), n*.15
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=K)
    r2 = n*.10
    d.ellipse([c[0] - r2, c[1] - r2, c[0] + r2, c[1] + r2], fill=W)
    d.rectangle([c[0] - n*.02, c[1] - n*.07, c[0] + n*.02, c[1] + n*.07], fill=K)


def strongbox(d, n):                 # C: strongbox (copied from bank_ah_crest.py, which runs on import)
    d.rounded_rectangle([n*.12, n*.30, n*.88, n*.84], radius=n*.05, fill=W)
    d.rectangle([n*.12, n*.44, n*.88, n*.48], fill=K)
    d.rounded_rectangle([n*.22, n*.16, n*.78, n*.32], radius=n*.06, outline=W, width=int(n*.05))
    d.rounded_rectangle([n*.41, n*.40, n*.59, n*.62], radius=n*.03, fill=K)
    d.ellipse([n*.47, n*.46, n*.53, n*.52], fill=W)
    d.rectangle([n*.485, n*.50, n*.515, n*.57], fill=W)


def glyph(fn, size, S=8):
    N = size * S
    im = Image.new('L', (N, N), 0); fn(ImageDraw.Draw(im), N)
    a = im.resize((size, size), Image.LANCZOS)
    g = Image.new('RGBA', (size, size), GOLD + (0,)); g.putalpha(a)
    return g


OPTS = [("A  Treasure chest", chest), ("B  Open chest", open_chest),
        ("C  Strongbox", strongbox), ("D  Coin sack", coin_bag)]


def tab_img(fn, size, S=6):
    """navy rounded tab, thick gold frame (open tab, style B), gold glyph"""
    n = size * S
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rad = int(n * .10)
    d.rounded_rectangle([0, 0, n - 1, n - 1], radius=rad, fill=GOLD + (255,))
    t = int(n * .055)
    d.rounded_rectangle([t, t, n - 1 - t, n - 1 - t], radius=rad - t, fill=NAVY + (255,))
    g = glyph(fn, int(size * .62), S=8).resize((int(n * .62), int(n * .62)), Image.LANCZOS)
    im.alpha_composite(g, (int(n * .19), int(n * .19)))
    return im.resize((size, size), Image.LANCZOS)


shot = Image.open(src).convert('RGBA')
BOX = (736, 154, 814, 229)            # Blizzard's chest tab on the screenshot
size = BOX[2] - BOX[0]
font = ImageFont.truetype('/home/claude/aether-repo/AetherHub/Media/Fonts/FiraSans-Bold.ttf', 22)

# actual size: the window's right part with each option
crop = (430, 40, 835, 330)
cw, ch = crop[2] - crop[0], crop[3] - crop[1]
pad, lab = 14, 36
sheet = Image.new('RGB', (4 * (cw + pad) + pad, ch + lab + pad), (24, 26, 32))
dr = ImageDraw.Draw(sheet)
zoom = Image.new('RGB', (4 * (240 + pad) + pad, 240 + lab + pad), (24, 26, 32))
dz = ImageDraw.Draw(zoom)
for i, (name, fn) in enumerate(OPTS):
    s = shot.copy()
    s.alpha_composite(tab_img(fn, size), (BOX[0], BOX[1] + (BOX[3] - BOX[1] - size) // 2))
    x = pad + i * (cw + pad)
    sheet.paste(s.crop(crop).convert('RGB'), (x, lab))
    dr.text((x + 4, 6), name, font=font, fill=(235, 235, 240))
    zx = pad + i * (240 + pad)
    zoom.paste(tab_img(fn, 240).convert('RGB') if False else Image.alpha_composite(
        Image.new('RGBA', (240, 240), (24, 26, 32, 255)), tab_img(fn, 240)).convert('RGB'), (zx, lab))
    dz.text((zx + 4, 6), name, font=font, fill=(235, 235, 240))
sheet.save(f'{out}/bank_tab_actual.png'); zoom.save(f'{out}/bank_tab_zoom.png')
print('ok')
