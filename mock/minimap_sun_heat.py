# S2 with heat radiating out from the center (user Dec 19 21:31: "I like
# S2 but the heat should radiate from the center out, not up"). Today the
# two heat layers scroll upward (SetTexCoord's v grows). In game, outward
# motion comes from zooming: each heat layer's SetTexCoord window shrinks
# around the center, so the noise swells outward; three layers, staggered,
# each fading in and out over its cycle with a new offset (like the rays).
#   S2   heat rising (as today)
#   H1   heat swells outward: the same noise, zoomed from the center
#   H2   heat ripples outward: a ring-shaped noise (new art: wavy rings,
#        broken up around the circle), zoomed the same way
#   H1, 2x on the upper left of the ring
# Usage: python3 -I minimap_sun_heat.py out.mp4
import sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
OUT_H = sys.argv[1]
sys.argv = ['x', '/dev/null']
exec(open(R + 'mock/minimap_sun_rays2.py').read().split("if __name__")[0])
# ring-noise art (256x256): wavy concentric rings, broken by angular noise
ga, gb = np.mgrid[0:256, 0:256] + 0.5
gr = np.hypot(ga - 128, gb - 128) / 128; gth = np.arctan2(ga - 128, gb - 128)
rq = np.random.default_rng(5)
wob = sum(rq.standard_normal() / k * np.cos(k * gth + rq.uniform(0, 6.3)) for k in range(2, 9))
brk = sum(rq.standard_normal() / k ** 0.8 * np.cos(k * gth + rq.uniform(0, 6.3)) for k in range(3, 14))
RINGS = (0.5 + 0.5 * np.sin(2 * np.pi * (gr * 5 + 0.08 * wob))) ** 2 * np.clip(0.55 + 0.45 * brk / np.abs(brk).max(), 0, 1)
RINGS = cv2.GaussianBlur(RINGS.astype(np.float32), (0, 0), 2.5)
RINGS /= RINGS.max()
def zoomed(tex, span, s, u0, v0):
    # SetTexCoord window of span/s around (u0, v0): the noise swells by s from the center
    m1 = ((u0 + (fx - 0.5) * span / s) % 1) * tex.shape[1]
    m2 = ((v0 + (fy - 0.5) * span / s) % 1) * tex.shape[0]
    return cv2.remap(tex, m1.astype(np.float32), m2.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
def radial(t, tex, span, per, grow):
    out = np.zeros_like(rpx)
    for i in range(3):
        u = t / per + i / 3; cyc = math.floor(u); p = u - cyc
        r4 = np.random.default_rng(cyc * 3 + i)
        u0, v0 = (r4.uniform(0, 1), r4.uniform(0, 1)) if tex is heat else (0.5, 0.5)
        out += zoomed(tex, span, 1 + grow * p, u0, v0) * math.sin(math.pi * p) ** 1.5
    return out / 1.27                                     # the three layers' mean weight
def light_with(t, heatfn):
    fl = 0.82 + 0.1 * math.sin(t * 2.1) * math.sin(t * 3.7 + 1) + 0.08 * math.sin(t * 5.3)
    return cday * (0.35 * fl + heatfn(t)) * outside + ring * 0.7
def rising(t): return 0.154 * scroll(3, 0, t * 0.16) + 0.102 * scroll(5, 0.37, t * 0.29)
def h1(t): return 0.154 * radial(t, heat, 3, 3.0, 0.6) + 0.102 * radial(t + 1.1, heat, 5, 2.2, 0.6)
def h2(t): return 0.30 * radial(t, RINGS, 1.0, 4.0, 0.45)
def frame_of(t, heatfn):
    light = light_with(t, heatfn) + streamers(t)
    lit = np.minimum(np.clip(light * vis, 0, 1.2)[..., None] * SUN, 1.0)
    img = plate + 255 * lit
    return np.clip(img * (1 - btn[..., None]) + frame * btn[..., None], 0, 255)
font = ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf', 19)
T = 380; W, H = T * 2 + 6, T * 2 + 6
FPS, SECS = 24, 12
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                       '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', OUT_H], stdin=subprocess.PIPE)
def lab(tl, name):
    d = ImageDraw.Draw(tl); d.rectangle((0, 0, T, 27), fill=(8, 16, 34)); d.text((8, 3), name, font=font, fill=(255, 176, 0))
for i in range(FPS * SECS):
    t = i / FPS
    canvas = Image.new('RGB', (W, H))
    a = frame_of(t, rising).astype(np.uint8); b = frame_of(t, h1).astype(np.uint8); c = frame_of(t, h2).astype(np.uint8)
    for kk, (name, img) in enumerate((('S2, heat rising (today)', a), ('H1 Heat swells outward', b), ('H2 Heat ripples outward', c))):
        tl = Image.fromarray(img).crop((10, 0, 390, 380)); lab(tl, name)
        canvas.paste(tl, ((kk % 2) * (T + 6), (kk // 2) * (T + 6)))
    z = Image.fromarray(b).crop((20, 20, 210, 210)).resize((T, T), Image.BICUBIC); lab(z, 'H1, 2x')
    canvas.paste(z, (T + 6, T + 6))
    ff.stdin.write(np.asarray(canvas).tobytes())
    if i == FPS * 3: canvas.save(OUT_H.rsplit('.', 1)[0] + '.png')
ff.stdin.close(); ff.wait()
