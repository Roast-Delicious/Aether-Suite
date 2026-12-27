# His riveted pointer with the lion swallowed by a spinning black hole and
# flames burning over every layer (user Dec 27 05:44). A mockup only: his
# picture's source is still unknown, so it isn't in the repo or the addons.
# python3 pointer_blackhole.py <his pointer.png> <his Ratchet shot> <out dir>
import sys, os, math, numpy as np, cv2, subprocess
from PIL import Image, ImageDraw, ImageFont
N, FPS, Z = 60, 20, 640
pic, shot, out = sys.argv[1:4]; k = Z / 1254; tau = 2 * math.pi
src = np.asarray(Image.open(pic).convert('RGBA'), np.float32).copy(); src[1028:, :, 3] = 0          # no floor shadow
src[..., :3] *= src[..., 3:] / 255; src = cv2.resize(src, (Z, Z), interpolation=cv2.INTER_AREA)
base, A = src[..., :3], src[..., 3:] / 255                                                          # premultiplied
def poly(pts, blur=0):
    m = np.zeros((Z * 4, Z * 4), np.uint8); cv2.fillPoly(m, [np.int32(np.array(pts) * k * 4)], 255)
    m = cv2.resize(m, (Z, Z), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    return cv2.GaussianBlur(m, (0, 0), blur) if blur else m
CORE = [(322, 296), (900, 607), (708, 650), (863, 903), (832, 930), (606, 736), (474, 872)]
OUTER = [(247, 205), (1000, 628), (992, 662), (802, 700), (936, 916), (828, 1020), (602, 824), (444, 997)]
core, body = poly(CORE, 1.0), poly(OUTER)
yy, xx = np.mgrid[0:Z, 0:Z].astype(np.float32)
hx, hy, H = 560 * k, 565 * k, 62 * k                                 # the hole: its center and horizon
dx, dy = xx - hx, yy - hy; r = np.sqrt(dx * dx + dy * dy) + 1e-3; th = np.arctan2(dy, dx); q = r / H
# red on the left, blue on the right, split along the arrow's own axis
side = np.clip(((dx * .798 - dy * .602) / H) * .55 + .5, 0, 1); side = (side * side * (3 - 2 * side))[..., None]
ramp = lambda v, cs: np.stack([np.interp(v, np.linspace(0, 1, len(cs)), [c[i] for c in cs]) for i in range(3)], -1)
FIRE = [(6, 3, 6), (96, 12, 6), (214, 46, 10), (255, 122, 14), (255, 184, 60), (255, 236, 206)]
FROST = [(3, 5, 14), (8, 26, 104), (20, 88, 226), (70, 170, 255), (160, 220, 255), (240, 250, 255)]
def hole(t):
    s = np.log(q)                                                     # spiral arms, inner gas laps outer gas
    arm = lambda m, n, w, p: .5 + .5 * np.cos(m * th + w * s - tau * n * t + p)
    g = .50 * arm(2, 2, 6.5, 0) ** 2.2 + .32 * arm(3, 4, 9, 1.3) ** 3 + .26 * arm(5, 6, 13, 4) ** 3 + .12 * arm(9, 11, 20, 2) ** 2
    fall = np.exp(-((q - 1.25) / 1.15) ** 2) * 1.05 + .42 * np.exp(-(q / 5.2) ** 2)
    v = np.clip(g * fall * 1.35, 0, 1); v += .85 * np.exp(-((q - 1.10) / .075) ** 2)                 # the bright ring
    v = np.clip(v, 0, 1) * np.clip((q - .97) / .07, 0, 1)
    return ramp(v, FIRE) * (1 - side) + ramp(v, FROST) * side
# his own glowing cracks stay near the frame; everything gray (lion, scrolls) goes
sat = (base.max(-1) - base.min(-1)) / (base.max(-1) + 1); keep = np.clip((sat - .55) / .25, 0, 1) * np.clip((base.max(-1) - 60) / 80, 0, 1)
gone = np.maximum(poly([(395, 360), (545, 400), (720, 480), (705, 640), (735, 760), (560, 800), (440, 730), (415, 480)], 9), np.clip(1.5 - q / 3.4, 0, 1))
keep = cv2.GaussianBlur(keep * (1 - np.clip(gone, 0, 1)), (0, 0), 1.2)[..., None]
# flame: heat rises, curls, cools, and is fed along the edges
rng = np.random.default_rng(7)
def segs(pts, w):
    m = np.zeros((Z, Z), np.float32)
    for a, b in pts: cv2.line(m, tuple(int(v * k) for v in a), tuple(int(v * k) for v in b), 1.0, w, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), 3.5) * 1.5
RED = segs([((262, 240), (446, 960)), ((446, 960), (598, 806)), ((262, 240), (560, 400))], 7)
BLU = segs([((600, 420), (985, 640)), ((812, 712), (922, 915)), ((640, 850), (828, 1000)), ((985, 650), (812, 690))], 7)
def noise(sz):
    n = rng.random((Z // sz + 3, Z // sz + 3)).astype(np.float32); return cv2.resize(n, (Z, Z), interpolation=cv2.INTER_CUBIC)
PRE, X = 70, 14; big, mid, fine = [noise(56) for _ in range(2)], [noise(24) for _ in range(2)], [noise(9) for _ in range(2)]
def roll(n, d):                                                       # moves by fractions of a pixel, so nothing combs
    d = -d % Z; i = int(d); w = d - i; return np.roll(n, i, 0) * (1 - w) + np.roll(n, i + 1, 0) * w
hr, hb = np.zeros((Z, Z), np.float32), np.zeros((Z, Z), np.float32); F = []
for f in range(PRE + N + X):
    for sub in range(5):
        T = (f * 5 + sub) * .4
        u = (roll(big[0], T * 3) - .5) * 9 + (roll(mid[0], T * 5) - .5) * 7; up = 3.6 + 4.0 * roll(big[1], T * 4) + (roll(mid[1], T * 6) - .5) * 3
        fuel = np.clip(roll(fine[0], T * 5) * .7 + roll(mid[0], -T * 4) * 1.1 - .74, 0, 1) * .42; cool = .958 + .026 * roll(mid[1], T * 5)
        mx, my = xx - u * .24, yy + up * .42
        hr = np.clip(cv2.remap(hr, mx, my, cv2.INTER_LINEAR) * cool - .0035 + RED * fuel, 0, 1.6); hb = np.clip(cv2.remap(hb, mx, my, cv2.INTER_LINEAR) * cool - .0035 + BLU * fuel, 0, 1.6)
    if f >= PRE: F.append((hr.copy(), hb.copy()))
def heat(f):                                                          # the last frames fade into the first, so it loops
    a = F[f + X] if f + X < len(F) and f < N - X else F[f + X]
    if f < N - X: return a
    w = (f - (N - X) + 1) / (X + 1); b = F[f - (N - X)]; return tuple(p * (1 - w) + z * w for p, z in zip(a, b))
FL_R = [(110, 10, 4), (206, 38, 10), (246, 100, 14), (255, 160, 20), (255, 206, 120)]; FL_B = [(6, 26, 130), (18, 80, 226), (56, 150, 255), (140, 212, 255), (232, 248, 255)]
def over(rgb, a, h, cs):
    v = 1 - np.exp(-1.25 * np.maximum(cv2.GaussianBlur(h, (0, 0), .9), 0)); al = (np.clip(v * 1.75 - .1, 0, 1) ** 1.25 * .9)[..., None]; c = ramp(np.clip(v * 1.15 - .05, 0, 1), cs)
    return rgb * (1 - al) + c * al, a + (1 - a) * al
outside = (1 - cv2.dilate(body, np.ones((5, 5))))[..., None]; fl = np.clip((sat - .35) / .2, 0, 1)[..., None] * outside
def frame(f):
    t = f / N
    sx = 4 * np.sin(tau * t + yy / 26) + 2.4 * np.sin(2 * tau * t + yy / 13 + xx / 30); sy = 3 * np.sin(tau * t + xx / 24)
    own = cv2.remap(np.dstack([base * fl, A * fl]), xx + sx, yy + sy, cv2.INTER_LINEAR)             # his flames, swaying
    rgb, a = base * (1 - fl), A * (1 - fl); rgb = rgb * (1 - own[..., 3:]) + own[..., :3]; a = a * (1 - own[..., 3:]) + own[..., 3:]
    c = core[..., None]; g = hole(t); g = np.maximum(g, base * keep * (.85 + .15 * math.sin(2 * tau * t))); rgb = rgb * (1 - c) + g * c; a = np.maximum(a, c)
    h1, h2 = heat(f); hole_safe = np.clip((q - .8) / 1.6, .18, 1)     # the flames thin out over the hole
    rgb, a = over(rgb, a, h1 * hole_safe, FL_R); rgb, a = over(rgb, a, h2 * hole_safe, FL_B); return rgb, a
im = Image.open(shot).convert('RGB'); K = im.size[0] / 2419; cx, cy, rr = 2239.5 * K, 222 * K, round(27 * K)
x0, y0 = round(cx) - rr, round(cy) - rr; nat = im.crop((x0, y0, x0 + 2 * rr, y0 + 2 * rr)); S = 6
mini = np.asarray(nat.resize((2 * rr * S,) * 2, Image.LANCZOS), np.float32); MW = mini.shape[0]; L = 24 * 1.41 * K * S; sc = L / (980 * k)
M = cv2.getRotationMatrix2D((545 * k, 601 * k), -(205 + 37), sc); M[0, 2] += (cx - x0) * S - 545 * k; M[1, 2] += (cy - y0) * S - 601 * k
FT = lambda s: ImageFont.truetype('/home/claude/brand/AetherHub/Media/Fonts/FiraSans-Bold.ttf', s)
os.makedirs(out + '/fr', exist_ok=True); g = 20; top = 60; HH = Z + top + g; WW = Z + MW + g * 3
yb = np.linspace(0, 1, Z)[:, None, None]; bgc = np.array([15, 20, 34]) * (1 - yb) + np.array([34, 44, 66]) * yb; bgc = np.broadcast_to(bgc, (Z, Z, 3))
for f in range(N):
    rgb, a = frame(f); bigp = np.clip(rgb + bgc * (1 - a), 0, 255).astype(np.uint8)
    w = cv2.warpAffine(cv2.GaussianBlur(np.dstack([rgb, a]), (0, 0), .8), M, (MW, MW), flags=cv2.INTER_AREA); m = Image.fromarray(np.clip(w[..., :3] + mini * (1 - w[..., 3:]), 0, 255).astype(np.uint8))
    sh = Image.new('RGB', (WW, HH), (19, 40, 74)); d = ImageDraw.Draw(sh); sh.paste(Image.fromarray(bigp), (g, top)); x = Z + g * 2; sh.paste(m, (x, top))
    d.text((g, 12), 'Up close', font=FT(32), fill=(255, 176, 0)); d.text((x, 12), 'On your minimap', font=FT(32), fill=(255, 176, 0))
    n1 = m.resize(nat.size, Image.LANCZOS); y = top + MW + 58; d.text((x, top + MW + 14), 'Real size, then tripled', font=FT(24), fill='white')
    sh.paste(n1, (x, y)); sh.paste(n1.resize((n1.width * 3, n1.height * 3), Image.LANCZOS), (x + n1.width + 16, y)); sh.save(f'{out}/fr/{f:03d}.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', out + '/fr/%03d.png', '-vf', 'split[a][b];[a]palettegen=stats_mode=full[p];[b][p]paletteuse=dither=sierra2_4a', '-loop', '0', out + '/pointer-black-hole.gif'], check=True)
s = Image.new('RGB', (WW, HH * 2))
for i, f in enumerate((8, 38)): s.paste(Image.open(f'{out}/fr/{f:03d}.png'), (0, i * HH))
s.save(out + '/bh.png')
