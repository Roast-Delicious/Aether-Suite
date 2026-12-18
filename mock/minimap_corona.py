# Minimap corona, night and day (user Dec 18 02:23: "the moon glow is a bit
# too intense. The corona should be a bit wider but more transparent,
# similar to moonlight"; 02:23 "sun corona should be larger, and just
# slightly more transparent on the edges"). Clip 02-23-54 (Stormwind, night).
# The clip's own glow is taken back out of the frame (the game's blend run
# backwards, inpainting where it clipped to white), then each option is
# drawn the way AetherSkins composites it.
import sys, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
FB = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'
src_path = sys.argv[1]; out = sys.argv[2]
full = cv2.cvtColor(cv2.imread(src_path), cv2.COLOR_BGR2RGB).astype(np.float32)
X0, Y0, Wc, Hc = 1784, 20, 520, 330
frame = full[Y0:Y0 + Hc, X0:X0 + Wc]
CX, CY, ROPX = 348.0, 190.5, 140.0
yy, xx = np.mgrid[0:Hc, 0:Wc] + 0.5
rpx = np.hypot(xx - CX, yy - CY)
TPX = 415 / ROPX                       # ring texels per video pixel
PX = 2.68                              # texels per 'width_px' unit (gen_minimap_gold.py)
r = rpx * TPX
up = np.clip((CY - yy) / (0.31 * 1024 / 2 / TPX * 1.75 / 1.2821), -1, 1)

def glow(width, k, top, kg=1.75, tail=1.0):
    o = np.clip((r - 415) / (width * PX), 0, None)
    a = np.where(r >= 413, np.exp(-k * o ** tail), 0.0)
    redge = 512 * kg / 1.2821
    w = np.clip((redge - 30 - r) / 140, 0, 1); a = a * w * w * (3 - 2 * w)
    a *= (1 - top) + top * (0.75 + 0.35 * up) / 1.1
    return a

# buttons, swords and pills sit above the glow: keep them out of it
keep = np.zeros((Hc, Wc), np.float32)
for bx, by, br in ((253, 92, 22), (443, 94, 22), (240, 275, 22)):
    keep[np.hypot(xx - bx, yy - by) < br] = 1
keep[:48, 320:378] = 1; keep[330:, :] = 1
keep = cv2.GaussianBlur(keep, (0, 0), 1.5)
outside = (rpx >= ROPX + 0.5).astype(np.float32) * (1 - keep)

HEATM = 0.377                          # mean of mm_heat
COLD = np.array([0.84, 0.91, 1]); NAVY = np.array([0.012, 0.025, 0.055]) * 255
HEAT = np.array([1, 0.69, 0]); HOT = np.array([1, 0.86, 0.55])
BREATH = 0.86

def night_layers(g, halo):
    add = (COLD * 0.75 * BREATH + 1 * 0.6 * BREATH * 0.3125 + (0.5 + 0.3 * COLD) * HEATM)[None, None] * g[..., None] * 255
    return add, halo
def day_layers(g):
    return (HEAT * 0.82 + (HOT * 0.55 + HEAT * 0.35) * HEATM)[None, None] * g[..., None] * 255

# take the clip's own night glow out
add0, h0 = night_layers(glow(18, 2.0, 0.0), 0.55 * glow(13, 1.0, 0.0))
h0 = h0 * outside; add0 = add0 * outside[..., None]
base = (frame - add0 - NAVY * h0[..., None]) / np.clip(1 - h0[..., None], 0.05, 1)
clipped = ((frame.max(2) > 235) & (outside > 0.5)).astype(np.uint8)
clipped = cv2.dilate(clipped, np.ones((5, 5), np.uint8))
base = np.clip(base, 0, 255).astype(np.uint8)
base = cv2.inpaint(base, clipped, 9, cv2.INPAINT_TELEA).astype(np.float32)
# outside the ring with no glow the wall is dark; keep the ring and map as they were
base = base * outside[..., None] + frame * (1 - outside[..., None])

def comp_night(g, halo):
    add, h = night_layers(g, halo)
    h = h * outside; add = add * outside[..., None]
    img = base * (1 - h[..., None]) + NAVY * h[..., None] + add
    return np.clip(img, 0, 255)

# day: the ring gold (it's the same white art tinted in game)
ringband = (rpx > ROPX - 8) & (rpx < ROPX + 1)
day_base = base.copy()
lum = frame.mean(2) / 255
rb = ringband & (lum > 0.45) & (keep < 0.1)
day_base[rb] = np.clip(np.array([255, 176, 0.])[None] * np.clip(lum[rb] * 1.05, 0, 1)[:, None], 0, 255)
def comp_day(g):
    add = day_layers(g) * outside[..., None]
    return np.clip(day_base + add, 0, 255)

NIGHT = [
    ('Now', comp_night(glow(18, 2.0, 0.0), 0.55 * glow(13, 1.0, 0.0))),
    ('N1 Wider, half', comp_night(0.6 * glow(28, 1.8, 0.0, 2.0), 0.55 * glow(18, 1.0, 0.0, 2.0))),
    ('N2 Moonlight', comp_night(0.35 * glow(10, 2.0, 0.0, 2.2) + 0.36 * glow(46, 1.5, 0.0, 2.2),
                                0.5 * glow(24, 1.0, 0.0, 2.2))),
    ('N3 Faint wide', comp_night(0.48 * glow(50, 1.5, 0.0, 2.3), 0.5 * glow(26, 1.0, 0.0, 2.3))),
]
DAY = [
    ('Now', comp_day(glow(22, 3.2, 1.0))),
    ('D1 Larger', comp_day(0.95 * glow(32, 3.0, 1.0, 2.0, 1.15))),
    ('D2 Larger, soft rim', comp_day(0.9 * glow(42, 2.8, 1.0, 2.2, 1.3))),
    ('D3 Largest', comp_day(0.88 * glow(52, 2.8, 1.0, 2.3, 1.4))),
]

font = ImageFont.truetype(FB, 22)
def sheet(rows, title):
    tiles = []
    for name, img in rows:
        t = Image.fromarray(img.astype(np.uint8)).crop((150, 0, 520, 330))
        d = ImageDraw.Draw(t); d.rectangle((0, 0, 370, 30), fill=(8, 16, 34))
        d.text((8, 3), name, font=font, fill=(255, 176, 0))
        tiles.append(t)
    W = sum(t.width for t in tiles) + 6 * (len(tiles) - 1)
    s = Image.new('RGB', (W, 330), (0, 0, 0)); x = 0
    for t in tiles: s.paste(t, (x, 0)); x += t.width + 6
    return s
a = sheet(NIGHT, 'night'); b = sheet(DAY, 'day')
s = Image.new('RGB', (a.width, a.height + b.height + 6)); s.paste(a, (0, 0)); s.paste(b, (0, a.height + 6))
s.save(out)
# check: our re-drawn "Now" should match the clip
print('night Now vs clip, mean abs diff:', np.abs(NIGHT[0][1] - frame).mean())
