# The target's health bar (mirrored, filling from the right) showed the
# vial's sealed end as blood hanging from the top at its right end (user
# Dec 22 08:41: "It should be at the bottom"). LQ.Cell mirrors the art left
# to right only; turning the blood over as well (mirror + flip, a half turn)
# puts that end's blood at the bottom. Only the full bar turns over: the
# vial's blood already lies along the bottom. Rage flames etc. are untouched.
#   python3 mock/target_blood_flip.py <outdir>
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
M = os.path.join(HERE, '..', 'AetherHub', 'Media')
F = ImageFont.truetype(os.path.join(HERE, '..', 'AetherHub', 'Media', 'Fonts', 'FiraSans-Bold.ttf'), 24)
FN = ImageFont.truetype(os.path.join(HERE, '..', 'AetherHub', 'Media', 'Fonts', 'FiraSans-SemiBold.ttf'), 44)
W, H, Z = 237, 15, 5       # the target's bar in UI units (about) and the zoom


def cell(name, i=0):
    im = Image.open(os.path.join(M, name + '.tga')).convert('RGBA')
    return im.crop(((i % 8) * 256, (i // 8) * 16, (i % 8 + 1) * 256, (i // 8 + 1) * 16))


def bar(art, flipv, left, right):
    a = art.transpose(Image.FLIP_LEFT_RIGHT)
    if flipv: a = a.transpose(Image.FLIP_TOP_BOTTOM)
    a = a.resize((W * Z, H * Z), Image.LANCZOS)
    bg = Image.new('RGBA', (W * Z + 40, H * Z + 40), (10, 12, 18, 255))
    m = Image.new('L', (W * Z, H * Z), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, W * Z - 1, H * Z - 1], radius=10, fill=255)
    bg.paste(a, (20, 20), m)
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle([18, 18, W * Z + 21, H * Z + 21], radius=12, outline=(77, 166, 255), width=3)
    d.text((60, 20 + H * Z / 2), left, font=FN, fill=(255, 255, 255), anchor='lm')
    d.text((W * Z - 20, 20 + H * Z / 2), right, font=FN, fill=(255, 255, 255), anchor='rm')
    return bg.convert('RGB')


rows = []
for lab, art, fv in (("Full bar now: its right end hangs from the top", cell('liq_blood_full', 0), False),
                     ("Full bar fixed: turned over, the blood settles at the bottom", cell('liq_blood_full', 0), True),
                     ("The vial after a hit: unchanged (its blood already lies at the bottom)", cell('liq_blood', 0), False)):
    for sub in ("",):
        b = bar(art, fv, "1745", "100%")
        t = Image.new('RGB', (b.width, b.height + 40), (14, 16, 20)); t.paste(b, (0, 40))
        ImageDraw.Draw(t).text((10, 8), lab, font=F, fill=(250, 214, 110)); rows.append(t)
sheet = Image.new('RGB', (rows[0].width, sum(r.height for r in rows)), (14, 16, 20))
y = 0
for r in rows: sheet.paste(r, (0, y)); y += r.height
sheet.save(os.path.join(OUT, 'target_blood_flip.png')); print('ok', sheet.size)
