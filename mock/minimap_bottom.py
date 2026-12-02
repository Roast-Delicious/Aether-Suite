# Minimap: ideas for the bottom chevron (user Dec 1 15:50: loves the minimap
# except the bottom chevron). Drawn on refs/minimap_bottom_src.png.
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/Aether-Suite/'
FB = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'
GOLD = (255, 176, 0); NAVY = (14, 30, 60); WHITE = (245, 245, 245); DARK = (6, 8, 12)
src = Image.open(R + 'refs/minimap_bottom_src.png').convert('RGB')
a = np.array(src).copy()
H, W = a.shape[:2]
# 1) the old pill and the space under the ring: background from the left
patch = a[362:411, 5:175].astype(float); dst = a[362:411, 145:315].astype(float)
wgt = np.ones(170); ramp = np.linspace(0, 1, 25); wgt[:25] = ramp; wgt[-25:] = ramp[::-1]
wgt = wgt[None, :, None]
a[362:411, 145:315] = (patch * wgt + dst * (1 - wgt)).astype(np.uint8)
# 2) the chevron's top part inside the ring glow: inpaint gold pixels only
box = np.zeros((H, W), np.uint8); box[351:364, 203:262] = 1
r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
gold = (((r > 170) & (g > 110) & (b < 90)) | ((r + g + b) < 75)) & (box > 0)
m = (box * 255).astype(np.uint8)   # the whole box under the ring (chevron + its shadow)
a = cv2.inpaint(a, m, 3, cv2.INPAINT_TELEA)
clean = Image.fromarray(a).convert('RGBA')
CX = 232; RING_BOT = 347
SS = 8
TOP = Image.open('/tmp/mt_src.png').convert('RGBA') if False else None
# a small double chevron the size of the 12/3/9 ones (about 21 x 16), pointing down
def small_chev(cx, top, w=21, h=16):
    lay = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for dy in (0, 7):
        for col, th in ((DARK, 5.2), (GOLD, 3.2)):
            pts = [((cx - w / 2) * SS, (top + dy) * SS), (cx * SS, (top + dy + h / 2) * SS), ((cx + w / 2) * SS, (top + dy) * SS)]
            d.line(pts, fill=col + (255,), width=int(th * SS), joint='curve')
    return lay.resize((W, H), Image.LANCZOS)
def pill(top, w=118, h=24, ring=False):
    lay = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x0 = (CX - w / 2) * SS; y0 = top * SS; x1 = (CX + w / 2) * SS; y1 = (top + h) * SS
    d.rounded_rectangle([x0, y0, x1, y1], h * SS / 2, fill=GOLD + (255,))
    e = 1.6 * SS
    d.rounded_rectangle([x0 + e, y0 + e, x1 - e, y1 - e], h * SS / 2 - e, fill=NAVY + (255,))
    f = ImageFont.truetype(FB, 17 * SS); t = '29.3, 47.8'
    l, tt, rr, bb = d.textbbox((0, 0), t, font=f)
    d.text((CX * SS - (rr - l) / 2 - l, (top + h / 2) * SS - (bb - tt) / 2 - tt), t, font=f, fill=WHITE + (255,), stroke_width=SS, stroke_fill=DARK + (255,))
    return lay.resize((W, H), Image.LANCZOS)
def diamond(cy, s=5):
    lay = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k, col in ((s + 1.5, DARK), (s, GOLD)):
        d.polygon([(CX * SS, (cy - k) * SS), ((CX + k) * SS, cy * SS), (CX * SS, (cy + k) * SS), ((CX - k) * SS, cy * SS)], fill=col + (255,))
    return lay.resize((W, H), Image.LANCZOS)
def build(k):
    im = clean.copy()
    if k == 'A':      # no chevron, pill just under the ring
        im = Image.alpha_composite(im, pill(RING_BOT + 6))
    elif k == 'B':    # small chevron like 12/3/9, pill under it
        im = Image.alpha_composite(im, small_chev(CX, RING_BOT + 5))
        im = Image.alpha_composite(im, pill(RING_BOT + 24))
    elif k == 'C':    # pill seated on the ring (straddles the gold line)
        im = Image.alpha_composite(im, pill(RING_BOT - 11))
    elif k == 'D':    # gold diamond on the ring at 6, pill under it
        im = Image.alpha_composite(im, diamond(RING_BOT + 1))
        im = Image.alpha_composite(im, pill(RING_BOT + 12))
    return im.convert('RGB')
labels = {'A': 'No chevron, pill moves up', 'B': 'Small chevron like 12, 3 and 9',
          'C': 'Pill seated on the ring', 'D': 'Small gold diamond on the ring'}
crop = (120, 230, 345, 411)
tiles = []
for k in 'ABCD':
    im = build(k); im.save(R + 'mock/out_mmbot_%s_full.png' % k)
    c = im.crop(crop); z = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
    t = Image.new('RGB', (c.width + z.width + 30, z.height + 40), (20, 22, 28))
    t.paste(c, (10, 40)); t.paste(z, (c.width + 20, 40))
    ImageDraw.Draw(t).text((10, 8), '%s  %s   (actual size, then 2x)' % (k, labels[k]), font=ImageFont.truetype(FB, 18), fill=(230, 230, 235))
    tiles.append(t)
sheet = Image.new('RGB', (tiles[0].width * 2 + 10, tiles[0].height * 2 + 10), (10, 10, 12))
for i, t in enumerate(tiles): sheet.paste(t, ((i % 2) * (t.width + 10), (i // 2) * (t.height + 10)))
sheet.save(R + 'mock/out_minimap_bottom.png'); print(sheet.size)
