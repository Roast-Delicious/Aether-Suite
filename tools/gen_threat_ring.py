# The threat ring's art, from the user's own reference images (Dec 21:
# water "A" picked 15:01, flames "B" picked 15:07, "buuuuuuuuuild!" 15:09).
#   mock/ref/deep_ocean_ring.gif  (top-down water ring, 48 frames)
#   mock/ref/flame_ring.png       (a ring of flames on black)
# Three seamless looping flipbooks, 16 frames of 256 px in a 4 x 4 atlas
# (1024 px). Each cell spans SPILL x the crest's size, so the flame tips can
# run past the crest's edge: the crest's radius is CELL / 2 / SPILL.
#   thr_water  the ocean ring as is, in the band RING_IN..1 of the crest
#   thr_amber  the flames, smaller, dimmer and amber, tips a little past
#   thr_fire   the flames at full strength, tips 10% past the rim (B; were 22%
#              until AetherFrames 1.27.0, user Dec 22 05:56 "a bit narrower")
# The band itself is opaque (an ember bed under the flames); past the rim the
# flames carry their own alpha (from their brightness). Water's frames loop
# by cross-fading its last 10 frames into its first; the flames move by a
# noise warp that is periodic in time. AetherFrames cross-fades frame to frame.
# Mocks: mock/threat_water4.py (A), mock/threat_flame_video.py (B).
# Run from tools/: python3 -I gen_threat_ring.py
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gen_skins_art import write_rgba
MEDIA = os.path.join(HERE, '..', 'AetherHub', 'Media')
REF = os.path.join(HERE, '..', 'mock', 'ref')

RING_IN = 0.80          # the face's edge, of the crest's radius (AetherFrames THR.RING_IN)
SPILL = 1.25            # the art's box, of the crest's size (AetherFrames THR.SPILL)
CELL, FR, SS = 256, 16, 2
RC = CELL * SS / 2 / SPILL          # the crest's radius in supersampled texels

N = CELL * SS
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) + 0.5
DX, DY = xx - N / 2, yy - N / 2
RR = np.hypot(DX, DY) / RC                  # 0 centre .. 1 crest edge .. SPILL box edge
TH = np.arctan2(DY, DX)
AA = 1.0 / RC
BAND = np.clip((RR - RING_IN) / AA + .5, 0, 1) * np.clip((1 - RR) / AA + .5, 0, 1)
OUTSIDE = np.clip((RR - 1) / AA + .5, 0, 1)

def bilinear(img, x, y):
    h, w = img.shape[:2]
    x = np.clip(x, 0, w - 1.001); y = np.clip(y, 0, h - 1.001)
    x0 = x.astype(int); y0 = y.astype(int); fx = (x - x0)[..., None]; fy = (y - y0)[..., None]
    return ((img[y0, x0] * (1 - fx) + img[y0, x0 + 1] * fx) * (1 - fy) +
            (img[y0 + 1, x0] * (1 - fx) + img[y0 + 1, x0 + 1] * fx) * fy)

# ---- water: the ocean ring as is, mapped onto the band --------------------
def gif_frames(p):
    G = Image.open(p); out = []
    for k in range(G.n_frames):
        G.seek(k); out.append(np.array(G.convert('RGB')).astype(np.float32) / 255)
    return out

def seamless(fr, m):
    n = len(fr); L = n - m
    return [fr[i + L] * (1 - i / m) + fr[i] * (i / m) if i < m else fr[i] for i in range(L)]

O_IN, O_OUT = (89.5, 90.5, 28.5, 28.5), (89.5, 90.5, 50.0, 47.0)

def water_frames():
    src = seamless(gif_frames(os.path.join(REF, 'deep_ocean_ring.gif')), 10)
    t = 0.06 + 0.88 * np.clip((RR - RING_IN) / (1 - RING_IN), 0, 1)
    cx = O_IN[0] + (O_OUT[0] - O_IN[0]) * t; cy = O_IN[1] + (O_OUT[1] - O_IN[1]) * t
    rx = O_IN[2] + (O_OUT[2] - O_IN[2]) * t; ry = O_IN[3] + (O_OUT[3] - O_IN[3]) * t
    sx, sy = cx + rx * np.cos(TH), cy + ry * np.sin(TH)
    out = []
    for f in range(FR):
        pos = f / FR * len(src); a = int(pos); w = pos - a
        img = src[a % len(src)] * (1 - w) + src[(a + 1) % len(src)] * w
        out.append((bilinear(img, sx, sy), BAND))
    return out

# ---- flames: the reference ring, warped outward ---------------------------
FL = np.array(Image.open(os.path.join(REF, 'flame_ring.png')).convert('RGB')).astype(np.float32) / 255
FCX, FCY, F_IN, F_TIP = 522.0, 532.5, 225.0, 440.0

def pnoise(h, w, cu, cv, seed):
    r = np.random.default_rng(seed); n = r.standard_normal((h, w))
    f = np.sqrt((np.fft.fftfreq(w)[None, :] * w / cu) ** 2 + (np.fft.fftfreq(h)[:, None] * h / cv) ** 2)
    o = np.real(np.fft.ifft2(np.fft.fft2(n) * np.exp(-f ** 2)))
    return ((o - o.mean()) / o.std()).astype(np.float32)
NT, NA = pnoise(256, 512, 9, 6, 5), pnoise(256, 512, 9, 6, 6)

def wrap_sample(n, u, v):
    h, w = n.shape
    x = (u % 1) * w; y = (v % 1) * h
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); fx = x - x0; fy = y - y0
    x0 %= w; y0 %= h; x1 = (x0 + 1) % w; y1 = (y0 + 1) % h
    return (n[y0, x0] * (1 - fx) + n[y0, x1] * fx) * (1 - fy) + (n[y1, x0] * (1 - fx) + n[y1, x1] * fx) * fy

def flame_frames(tip, gain, tint, bed):
    """tip: how far past the rim the tips reach (of the crest's radius)"""
    out = []
    t = (RR - RING_IN) / (tip - RING_IN)                    # 0 at the face's edge, 1 at the tips
    u = (TH / (2 * np.pi)) % 1
    for f in range(FR):
        ph = f / FR
        rho = t * 0.5 - ph                                  # one noise tile outward per loop
        wt = wrap_sample(NT, u, rho) * 0.16
        wa = wrap_sample(NA, u, rho * 0.7 + 0.3) * 0.05
        ts = np.clip(t - wt * (0.4 + 0.6 * np.clip(t, 0, 1)), -0.2, 2.0)
        sr = F_IN + (F_TIP - F_IN) * ts
        a = TH + wa
        fire = bilinear(FL, FCX + sr * np.cos(a), FCY + sr * np.sin(a)) * gain
        if tint is not None:
            lum = fire.max(-1, keepdims=True)
            fire = np.clip(lum * np.array(tint, np.float32), 0, 1)
        band_rgb = 1 - (1 - np.array(bed, np.float32)) * (1 - np.clip(fire, 0, 1))
        tipA = np.clip(fire.max(-1) * 1.6 - 0.15, 0, 1) * OUTSIDE
        alpha = np.maximum(BAND, tipA * (1 - BAND))
        rgb = np.where(BAND[..., None] > 0.5, band_rgb, np.clip(fire, 0, 1))
        out.append((rgb, alpha))
    return out

def atlas(frames):
    out = np.zeros((CELL * 4, CELL * 4, 4), np.float32)
    for f, (rgb, a) in enumerate(frames):
        prem = (rgb * a[..., None]).reshape(CELL, SS, CELL, SS, 3).mean((1, 3))
        al = a.reshape(CELL, SS, CELL, SS).mean((1, 3))
        rgbd = np.where(al[..., None] > 1e-4, prem / np.maximum(al[..., None], 1e-4), 0)
        cy, cx = divmod(f, 4)
        out[cy * CELL:(cy + 1) * CELL, cx * CELL:(cx + 1) * CELL] = np.concatenate([np.clip(rgbd, 0, 1), al[..., None]], 2)
    return Image.fromarray((out * 255 + 0.5).astype(np.uint8), 'RGBA')

if __name__ == "__main__":
    for name, frames in (
            ("thr_water", water_frames),
            ("thr_amber", lambda: flame_frames(1.10, 0.85, (1.00, 0.62, 0.16), (0.14, 0.06, 0.01))),
            ("thr_fire", lambda: flame_frames(1.10, 1.0, None, (0.10, 0.02, 0.01)))):   # fire tips 1.22 -> 1.10 (user Dec 22 06:08, B of mock/threat_flame_narrow.py)
        write_rgba(os.path.join(MEDIA, name + '.tga'), atlas(frames()))
        print("ok", name)
