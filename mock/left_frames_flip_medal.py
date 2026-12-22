# User Dec 22 09:09: the frames on the left (you, your pet) still show the
# full blood bar as drawn, its left end hanging from the top; the target's was
# turned over in 1.27.2. Wanted: yours turned over too (blood at the bottom),
# the target's its mirror image. And the medallion (class glyph; the pet's
# happiness face) sits at 3 o'clock over the start of the health bar: move it
# to the crest's outer side (9 o'clock on the left frames, 3 o'clock on the
# target), so it never covers the bar.
#   python3 mock/left_frames_flip_medal.py <user shot> <outdir>
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
SHOT, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
M = os.path.join(HERE, '..', 'AetherHub', 'Media')
FT = ImageFont.truetype(os.path.join(M, 'Fonts', 'FiraSans-Bold.ttf'), 26)
im = Image.open(SHOT).convert('RGB')
A = np.asarray(im).copy()
art = Image.open(os.path.join(M, 'liq_blood_full.tga')).convert('RGBA').crop((0, 32, 256, 48))   # cell 16: full, at rest


def repaint(a, box, flip):
    """New bar interior (box x0,y0,x1,y1 incl.), keeping the white numbers."""
    x0, y0, x1, y1 = box
    old = a[y0:y1 + 1, x0:x1 + 1].astype(float)
    c = art.transpose(Image.FLIP_TOP_BOTTOM) if flip else art
    c = np.asarray(c.resize((x1 - x0 + 1, y1 - y0 + 1), Image.LANCZOS)).astype(float)
    bg = np.array([10, 10, 14], float)
    new = bg * (1 - c[:, :, 3:] / 255) + c[:, :, :3] * (c[:, :, 3:] / 255)
    # text: bright, unsaturated pixels and their dark outline
    lum = old.mean(2); sat = old.max(2) - old.min(2)
    txt = (lum > 150) & (sat < 60)
    from scipy.ndimage import binary_dilation
    ring = binary_dilation(txt, iterations=1) & ~txt
    out = new.copy()
    out[ring] = old[ring] * 0.3 + out[ring] * 0.2
    out[txt] = old[txt]
    a[y0:y1 + 1, x0:x1 + 1] = out.clip(0, 255).astype(np.uint8)


def move_medal(a, crest, medal, r, cut):
    """Cut the medallion at `medal` and put it at the same spot mirrored
    across the crest; the hole gets the crest's own ring, turned 40 deg."""
    (cx, cy, R), (mx, my) = crest, medal
    src = Image.fromarray(a)
    disc = src.crop((mx - r, my - r, mx + r + 1, my + r + 1))
    mask = Image.new('L', disc.size, 0); ImageDraw.Draw(mask).ellipse([0, 0, 2 * r, 2 * r], fill=255)
    rot = np.asarray(src.rotate(-40, center=(cx, cy), resample=Image.BICUBIC))
    for y in range(my - cut, my + cut + 1):
        for x in range(mx - cut, mx + cut + 1):
            if (x - mx) ** 2 + (y - my) ** 2 > cut * cut: continue
            d = math.hypot(x - cx, y - cy)
            if d <= R + 1: a[y, x] = rot[y, x]
            else: a[y, x] = a[y, mx + cut + 2]                 # the bar's frame, carried left
    nx = int(round(2 * cx - mx))
    out = Image.fromarray(a); out.paste(disc, (nx - r, my - r), mask)
    a[:] = np.asarray(out)


B = A.copy()
move_medal(B, (73.5, 97.5, 52.7), (128, 99), 15, 18)                 # you: class glyph
move_medal(B, (134.5, 222.5, 32.5), (172, 223), 12, 14)              # Johnson: happiness face
repaint(B, (128, 92, 370, 106), True)                            # your health bar, turned over
pet = (np.asarray(im)[215:240, 160:372, 0] > 90).any(1)
py = np.where(pet)[0] + 215
repaint(B, (150, int(py.min()), 370, int(py.max())), True)       # Johnson's
after = Image.fromarray(B)

Z = 3
def panel(img, title, w):
    p = Image.new('RGB', (w, img.height + 44), (14, 16, 20)); p.paste(img, (0, 44))
    ImageDraw.Draw(p).text((10, 8), title, font=FT, fill=(250, 214, 110)); return p
real = [panel(im, "Now", im.width), panel(after, "Proposed", im.width)]
top = Image.new('RGB', (im.width * 2 + 20, real[0].height), (14, 16, 20))
top.paste(real[0], (0, 0)); top.paste(real[1], (im.width + 20, 0))
zb = (0, 50, 380, 140)
zoom = [panel(x.crop(zb).resize(((zb[2] - zb[0]) * Z, (zb[3] - zb[1]) * Z), Image.LANCZOS), t, (zb[2] - zb[0]) * Z)
        for x, t in ((im, "Now, 3x: medallion over the bar's start, blood hanging from the top"),
                     (after, "Proposed, 3x: medallion on the outer side, blood settled at the bottom"))]
H = top.height + sum(z.height for z in zoom) + 20
sheet = Image.new('RGB', (max(top.width, zoom[0].width), H), (14, 16, 20))
sheet.paste(top, (0, 0)); y = top.height + 10
for z in zoom: sheet.paste(z, (0, y)); y += z.height + 10
sheet.save(os.path.join(OUT, 'left_frames.png')); after.save(os.path.join(OUT, 'left_frames_after_real.png'))
print('ok', sheet.size)
