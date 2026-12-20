# R2b at shorter lengths (user Dec 20 05:05: "I like R2b, but I think the
# rays are still too long"). Strand lengths and growth x1 (as sent), .7, .5,
# .35 (most of R2b's length is how far the strands slide out).
# Usage: python3 -I minimap_sun_r2b_len.py out.mp4
import sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
OUT_L = sys.argv[1]
src = open(R + 'mock/minimap_sun_motion.py').read()
sys.argv = ['x', '/dev/null']
GROW = 0.22
exec(src.split("OPTS_SM = [")[0].replace("sc = 1 + 0.22 * p", "sc = 1 + GROW * p"))
BASE = [s['L'] for s in STREAM]
def frame_len(t, k):
    # most of R2b's length is how far the strands slide out (the growth), so
    # both shrink together
    global GROW
    for s, L in zip(STREAM, BASE): s['L'] = L * k
    GROW = 0.22 * k
    return frame_mode(t, 'stream2')
OPTS_L = [('R2b as sent', 1.0), ('Rays 70%', 0.7), ('Rays 50% (my pick)', 0.5), ('Rays 35%', 0.35)]
font = ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf', 19)
T = 380; W, H = T * 2 + 6, T * 2 + 6
FPS, SECS = 24, 12
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                       '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', OUT_L], stdin=subprocess.PIPE)
for i in range(FPS * SECS):
    t = i / FPS
    canvas = Image.new('RGB', (W, H))
    for kk, (name, k) in enumerate(OPTS_L):
        tl = Image.fromarray(frame_len(t, k).astype(np.uint8)).crop((10, 0, 390, 380))
        d = ImageDraw.Draw(tl); d.rectangle((0, 0, T, 27), fill=(8, 16, 34)); d.text((8, 3), name, font=font, fill=(255, 176, 0))
        canvas.paste(tl, ((kk % 2) * (T + 6), (kk // 2) * (T + 6)))
    ff.stdin.write(np.asarray(canvas).tobytes())
    if i == int(FPS * 2.5): canvas.save(OUT_L.rsplit('.', 1)[0] + '.png')
ff.stdin.close(); ff.wait()
