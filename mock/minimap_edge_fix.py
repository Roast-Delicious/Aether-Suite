# The circle where the animation stops (user Dec 19 20:58: "for all coronas
# and weather effects, I can see the circle cutting off the animation.
# Propose fix"). Clip 20-09-20: the moving light ends on a clean circle
# about 0.3 map radii out, because every ray layer is the same sunburst
# grown to the same size and faded at the same distance. Fix: rays of
# uneven length (each beam its own reach and beat, the set turning very
# slowly), so the edge breaks up. Night on the Wetlands clip (T3's
# silver, night 20% dimmer), today's moon rays vs uneven soft beams.
# Usage: python3 -I minimap_edge_fix.py out.mp4
import sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
OUT_EF = sys.argv[1]
sys.argv = ['x', R + 'refs/minimap_dusk_src.png', '/dev/null']
exec(open(R + 'mock/minimap_twilight.py').read().split("T3 = OPTS[3][1]")[0])
ang = np.arctan2(-(yy - CY), xx - CX); d_out = np.clip(rpx - RC, 0, None)
def dang(a, b): return (a - b + math.pi) % (2 * math.pi) - math.pi
rng = np.random.default_rng(21)
BEAMS = [dict(a=rng.uniform(0, 2 * math.pi), w=math.radians(rng.uniform(6, 13)), L=MAPR * rng.uniform(0.18, 0.7),
              per=rng.choice([6, 9, 12]), ph=rng.uniform(0, 1)) for _ in range(13)]
def soft_beams(t):
    out = np.zeros_like(rpx); spin = t * 2 * math.pi / 300
    for b in BEAMS:
        e = math.sin(math.pi * (((t / b['per']) + b['ph']) % 1)) ** 2
        if e < 0.01: continue
        out += e * np.exp(-(dang(ang, b['a'] + spin) / (b['w'] * (1 + d_out / MAPR))) ** 2) * np.exp(-(d_out / b['L']) ** 1.5 * 2.2)
    return out * outm
def night(t, fixed, nd=0.8):
    silver = C['silver']
    img = plate.copy()
    h = halo * vis * outside
    img = img * (1 - h[..., None]) + NAVY * h[..., None]
    breath = 0.72 + 0.28 * math.sin(t * 2 * math.pi / 4)
    n1, n2 = scroll(3, 0, t * 0.16 * 0.25), scroll(5, 0.37, t * 0.29 * 0.25)
    glow = cnight * (0.095 * breath + 0.076 * breath * 0.31 + 0.063 * n1 + 0.038 * n2)
    if fixed:
        rays = 0.6 * soft_beams(t)
    else:
        rays = np.zeros_like(rpx)
        for i in range(3):
            u = t / 6 + i / 3; cyc = math.floor(u); p = u - cyc
            rays += place(RAYS_N, 2.2, 1 + 0.19 * p, ((cyc * 3 + i + 1) * 2.39996) % (2 * math.pi)) * math.sin(math.pi * p) ** 1.5 * 0.26 * outm
    light = (glow + rays) * outside * nd + ring * 0.5 * nd
    img = img + 255 * (light * vis)[..., None] * silver
    return np.clip(img * (1 - btn[..., None]) + frame * btn[..., None], 0, 255)
font = ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf', 19)
W, H = SW_ * 2 + 6, SH_
FPS, SECS = 24, 12
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                       '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', OUT_EF], stdin=subprocess.PIPE)
for i in range(FPS * SECS):
    t = i / FPS
    canvas = Image.new('RGB', (W, H))
    for k, (name, fixed) in enumerate((('Now: every ray ends together', False), ('Fixed: uneven beams', True))):
        tl = Image.fromarray(night(t, fixed).astype(np.uint8))
        d = ImageDraw.Draw(tl); d.rectangle((0, 0, SW_, 27), fill=(8, 16, 34)); d.text((8, 3), name, font=font, fill=(255, 176, 0))
        canvas.paste(tl, (k * (SW_ + 6), 0))
    ff.stdin.write(np.asarray(canvas).tobytes())
    if i == FPS * 4: canvas.save(OUT_EF.rsplit('.', 1)[0] + '.png')
ff.stdin.close(); ff.wait()
