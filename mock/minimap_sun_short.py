# S2 + H1 with shorter rays (user Dec 19 21:41 on H1: "I like it. shorten
# the rays"). The streamers' lengths scaled: today's S2, 75%, 55%, 40%.
# Usage: python3 -I minimap_sun_short.py out.mp4
import sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
OUT_S = sys.argv[1]
src = open(R + 'mock/minimap_sun_heat.py').read()
sys.argv = ['x', '/dev/null']
exec(src.split("font = ImageFont")[0])
BASE_L = [s['L'] for s in STREAM]
def frame_k(t, k):
    for s, L in zip(STREAM, BASE_L): s['L'] = L * k
    return frame_of(t, h1)
OPTS_S = [('S2 + H1, rays as shown', 1.0), ('Rays 75%', 0.75), ('Rays 55% (my pick)', 0.55), ('Rays 40%', 0.40)]
font = ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf', 19)
T = 380; W, H = T * 2 + 6, T * 2 + 6
FPS, SECS = 24, 12
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                       '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', OUT_S], stdin=subprocess.PIPE)
for i in range(FPS * SECS):
    t = i / FPS
    canvas = Image.new('RGB', (W, H))
    for kk, (name, k) in enumerate(OPTS_S):
        tl = Image.fromarray(frame_k(t, k).astype(np.uint8)).crop((10, 0, 390, 380))
        d = ImageDraw.Draw(tl); d.rectangle((0, 0, T, 27), fill=(8, 16, 34)); d.text((8, 3), name, font=font, fill=(255, 176, 0))
        canvas.paste(tl, ((kk % 2) * (T + 6), (kk // 2) * (T + 6)))
    ff.stdin.write(np.asarray(canvas).tobytes())
    if i == FPS * 3: canvas.save(OUT_S.rsplit('.', 1)[0] + '.png')
ff.stdin.close(); ff.wait()
