# The lightning arrow on the world map (user Dec 27 09:05: "world map got no
# love?"), drawn from the real sheets the way the game would.
# python3 world_map_arrow.py <his 09:05 Westfall shot> <out dir>
import sys, os, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../tools'); import gen_lightning_arrow as G
shot, out = sys.argv[1:3]; im = np.asarray(Image.open(shot).convert('RGB'), np.float32) / 255; K = im.shape[1] / 2419
CX, CY = (415 + 529 * .065) * K, (585 + 471 * .065) * K; TH = math.radians(66); UNIT = 1.41 * K; S128 = G.sheet(128, 1.6)
def draw(L, f):
    size = 128; q = L / G.SPAN / 1.42; o = im.copy(); r = int(q / 2) + 2; ix, iy = int(CX), int(CY); ys, xs = np.mgrid[iy - r:iy + r + 1, ix - r:ix + r + 1].astype(np.float32); x, y = xs + .5 - CX, -(ys + .5 - CY)
    m = (abs(x) < q / 2) & (abs(y) < q / 2); sx, sy = x * math.cos(TH) + y * math.sin(TH), -x * math.sin(TH) + y * math.cos(TH); s = size * G.SPAN / L
    t = cv2.remap(S128, ((f % 8 + .5) * size + sx * s - .5).astype(np.float32), ((f // 8 + .5) * size - sy * s - .5).astype(np.float32), cv2.INTER_LINEAR) * m[..., None]
    p = o[iy - r:iy + r + 1, ix - r:ix + r + 1]; p[:] = p * (1 - t[..., 3:]) + t[..., :3] * t[..., 3:]; return o
box = [round(v * K) for v in (245, 480, 625, 760)]; near = [round(v) for v in (CX - 34, CY - 34, CX + 34, CY + 34)]
FT = lambda s: ImageFont.truetype(HERE + '/../AetherHub/Media/Fonts/FiraSans-Bold.ttf', s); os.makedirs(out + '/fr', exist_ok=True)
def pic(a, b, z): c = Image.fromarray((np.clip(a[b[1]:b[3], b[0]:b[2]], 0, 1) * 255).astype(np.uint8)); return c.resize((round(c.width * z), round(c.height * z)), Image.LANCZOS)
now, nowz = pic(im, box, 1.25), pic(im, near, 5)
for f in range(64):
    a = draw(24 * UNIT, f); w, h = now.size; sh = Image.new('RGB', (w * 2 + 60, h + nowz.height + 130), (19, 40, 74)); d = ImageDraw.Draw(sh)
    for k, (t, p, z) in enumerate((('Now', now, nowz), ('With the lightning arrow', pic(a, box, 1.25), pic(a, near, 5)))):
        x = 20 + k * (w + 20); d.text((x, 14), t, font=FT(32), fill=(255, 176, 0)); sh.paste(p, (x, 60)); sh.paste(z, (x, h + 80)); d.text((x + z.width + 16, h + 90), 'Up close', font=FT(24), fill='white')
    sh.save(f'{out}/fr/{f:03d}.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24.6', '-i', out + '/fr/%03d.png', '-vf', 'split[a][b];[a]palettegen=stats_mode=full[p];[b][p]paletteuse=dither=sierra2_4a', '-loop', '0', out + '/world-map-arrow.gif'], check=True)
