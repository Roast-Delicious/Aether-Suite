# Art for the flame cast strip on the unit frames (user Dec 15 16:09 "boogie";
# look: mock/castbar_wispy.py comet_flare, "B + dark wisps + flares"). All
# white with alpha (tinted in game) unless noted. Tileable ones wrap left-right
# so the game can scroll them with texture coordinates.
#   cast_flame.tga   256 x 64  soft wisps of flame along the middle, flat-topped
#                              profile (no bright center line), wraps
#   cast_smoke.tga   256 x 64  the dark smoky backdrop, torn top and bottom, wraps
#   cast_puffs1.tga  256 x 64  billowing smoke (user Dec 15 17:52, B of
#   cast_puffs2.tga            mock/castbar_smoke.py): round puffs of different
#                              heights, thick and thin spots, never bare; two
#                              tiles, drifted apart and rolled out of step in game
#   cast_lead.tga    128 x 64  the smoke that runs ahead of the head: solid at
#                              the left, wisps fading out to the right
#   cast_flares.tga  256 x 128 licks that leave the middle up and down, wraps
#   cast_head.tga     64 x 64  the bright head: a soft round glow
#   cast_trail.tga   128 x 32  a soft band, alpha 0 at the left to 1 at the right
#   cast_glow.tga    128 x 64  a soft blurred band (the glow around the flame)
#   cast_mask_ramp.tga 64 x 8  mask: ramps up over 3/4, then tapers to 0 at the head (flares)
#   cast_mask_rampm.tga 64 x 8 the same ramp mirrored (the target's strip)
#   cast_mask_start.tga 256 x 64 mask over the whole strip (and 24 units above and
#                              below): the crest end fades in and narrows to a point
#                              over its first 30 units, like a comet's tail (user Dec
#                              15 17:39, B of mock/castbar_origin.py); solid after
#   cast_mask_startm.tga       the same, mirrored (the target's strip)
#   cast_mask_fade.tga 128 x 64 mask laid from the head 34 units forward, on a twin
#                              of each smoke layer: the billowing smoke runs on past the head and
#                              thins out in wisps of different lengths (user Dec 15
#                              17:56: the seam where the smoke stopped and a separate
#                              smaller puff took over)
#   cast_mask_fadem.tga        the same, mirrored
#   cast_mask_solid.tga 8 x 8  mask: solid white
#   cast_billow1/2.tga 64 x 64 a round, lumpy puff (soft all round, nothing at its edges):
#                              the interrupt's red billows, one sprite each
#   cast_mask_spread.tga 128 x 8 mask: solid with soft ends, laid between the two fronts
#                              of an interrupt's red flame as it spreads
# 1 texel ~ 0.25 UI units across (the strip is ~185 units long, 13 tall).
import sys, os, struct
import numpy as np

OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/brand/AetherHub/Media'

def write(name, alpha):
    a = np.clip(np.round(alpha * 255), 0, 255).astype(np.uint8)
    h, w = a.shape
    rgba = np.zeros((h, w, 4), np.uint8); rgba[..., :3] = 255; rgba[..., 3] = a
    bgra = rgba[::-1][..., [2, 1, 0, 3]]
    with open(os.path.join(OUT, name + '.tga'), 'wb') as fh:
        fh.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8)); fh.write(bgra.tobytes())

def noise(h, w, seed, cy, cx):
    """Periodic soft noise (wraps both ways), cutoffs in cycles per texel."""
    rng = np.random.default_rng(seed)
    f = np.fft.fft2(rng.standard_normal((h, w)))
    ky, kx = np.meshgrid(np.fft.fftfreq(h), np.fft.fftfreq(w), indexing='ij')
    f *= np.exp(-((kx / cx) ** 2 + (ky / cy) ** 2) / 2)
    n = np.real(np.fft.ifft2(f)); return (n - n.min()) / (n.max() - n.min())

def rows(h):
    return (np.arange(h) + 0.5)[:, None] / h * 2 - 1          # -1 top .. 1 bottom

# flame: streaks stretched along x, a flat-topped profile with a wavy middle
W, H = 256, 64
n = 0.6 * noise(H, W, 1, 0.05, 0.012) + 0.4 * noise(H, W, 2, 0.09, 0.03)
n2 = noise(H, W, 3, 0.04, 0.02)
x = np.arange(W)[None, :] / W * 2 * np.pi
wav = 0.10 * np.sin(x * 2) + 0.06 * np.sin(x * 5 + 1.3)       # wraps: whole cycles
y = rows(H) - wav
w = 0.62 * (0.6 + 0.8 * n2)
prof = np.exp(-np.abs(y / w) ** 4) * (0.55 + 0.45 * n2)
wisps = prof * np.clip(0.25 + n * 2.0 - 0.5, 0, 1) * 1.2       # broken up into wisps
core = np.exp(-np.abs(rows(H) / 0.5) ** 3) * 0.55                # a soft solid core, so no dark seam or bright stripe runs along the middle
write('cast_flame', np.clip(np.maximum(wisps, core * (0.75 + 0.25 * n2)), 0, 1)
      * np.clip((1 - np.abs(rows(H))) / 0.22, 0, 1))   # nothing at the top or bottom row: no edge   # (user Dec 15 18:08: "the line running through the center")

# smoke backdrop: torn edges
n3 = noise(H, W, 4, 0.06, 0.02); n4 = noise(H, W, 5, 0.03, 0.012)
half = 0.82 * (0.75 + 0.5 * n3)
prof = np.clip((half - np.abs(rows(H))) / 0.28, 0, 1)
# (cast_smoke retired Dec 15: the billowing cast_puffs1/2 replaced it)

# puffs: billowing smoke (two tiles)
def puffs(seed):
    n = 0.65 * noise(64, 256, seed, 0.045, 0.03) + 0.35 * noise(64, 256, seed + 1, 0.1, 0.07)
    edge = noise(64, 256, seed + 2, 0.04, 0.025)
    half = 0.55 + 0.45 * edge
    prof = np.clip((half - np.abs(rows(64))) / 0.35, 0, 1)
    return prof * np.clip(0.35 + (n - 0.3) / 0.35, 0, 1)
write('cast_puffs1', puffs(11))
write('cast_puffs2', puffs(21))

# lead: the smoke, fading out to the right in wisps of different lengths
LW = 128
n5 = noise(H, LW, 6, 0.08, 0.02); n6 = noise(H, LW, 7, 0.05, 0.03)
t = (np.arange(LW)[None, :] + 0.5) / LW
reach = 0.55 + 0.9 * n5
fade = np.clip(1 - t / (reach * 0.75), 0, 1) ** 1.2
half = 0.82 * (0.75 + 0.5 * n6)
prof = np.clip((half - np.abs(rows(H))) / 0.28, 0, 1)
# (cast_lead retired Dec 15: smoke twins under cast_mask_fade replaced it)

# flares: separate narrow licks from the middle, some up, some down, tapering
# to a point (wrapped in x)
FH = 128
rng = np.random.default_rng(8)
xs = np.arange(W)[None, :] + 0.0; yy = rows(FH)
a = np.zeros((FH, W))
for i in range(22):
    x0 = rng.uniform(0, W); hgt = rng.uniform(0.45, 1.0); wid = rng.uniform(7.0, 12.0)
    sgn = -1 if rng.random() < 0.5 else 1
    d = yy * sgn                                                # distance out on this lick's side
    k = np.clip(d / hgt, 0, 1)
    dx = np.minimum(np.abs(xs - x0), W - np.abs(xs - x0))       # wraps
    lean = (xs - x0) * 0 + k * 6 * (rng.random() - 0.5)          # a little lean
    shape = np.exp(-((dx - lean) / (wid * (1 - k) + 0.6)) ** 2) * (d > 0.05) * (1 - k) ** 0.8
    a = np.maximum(a, shape * np.clip((d - 0.05) / 0.12, 0, 1))
write('cast_flares', np.clip(a * 1.7, 0, 1))

# head: soft round glow
g = (np.arange(64) + 0.5) / 64 * 2 - 1
r = np.hypot(g[None, :], g[:, None])
write('cast_head', np.exp(-(r / 0.45) ** 2) * (r < 1))

# trail: soft band, ramping up to the right
t = (np.arange(128) + 0.5)[None, :] / 128
nt = noise(32, 128, 17, 0.12, 0.05)
write('cast_trail', (t ** 1.6) * np.exp(-np.abs(rows(32) / 0.8) ** 4) * (0.45 + 0.35 * nt))   # broad and soft: no bright line down the middle

# glow: blurred band
write('cast_glow', np.exp(-(rows(64) / 0.5) ** 2) * np.ones((1, 128)))

# masks
# rises toward the head, then tapers to nothing in the last quarter, so the
# flares never end in a hard edge at the head (user Dec 15 21:21: "the
# vertical line, clearly visible right behind the fireball")
_rx = (np.arange(64) + 0.5) / 64
_rd = np.clip((1 - _rx) / 0.25, 0, 1)
_ramp = np.minimum(_rx / 0.75, 1) * _rd * _rd * (3 - 2 * _rd)
write('cast_mask_ramp', np.tile(_ramp[None, :], (8, 1)))
write('cast_mask_rampm', np.tile(_ramp[::-1][None, :], (8, 1)))   # mirrored (target)
write('cast_mask_solid', np.ones((8, 8)))
_sx = (np.arange(128) + 0.5) / 128
_se = np.clip(np.minimum(_sx, 1 - _sx) / 0.12, 0, 1)
write('cast_mask_spread', np.tile((_se * _se * (3 - 2 * _se))[None, :], (8, 1)))
n7 = noise(64, 128, 13, 0.06, 0.02)
tt = (np.arange(128) + 0.5)[None, :] / 128
reach = 0.45 + 0.55 * n7                                       # each row's wisp ends at its own length
fade = np.clip(1 - tt / reach, 0, 1) ** 1.3
fade[:, :2] = 1.0                                              # full at the head, where it meets the smoke behind
write('cast_mask_fade', fade)
write('cast_mask_fadem', fade[:, ::-1])
# start mask: the strip is ~184.4 units long (capW 224 - 12 - 27.6), the mask
# 13 + 48 = 61 units tall, centered on the strip
SW, SH, LEN, TALL = 184.4, 61.0, 30.0, 61.0
xu = (np.arange(256) + 0.5) / 256 * SW
yu = ((np.arange(64) + 0.5) / 64 - 0.5) * TALL
t = np.clip(xu / LEN, 0, 1)[None, :]
half = 1.5 + (23 - 1.5) * t ** 0.8          # to 23: room for the billowing smoke
start = (t ** 1.3) * np.clip((half - np.abs(yu)[:, None]) / 2.0, 0, 1)
write('cast_mask_start', start)
write('cast_mask_startm', start[:, ::-1])
print('ok')

# round billows for the interrupt: a few overlapping lumps, torn a little by
# noise, falling to nothing well inside the square so no edge ever shows
def billow(seed):
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:64, 0:64]
    u, v = (xx + 0.5) / 32 - 1, (yy + 0.5) / 32 - 1
    a = np.zeros((64, 64))
    for _ in range(7):
        ang, dist = r.uniform(0, 2 * np.pi), r.uniform(0, 0.38)
        cx, cy, rad = dist * np.cos(ang), dist * np.sin(ang), r.uniform(0.2, 0.32)
        a = np.maximum(a, np.exp(-((u - cx) ** 2 + (v - cy) ** 2) / (2 * rad * rad)))
    a = a * (0.7 + 0.3 * noise(64, 64, seed + 1, 0.12, 0.12))
    fall = np.clip((0.95 - np.hypot(u, v)) / 0.35, 0, 1)
    return np.clip(a * fall * fall * (3 - 2 * fall) * 1.15, 0, 1)
write('cast_billow1', billow(41))
write('cast_billow2', billow(57))
