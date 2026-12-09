# Action bar key numbers: now (10pt, white / Blizzard red) vs proposed (12pt, gold / light red / white)
# Built on the user's screenshot (Dec 9, 2026). Usage: python3 hotkey_range.py SCREENSHOT OUT.png
import sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

SRC, OUT = sys.argv[1], sys.argv[2]
FONT = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-Bold.ttf'
GOLD = (255, 176, 0); LRED = (255, 96, 88); BRED = (255, 26, 26); WHITE = (240, 240, 240)
GOLD_T = (255, 176, 0); NAVY = (19, 40, 74); DIM = (170, 176, 188); BG = (16, 18, 24)
SCALE = 3                                   # upscale so the numbers are easy to judge
NOW_PX, NEW_PX = 11.6, 14                  # 10pt and 12pt as they render at this UI scale

src = np.array(Image.open(SRC).convert('RGB'))
X0, X1, Y0, Y1 = 36, 264, 192, 252        # main bar, keys 1-4
KEYS = [('1', 93), ('2', 148), ('3', 203), ('4', 258)]   # label right edges

def label_mask(img):
    m = np.zeros(img.shape[:2], np.uint8)
    for _, rx in KEYS:
        box = img[197:212, rx - 12:rx + 3]
        sub = ((box.min(axis=2) > 140) & (box.max(axis=2) - box.min(axis=2) < 60)).astype(np.uint8)
        m[197:212, rx - 12:rx + 3] = sub
    return m

mask = label_mask(src)
clean = cv2.inpaint(src, cv2.dilate(mask, np.ones((3, 3), np.uint8), 2) * 255, 3, cv2.INPAINT_TELEA)

def now(color):
    img = src.copy().astype(float)
    if color is not None:
        sel = mask.astype(bool)
        img[sel] = img[sel] * np.array(color) / 255.0
    return Image.fromarray(img.clip(0, 255).astype(np.uint8))

def proposed(colors, stroke=1, shadow=0, halo=False, spread=3, blur=1.6, passes=2):
    im = Image.fromarray(clean.copy()).convert('RGBA')
    f = ImageFont.truetype(FONT, NEW_PX)
    if halo:      # soft dark glow behind the number (a small blurred backing)
        from PIL import ImageFilter
        g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        for k, rx in KEYS:
            gd.text((rx + 1, 197), k, font=f, fill=(0, 0, 0, 255), anchor='ra', stroke_width=spread, stroke_fill=(0, 0, 0, 255))
        g = g.filter(ImageFilter.GaussianBlur(blur))
        for _ in range(passes): im.alpha_composite(g)
    if shadow:    # drop shadow down-right, like SetShadowOffset(n, -n)
        s = Image.new('RGBA', im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(s)
        for k, rx in KEYS:
            sd.text((rx + 1 + shadow, 197 + shadow), k, font=f, fill=(0, 0, 0, 255), anchor='ra', stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
        im.alpha_composite(s)
    d = ImageDraw.Draw(im)
    for (k, rx), c in zip(KEYS, colors):
        d.text((rx + 1, 197), k, font=f, fill=c, anchor='ra', stroke_width=stroke, stroke_fill=(0, 0, 0))
    return im.convert('RGB')

def strip(im):
    c = im.crop((X0, Y0, X1, Y1))
    return c.resize((c.width * SCALE, c.height * SCALE), Image.NEAREST)

MIX = [LRED, LRED, GOLD, GOLD]
rows = [
    ("A. Thin outline (current Aether look, 12pt)", strip(proposed(MIX))),
    ("B. Thin outline + 1px drop shadow", strip(proposed(MIX, shadow=1))),
    ("C. Thick outline", strip(proposed(MIX, stroke=2))),
    ("C/D 1. Thin outline + tighter, firmer glow", strip(proposed(MIX, halo=True, spread=2, blur=1.0, passes=2))),
    ("C/D 2. Thick outline + faint glow  (your lean)", strip(proposed(MIX, stroke=2, halo=True, spread=3, blur=1.4, passes=1))),
    ("D. Thin outline + soft dark glow behind", strip(proposed(MIX, halo=True))),
]
W = rows[0][1].width + 40
H = 60 + sum(r[1].height + 40 for r in rows)
out = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(out)
d.text((20, 14), "All key number options, 12pt (3x zoom)", font=ImageFont.truetype(FONT.replace('Bold', 'SemiBold'), 22), fill=GOLD_T)
y = 56
for t, im in rows:
    d.text((20, y), t, font=ImageFont.truetype(FONT.replace('Bold', 'Regular'), 16), fill=DIM)
    out.paste(im, (20, y + 26)); y += im.height + 40
out.save(OUT)
