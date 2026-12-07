# Interact cursor (user, Dec 7 15:31-15:36): the gold gear WoW shows over
# things you can use (here a fishing bobber) gets lost against the world.
# An addon can't replace that cursor over the 3D world (SetCursor does nothing
# over WorldFrame), but WoW draws the cursor ABOVE every frame, so a backing
# can sit under it. Mockup: Blizzard's own cursor lifted from the user's phone
# photo, our backing drawn under it, on dark water, bright grass (user's
# screenshot) and a light stand-in for snow or sand.
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = '/home/claude/aether-suite/'
GOLD = (255, 176, 0); NAVY = (19, 40, 74); BLUE = (77, 166, 255)
F = lambda n, w='SemiBold': ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-' + w + '.ttf', n)

photo = Image.open('/mnt/user-data/uploads/a20087e3-image.jpg').convert('RGB')
BOX = (560, 1220, 780, 1420)
crop = photo.crop(BOX)
a = np.asarray(crop).astype(np.float32)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
mask = ((r > 140) & (r - b > 35)).astype(np.uint8) * 255
m = Image.fromarray(mask).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
cursor = crop.convert('RGBA'); cursor.putalpha(m)
W, H = crop.size
GC = (124, 115)          # gear centre in the crop
GR = 46                  # gear radius

shot = Image.open('/mnt/user-data/uploads/93a82d19-image.png').convert('RGB')
grass = shot.crop((1150, 880, 1150 + W, 880 + H))
water = crop
rng = np.random.default_rng(3)
light = np.clip(np.full((H, W, 3), (226, 222, 210), np.float32) + rng.normal(0, 6, (H, W, 1)), 0, 255).astype(np.uint8)
light = Image.fromarray(light).filter(ImageFilter.GaussianBlur(1.2))
BGS = [('Dark water', water), ('Bright grass', grass), ('Light (snow/sand stand-in)', light)]

S = 4   # supersample
def disc(fill=None, ring=None, ring_w=0, edge=None, rad=62):
    im = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = GC[0] * S, GC[1] * S; rr = rad * S
    if fill: d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=fill)
    if edge: d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=edge, width=int(2 * S))
    if ring:
        q = rr - (3 * S if edge else 0)
        d.ellipse([cx - q, cy - q, cx + q, cy + q], outline=ring, width=int(ring_w * S))
    return im.resize((W, H), Image.LANCZOS)
def shadow():
    y, x = np.mgrid[0:H, 0:W]
    d = np.sqrt((x - GC[0]) ** 2 + (y - GC[1]) ** 2) / 70.0
    al = np.clip(1 - d, 0, 1) ** 1.3 * 200
    im = np.zeros((H, W, 4), np.uint8); im[..., 3] = al.astype(np.uint8)
    return Image.fromarray(im)

OPTS = [('Today', None),
        ('A  Navy disc + gold ring (my pick)', disc(fill=NAVY + (225,), ring=GOLD + (255,), ring_w=2.5)),
        ('B  Navy disc + blue edge', disc(fill=NAVY + (225,), edge=BLUE + (240,))),
        ('C  Dark soft shadow', shadow()),
        ('D  Gold ring + navy outline, no fill', disc(edge=NAVY + (255,), ring=GOLD + (255,), ring_w=3))]

def tile(bg, backing):
    t = bg.convert('RGBA').copy()
    if backing is not None: t.alpha_composite(backing)
    t.alpha_composite(cursor)
    return t

def sheet(scale, path):
    tw, th = int(W * scale), int(H * scale); gap = 16; lw = 360
    out = Image.new('RGB', (lw + 3 * (tw + gap) + gap, 50 + len(OPTS) * (th + gap) + gap), (24, 26, 32))
    d = ImageDraw.Draw(out)
    for j, (name, _) in enumerate(BGS):
        d.text((lw + gap + j * (tw + gap), 14), name, font=F(20), fill=(235, 235, 235))
    for i, (label, back) in enumerate(OPTS):
        y = 50 + i * (th + gap)
        d.text((gap, y + th // 2), label, font=F(22), fill=GOLD if 'pick' in label else (235, 235, 235), anchor='lm')
        for j, (_, bg) in enumerate(BGS):
            out.paste(tile(bg, back).resize((tw, th), Image.LANCZOS).convert('RGB'), (lw + gap + j * (tw + gap), y))
    out.save(path)
sheet(1, '/mnt/user-data/outputs/interact_cursor_actual.png')
sheet(2, '/mnt/user-data/outputs/interact_cursor_zoom.png')
print('ok')
