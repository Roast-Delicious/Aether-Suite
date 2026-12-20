# The sun's streamers, with motion (user Dec 20 04:39, clip 04-39-15: "rays
# don't seem to be moving at all"). As built (Skins 1.27.0) the three sheets
# only brighten and dim over 6-12 s and sway a hair. Same art (S2 at 55%),
# same heat (H1); the sheets move:
#   Now   as built
#   R1    Slow turn: each sheet turns on its own, two one way, one the other
#         (a turn in 60-90 s), so strands slide past each other
#   R2    Streaming out: each sheet grows out from the ring and fades on a
#         4 s beat, the three staggered, turned a new way each time
#   R3    Light runs out: brightness waves travel out along the strands
# Usage: python3 -I minimap_sun_motion.py out.mp4
import sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
OUT_SM = sys.argv[1]
src = open(R + 'mock/minimap_sun_heat.py').read()
FIX = len(sys.argv) > 2 and sys.argv[2] == 'fix'
sys.argv = ['x', '/dev/null'] + (['fix'] if FIX else [])
exec(src.split("font = ImageFont")[0])
for s in STREAM: s['L'] *= 0.55
PERS = [(6, 0.0), (12, 0.37), (12, 0.71)]
def strand(s, rr, rot):
    dd = np.clip(rr - RC, 0, None)
    da = dang(ang, s['a'] + rot + s['c'] * dd)
    return np.exp(-(da / (s['w'] * (1 + dd / 60))) ** 2) * np.exp(-(dd / s['L']) ** 1.3 * 2.0) * (rr > RC - 1)
# Dec 20 04:50 (user on R2: "is that how you intended R2 to look?" - no: growing
# the sheet pulled the strands' bases off the ring, so they floated away as
# short dashes). R2b: each strand runs on under the ring (from .8 of the
# ring's radius, hidden by the ring mask), so as the sheet grows it slides
# out of the ring and stays attached, lengthening while it fades.
def strand_in(s, rr, rot):
    dd = np.clip(rr - RC, 0, None)
    da = dang(ang, s['a'] + rot + s['c'] * dd)
    return np.exp(-(da / (s['w'] * (1 + dd / 60))) ** 2) * np.exp(-(dd / s['L']) ** 1.3 * 2.0) * (rr > 0.8 * RC)
def sheets(t, mode):
    out = np.zeros_like(rpx)
    for k in range(3):
        group = [s for j, s in enumerate(STREAM) if j % 3 == k]
        per, ph = PERS[k]
        if mode == 'now':
            e = 0.55 * (0.55 + 0.45 * math.sin(2 * math.pi * (t / per + ph)))
            rot = 0.004 * math.sin(t * 0.5 + ph * 6)
            out += e * sum(strand(s, rpx, rot) for s in group)
        elif mode == 'turn':
            e = 0.55 * (0.55 + 0.45 * math.sin(2 * math.pi * (t / per + ph)))
            rot = t * 2 * math.pi * (1 / 60, -1 / 75, 1 / 90)[k]
            out += e * sum(strand(s, rpx, rot) for s in group)
        elif mode == 'stream':
            u = t / 4 + k / 3; cyc = math.floor(u); p = u - cyc
            sc = 1 + 0.18 * p
            rot = (cyc * 3 + k + 1) * 2.39996
            e = 0.75 * math.sin(math.pi * p) ** 1.2
            out += e * sum(strand(s, rpx / sc, rot) for s in group)
        elif mode == 'stream2':
            u = t / 4 + k / 3; cyc = math.floor(u); p = u - cyc
            sc = 1 + 0.22 * p
            rot = (cyc * 3 + k + 1) * 2.39996
            e = 0.75 * math.sin(math.pi * p) ** 1.2
            out += e * sum(strand_in(s, rpx / sc, rot) for s in group)
        elif mode == 'run':
            dd = np.clip(rpx - RC, 0, None)
            wave = 0.35 + 0.65 * (0.5 + 0.5 * np.cos(2 * math.pi * (dd / 22 - t / 1.6 + k / 3))) ** 2
            out += 0.62 * wave * sum(strand(s, rpx, 0.0) for s in group)
    return out * outm
def frame_mode(t, mode):
    light = light_with(t, h1) + sheets(t, mode)
    lit = np.minimum(np.clip(light * vis, 0, 1.2)[..., None] * SUN, 1.0)
    img = plate + 255 * lit
    return np.clip(img * (1 - btn[..., None]) + frame * btn[..., None], 0, 255)
OPTS_SM = [('Now (as built)', 'now'), ('R1 Slow turn', 'turn'), ('R2 Streaming out (my pick)', 'stream'), ('R3 Light runs out', 'run')]
if FIX: OPTS_SM = [('R2 as sent (detaches)', 'stream'), ('R2b Streaming out, attached', 'stream2')]
font = ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf', 19)
T = 380; W, H = T * 2 + 6, T * 2 + 6
if len(OPTS_SM) == 2: W, H = T * 2 + 6, T
FPS, SECS = 24, 12
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                       '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', OUT_SM], stdin=subprocess.PIPE)
for i in range(FPS * SECS):
    t = i / FPS
    canvas = Image.new('RGB', (W, H))
    for kk, (name, mode) in enumerate(OPTS_SM):
        tl = Image.fromarray(frame_mode(t, mode).astype(np.uint8)).crop((10, 0, 390, 380))
        d = ImageDraw.Draw(tl); d.rectangle((0, 0, T, 27), fill=(8, 16, 34)); d.text((8, 3), name, font=font, fill=(255, 176, 0))
        canvas.paste(tl, ((kk % 2) * (T + 6), (kk // 2) * (T + 6)))
    ff.stdin.write(np.asarray(canvas).tobytes())
    if i == FPS * 3: canvas.save(OUT_SM.rsplit('.', 1)[0] + '.png')
ff.stdin.close(); ff.wait()
