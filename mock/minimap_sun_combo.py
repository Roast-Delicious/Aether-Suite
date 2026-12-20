# Sun: Now + S2 combined (user Dec 19 21:14: "combine Now and S2?").
# Reuses minimap_sun_rays2.py. The eclipse streamers stay as the steady
# layer; today's sunburst pulses (growing, fading, shimmering pairs) run
# over them.
#   S2       eclipse streamers alone (reference)
#   C1       S2 + today's rays as they are (the even edge stays)
#   C2       S2 + today's rays, their reach set by an uneven, slowly
#            turning length map, so each pulse dies at a different
#            distance (no circle)
#   C3       the streamers themselves pulse: each strand swells out and
#            fades on its own beat, with today's shimmer (pairs trading light)
# Usage: python3 -I minimap_sun_combo.py out.mp4
import sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
OUT_C = sys.argv[1]
sys.argv = ['x', '/dev/null']
exec(open(R + 'mock/minimap_sun_rays2.py').read().split("if __name__")[0])
rq = np.random.default_rng(31)
HARM = [(k, rq.standard_normal() / k ** 0.7, rq.uniform(0, 6.283)) for k in range(2, 14)]
def reach_map(t):
    spin = t * 2 * math.pi / 200
    v = sum(a * np.cos(k * (ang - spin) + p) for k, a, p in HARM)
    v = (v - v.mean()) / v.std()
    return MAPR * (0.18 + 0.5 * np.clip(0.5 + 0.3 * v, 0, 1) ** 1.5)       # 0.18 .. ~0.6 R, uneven
def c1(t): return streamers(t) + 0.8 * rays_now(t)
def c2(t):
    L = reach_map(t)
    # the sunburst runs to ~2.2x its normal length, cut by the uneven reach
    return streamers(t) + 1.1 * rays_now(t) * np.exp(-(d_out / L) ** 1.6 * 1.6)
def c3(t):
    out = np.zeros_like(rpx)
    for j, s in enumerate(STREAM):
        u = ((t / 4) + s['ph']) % 1
        grow = 1 + 0.35 * u; e = 0.35 + 0.65 * math.sin(math.pi * u) ** 1.5
        w = 0.5 + 0.5 * math.sin(t * 7 + j * 2.1)
        for off, ww in ((0.0, 0.25 + 0.75 * w), (0.035, 0.25 + 0.75 * (1 - w))):
            da = dang(ang, s['a'] + off + s['c'] * d_out)
            out += e * ww * np.exp(-(da / (s['w'] * (1 + d_out / 60))) ** 2) * np.exp(-(d_out / (s['L'] * grow)) ** 1.3 * 2.0)
    return 0.42 * out * outm
OPTS_C = [('S2 Eclipse streamers', streamers), ('C1 S2 + Now', c1), ('C2 S2 + Now, uneven (my pick)', c2), ('C3 Pulsing streamers', c3)]
font = ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf', 19)
T = 380; W, H = T * 2 + 6, T * 2 + 6
FPS, SECS = 24, 12
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                       '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', OUT_C], stdin=subprocess.PIPE)
for i in range(FPS * SECS):
    t = i / FPS
    canvas = Image.new('RGB', (W, H))
    for kk, (name, fn) in enumerate(OPTS_C):
        tl = Image.fromarray(draw(t, fn, 1.0).astype(np.uint8)).crop((10, 0, 390, 380))
        d = ImageDraw.Draw(tl); d.rectangle((0, 0, T, 27), fill=(8, 16, 34)); d.text((8, 3), name, font=font, fill=(255, 176, 0))
        canvas.paste(tl, ((kk % 2) * (T + 6), (kk // 2) * (T + 6)))
    ff.stdin.write(np.asarray(canvas).tobytes())
    if i == FPS * 3: canvas.save(OUT_C.rsplit('.', 1)[0] + '.png')
ff.stdin.close(); ff.wait()
