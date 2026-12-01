# Smaller chevrons at 12, 3 and 9 o'clock (user, Nov 30 17:18); the one at 6
# stays. On the look-A minimap (out_mm_A_real.png), with the real chevron art.
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
MED = '../AetherHub/Media/'
base = Image.open('out_mm_A_real.png').convert('RGBA')
BOX = {'up': (176, 32, 209, 49), 'left': (11, 196, 28, 229), 'right': (356, 196, 373, 229)}
def erase(im):
    a = np.asarray(im.convert('RGB')).copy(); m = np.zeros(a.shape[:2], np.uint8)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    rr = np.hypot(xx - 192, yy - 211.5)
    band = (rr >= 146) & (rr <= 163)
    for d, (x0, y0, x1, y1) in BOX.items():
        m[y0 - 8:y1 + 9, x0 - 9:x1 + 9] = 255
        near = np.zeros_like(band); near[y0 - 30:y1 + 30, x0 - 30:x1 + 30] = True
        m[band & near] = 255                     # the ring there too: drawn back crisp below
    out = Image.fromarray(cv2.inpaint(a, m, 6, cv2.INPAINT_TELEA)).convert('RGBA')
    # the ring back on top, crisp, from the real texture (as mm_a_check.py)
    size = 380; ring = Image.open(MED + 'ring_plain.tga').convert('RGBA')
    while ring.size[0] >= 2 * size: ring = ring.resize((ring.size[0] // 2,) * 2, Image.BOX)
    ring = ring.resize((size, size), Image.BILINEAR)
    L = Image.new('RGBA', out.size, (0, 0, 0, 0)); L.paste(ring, (round(192 - size / 2), round(211.5 - size / 2)))
    keep = m > 0
    btn = np.zeros_like(keep)
    for bx, by in ((85, 103), (298, 103), (80.5, 317.5)): btn |= np.hypot(xx - bx, yy - by) <= 21
    keep |= ((rr >= 140) & (rr <= 170)) & ~btn            # the whole ring, crisp, except under the buttons
    L.putalpha(Image.fromarray((np.asarray(L)[..., 3] * keep).astype(np.uint8)))
    return Image.alpha_composite(out, L)
def gold_box(sprite):
    a = np.asarray(sprite); g = (a[..., 3] > 128) & (a[..., 0] > 180)
    ys, xs = np.nonzero(g); return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
def place(im, d, f):
    x0, y0, x1, y1 = BOX[d]
    ref = gold_box(Image.open(MED + 'chev3d_' + d + '.tga').convert('RGBA'))
    full = 128 * (x1 - x0) / (ref[2] - ref[0]) if d == 'up' else 128 * (y1 - y0) / (ref[3] - ref[1])   # today's size
    S = max(8, round(full * f))
    sp = Image.open(MED + 'chev3d_' + d + '.tga').convert('RGBA').resize((S, S), Image.LANCZOS)
    gx0, gy0, gx1, gy1 = gold_box(sp)
    if d == 'up':    ax, ay, sx, sy = (x0 + x1) / 2, y1, (gx0 + gx1) / 2, gy1          # inner (bottom) edge stays
    elif d == 'left': ax, ay, sx, sy = x1, (y0 + y1) / 2, gx1, (gy0 + gy1) / 2
    else:             ax, ay, sx, sy = x0, (y0 + y1) / 2, gx0, (gy0 + gy1) / 2
    im.alpha_composite(sp, (round(ax - sx), round(ay - sy)))
clean = erase(base)
OPTS = [('Today', 1.0), ('A  85%', 0.85), ('B  70%', 0.70), ('C  55%', 0.55)]
ims = []
for name, f in OPTS:
    im = clean.copy()
    for d in BOX: place(im, d, f)
    ims.append((name, im))
W, H = base.size
fl = ImageFont.truetype('../AetherHub/Media/Fonts/FiraSans-SemiBold.ttf', 22)
sheet = Image.new('RGB', (W * 4, H + 40), (14, 16, 22)); d = ImageDraw.Draw(sheet)
for i, (n, im) in enumerate(ims):
    sheet.paste(im.convert('RGB'), (i * W, 40)); d.text((i * W + 10, 8), n, font=fl, fill=(255, 176, 0))
sheet.save('out_chev_small_actual.png')
z = Image.new('RGB', (W * 2 * 2, H * 2 * 2 // 2 + 50), (14, 16, 22)); d = ImageDraw.Draw(z)
for i, (n, im) in enumerate(ims):
    c = im.crop((0, 0, W, H // 2 + 20)).resize((W * 2 // 2 * 1, (H // 2 + 20)), Image.LANCZOS)
for i, (n, im) in enumerate(ims):
    pass
zs = Image.new('RGB', (W * 2 * 2, (H // 2 + 30) * 2 * 2 // 2 + 60), (14, 16, 22)); d = ImageDraw.Draw(zs)
for i, (n, im) in enumerate(ims):
    c = im.crop((0, 20, W, H // 2 + 50)).resize((W * 2, (H // 2 + 30) * 2), Image.LANCZOS)
    x, y = (i % 2) * W * 2, (i // 2) * ((H // 2 + 30) * 2 + 30)
zs = Image.new('RGB', (W * 4, ((H // 2 + 30) * 2 + 34) * 2), (14, 16, 22)); d = ImageDraw.Draw(zs)
for i, (n, im) in enumerate(ims):
    c = im.crop((0, 20, W, H // 2 + 50)).resize((W * 2, (H // 2 + 30) * 2), Image.LANCZOS)
    x, y = (i % 2) * W * 2, (i // 2) * ((H // 2 + 30) * 2 + 34)
    zs.paste(c.convert('RGB'), (x, y + 34)); d.text((x + 10, y + 4), n, font=fl, fill=(255, 176, 0))
zs.save('out_chev_small_zoom.png')
print('ok')
