# Sizes for the lightning arrow on the world map (user Dec 27 10:08: "make the
# cursor a bit smaller"), drawn from the real sheets the way the game would.
# python3 world_map_arrow.py <his 09:05 Westfall shot> <out dir>
import sys, os, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../tools'); import gen_lightning_arrow as G
shot, out = sys.argv[1:3]; im = np.asarray(Image.open(shot).convert('RGB'), np.float32) / 255; K = im.shape[1] / 2419
CX, CY = (415 + 529 * .065) * K, (585 + 471 * .065) * K; TH = math.radians(66); UNIT = 1.41 * K; S64, S128 = G.sheet(), G.sheet(128, 1.6)
mk = np.zeros(im.shape[:2], np.uint8); cv2.circle(mk, (round(CX) + 2, round(CY) + 1), 25, 255, -1)      # the silver arrow, painted out
im = cv2.inpaint((im * 255).astype(np.uint8), mk, 3, cv2.INPAINT_TELEA).astype(np.float32) / 255
rng = np.random.default_rng(1); im[mk > 0] = np.clip(im[mk > 0] + rng.normal(0, .02, (int((mk > 0).sum()), 1)), 0, 1)
def draw(L, f, sheet):
    size = sheet.shape[0] // 8; q = L / G.SPAN / 1.42; o = im.copy(); r = int(q / 2) + 2; ix, iy = int(CX), int(CY); ys, xs = np.mgrid[iy - r:iy + r + 1, ix - r:ix + r + 1].astype(np.float32); x, y = xs + .5 - CX, -(ys + .5 - CY)
    m = (abs(x) < q / 2) & (abs(y) < q / 2); sx, sy = x * math.cos(TH) + y * math.sin(TH), -x * math.sin(TH) + y * math.cos(TH); s = size * G.SPAN / L
    t = cv2.remap(sheet, ((f % 8 + .5) * size + sx * s - .5).astype(np.float32), ((f // 8 + .5) * size - sy * s - .5).astype(np.float32), cv2.INTER_LINEAR) * m[..., None]
    p = o[iy - r:iy + r + 1, ix - r:ix + r + 1]; p[:] = p * (1 - t[..., 3:]) + t[..., :3] * t[..., 3:]; return o
box = [round(v * K) for v in (345, 520, 575, 720)]; near = [round(v) for v in (CX - 30, CY - 30, CX + 30, CY + 30)]
FT = lambda s: ImageFont.truetype(HERE + '/../AetherHub/Media/Fonts/FiraSans-Bold.ttf', s); os.makedirs(out + '/fr', exist_ok=True)
def pic(a, b, z): c = Image.fromarray((np.clip(a[b[1]:b[3], b[0]:b[2]], 0, 1) * 255).astype(np.uint8)); return c.resize((round(c.width * z), round(c.height * z)), Image.LANCZOS)
P = [('Now', 24, S128), ('A  17% smaller', 20, S64), ('B  25% smaller', 18, S64), ('C  33% smaller', 16, S64)]
for f in range(64):
    ps = [(t, pic(a, box, 1.4), pic(a, near, 5)) for t, n, sh in P for a in (draw(n * UNIT, f, sh),)]; w, h = ps[0][1].size
    sh = Image.new('RGB', (w * 4 + 100, h + ps[0][2].height + 100), (19, 40, 74)); d = ImageDraw.Draw(sh)
    for k, (t, p, z) in enumerate(ps): x = 20 + k * (w + 20); d.text((x, 14), t, font=FT(30), fill=(255, 176, 0)); sh.paste(p, (x, 60)); sh.paste(z, (x + (w - z.width) // 2, h + 80))
    sh.save(f'{out}/fr/{f:03d}.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24.6', '-i', out + '/fr/%03d.png', '-vf', 'split[a][b];[a]palettegen=stats_mode=full[p];[b][p]paletteuse=dither=sierra2_4a', '-loop', '0', out + '/world-map-arrow-sizes.gif'], check=True)
