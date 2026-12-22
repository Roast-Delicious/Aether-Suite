# User Dec 22 09:32: "if you were to fix the blood outside the border look,
# what would that look like". The glass's white sheen (liq_glass rows 0-2)
# sits one row below the bar's top, so a row of blood and the full bar's red
# glow show above it, and the sheen reads as the border. Options, painted on
# the user's screenshot (bars at y 143-177): the sheen is unblended (white
# 255,235,235 at a measured alpha per row) to get the blood under it, then
#   A  the sheen moved up to the top edge: nothing above it
#   B  the sheen stays; above it, glass, no blood (the blood fills to it)
#   C  no hard line: a soft, wide reflection a little lower in the blood
#   python3 mock/blood_sheen_options.py <shot> <outdir>
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
SHOT, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
FT = ImageFont.truetype(os.path.join(HERE, '..', 'AetherHub', 'Media', 'Fonts', 'FiraSans-Bold.ttf'), 22)
im = Image.open(SHOT).convert('RGB'); A0 = np.asarray(im).astype(float)
Y0, Y1 = 143, 178                                   # the bar's inside
BARS = [(262, 737), (927, 1412)]                    # your health bar, the target's
W = np.array([255, 235, 235.])
ys = np.arange(Y0, Y1)
def sheen(yc, peak=0.80, sig=1.3): return peak * np.exp(-((ys - yc) / sig) ** 2)
a_now = sheen(148.2)
def text_mask(seg):
    lum = seg.mean(2); sat = seg.max(2) - seg.min(2)
    t = (lum > 150) & (sat < 60)
    t[:9] = False                                   # the sheen rows are not text
    from scipy.ndimage import binary_dilation
    return binary_dilation(t, iterations=2)
def variant(kind):
    A = A0.copy()
    for x0, x1 in BARS:
        seg = A0[Y0:Y1, x0:x1].copy(); keep = text_mask(seg)
        a = a_now[:, None, None]
        blood = np.clip((seg - W * a) / np.maximum(1 - a, 0.2), 0, 255)
        # where the sheen was strong the unblend is noisy: take the row below
        strong = a_now > 0.45
        for i in np.where(strong)[0]: blood[i] = blood[np.where(~strong)[0][np.where(~strong)[0] > i][0]]
        if kind == "now": new = seg
        elif kind == "A":
            b = blood.copy(); b[:3] = blood[3:6] * 0.85        # the top rows: blood, under the sheen now
            al = sheen(144.3, 0.85, 1.25)[:, None, None]
            new = b * (1 - al) + W * al
        elif kind == "B":
            b = blood.copy()
            glass = np.array([30, 22, 24.])
            top = np.clip((150.5 - ys) / 1.0, 0, 1)[:, None, None]   # glass above the line, blood from it down
            b = b * (1 - top) + glass * top
            al = a_now[:, None, None]
            new = b * (1 - al) + W * al
        elif kind == "C":
            al = sheen(153.5, 0.16, 3.2)[:, None, None]
            new = blood * (1 - al) + W * al
        new = np.where(keep[..., None], seg, new)
        A[Y0:Y1, x0:x1] = new
    return Image.fromarray(A.clip(0, 255).astype(np.uint8))
V = [("Now", variant("now")), ("A: the sheen on the very top edge", variant("A")),
     ("B: the sheen stays; nothing but glass above it", variant("B")),
     ("C: no hard line, a soft reflection lower in the blood", variant("C"))]
Z = 3
rows = []
for title, v in V:
    p = v.crop((620, 125, 760, 195)).resize((140 * Z, 70 * Z), Image.LANCZOS)
    t = v.crop((905, 125, 1045, 195)).resize((140 * Z, 70 * Z), Image.LANCZOS)
    real = v.crop((0, 40, 1679, 260))
    w = max(real.width, p.width * 2 + 30)
    r = Image.new('RGB', (w, 40 + real.height + 10 + p.height), (14, 16, 20))
    ImageDraw.Draw(r).text((10, 8), title, font=FT, fill=(250, 214, 110))
    r.paste(real, (0, 40)); r.paste(p, (0, 50 + real.height)); r.paste(t, (p.width + 30, 50 + real.height))
    rows.append(r)
sheet = Image.new('RGB', (rows[0].width, sum(r.height + 16 for r in rows)), (14, 16, 20)); y = 0
for r in rows: sheet.paste(r, (0, y)); y += r.height + 16
sheet.save(os.path.join(OUT, 'blood_sheen_options.png')); print('ok', sheet.size)
