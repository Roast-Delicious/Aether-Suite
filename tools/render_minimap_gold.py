# Renders the new minimap (Dec 1 07:08) from the real textures with the exact
# Layout() numbers in AetherSkins.lua, at the user's minimap size (R 148.8 px),
# over the mockup's background (chevrons and ring taken out).
import sys, math, numpy as np
sys.path.insert(0, '/home/claude/aether-suite/mock')
from PIL import Image
MED = '/home/claude/brand/AetherHub/Media/'
def tga(n): return Image.open(MED + n + '.tga').convert('RGBA')
src = open('/home/claude/aether-suite/mock/minimap_glow.py').read()
G = {}; exec(src[:src.index("def layer():")], G)            # world: the screenshot without ring/chevrons
w0 = Image.fromarray(G['world'].astype(np.uint8)).convert('RGBA')
world = Image.new('RGBA', (w0.width + 80, w0.height + 80), (20, 26, 30, 255)); world.paste(w0, (40, 40))
cx, cy, R, K = 261.0 + 40, 225.0 + 40, 148.8, 1.2821
CHEV_IN = 1.0594
INNER = {'up': 0.203, 'left': 0.203, 'right': 0.211, 'down': 0.211}
night = len(sys.argv) > 1 and sys.argv[1] == 'night'
im = world.copy()
def put(img, x, y, size, rot=0, add=False, color=None):
    s = int(round(size)); t = img.resize((s, s), Image.LANCZOS)
    if rot: t = t.rotate(rot, resample=Image.BICUBIC)
    if color:
        a = np.array(t).astype(float); a[..., :3] *= np.array(color)[None, None, :]; t = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    x0, y0 = int(round(x - s / 2)), int(round(y - s / 2))
    if add:
        base = np.array(im).astype(float); a = np.array(t).astype(float)
        reg = base[y0:y0 + s, x0:x0 + s]
        reg[..., :3] = np.clip(reg[..., :3] + a[..., :3] * (a[..., 3:4] / 255) * 0.75, 0, 255)
        base[y0:y0 + s, x0:x0 + s] = reg
        im.paste(Image.fromarray(base.astype(np.uint8)))
    else:
        im.alpha_composite(t, (x0, y0))
glow = 'mm_glow_night' if night else 'mm_glow_day'
put(tga(glow), cx, cy, 2 * K * R, add=True, color=(0.84, 0.91, 1) if night else (1, 0.69, 0))
put(tga('ring_plain'), cx, cy, 2 * K * R)
for dx, dy, rot, d in ((0, 1, 0, 'up'), (1, 0, -90, 'right'), (0, -1, 180, 'down'), (-1, 0, 90, 'left')):
    full = 0.343 * R; f = 1 if d == 'down' else 0.55; s = full * f
    at = CHEV_IN * R + INNER[d] * s
    x, y = cx + dx * at, cy - dy * at
    put(tga('win_chev_dark'), x, y, s, rot, color=(0.04, 0.045, 0.055))
    put(tga('chev3d_' + d), x, y, s)
out = im.crop((100, 70, 502, 470)).resize((804, 800), Image.LANCZOS)
out.save('/tmp/render_%s.png' % ('night' if night else 'day'))
print('ok')
