# Narrower aggro flames (user Dec 22 05:56: "can you make the aggro flame a
# bit narrower?"). The fire ring's tips now reach 1.22 x the crest's radius
# (tools/gen_threat_ring.py thr_fire); options with the tips nearer the rim,
# on the user's 04:07 clip (2 s, no aggro: the water ring painted over).
#   python3 mock/threat_flame_narrow.py <outdir>
import os, sys, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('g', os.path.join(HERE, '..', 'tools', 'gen_threat_ring.py'))
g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FONT = ImageFont.truetype(os.path.join(HERE, '..', 'AetherHub', 'Media', 'Fonts', 'FiraSans-Bold.ttf'), 24)
base = Image.open(os.path.join(HERE, 'ref', 'clip_0407_02s.png')).convert('RGB')
CX, CY, R = 846.0, 1082.0, 54.0          # the player's crest on the clip (face edge = gold line at 0.80 R)
X0, Y0, W, H = 760, 1000, 260, 170
Z = 3
TIPS = [(1.22, 'now (1.22)'), (1.15, 'A  1.15'), (1.10, 'B  1.10'), (1.06, 'C  1.06')]
FRAMES = (0, 6)


def cells(tip):
    at = g.atlas(g.flame_frames(tip, 1.0, None, (0.10, 0.02, 0.01)))
    return [at.crop(((f % 4) * g.CELL, (f // 4) * g.CELL, (f % 4 + 1) * g.CELL, (f // 4 + 1) * g.CELL)) for f in FRAMES]


def put(bg, cell, s):
    box = 2 * R * g.SPILL * s
    art = cell.resize((int(round(box)), int(round(box))), Image.LANCZOS)
    x = (CX - X0) * s - box / 2; y = (CY - Y0) * s - box / 2
    out = bg.convert('RGBA'); out.alpha_composite(art, (int(round(x)), int(round(y))))
    return out.convert('RGB')


crop = base.crop((X0, Y0, X0 + W, Y0 + H))
big = crop.resize((W * Z, H * Z), Image.LANCZOS)
cols = []
for tip, label in TIPS:
    cs = cells(tip)
    zs = [put(big, c, Z) for c in cs]
    act = put(crop, cs[0], 1)
    col = Image.new('RGB', (W * Z, 40 + H * Z * 2 + 10 + H + 10), (14, 16, 20))
    d = ImageDraw.Draw(col); d.text((10, 6), label, font=FONT, fill=(250, 214, 110))
    col.paste(zs[0], (0, 40)); col.paste(zs[1], (0, 40 + H * Z))
    col.paste(act, (10, 40 + 2 * H * Z + 10))
    cols.append(col)
sheet = Image.new('RGB', (sum(c.width for c in cols) + 10 * (len(cols) - 1), cols[0].height), (14, 16, 20))
x = 0
for c in cols:
    sheet.paste(c, (x, 0)); x += c.width + 10
sheet.save(os.path.join(OUT, 'flame_narrow.png'))
print('ok', sheet.size)
