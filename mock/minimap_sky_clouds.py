# Fair-weather clouds (user Dec 20 12:31: "love C7! Let's include it in the build. How about
# smaller, fluffier, wispier clouds for the night, day, and transition cycles? Keep in mind, the
# color of the clouds will vary"). Same layering as C7 (behind the map, over the ring, drifting
# right to left, the side facing the ring's light lit), but small fluffy puffs with wispy tails,
# scattered with sky between them, colored by the time of day. On real frames:
#   Day    Menethil (refs/sun_arcs_ingame_1228.png): white, sunlit tops, soft blue-gray shadows
#   Dusk   Wetlands (refs/minimap_dusk_src.png): gold-orange lit sides, purple shadows
#   Night  Darnassus, E1 moon (refs/minimap_night_e1_src.png, outdoors): dark blue-gray, silver edges
#   Dawn   (the dusk frame): rose lit sides, lavender shadows
# Usage: python3 -I minimap_sky_clouds.py out.mp4
import sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
OUT = sys.argv[1]
T = 360
def smooth(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def fbm(seed, w, h, octs):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32)
    for sx, sy, amp in octs:
        n = r.normal(0, 1, (h, w)).astype(np.float32)
        n = cv2.GaussianBlur(np.tile(n, (3, 3)), (0, 0), sx, sigmaY=sy)[h:2 * h, w:2 * w]
        out += amp * n / (n.std() + 1e-6)
    return (out - out.min()) / np.ptp(out)
# small puffs (fine octaves, little stretch) + a stretched octave for wispy tails
# (round puffs: the finest octaves turned down so edges billow instead of crumble; a stretched octave for wispy tails)
PUFF = fbm(11, 1024, 512, ((18, 11, 1.0), (9, 6.5, 0.5), (4.5, 3.5, 0.22), (2.2, 2.0, 0.07), (36, 3.5, 0.42)))
class Base:
    def __init__(s, path, cx, cy, rc, crop_r):
        full = np.asarray(Image.open(R + path).convert('RGB')).astype(np.float32)
        s.x0, s.y0 = int(cx - crop_r), int(max(0, cy - crop_r))
        s.fr = full[s.y0:s.y0 + 2 * crop_r, s.x0:s.x0 + 2 * crop_r].copy()
        H, W = s.fr.shape[:2]
        s.cx, s.cy, s.rc = cx - s.x0, cy - s.y0, rc
        s.mapr = rc * 399.3 / 409.5
        yy, xx = np.mgrid[0:H, 0:W] + 0.5
        s.xx, s.yy = xx, yy
        s.rpx = np.hypot(xx - s.cx, yy - s.cy)
        k = rc / 137.6
        btn = np.zeros((H, W), np.float32)
        for dx, dy, br in ((-96.5, -98, 20), (95.5, -98, 20), (-107.5, 85.5, 20), (0, -170, 26)):
            btn[np.hypot(xx - (s.cx + dx * k), yy - (s.cy + dy * k)) < br * k] = 1
        btn[(yy > s.cy + rc + 4 * k) & (np.abs(xx - s.cx) < 60 * k)] = 1
        s.vis = 1 - cv2.GaussianBlur(btn, (0, 0), 0.8)
        s.behind = np.clip((s.rpx - (s.mapr - 0.5)) / 1.5, 0, 1) * s.vis
        s.ux, s.uy = -(xx - s.cx) / np.maximum(s.rpx, 1), -(yy - s.cy) / np.maximum(s.rpx, 1)
B = {
    'day': Base('refs/sun_arcs_ingame_1228.png', 2370, 234, 154, 220),
    'dusk': Base('refs/minimap_dusk_src.png', 2133, 210.5, 137.6, 196),
    'night': Base('refs/minimap_night_e1_src.png', 2134, 209, 137.5, 196),
}
B['dawn'] = B['dusk']
COL = {   # shadow side, lit side, rim, body alpha
    'day': ((0.62, 0.67, 0.78), (1.0, 0.98, 0.94), (1.0, 0.95, 0.80), 0.78),
    'dusk': ((0.36, 0.26, 0.46), (1.0, 0.64, 0.42), (1.0, 0.80, 0.52), 0.80),
    'night': ((0.06, 0.08, 0.15), (0.34, 0.39, 0.50), (0.78, 0.84, 0.95), 0.82),
    'dawn': ((0.46, 0.38, 0.58), (1.0, 0.75, 0.74), (1.0, 0.86, 0.80), 0.78),
}
def clouds(b, t, when):
    sh_c, lit_c, rim_c, A = [np.array(c) if isinstance(c, tuple) else c for c in COL[when]]
    FD = 2 * 1.6 * b.mapr
    gx = (b.xx - b.cx) / FD + 0.5; gy = (b.yy - b.cy) / FD + 0.5
    # Dec 20 12:35 (user: "the clouds seem to be flipped 90 degrees lol. Also, they may be moving a
    # bit too fast. They should be moving just slightly faster than real world clouds"): the field
    # is 2:1, so laying it on a square squeezed every cloud to half its width (the tails stood up);
    # now the same field pixels per screen pixel both ways. Speed: across the map in about a minute
    # (was ~12 s).
    # Dec 20 12:37 (user: "fewer clouds, slightly larger in size"): the field shown larger (span .9 -> .6)
    # and a higher cut-off (.58 -> .61), so fewer puffs, each bigger
    span_x = 0.6; span_y = span_x * PUFF.shape[1] / PUFF.shape[0]
    sp = (2 * b.mapr / 60) / (FD / span_x)               # field widths per second: the map's width in 60 s
    # Dec 20 12:42 (user: "fewer clouds, up to 5 times larger in some places. Coloring and shading
    # look great. keep high def"): two sizes in one field: the small puffs, and big clouds (the
    # same texture shown 4.5x larger, elsewhere in it) with the small field's fine billows laid on
    # them so they stay sharp; the cloud is wherever either is. Fewer: higher cut-offs.
    def samp(dx, dy, k, u0, v0):
        mx = ((u0 + t * sp / k + (gx + dx) * span_x / k) % 1) * PUFF.shape[1]
        my = ((v0 + (gy + dy) * span_y / k) % 1) * PUFF.shape[0]
        return cv2.remap(PUFF, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)
    def fld(dx=0.0, dy=0.0):
        small = samp(dx, dy, 1.0, 0.0, 0.4)
        big = samp(dx, dy, 4.5, 0.37, 0.71)
        big_hd = 0.8 * big + 0.2 * small + 0.02           # big shapes, small billows on their edges
        return np.maximum(small - 0.035, big_hd)
    f0 = fld()
    lo, hi = 0.62, 0.78                                   # sparse: lots of sky between the clouds; soft edges
    c = smooth(f0, lo, hi)
    toward = np.sign(b.rpx - b.rc)
    fl = fld(b.ux * 2.2 / FD * toward, b.uy * 2.2 / FD * toward)
    rim = np.clip(c - smooth(fl, lo, hi), 0, 1)
    fl6 = fld(b.ux * 5 / FD * toward, b.uy * 5 / FD * toward)
    Lf = np.clip(0.5 + (f0 - fl6) * 6.0, 0, 1)[..., None]
    col = sh_c * (1 - Lf) + lit_c * Lf
    near = np.exp(-np.abs(b.rpx - b.rc) / 40)
    a = c * A * (0.8 + 0.2 * smooth(f0, hi, hi + 0.12)) * b.behind
    img = b.fr * (1 - a[..., None]) + col * 255 * a[..., None]
    img = img + 255 * (np.clip(rim * 1.3, 0, 1) * (0.35 + 0.65 * near) * b.behind * 0.55)[..., None] * rim_c
    return np.clip(img, 0, 255)
font = ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf', 18)
TILES = [('Day', 'day'), ('Dusk', 'dusk'), ('Night', 'night'), ('Dawn', 'dawn')]
W, H = T * 2 + 6, T * 2 + 6
FPS, SECS = 24, 16
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                       '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
for i in range(FPS * SECS):
    t = i / FPS
    canvas = Image.new('RGB', (W, H))
    for k, (name, when) in enumerate(TILES):
        tl = Image.fromarray(clouds(B[when], t + k * 4.0, when).astype(np.uint8)).resize((T, T), Image.LANCZOS)
        d = ImageDraw.Draw(tl); d.rectangle((0, 0, T, 26), fill=(8, 16, 34)); d.text((8, 3), name, font=font, fill=(255, 176, 0))
        canvas.paste(tl, ((k % 2) * (T + 6), (k // 2) * (T + 6)))
    ff.stdin.write(np.asarray(canvas).tobytes())
    if i == FPS * 4: canvas.save(OUT.rsplit('.', 1)[0] + '.png')
ff.stdin.close(); ff.wait()
