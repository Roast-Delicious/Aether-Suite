# Threat ring, B with living fills (user Dec 21 13:50: "can B have animated red
# flames billowing inside the ring for aggro and calm waters for safe :)").
# The outer ring of B (mock/threat_outer_ring.py) filled with:
#   safe     calm water flowing slowly round the ring, soft light ripples
#   close    the water warming: amber glints rising through it
#   pull     flames starting to lick up through the water (fast)
#   aggro    red flames billowing outward
#   lost     the flames die back into water
# Writes /mnt/user-data/outputs/threat_ring_fx.mp4 (zoom + real size).
import sys, math, subprocess, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'threat_outer_ring.py')).read()
src = src[:src.index('def tile(')]
exec(src)                     # im, NOW, CX, CY, RO, U, r, model, top, build()

RW = 6                        # ring width in units (B)
RF = RO - RW * U
base = build(RW, True, (0, 0, 0))
ring = (r >= RF + 0.6 * U) & (r <= RO - 0.35 * U)      # inside the gold line and the outer lip
ys, xs = np.nonzero(ring)
theta = (np.arctan2(ys - CY, xs - CX) + math.pi) / (2 * math.pi)       # 0..1 round the ring
rad = (r[ys, xs] - (RF + 0.6 * U)) / ((RO - 0.35 * U) - (RF + 0.6 * U))  # 0 inner .. 1 outer

def tileable(seed, w, h, octs):
    g = np.random.default_rng(seed); out = np.zeros((h, w), np.float32)
    for s, a in octs:
        n = g.normal(0, 1, (h, w)).astype(np.float32)
        n = cv2.GaussianBlur(np.tile(n, (3, 3)), (0, 0), s)[h:2 * h, w:2 * w]
        out += a * n / (n.std() + 1e-6)
    return (out - out.min()) / np.ptp(out)
WN = tileable(3, 512, 128, ((14, 1.0), (6, 0.45)))       # water: long along the ring
FN = tileable(7, 512, 256, ((12, 1.0), (5, 0.55), (2.2, 0.2)))       # flames: billows
FN2 = tileable(9, 512, 256, ((6, 1.0), (2.5, 0.4)))

def sample(tex, u, v):
    # bilinear, wrapping (numpy: cv2.remap caps maps at 32767 points)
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

def water(t, warm=0.0):
    # smooth streaks flowing round the ring, light glints riding them (caustics)
    u = theta * 2.6 + t * 0.022
    v = rad * 0.2 + 0.05 * np.sin(theta * 2 * math.pi * 4 + t * 0.7)
    n = 0.6 * sample(WN, u, v) + 0.4 * sample(WN, u * 1.9 - t * 0.017 + 0.3, v * 1.3 + 0.5)
    caust = (1 - np.abs(2 * sample(WN, u * 1.6 + t * 0.015, v * 1.5 + 0.2) - 1)) ** 9
    c = ramp(n, [(0, (10, 55, 115)), (0.5, (25, 115, 185)), (0.8, (70, 175, 230)), (1, (130, 210, 245))])
    c = c + caust[:, None] * np.array([140, 120, 80])
    shade = (0.7 + 0.3 * np.cos((rad - 0.45) * math.pi))[:, None]
    c = c * shade
    if warm > 0:                                           # the water warms: amber glints rising through
        g = sample(FN2, theta * 3, rad * 0.18 - t * 0.3)
        a = np.clip((g - 0.4) * 3.0, 0, 1) * warm
        lum = c.mean(1, keepdims=True) / 95.0                 # the same ripples, lit amber
        amber = np.clip(lum * np.array([255, 130, 35]), 0, 255)
        k = min(1.0, 0.95 * warm)                              # blue + orange mixes to gray: replace, don't blend
        c = c * (1 - k) + amber * k
        c = c * (1 - a[:, None]) + np.array([255, 150, 45]) * a[:, None]
    return c

def flames(t, heat=1.0):
    # tongues of flame rising outward from the ring's inner edge, flickering
    u = theta * 2.8 + 0.01 * np.sin(t * 1.7 + rad * 5)
    v = rad * 0.2 - t * 0.6
    n = 0.65 * sample(FN, u, v) + 0.35 * sample(FN2, u * 1.4 + 0.37, v * 1.3 - t * 0.25)
    tongue = (n * 1.55 - rad * 0.95 + 0.12) * heat * (0.92 + 0.08 * math.sin(t * 9))
    c = ramp(tongue, [(0, (30, 2, 2)), (0.18, (95, 8, 6)), (0.32, (185, 22, 12)), (0.46, (232, 55, 20)),
                      (0.6, (255, 105, 35)), (0.75, (255, 165, 80)), (1, (255, 235, 205))])
    return c

def frame(t, state, k=0.0):
    out = base.copy()
    if state == "safe": c = water(t)
    elif state == "close": c = water(t, warm=0.7 + 0.3 * math.sin(t * 2 * math.pi / 1.6))
    elif state == "pull":
        f = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 0.5)
        c = water(t, 0.8) * (1 - f) + flames(t, 0.8) * f
    elif state == "aggro": c = flames(t, 1.0)
    elif state == "lost": c = flames(t, 1 - k) * (1 - k) + water(t) * k
    out[ys, xs] = c
    out[top] = NOW[top]          # the level badge (and the bow medallion) sit over the ring, as in game
    return out

if __name__ == "__main__":
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24)
    LABEL = {"safe": "Safe: calm water", "close": "Getting close: the water warms", "pull": "About to pull: flames lick through",
             "aggro": "Aggro: red flames", "lost": "Lost it: back to water"}
    seq = [("safe", 3.0), ("close", 3.2), ("pull", 2.0), ("aggro", 4.0), ("lost", 1.2), ("safe", 1.5)]
    fps = 24
    tmp = '/tmp/ringfx'; os.makedirs(tmp, exist_ok=True)
    for fn in os.listdir(tmp): os.remove(os.path.join(tmp, fn))
    n = 0; T = 0.0
    for st, dur in seq:
        for i in range(int(dur * fps)):
            a = frame(T, st, i / (dur * fps))
            img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).crop((40, 60, 700, 680))
            big = img.resize((560, 526), Image.LANCZOS)
            real = img.resize((int(img.width / 4.62), int(img.height / 4.62)), Image.LANCZOS)
            fr = Image.new('RGB', (560 + 20 + 150, 580), (16, 20, 32)); d = ImageDraw.Draw(fr)
            fr.paste(big, (0, 50)); fr.paste(real, (580, 50 + 526 - real.height))
            d.text((8, 12), LABEL[st], fill=(255, 176, 0), font=f)
            fr.save(os.path.join(tmp, 'f%04d.jpg' % n), quality=92); n += 1; T += 1 / fps
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-i', os.path.join(tmp, 'f%04d.jpg'),
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                    '/mnt/user-data/outputs/threat_ring_fx.mp4'], check=True)
    print(n, "frames")
