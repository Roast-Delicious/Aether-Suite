# The moon, from the user's inspiration (Dec 19 22:13, a lunar eclipse photo,
# refs/moon_eclipse_inspiration.png: "glow inspiration"). What makes it
# work: a creamy ivory corona hugging the disc, brightest right at the rim,
# falling off smoothly with no edge, stronger on one side, against a dark
# starry sky. Here the map is the moon: a dark night-sky backing (painted,
# so it shows on bright ground, soft ragged edge), the corona painted over
# it with a little added light, faint stars.
#   (user 22:13: "I think we should keep it white")
#   E1 white corona, brightest and widest at the upper left
#   E2 white, even all round, breathing slowly
#   E3 a lighter shade of the photo's ivory, brightest at the upper left
# Usage: python3 -I minimap_moon_eclipse.py out.mp4  (also out.png: stills on
# the purple and sky frames)
import sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
OUT_E = sys.argv[1]
src = open(R + 'mock/minimap_moon_redesign.py').read()
sys.argv = ['x', R + 'refs/minimap_night_gray_src.png', '/dev/null']
exec(src.split("# stills on the purple")[0])
SKY = np.array([0.015, 0.018, 0.03])
WHITE_IN, WHITE_OUT = np.array([1.0, 1.0, 1.0]), np.array([0.80, 0.83, 0.88])   # user 22:13: "keep it white"
PALE_IN, PALE_OUT = np.array([1.0, 0.97, 0.92]), np.array([0.86, 0.80, 0.72])   # user 22:13: "or a lighter shade"
SILV_IN, SILV_OUT = np.array([0.90, 0.94, 1.0]), np.array([0.55, 0.64, 0.80])
BRIGHT = math.radians(150)                     # the brighter side: upper left
r5 = np.random.default_rng(8)
FAINT = [(r5.uniform(0, 2 * math.pi), r5.uniform(10, 40), r5.uniform(0.6, 1.2), r5.uniform(0, 6.3), r5.uniform(0.5, 1.5)) for _ in range(60)]
def eclipse(fr, t, cin, cout, lop):
    img = fr.copy()
    # dark sky backing, soft and ragged
    reach = 40 + 10 * edge_noise(t * 2 * math.pi / 150)
    sky = np.clip(1 - np.clip(d, 0, None) / reach, 0, 1) ** 1.2 * outside
    img = blend(img, sky * 0.82 * vis, SKY)
    # stars, faint, mostly where the sky is darkest
    for a, rr, sz, ph, sp in FAINT:
        x, y = CX + (RC + rr) * math.cos(a), CY - (RC + rr) * math.sin(a)
        x0, x1, y0, y1 = int(x - 3), int(x + 4), int(y - 3), int(y + 4)
        if x0 < 0 or y0 < 0 or x1 > SW_ or y1 > SH_: continue
        dd = np.hypot(xx[y0:y1, x0:x1] - x, yy[y0:y1, x0:x1] - y)
        s = np.exp(-(dd / sz) ** 2) * (0.5 + 0.5 * (0.5 + 0.5 * math.sin(t * sp * 2 + ph)) ** 2) * sky[y0:y1, x0:x1] * vis[y0:y1, x0:x1]
        img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - s[..., None]) + 255 * s[..., None] * SILV
    # the corona: widest and brightest on one side (lop), smooth, faint streamers in it
    side = ((1 + np.cos(ang - BRIGHT)) / 2) ** 1.5 if lop else np.full_like(ang, 0.55)
    breath = 1.0 if lop else 0.88 + 0.12 * math.sin(t * 2 * math.pi / 6)
    w = 8 + 20 * side
    dd = np.clip(d, 0, None)
    core = np.exp(-(dd / (w * 0.35)) ** 1.1)
    tail = np.exp(-(dd / w) ** 1.2)
    streak = 0.85 + 0.15 * pnoise(9, 60, t * 2 * math.pi / 200, 0, heatm)
    g = np.clip(core * 0.75 + tail * 0.45, 0, 1) * (0.55 + 0.45 * side) * breath * streak * outside
    col = cin[None, None] * core[..., None] + cout[None, None] * (1 - core[..., None])
    img = img * (1 - (g * vis)[..., None]) + 255 * col * (g * vis)[..., None]
    img = addl(img, core * 0.18 * (0.55 + 0.45 * side) * breath * vis * outside, cin)
    rim = np.exp(-((rpx - RC) / 1.2) ** 2) * 0.55
    return blend(img, rim * vis, cin)
OPTS_E = [('E1 White, one side (my pick)', lambda fr, t: eclipse(fr, t, WHITE_IN, WHITE_OUT, True)),
          ('E2 White, even, breathing', lambda fr, t: eclipse(fr, t, WHITE_IN, WHITE_OUT, False)),
          ('E3 Pale ivory, one side', lambda fr, t: eclipse(fr, t, PALE_IN, PALE_OUT, True))]
font = ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf', 19)
FR = {k: fr_of(k) for k in ('gray', 'purple', 'sky')}
rows = [np.concatenate([np.pad(lab(fn(FR[b], 2.0), nm), ((0, 0), (0, 6), (0, 0))) for nm, fn in OPTS_E], 1) for b in ('purple', 'sky')]
Image.fromarray(np.concatenate([np.pad(r_, ((0, 6), (0, 0), (0, 0))) for r_ in rows], 0).astype(np.uint8)).save(OUT_E.rsplit('.', 1)[0] + '.png')
W, H = SW_ * 3 + 12, SH_
FPS, SECS = 24, 10
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                       '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', OUT_E], stdin=subprocess.PIPE)
for i in range(FPS * SECS):
    t = i / FPS
    canvas = np.zeros((H, W, 3), np.uint8)
    for k, (nm, fn) in enumerate(OPTS_E):
        canvas[:, k * (SW_ + 6):k * (SW_ + 6) + SW_] = lab(fn(FR['gray'], t), nm)
    ff.stdin.write(canvas.tobytes())
ff.stdin.close(); ff.wait()
