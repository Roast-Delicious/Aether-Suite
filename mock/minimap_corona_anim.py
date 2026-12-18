# Animated minimap corona (user Dec 18 04:30: "I like M2 and S3. Show
# animated mockups"). Uses minimap_corona.py's plate and ring_light(), and
# moves it the way AetherSkins does: night = breath (4 s), the pale band
# turning once every 12 s, the shimmer rising at a quarter of the day's
# speed; day = flicker and two layers of heat rising. Top row actual size,
# bottom row 2x on the upper right of the ring.
import sys, math, subprocess, numpy as np, cv2
from PIL import Image
R = '/home/claude/aether-suite/'
SRC, OUT = sys.argv[1], sys.argv[2]
code = open(R + 'mock/minimap_corona.py').read()
code = code[:code.index('NIGHT = [')]
sys.argv = ['x', SRC, '/dev/null']
exec(code)

# Dec 18 04:35 (user): "the corona should emanate from the center out, like
# rays of the sun/moon. Also, very slightly brighter on the moon glow".
# The ring core stays; the corona is half a steady glow and half rays:
# three layers of soft rays (a sunburst texture in game), each growing
# outward from the ring and fading, staggered, each turned a new way.
M2 = ring_light(0.50, 2.4, 0.14, 46, 1.5, 2.2)      # core +10%, steady corona half
S3 = ring_light(0.95, 3.0, 0.33, 42, 2.0, 2.2)
ang = np.arctan2(-(yy - CY), xx - CX)
def ray_pattern(seed, kmax=40, sharp=2.2):
    rng = np.random.default_rng(seed)
    v = np.zeros_like(ang)
    for k in range(5, kmax):
        v += rng.standard_normal() / k ** 0.6 * np.cos(k * ang + rng.uniform(0, 6.283))
    v = (v - v.mean()) / v.std()
    return np.clip(0.5 + 0.45 * v, 0, 1) ** sharp
RAYS = [ray_pattern(s) for s in range(12)]
# Dec 18 05:05 (user): "softer rays on the moon": broader, gentler rays
# (no fine streaks, a softer edge), same overall light
SOFT = [ray_pattern(s, 18, 1.3) for s in range(12)]
d_out = np.clip(rpx - RC, 0, None)
edge = np.clip((512 * 2.2 / 1.2821 / TPX - 10 - rpx) / 47, 0, 1); edge = edge * edge * (3 - 2 * edge)
def rays(t, period, strength, cw, ck, pats=None):
    pats = pats or RAYS
    out = np.zeros_like(rpx)
    for i in range(3):
        u = t / period + i / 3
        cyc, p = int(u), u % 1
        pat = pats[(cyc * 3 + i) % len(pats)]
        L = cw * PX / TPX * (0.4 + 0.75 * p)             # the rays grow outward (Dec 18 05:04: "slightly shorter", was 0.5 + 1.0p)
        a = math.sin(math.pi * p) ** 1.5                 # in, then fade away
        out += a * pat * np.exp(-ck * (d_out / L) ** 1.3)
    return strength * out * (rpx > RC) * edge
HALO = 0.5 * glow(24, 1.0, 0.0, 2.2) * (rpx > RC) * vis
noise = np.asarray(Image.open(R + 'AetherHub/Media/mm_heat.tga'))[..., 3].astype(np.float32) / 255
NM = noise.mean()
# the glow frame: 2*KG map radii across, centred on the map
MAPR = ROPX * (512 / 1.2821) / 415
FD = 2 * 2.2 * MAPR
fx = ((xx - CX) / FD + 0.5).astype(np.float32); fy = ((yy - CY) / FD + 0.5).astype(np.float32)
def heat(u0, span, v):
    # SetTexCoord(u0, u0+span, v, v+span) over the frame, REPEAT
    mx = ((u0 + fx * span) % 1) * 256; my = ((v + fy * span) % 1) * 256
    return cv2.remap(noise, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
ang = np.arctan2(-(yy - CY), xx - CX)
COLDv = np.array([0.84, 0.91, 1]); WHITE = np.ones(3)
# Dec 18 05:05 (user): "make the shade of the sun more gold": the heat's pale
# HOT layer is gold too, and the sun's light is capped at full Aether gold so
# adding it up never washes out to yellow-white.
GOLD = np.array([1, 0.69, 0]); HOTv = GOLD
# the static mock showed the mean of these; scale so the average look matches
NIGHT_MEAN = (0.75 * 0.86 + 0.6 * 0.86 * 0.3125 + 0.8 * NM)
DAY_MEAN = (0.82 + 0.9 * NM)

def night(t):
    breath = 0.72 + 0.28 * math.sin(t * 2 * math.pi / 4)
    band = (np.cos(ang + t * 2 * math.pi / 12) * 0.5 + 0.5) ** 3
    n1 = heat(0, 3, t * 0.16 * 0.25); n2 = heat(0.37, 5, t * 0.29 * 0.25)
    col = ((0.75 * breath) * COLDv[None, None] + (0.6 * breath * band)[..., None] * WHITE
           + (0.5 * n1)[..., None] * WHITE + (0.3 * n2)[..., None] * COLDv) / NIGHT_MEAN
    img = nor * (1 - HALO[..., None]) + NAVY * HALO[..., None]
    return np.clip(img + 255 * col * ((M2 + rays(t, 6.0, 0.26, 46, 1.5, SOFT)) * vis)[..., None], 0, 255)

def day(t):
    fl = 0.82 + 0.1 * math.sin(t * 2.1) * math.sin(t * 3.7 + 1) + 0.08 * math.sin(t * 5.3)
    n1 = heat(0, 3, t * 0.16); n2 = heat(0.37, 5, t * 0.29)
    col = (fl * GOLD[None, None] + (0.55 * n1)[..., None] * HOTv + (0.35 * n2)[..., None] * GOLD) / DAY_MEAN
    lit = np.clip((S3 + rays(t, 4.0, 0.75, 42, 2.0)) * vis, 0, 1.0)[..., None] * col
    lit = np.minimum(lit, GOLD[None, None] * 1.0)
    return np.clip(nor + 255 * lit, 0, 255)

FPS, SECS = 24, 12
W, H = 370 * 2 + 6, 330 * 2 + 6
W += W % 2
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                       '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                       '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', OUT],
                      stdin=subprocess.PIPE)
for i in range(FPS * SECS):
    t = i / FPS
    canvas = np.zeros((H, W, 3), np.uint8)
    for k, img in enumerate((night(t), day(t))):
        tile = img[:, 150:520].astype(np.uint8)
        x0 = k * (370 + 6)
        canvas[:330, x0:x0 + 370] = tile
        z = tile[20:185, 185:370]                       # the upper right of the ring
        canvas[336:666, x0:x0 + 370] = cv2.resize(z, (370, 330), interpolation=cv2.INTER_CUBIC)
    ff.stdin.write(canvas.tobytes())
ff.stdin.close(); ff.wait()
