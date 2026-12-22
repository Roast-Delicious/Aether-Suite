# The target's medallion (a player target's class glyph) sits at 9 o'clock on
# its mirrored crest, over the health bar's right end (user Dec 22 09:09:
# "have it on the right so that it doesn't block the HP bar"). Proposed: 3
# o'clock, the crest's outer side, between the threat hex (up and out) and
# the PvP swords (down and out). Simon Tanner is an NPC, so the medallion
# here is borrowed from the user's own frame. The bar is the turned-over
# blood shipped in 1.27.2, mirrored (here from the 08:41 shot, before it).
#   python3 mock/target_medal_outer.py <ref shot> <user shot> <outdir>
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
REF, ME, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
M = os.path.join(HERE, '..', 'AetherHub', 'Media')
FT = ImageFont.truetype(os.path.join(M, 'Fonts', 'FiraSans-Bold.ttf'), 26)
ref = Image.open(REF).convert('RGB').crop((1300, 1120, 1720, 1300))
me = Image.open(ME).convert('RGB')
r = 15
disc = me.crop((128 - r, 99 - r, 128 + r + 1, 99 + r + 1))
mask = Image.new('L', disc.size, 0); ImageDraw.Draw(mask).ellipse([0, 0, 2 * r, 2 * r], fill=255)
g = np.asarray(ref.convert('L'))
import cv2
c = cv2.HoughCircles(g, cv2.HOUGH_GRADIENT, 1, 40, param1=80, param2=25, minRadius=40, maxRadius=60)[0][0]
cx, cy = int(c[0]), int(c[1]); D = 55
art = Image.open(os.path.join(M, 'liq_blood_full.tga')).convert('RGBA').crop((0, 32, 256, 48))
def bar(img):
    a = np.asarray(img).copy().astype(float)
    red = (a[:, :, 0] > 90) & (a[:, :, 0] > a[:, :, 1] * 2)
    ys, xs = np.where(red[cy - 18:cy + 4, :cx - 40]); ys = ys + cy - 18; y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    old = a[y0:y1 + 1, x0:x1 + 1]
    t = art.transpose(Image.FLIP_LEFT_RIGHT).transpose(Image.FLIP_TOP_BOTTOM).resize((x1 - x0 + 1, y1 - y0 + 1), Image.LANCZOS)
    t = np.asarray(t).astype(float); al = t[:, :, 3:] / 255
    new = np.array([10, 10, 14.]) * (1 - al) + t[:, :, :3] * al
    lum = old.mean(2); sat = old.max(2) - old.min(2); txt = (lum > 150) & (sat < 60)
    from scipy.ndimage import binary_dilation
    ring = binary_dilation(txt) & ~txt
    new[ring] = old[ring] * 0.3 + new[ring] * 0.2; new[txt] = old[txt]
    a[y0:y1 + 1, x0:x1 + 1] = new
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))
base = bar(ref)
now = base.copy(); now.paste(disc, (cx - D - r, cy - r), mask)
prop = base.copy(); prop.paste(disc, (cx + D - r, cy - r), mask)
Z = 3
def panel(img, title):
    p = Image.new('RGB', (img.width, img.height + 44), (14, 16, 20)); p.paste(img, (0, 44))
    ImageDraw.Draw(p).text((10, 8), title, font=FT, fill=(250, 214, 110)); return p
top = [panel(now, "Target now"), panel(prop, "Proposed")]
zb = (100, cy - 45, 420, cy + 60)
zoom = [panel(x.crop(zb).resize(((zb[2] - zb[0]) * Z, (zb[3] - zb[1]) * Z), Image.LANCZOS), t) for x, t in
        ((now, "Now, 3x: a player target's medallion covers the bar's end"), (prop, "Proposed, 3x: on the crest's outer side"))]
W = max(top[0].width * 2 + 20, zoom[0].width)
sheet = Image.new('RGB', (W, top[0].height + sum(z.height for z in zoom) + 20), (14, 16, 20))
sheet.paste(top[0], (0, 0)); sheet.paste(top[1], (top[0].width + 20, 0)); y = top[0].height + 10
for z in zoom: sheet.paste(z, (0, y)); y += z.height + 10
sheet.save(os.path.join(OUT, 'target_medal.png')); print('ok', sheet.size, cx, cy)
