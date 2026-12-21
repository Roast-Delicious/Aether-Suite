# The threat ring's art (user Dec 21 13:50-13:55, mock/threat_ring_fx.py, "yes"):
# three seamless looping flipbooks, each 16 frames of 128 px in a 4 x 4 atlas
# (512 px), ring-shaped: opaque from the face's edge (RING_IN of the crest's
# radius) out to the crest's edge, clear elsewhere.
#   thr_water   calm water flowing round the ring, light ripples   (loop 12 s)
#   thr_amber   the same water warmed to amber, glints rising      (loop 12 s)
#   thr_fire    red flames billowing outward                      (loop 1.6 s)
# Every motion is a whole number of noise tiles per loop, so frame 16 runs
# straight back into frame 1. AetherFrames cross-fades frame to frame.
# Run from tools/: python3 -I gen_threat_ring.py
import os, sys, math
import numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gen_skins_art import write_rgba
MEDIA = os.path.join(HERE, '..', 'AetherHub', 'Media')

RING_IN = 0.85          # the face's edge, of the crest's radius (AetherFrames THREAT_RING_IN)
CELL, FR, SS = 128, 16, 4

def tileable(seed, w, h, octs):
    g = np.random.default_rng(seed); out = np.zeros((h, w), np.float32)
    for s, a in octs:
        n = g.normal(0, 1, (h, w)).astype(np.float32)
        n = cv2.GaussianBlur(np.tile(n, (3, 3)), (0, 0), s)[h:2 * h, w:2 * w]
        out += a * n / (n.std() + 1e-6)
    return (out - out.min()) / np.ptp(out)
WN = tileable(3, 512, 128, ((14, 1.0), (6, 0.45)))
FN = tileable(7, 512, 256, ((12, 1.0), (5, 0.55), (2.2, 0.2)))
FN2 = tileable(9, 512, 256, ((6, 1.0), (2.5, 0.4)))

def sample(tex, u, v):
    h, w = tex.shape
    x = (u % 1) * w; y = (v % 1) * h
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); fx = x - x0; fy = y - y0
    x0 %= w; y0 %= h; x1 = (x0 + 1) % w; y1 = (y0 + 1) % h
    return (tex[y0, x0] * (1 - fx) * (1 - fy) + tex[y0, x1] * fx * (1 - fy) +
            tex[y1, x0] * (1 - fx) * fy + tex[y1, x1] * fx * fy)

def ramp(x, stops):
    x = np.clip(x, 0, 1); out = np.zeros(x.shape + (3,), np.float32)
    for (x0, c0), (x1, c1) in zip(stops[:-1], stops[1:]):
        m = (x >= x0) & (x <= x1); k = ((x - x0) / max(1e-6, x1 - x0))[m][:, None]
        out[m] = np.array(c0) * (1 - k) + np.array(c1) * k
    return out

# the ring, supersampled: polar coordinates of every texel in it
N = CELL * SS
yy, xx = np.mgrid[0:N, 0:N] + 0.5
dx, dy = xx - N / 2, yy - N / 2
rr = np.hypot(dx, dy) / (N / 2)                       # 0 centre .. 1 crest edge
inside = (rr >= RING_IN - 0.02) & (rr <= 1.0)
ys, xs = np.nonzero(inside)
theta = ((np.arctan2(dy[ys, xs], dx[ys, xs]) + math.pi) / (2 * math.pi))
rad = np.clip((rr[ys, xs] - RING_IN) / (1 - RING_IN), 0, 1)
# coverage with soft edges (1/SS texel wide), from the supersampled radius
cov = np.clip(np.minimum((rr - (RING_IN - 0.005)) * (N / 2), (1.0 - rr) * (N / 2)) + 0.5, 0, 1)

def water(phase):
    u = theta * 3 + phase                            # one tile round per loop: flows round the ring
    v = rad * 0.2 + 0.05 * np.sin(theta * 2 * math.pi * 4 + phase * 2 * math.pi)
    n = 0.6 * sample(WN, u, v) + 0.4 * sample(WN, theta * 5 - phase + 0.3, v * 1.3 + 0.5)
    caust = (1 - np.abs(2 * sample(WN, theta * 5 + 2 * phase, v * 1.5 + 0.2) - 1)) ** 9
    c = ramp(n, [(0, (10, 55, 115)), (0.5, (25, 115, 185)), (0.8, (70, 175, 230)), (1, (130, 210, 245))])
    c = c + caust[:, None] * np.array([140, 120, 80])
    return c * (0.7 + 0.3 * np.cos((rad - 0.45) * math.pi))[:, None]

def amber(phase):
    c = water(phase)
    g = sample(FN2, theta * 3, rad * 0.18 - 2 * phase)     # glints rising through
    a = np.clip((g - 0.4) * 3.0, 0, 1)
    lum = c.mean(1, keepdims=True) / 95.0
    c = np.clip(lum * np.array([255, 130, 35]), 0, 255)
    return c * (1 - a[:, None]) + np.array([255, 150, 45]) * a[:, None]

def fire(phase):
    u = theta * 3 + 0.01 * np.sin(phase * 2 * math.pi + rad * 5)
    v = rad * 0.2 - phase                            # billowing outward, one tile per loop
    n = 0.65 * sample(FN, u, v) + 0.35 * sample(FN2, theta * 4 + 0.37, rad * 0.26 - 2 * phase)
    tongue = (n * 1.55 - rad * 0.95 + 0.12) * (0.92 + 0.08 * math.sin(phase * 2 * math.pi * 4))
    return ramp(tongue, [(0, (30, 2, 2)), (0.18, (95, 8, 6)), (0.32, (185, 22, 12)), (0.46, (232, 55, 20)),
                         (0.6, (255, 105, 35)), (0.75, (255, 165, 80)), (1, (255, 235, 205))])

def atlas(fn):
    out = np.zeros((CELL * 4, CELL * 4, 4), np.float32)
    for f in range(FR):
        big = np.zeros((N, N, 3), np.float32)
        big[ys, xs] = fn(f / FR)
        rgb = cv2.resize(big * cov[..., None], (CELL, CELL), interpolation=cv2.INTER_AREA)   # premultiplied
        a = cv2.resize(cov.astype(np.float32), (CELL, CELL), interpolation=cv2.INTER_AREA)
        rgb = np.where(a[..., None] > 1e-4, rgb / np.maximum(a[..., None], 1e-4), 0)
        cy, cx = divmod(f, 4)
        out[cy * CELL:(cy + 1) * CELL, cx * CELL:(cx + 1) * CELL] = np.concatenate([np.clip(rgb, 0, 255) / 255, a[..., None]], 2)
    return Image.fromarray((out * 255 + 0.5).astype(np.uint8), 'RGBA')

if __name__ == "__main__":
    for name, fn in (("thr_water", water), ("thr_amber", amber), ("thr_fire", fire)):
        write_rgba(os.path.join(MEDIA, name + '.tga'), atlas(fn))
        print("ok", name)
