# Sun corona colors + shimmering rays (user Dec 18 05:49: "For the sun, try a
# lighter yellow instead? give me a few options to choose from. Also, can the
# sun rays shimmer"). 2x2, actual size, animated. Reuses
# minimap_corona_anim.py's plate, ring and rays. NOTE: the standing rule
# says Aether gold is the only yellow; Y3/Y4 would be the user's exception.
import sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
SRC2, OUT2 = sys.argv[1], sys.argv[2]
code = open(R + 'mock/minimap_corona_anim.py').read()
code = code[:code.index('FPS, SECS')]
sys.argv = ['x', SRC2, '/dev/null']
exec(code)
OPTIONS = [
    ('Y1 Bright gold', np.array([1, 0.76, 0.12])),
    ('Y2 Light gold', np.array([1, 0.82, 0.32])),
    ('Y3 Sunlight yellow', np.array([1, 0.88, 0.48])),
    ('Y4 Pale yellow', np.array([1, 0.93, 0.62])),
]
def sun(t, C):
    fl = 0.82 + 0.1 * math.sin(t * 2.1) * math.sin(t * 3.7 + 1) + 0.08 * math.sin(t * 5.3)
    n1 = heat(0, 3, t * 0.16); n2 = heat(0.37, 5, t * 0.29)
    # the rays shimmer: the rising heat runs through them, and each ray
    # twinkles on its own (a fast wobble along the ring)
    tw = 0.75 + 0.25 * np.sin(ang * 23 + t * 7.0) * np.sin(ang * 9 - t * 4.3)
    shim = (0.55 + 0.9 * n1 * (0.6 + 0.4 * n2) / NM) * tw
    r = rays(t, 4.0, 0.75, 42, 2.0) * shim
    glowc = (fl + 0.9 * (0.6 * n1 + 0.4 * n2)) / DAY_MEAN
    lit = np.clip((S3 * glowc + r) * vis, 0, 1.0)[..., None] * C[None, None]
    return np.clip(nor + 255 * lit, 0, 255)
font = ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf', 20)
FPS, SECS = 24, 10
W, H = 746, 666
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                       '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                       '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', OUT2],
                      stdin=subprocess.PIPE)
for i in range(FPS * SECS):
    t = i / FPS
    canvas = Image.new('RGB', (W, H))
    for k, (name, C) in enumerate(OPTIONS):
        tile = Image.fromarray(sun(t, C)[:, 150:520].astype(np.uint8))
        d = ImageDraw.Draw(tile); d.rectangle((0, 0, 370, 28), fill=(8, 16, 34))
        d.text((8, 3), name, font=font, fill=tuple(int(v * 255) for v in C))
        canvas.paste(tile, ((k % 2) * 376, (k // 2) * 336))
    ff.stdin.write(np.asarray(canvas).tobytes())
    if i == FPS * 2: canvas.save(OUT2.replace('.mp4', '.png'))
ff.stdin.close(); ff.wait()
