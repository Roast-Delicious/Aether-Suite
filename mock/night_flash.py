# What a one-frame flash round the night minimap would look like, layer by
# layer (user, Dec 25 04:26: "bright, white, all around the minimap"): each
# picture is white and leans on a tint or an opacity set in code; here one of
# them loses it. On a frame of his clip. python3 night_flash.py <frame.png> <out.png>
import sys, os, re, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.realpath(__file__)) + '/../'; MED = H + 'AetherHub/Media/'
K = float(re.search(r'local K\b[^=\n]*= *([\d.]+)', open(H + 'AetherSkins/AetherSkins.lua').read()).group(1))
F = cv2.imread(sys.argv[1]).astype(np.float32); cx, cy, R, n = 2132.5, 211.5, 133.6, 300
P = cv2.getRectSubPix(F, (2 * n, 2 * n), (cx, cy)) if cx + n < F.shape[1] and cy >= n else None
if P is None:
    G = cv2.copyMakeBorder(F, n, n, n, n, cv2.BORDER_REPLICATE); P = cv2.getRectSubPix(G, (2 * n, 2 * n), (cx + n, cy + n))
def al(name, half, uv=None):              # a picture's alpha, its half width in map radii
    im = np.array(Image.open(MED + name + '.tga').convert('RGBA'))[..., 3].astype(np.float32) / 255
    if uv: u, v, su, sv = uv; h, w = im.shape; s = 512; yy, xx = np.mgrid[:s, :s].astype(np.float32) / s; im = cv2.remap(im, ((u + xx * su) % 1 * w).astype(np.float32), ((v + yy * sv) % 1 * h).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    s = 2 * half * R; o = np.zeros((2 * n, 2 * n), np.float32); M = np.float32([[s / im.shape[1], 0, n - s / 2], [0, s / im.shape[0], n - s / 2]]); return cv2.warpAffine(im, M, (2 * n, 2 * n), flags=cv2.INTER_AREA)[..., None]
over = (1 - al('mm_moon_corona', 1.75)) * (1 - al('mm_moon_core', 1.75))
yy, xx = np.mgrid[:2 * n, :2 * n]; out = np.clip(np.hypot(xx - n, yy - n) - R + 2, 0, 1)[..., None]
add = lambda e: np.clip(P + e * 255, 0, 255)
sky = al('mm_moon_sky', 1.5) * .82 * over * out
cl = al('mm_cloud_puff', 1.6, (.1, .4, .6, 1.2)) * al('mm_cloud_out', 1.6) * .82
O = [('Normal', P), ('F1  The night sky loses its dark tint', add(sky)), ('F2  The shine loses its low opacity', add(al('mm_moon_add', 1.75) * .82)), ('F3  The ring loses its low opacity', add(al('mm_ring_light', K) * .675))]
f = lambda s, w='Regular': ImageFont.truetype(MED + 'Fonts/FiraSans-%s.ttf' % w, s); Zs = 430; x0 = int(n + F.shape[1] - cx) - 420; y0 = int(n - cy) + 1; C = lambda a: a[y0:y0 + 420, x0:x0 + 420]
S = Image.new('RGB', (20 + 2 * (Zs + 16), 2 * (Zs + 50) + 10), (22, 25, 31)); d = ImageDraw.Draw(S)
for i, (t, a) in enumerate(O): x, y = 20 + i % 2 * (Zs + 16), 10 + i // 2 * (Zs + 50); S.paste(Image.fromarray(C(a)[..., ::-1].astype(np.uint8)).resize((Zs, Zs), Image.LANCZOS), (x, y)); d.text((x, y + Zs + 6), t, font=f(22), fill=(225, 225, 230))
S.save(sys.argv[2]); r = np.hypot(xx - n, yy - n); m = (r > 1.05 * R) & (r < 1.4 * R)
for t, a in O: print(t, 'around the ring: %.0f' % a[m].mean())
