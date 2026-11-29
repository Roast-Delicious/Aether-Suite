# Minimap ring color options, painted onto the user's screenshot (Nov 28).
# Usage: python3 -I ring_colors.py <screenshot.png> <outdir>
# Recolors only the ring (annulus, bluish pixels, not the three buttons),
# keeping its bevel shading: brightness -> dark / base / light ramp.
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1], sys.argv[2]
im = np.array(Image.open(src).convert('RGB')).astype(np.float32)
H, W, _ = im.shape
CX, CY = 195.5, 202.5          # ring center (fitted)
R_IN, R_OUT = 143.0, 162.0     # ring band incl. anti-aliased edges
BUTTONS = [(88, 95), (301, 93), (115, 333)]   # magnifier, sun, bottom-left

yy, xx = np.mgrid[0:H, 0:W]
d = np.hypot(xx - CX, yy - CY)
r, g, b = im[..., 0], im[..., 1], im[..., 2]
ring = (d >= R_IN) & (d <= R_OUT) & (b > r + 6) & (b >= g)
for bx, by in BUTTONS:
    ring &= np.hypot(xx - bx, yy - by) > 21

lo, hi = np.percentile(b[ring], 4), np.percentile(b[ring], 97)
t = np.clip((b - lo) / (hi - lo), 0, 1)

GOLD = np.array([255, 176, 0.])
BLUE = np.array([77, 166, 255.])
NAVY = np.array([19, 40, 74.])
CREAM = np.array([255, 236, 196.])
WHITE = np.array([255, 255, 255.])


def ramp(base, light, dark_k=0.32):
    dark = base * dark_k
    tt = t[..., None]
    a = dark + (base - dark) * np.clip(tt / 0.65, 0, 1)
    c = base + (light - base) * np.clip((tt - 0.65) / 0.35, 0, 1)
    return np.where(tt < 0.65, a, c)


def recolor(base, light, dark_k=0.32):
    o = im.copy()
    o[ring] = ramp(base, light, dark_k)[ring]
    return o


def edges(img, color, width=1.4):
    """thin lines on the ring's inner and outer edge (anti-aliased)"""
    o = img.copy()
    band = (d >= R_IN) & (d <= R_OUT)
    for bx, by in BUTTONS:
        band &= np.hypot(xx - bx, yy - by) > 21
    band &= ~((r > 120) & (b < 90))          # not on the gold chevrons
    band &= ~((r + g + b) < 45) | ring        # nor their dark outlines
    for rad in (146.3, 158.7):
        a = np.clip(1 - np.abs(d - rad) / width, 0, 1) * band
        o = o * (1 - a[..., None]) + color * a[..., None]
    return o


opts = [
    ("A  Navy (today)", im),
    ("B  Aether Blue", recolor(BLUE, 0.55 * BLUE + 0.45 * WHITE, 0.30)),
    ("C  Aether Gold", recolor(GOLD, CREAM, 0.30)),
    ("D  Deep blue", recolor(np.array([42, 95, 168.]), BLUE * 0.8 + WHITE * 0.2, 0.32)),
    ("E  Navy, gold edges", edges(im, GOLD)),
]

font = ImageFont.truetype('/home/claude/aether-repo/AetherHub/Media/Fonts/FiraSans-Bold.ttf', 22)
pad, lab = 16, 40

# actual size, side by side
sheet = Image.new('RGB', (len(opts) * (W + pad) + pad, H + lab + pad), (24, 26, 32))
dr = ImageDraw.Draw(sheet)
for i, (name, a) in enumerate(opts):
    x = pad + i * (W + pad)
    sheet.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (x, lab))
    dr.text((x + 4, 8), name, font=font, fill=(235, 235, 240))
sheet.save(f'{out}/ring_options_actual.png')

# zoom 3x on the top-right of the ring (sun + right chevron)
box = (215, 40, 375, 230)
zw, zh = (box[2] - box[0]) * 3, (box[3] - box[1]) * 3
z = Image.new('RGB', (3 * (zw + pad) + pad, 2 * (zh + lab) + pad), (24, 26, 32))
dz = ImageDraw.Draw(z)
for i, (name, a) in enumerate(opts):
    col, row = i % 3, i // 3
    x, y = pad + col * (zw + pad), row * (zh + lab)
    crop = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).crop(box).resize((zw, zh), Image.LANCZOS)
    z.paste(crop, (x, y + lab))
    dz.text((x + 4, y + 8), name, font=font, fill=(235, 235, 240))
z.save(f'{out}/ring_options_zoom.png')
print('ok', sheet.size, z.size)
