# Rain over the sun's ring of light (user Dec 18 10:15 screenshot, Redridge in
# rain: "circle during rain is much too bright"). The ring, corona and rays
# are added light tinted toward the rain's steel blue, so they stay as
# strong as in sunshine and read near white. Options dim the sun's light in
# weather (the sun behind clouds). Drawn from the built art the way
# AetherSkins composites it; the clip's own glow is replaced by a smooth
# fit to the ground just outside it. The rain streaks stay as they are (not
# drawn here).
import sys, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
src, out = sys.argv[1], sys.argv[2]
full = cv2.cvtColor(cv2.imread(src), cv2.COLOR_BGR2RGB).astype(np.float32)
X0, Y0, S = 2160, 34, 400
frame = full[Y0:Y0 + S, X0:X0 + S].copy()
CX, CY = 2369.4 - X0, 234.6 - Y0
MAPR = 152.7 * 399.3 / 409.5
yy, xx = np.mgrid[0:S, 0:S] + 0.5
rpx = np.hypot(xx - CX, yy - CY)
btn = np.zeros((S, S), np.float32)
for bx, by, br in ((2263, 124, 24), (2478, 124, 26), (2250, 330, 24), (2368, 52, 26)):
    btn[np.hypot(xx - (bx - X0), yy - (by - Y0)) < br] = 1
btn[(yy > 352)] = 1
btn[(yy < 50) & (np.abs(xx - (2368 - X0)) < 34)] = 1
btn[(xx > 300) & (yy < 150) & (np.hypot(xx - (2490 - X0), yy - (132 - Y0)) < 34)] = 1
vis = 1 - cv2.GaussianBlur(btn, (0, 0), 0.8)
# ground under the glow: a smooth fit to the foggy ground just outside it
# (the clip's ground there is dim and soft in the rain)
RB = MAPR + 82
band = (rpx > MAPR - 0.5) & (rpx < RB)
fitm = (rpx > RB) & (rpx < RB + 60) & (btn < 0.5)
A = np.stack([np.ones_like(xx), xx, yy, xx * yy, xx ** 2, yy ** 2], -1)
plate = frame.copy()
rng = np.random.default_rng(1)
grain = cv2.GaussianBlur(rng.normal(0, 6, (S, S)).astype(np.float32), (0, 0), 1.2)
for c in range(3):
    coef = np.linalg.lstsq(A[fitm], frame[..., c][fitm], rcond=None)[0]
    plate[..., c] = np.where(band & (btn < 0.5), A @ coef + grain, frame[..., c])
plate = np.clip(plate, 0, 255)
MED = R + 'AetherHub/Media/'
def art(n): return np.asarray(Image.open(MED + n + '.tga'))[..., 3].astype(np.float32) / 255
def place(a, span, scale=1.0, rot=0.0):
    size = 2 * span * MAPR * scale; h = a.shape[0]; k = h / size
    c, s_ = math.cos(rot), math.sin(rot); dx, dy = xx - CX, yy - CY
    u = (c * dx - s_ * dy) * k + h / 2; v = (s_ * dx + c * dy) * k + h / 2
    return cv2.remap(a, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
SUN = np.array([1, 0.88, 0.48]); RAIN = np.array([120, 172, 232]) / 255
wm = 0.35 + 0.65 * 0.8                       # a steady rain
COL = SUN * (1 - wm) + RAIN * wm
ring = place(art('mm_ring_light'), 1.2821)
corona = place(art('mm_glow_day'), 2.2) * (0.35 * 0.82 + 0.256 * 0.377)
outm = place(art('mm_ring_outside'), 2.2); raysA = art('mm_rays')
t = 1.3; rays = np.zeros_like(rpx)
for i in range(3):
    u = t / 4 + i / 3; cyc = math.floor(u); p = u - cyc
    sc = 1 + 0.19 * p; a = math.sin(math.pi * p) ** 1.5 * 0.5
    rot = ((cyc * 3 + i) * 2.39996) % (2 * math.pi)
    rays += (place(raysA, 2.2, sc, rot) + place(raysA, 2.2, sc, rot + 0.07)) * 0.5 * a * outm
def comp(k_ring, k_corona, k_rays, col=COL):
    light = ring * 0.7 * k_ring + corona * k_corona + rays * k_rays
    img = plate + 255 * (light * vis)[..., None] * col
    return np.clip(img * (1 - btn[..., None]) + frame * btn[..., None], 0, 255)
OPTS = [
    ('Now', frame),
    ('W1 Overcast (half)', comp(0.5, 0.5, 0.5)),
    ('W2 Sun behind clouds', comp(0.4, 0.3, 0.15)),
    ('W3 No rays in rain', comp(0.45, 0.4, 0.0)),
]
font = ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf', 20)
tiles = []
for name, img in OPTS:
    tl = Image.fromarray(img.astype(np.uint8)).crop((10, 10, 390, 390))
    d = ImageDraw.Draw(tl); d.rectangle((0, 0, 380, 28), fill=(8, 16, 34)); d.text((8, 3), name, font=font, fill=(255, 176, 0))
    tiles.append(tl)
sheet = Image.new('RGB', (380 * 2 + 6, 380 * 2 + 6))
for k, tl in enumerate(tiles): sheet.paste(tl, ((k % 2) * 386, (k // 2) * 386))
sheet.save(out)
