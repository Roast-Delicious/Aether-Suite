# Art for the cast strip on the unit frames (the flame until Dec 17; the
# interrupt still uses cast_flame, cast_glow, cast_head, cast_billow1/2,
# cast_mask_start, cast_mask_spread; the rest of the flame's art is retired,
# see RETIRED). Originally: art for the flame cast strip (user Dec 15 16:09 "boogie";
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
#
# The smoke cast strip (user Dec 17 11:17-12:15, go 12:15; look: the last
# mock/castbar_smoke_speeds.py): the flame and its smoke are replaced by a
# cloud in the spell's color, blown along the strip, stretching into strands.
#   (Dec 17 13:35: cast_puff and cast_cloud are now the Glow cloud, see the end)
#   cast_rush.tga   512 x 64   smooth streaks that rush in at a cast's start
#   cast_mask_rush(m) 256 x 64 their mask from their front: converging on the puff
#   cast_mask_farfade(m) 256 x 8 the strip, its far end fading (where they come from)
#   cast_mask_leave(m) 128 x 64 a channel's leavings behind its burning edge
#   cast_puff.tga   512 x 512  the opening puff: 12 frames (4 x 4 sheet, last 4
#                              empty), a small dense puff blooming into a soft
#                              torn cloud, growing to the right (after the
#                              user's makeagif 98Y0aS reference)
#   cast_cloud.tga  512 x 512  the cloud: a seamless 16-frame churning loop,
#                              its back dragging out to the left
#   cast_wisps1/2   512 x 64   many fine torn curling strands (just behind the
#                              cloud), wrap left-right, fade to 0 top and bottom
#   cast_few.tga    512 x 64   three soft strands (the rest of the way back)
#   cast_streak.tga 512 x 64   thick streaks (the cloud stretched out behind it)
#   cast_strand.tga 256 x 32   one wavy strand (the end of the trail), wraps
#   cast_mask_funnel(m) 256 x 64 over the whole strip and 24 units above and
#                              below: the trail narrows toward the crest end to
#                              one strand, its top and bottom edges ragged (no
#                              straight edge anywhere), dimmer at the old end
#   cast_mask_funnelt(m) 256 x 64 the same, opening wider (29 units) over 90: the
#                              stretched cloud, which leaves the cloud at its height
#   cast_mask_wisps(m) 128 x 64 laid over the 80 units behind the head: the
#                              many wisps live there, 0 at the head and far end
#   cast_mask_tear(m) 128 x 64 behind the head: the stretched cloud fading off
#   cast_mask_strand(m) 64 x 16 the crest end's 60 units: the single strand
#   cast_zip(m)     512 x 64   the opening's strands (Dec 17 14:51, mock/castbar_
#                              smoke_zipmist.py): four thin wispy strands fanned
#                              out at the far end and meeting at the puff's spot,
#                              laid from 8 units in to 36 past the far end, 30 tall
#   cast_mask_zip(m) 256 x 64  the stretch of them showing, laid from their tip
#                              (left) to their tail: a sharp tip, fading behind,
#                              broken up so they're wispy (moved each frame)
#   cast_mist1/2    512 x 128  the dark mist (Dec 17 14:51, M1 of mock/castbar_
#                              smoke_zipmist.py): soft round billows, wrapping both
#                              ways (256 x 64 units), scrolled out from the middle
#   cast_mask_mistt/b 256 x 64 where the mist lies: the strip plus 6 each end,
#                              36 tall; long soft ends, ragged top and bottom;
#                              t for the billows above the middle, b below, the
#                              two cross-fading over 8 units at the middle
#   cast_mask_band  128 x 64   a soft band with ragged top and bottom edges: the
#                              cloud's middle, which carries on as the head
#   cast_mask_outer 128 x 64   what's outside that band, top side (outerb: the
#                              bottom side): the parts that drift off and fade
#
# 1 texel ~ 0.25 UI units across (the strip is ~185 units long, 13 tall).
import sys, os, struct
import numpy as np

OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/brand/AetherHub/Media'

# Retired Dec 17 with the flame (smoke replaced it; nothing uses them): not written.
RETIRED = {'cast_puffs1', 'cast_puffs2', 'cast_flares', 'cast_trail', 'cast_mask_ramp', 'cast_mask_rampm',
           'cast_mask_fade', 'cast_mask_fadem',
           # Dec 17 ~15:00: the zip-in opening replaced the rush
           'cast_rush', 'cast_mask_rush', 'cast_mask_rushm', 'cast_mask_farfade', 'cast_mask_farfadem',
           # Dec 17 ~16:50: the mist's halves cross-fade; no dense middle line
           'cast_mist_core', 'cast_mask_mist'}
def write(name, alpha):
    if name in RETIRED: return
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


# ==========================================
# THE SMOKE CAST STRIP (Dec 17)
# ==========================================
from PIL import Image, ImageFilter

def blur(a, r):
    return np.array(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255

# the puff and the cloud: 128 x 128 frames (the mock's were 96: same look, the
# noise cutoffs scaled to keep the same size of detail)
N = 128; K = 96 / 128
yy, xx = (np.mgrid[0:N, 0:N] + 0.5) / N
F1 = noise(N, N, 31, 0.08 * K, 0.08 * K); F2 = noise(N, N, 32, 0.18 * K, 0.18 * K); F3 = noise(N, N, 33, 0.35 * K, 0.35 * K)
E1 = noise(N, N, 34, 0.05 * K, 0.05 * K)
def roll(a, dx, dy): return np.roll(np.roll(a, int(round(dy)), 0), int(round(dx)), 1)
def smoke_frame(age, th, opening):
    ox, oy = 8 * math.cos(th), 8 * math.sin(th)
    fb = 0.5 * roll(F1, ox, oy) + 0.3 * roll(F2, -oy * 1.5, ox * 1.5) + 0.2 * roll(F3, ox * 2.5, -oy * 2.5)
    edge = roll(E1, -ox, oy)
    if opening:
        cx = 0.32 + 0.16 * age ** 0.6; R = 0.12 + 0.30 * age ** 0.55
        r = np.hypot((xx - cx) / 1.1, yy - 0.5); soft = 0.06 + 0.16 * age; detail = 0.55 + 0.45 * age
    else:
        cx = 0.55; R = 0.36
        r = np.hypot((xx - cx) / np.where(xx < cx, 1.45, 1.0), yy - 0.5); soft = 0.2; detail = 1.0
    rr = R * (0.8 + 0.45 * (edge - 0.5) * 2 * detail + 0.25 * (fb - 0.5) * detail)
    body = np.clip((rr - r) / soft, 0, 1)
    dens = body * np.clip(0.35 + 0.9 * (fb - 0.25) * (0.5 + 0.5 * detail), 0, 1) ** 0.9
    if opening: dens = dens * (1.0 - 0.15 * age) + np.clip((0.1 - r) / 0.1, 0, 1) * (1 - age) * 0.6
    # a little brighter where it's dense (the game draws it at 1.25x, ^0.75 in the mock)
    dens = np.clip(dens * 1.25, 0, 1) ** 0.75
    edge0 = np.clip(np.minimum.reduce([xx, 1 - xx, yy, 1 - yy]) / 0.04, 0, 1)   # nothing on the frame's border
    return dens * edge0
def sheet(frames):
    out = np.zeros((4 * N, 4 * N))
    for i, fr in enumerate(frames):
        r_, c_ = divmod(i, 4); out[r_ * N:(r_ + 1) * N, c_ * N:(c_ + 1) * N] = fr
    return out
import math
# (Dec 17 13:32: replaced by the Glow cloud below; the lumpy frames are kept as code only)
# write('cast_puff', sheet([smoke_frame(i / 11, i * 0.35, True) for i in range(12)]))
# write('cast_cloud', sheet([smoke_frame(1, i / 16 * 2 * math.pi, False) for i in range(16)]))

# strands (the mock's strands(): soft, thick and thin along their length, torn, blurred)
HS, WS = 64, 512
_X = np.arange(WS)[None, :]; _Y = np.arange(HS)[:, None]
_win = np.sin(np.pi * (np.arange(HS) + 0.5) / HS)[:, None] ** 2        # nothing at the top and bottom rows
def strands(seed, n, thick, curl, tear=None):
    out = np.zeros((HS, WS)); rng = np.random.default_rng(seed)
    warp = noise(HS, WS, seed + 3, 0.05, 0.012) - 0.5
    torn = noise(HS, WS, seed + 4, 0.12, 0.03)
    for i in range(n):
        y0 = rng.uniform(22, 42); ph = rng.uniform(0, 6.3)
        f = 2 * math.pi * rng.integers(1, 3) / WS
        yc = y0 + 5 * curl * np.sin(_X * f + ph) + 14 * curl * warp
        w = thick * (0.4 + 1.6 * noise(1, WS, seed * 10 + i, 1, 0.012)[0][None, :])
        out = np.maximum(out, np.exp(-((_Y - yc) / w) ** 2) * rng.uniform(0.55, 1))
    out = out * np.clip((torn - 0.2) / 0.45, 0, 1)
    haze = noise(HS, WS, seed + 7, 0.07, 0.02) * np.exp(-((_Y - 32) / 11.0) ** 2)
    out = blur(np.clip(out + 0.3 * haze, 0, 1), 1.6) * _win
    if tear is not None:
        out = out * np.clip((noise(HS, WS, tear, 0.2, 0.06) - 0.3) / 0.3, 0, 1)
    return np.clip(out, 0, 1)
write('cast_wisps1', strands(9, 10, 1.3, 1.5, 57) ** 1.6)          # the game shows them squared-ish: the strands more than their haze
write('cast_wisps2', strands(10, 9, 1.1, 1.7, 64) ** 1.6)
write('cast_few', strands(11, 3, 1.2, 1.2) ** 1.4)
write('cast_streak', 0.05 * _win + 0.85 * strands(12, 8, 3.0, 0.5) ** 1.5)     # a faint haze under the streaks
# one wavy strand: y = 1.3 units * sin(0.12 x), one tile = 2 pi / 0.12 = 52.4 units (4.9 texels a unit)
_xs = (np.arange(256) + 0.5)[None, :] / 256 * 2 * math.pi
_ys = (np.arange(32) + 0.5)[:, None]                                # 32 texels = 6.5 units tall
write("cast_strand",
      np.exp(-((_ys - 16 - 6.4 * np.sin(_xs)) / 4.4) ** 2) * np.sin(np.pi * (np.arange(32) + 0.5) / 32)[:, None] ** 0.5)

# masks
EDGE = noise(1, 4096, 77, 1, 0.004)[0]
def edgef(xu, seed):
    return EDGE[((np.asarray(xu) * 9 + seed) % 4096).astype(int)]
def ragged(half, soft, xu, yu, seed):
    top = half * (0.55 + 0.9 * edgef(xu, seed))[None, :]
    bot = half * (0.55 + 0.9 * edgef(xu, seed + 1700))[None, :]
    sb = np.clip((yu[:, None] + 3) / 6, 0, 1); sb = sb * sb * (3 - 2 * sb)
    return np.clip((top * (1 - sb) + bot * sb - np.abs(yu[:, None])) / soft, 0, 1)
# funnel: the strip (184.4 units) and 24 above and below (61 units tall), like cast_mask_start
xu = (np.arange(256) + 0.5) / 256 * SW
yu = ((np.arange(64) + 0.5) / 64 - 0.5) * TALL
tx = np.clip(xu / 60, 0, 1)[None, :]
half = 0.9 + 13 * tx ** 0.7
fun = ragged(half, 1.5 + 5 * tx, xu, yu, 0) * np.clip(xu / 3, 0, 1)[None, :] * np.clip(xu / 25, 0.3, 1)[None, :]
write('cast_mask_funnel', fun)
write('cast_mask_funnelm', fun[:, ::-1])
# the same for the stretched cloud: it leaves the cloud at the cloud's own height, so its
# funnel opens wider (to 29 units) and over 90 units (user Dec 17 12:36: "the transition
# from cloud to strands should be seamless")
tx2 = np.clip(xu / 90, 0, 1)[None, :]
half2 = 1.2 + 28 * tx2 ** 0.7
funt = ragged(half2, 2 + 6 * tx2, xu, yu, 300) * np.clip(xu / 3, 0, 1)[None, :] * np.clip(xu / 25, 0.3, 1)[None, :]
write('cast_mask_funnelt', funt)
write('cast_mask_funneltm', funt[:, ::-1])
# wisps: over the 80 units behind the head (left = 80 back, right = the head)
r = (1 - (np.arange(128) + 0.5) / 128) * 80                       # units behind the head
wis = np.clip((r - 4) / 22, 0, 1) * np.clip(1 - (r - 10) / 70, 0, 1) ** 1.3
write('cast_mask_wisps', np.tile(wis[None, :], (64, 1)))
write('cast_mask_wispsm', np.tile(wis[::-1][None, :], (64, 1)))
# tear: laid behind the cloud, its right end at the cloud's center + 0.1 of its width:
# rising over the first 24 units back (the cloud's back), then falling off with L = 37
# units (the game widens the mask as L grows, 28 -> 46); 209 units at L = 37
d = (1 - (np.arange(128) + 0.5) / 128) * 209                       # units back from its right end
tear = np.clip(d / 24, 0, 1) * np.exp(-np.maximum(0, d - 4) / 37)
write('cast_mask_tear', np.tile(tear[None, :], (64, 1)))
write('cast_mask_tearm', np.tile(tear[::-1][None, :], (64, 1)))
# the single strand at the crest end: over 60 units
x60 = (np.arange(64) + 0.5) / 64 * 60
se = np.clip(x60 / 14, 0, 1) ** 1.5 * np.clip(1 - x60 / 60, 0, 1)
write('cast_mask_strand', np.tile(se[None, :], (16, 1)))
write('cast_mask_strandm', np.tile(se[::-1][None, :], (16, 1)))
# the cloud's band (its middle) and what's outside it (the top half; flipped for the bottom).
# Laid over the cloud's own rectangle; the band's half-height is set by resizing the mask,
# so the art is drawn for a band filling the middle 60% of the mask (the rest soft edge).
bx = (np.arange(128) + 0.5) / 128 * 100; by = ((np.arange(64) + 0.5) / 64 - 0.5) * 50
band = ragged(np.full(1, 15.0), 9.0, bx, by, 600)
write('cast_mask_band', band)
outer = (1 - band) * np.clip((-by[:, None] + 3) / 6, 0, 1)         # the top side (screen up)
write('cast_mask_outer', outer)
write('cast_mask_outerb', outer[::-1])                              # the bottom side

# ==========================================
# THE GLOW CLOUD (Dec 17 13:32: "I think I love it"; mock/castbar_smoke_glow_all.py)
# ==========================================
# An aethereal cloud: a cluster of 11 soft round puffs slowly circling each
# other (no flat sides), padded so its blur never reaches the frame's edge,
# blurred, and a little noise for life. Replaces cast_cloud (16-frame loop)
# and cast_puff (12-frame opening, growing from a small puff).
_rng = np.random.default_rng(7)
PUFFS = []
for _i in range(11):
    _ang, _d = _rng.uniform(0, 2 * np.pi), _rng.uniform(0.05, 0.25)
    _bx = 1.35 if np.cos(_ang) < 0 else 0.95                  # more of it trailing behind (left)
    PUFFS.append((0.52 + _bx * _d * np.cos(_ang), 0.5 + 0.75 * _d * np.sin(_ang), _rng.uniform(0.05, 0.09),
                  _rng.uniform(0, 6.3), _rng.uniform(0.55, 1.0)))
NN = noise(N, N, 91, 0.12 * K, 0.12 * K)
_g = (np.arange(N) + 0.5) / N; GX, GY = np.meshgrid(_g, _g)
def blobs(age, th, opening):
    grow = (0.35 + 0.65 * age ** 0.6) if opening else 1.0
    shift = (-0.08 * (1 - age)) if opening else 0.0
    out = np.zeros((N, N))
    for (px, py, r, ph, wt) in PUFFS:
        cx_ = 0.5 + (px - 0.5) * grow + shift + 0.035 * math.cos(th + ph)
        cy_ = 0.5 + (py - 0.5) * grow + 0.03 * math.sin(th * 1.3 + ph)
        rr = r * grow * (1 + 0.15 * math.sin(th + 2 * ph))
        out = out + wt * np.exp(-((GX - cx_) ** 2 + (GY - cy_) ** 2) / (2 * rr * rr))
    out = out / out.max() * (0.8 + 0.2 * roll(NN, 5 * math.cos(th), 5 * math.sin(th)))
    return np.clip(out * 1.15, 0, 1)
def glow(age, th, opening):
    a = blobs(age, th, opening)
    a = a * np.clip((0.5 - np.hypot((GX - 0.5) / 1.1, GY - 0.5)) / 0.1, 0, 1)
    p = N // 6
    big = blur(np.pad(a, p), 3.5) ** 0.9
    small = np.array(Image.fromarray((np.clip(big, 0, 1) * 255).astype(np.uint8)).resize((N, N), Image.LANCZOS)).astype(np.float32) / 255
    return small
write('cast_puff', sheet([glow(i / 11, i * 0.35, True) for i in range(12)]))
write('cast_cloud', sheet([glow(1, i / 16 * 2 * math.pi, False) for i in range(16)]))
# the strands that rush in at a cast's start: smooth streaks (no grit), wrap left-right
write('cast_rush', strands(13, 7, 1.4, 0.6) ** 1.3)
# their mask, laid from their front (left) 240 units on: narrow at the front, widening
# over the first 50 units (they converge on the puff)
xr = (np.arange(256) + 0.5) / 256 * 240
yr = ((np.arange(64) + 0.5) / 64 - 0.5) * TALL
conv = np.clip(xr / 50, 0, 1)
rush = ragged(0.9 + 12 * conv ** 0.7, 1.5 + 4 * conv, xr, yr, 2200) * np.clip(xr / 3, 0, 1)[None, :]
write('cast_mask_rush', rush)
write('cast_mask_rushm', rush[:, ::-1])
# the strip with its far end fading over the last 30 units (the rush comes in from there)
xe = (np.arange(256) + 0.5) / 256 * SW
fe = np.clip((SW + 10 - xe) / 30, 0, 1)
write('cast_mask_farfade', np.tile(fe[None, :], (8, 1)))
write('cast_mask_farfadem', np.tile(fe[::-1][None, :], (8, 1)))
# a channel's leavings behind its burning edge: 1 at the edge, gone 60 units on (power 1.5)
xl = (np.arange(128) + 0.5) / 128 * 60
def sm(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
lv = np.clip(1 - xl / 60, 0, 1) ** 1.5 * sm(xl / 10)              # from nothing at the edge: no line there
write('cast_mask_leave', np.tile(lv[None, :], (64, 1)))
write('cast_mask_leavem', np.tile(lv[::-1][None, :], (64, 1)))
# ZIP-IN OPENING (Dec 17 14:51): a fan of four strands over the strip, from the
# puff's spot (8 units in) to 36 units past the far end, 30 units tall. Their
# paths are fixed; a moving mask shows the stretch from tip to tail.
ZSPAN, ZTALL = SW - 8 + 36, 30.0
xz = (np.arange(512) + 0.5) / 512 * ZSPAN                     # units from the puff's spot
yz = ((np.arange(64) + 0.5) / 64 - 0.5) * ZTALL                # units from the middle (+ up)
spz = np.clip(xz / (SW * 0.7), 0, 1) ** 0.55
fan = np.zeros((64, 512))
for j, (off, wd) in enumerate([(11, 0.8), (4, 1.0), (-3.5, 0.9), (-10, 0.75)]):
    wv = noise(1, 512, 770 + j, 0.5, 0.02)[0]
    wv = 0.55 + 0.45 * (wv - wv.min()) / (wv.max() - wv.min())
    yc = off * spz + 1.2 * np.sin(xz * 0.11 + j * 2.1) * spz
    th = wd * (0.8 + 0.5 * wv)
    fan = np.maximum(fan, np.exp(-((yz[:, None] - yc[None, :]) / th[None, :]) ** 2) * wv[None, :])
fan = fan[::-1]                                               # row 0 = top
write('cast_zip', fan)
write('cast_zipm', fan[:, ::-1])
xm = (np.arange(256) + 0.5) / 256
zm = np.clip(xm / 0.03, 0, 1) * np.clip(1 - xm, 0, 1) ** 1.6
br = noise(64, 256, 790, 0.05, 0.03); br = 0.35 + 0.65 * br
write('cast_mask_zip', zm[None, :] * br)
write('cast_mask_zipm', (zm[None, :] * br)[:, ::-1])
# THE DARK MIST (M1): billows 256 x 64 units at 2 texels a unit, wrapping
def mist(seed):
    # small round billows with gaps between (Dec 17 16:41: the first, broad
    # ones read as a dark rectangle in game)
    n = 0.7 * noise(128, 512, seed, 0.06, 0.03) + 0.3 * noise(128, 512, seed + 1, 0.12, 0.06)
    n = (n - n.min()) / (n.max() - n.min())
    b = np.clip((n - 0.5) / 0.18, 0, 1); b = b * b * (3 - 2 * b)
    big = np.pad(b, 8, mode='wrap')                           # blurred around the wrap: no seam
    return blur(big, 2.0)[8:-8, 8:-8]
write('cast_mist1', mist(601))
write('cast_mist2', mist(603))
yc_ = ((np.arange(64) + 0.5) / 64 - 0.5) * 36                 # units, + down (row 0 = top)
xmw = (np.arange(256) + 0.5) / 256 * (SW + 12)
ex = np.clip(xmw / 30, 0, 1) ** 1.3 * np.clip((SW + 12 - xmw) / 30, 0, 1) ** 1.3
hn = noise(1, 256, 880, 0.5, 0.03)[0]; hn = (hn - hn.min()) / (hn.max() - hn.min())
half = 6 + 11 * hn
env = ex[None, :] * np.clip(1 - np.abs(yc_)[:, None] / half[None, :], 0, 1) ** 0.6
def sm(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
# the halves cross-fade over 8 units at the middle line: no seam where they meet
write('cast_mask_mistt', env * sm((4 - yc_[:, None]) / 8))
write('cast_mask_mistb', env * sm((yc_[:, None] + 4) / 8))
# SOFT EDGES (Dec 17 16:41: "rectangle and vertical lines" on a channel): the
# masks that used to be solid now fade at their far side. upTo runs from the
# crest to 6 units past the head, the last 10% fading; the sweep's front (and,
# once the bar is full, its far end) fades over its last 15%
xs_ = (np.arange(256) + 0.5) / 256
upto = sm((1 - xs_) / 0.10)
sweep = sm((1 - xs_) / 0.15)
write('cast_mask_upto', np.tile(upto[None, :], (8, 1)))
write('cast_mask_uptom', np.tile(upto[::-1][None, :], (8, 1)))
write('cast_mask_sweep', np.tile(sweep[None, :], (8, 1)))
write('cast_mask_sweepm', np.tile(sweep[::-1][None, :], (8, 1)))
print('smoke art ok')
