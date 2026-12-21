"""Actual-size test (user Dec 21 14:58: "show them at actual size ... game
backgrounds of different brightness and textures. video"). Paints each
water option onto every frame of the user's 14:56 clip, on the player and
pet crests, 1:1 pixels, ring 0.80R..R, badges/medallions kept on top."""
import numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/aether-suite/mock')
import threat_water4 as W4                      # sources and option looks
CLIP = '/mnt/user-data/uploads/World_of_Warcraft_2026-12-21_14-56-42.mp4'
OUT = '/home/claude/wv/water_actual.mp4'
K, RIN = 3, 0.80
CRESTS = [  # cx, cy, R, discs kept on top (x, y, r)
    (845.0, 1083.3, 47.3, [(845.0, 1130.0, 12.8), (892.5, 1083.5, 12.8)]),
    (898.1, 1195.4, 33.8, [(899.5, 1231.0, 9.5), (931.5, 1196.5, 9.5)]),
]
BOX = (760, 1000, 1140, 1250)                   # 380 x 250 crop, 1:1
N = W4.N

def ring_patches(cx, cy, R, opt):
    """N RGBA float patches at 1x around the crest (premultiplied)"""
    s = int(np.ceil(R)) + 3
    x0, y0 = int(cx) - s, int(cy) - s; n = 2 * s
    yy, xx = np.mgrid[0:n*K, 0:n*K].astype(np.float32)
    dx = (xx + .5) / K + x0 - cx; dy = (yy + .5) / K + y0 - cy
    RR = np.hypot(dx, dy) / R; TH = np.arctan2(dy, dx)
    W4.RR, W4.TH, W4.T = RR, TH, np.clip((RR - RIN) / (1 - RIN), 0, 1)
    aa = 1 / (R * K)
    m = np.clip((RR - RIN)/aa + .5, 0, 1) * np.clip((1 - RR)/aa + .5, 0, 1)
    g = np.clip(1 - np.abs(RR - RIN)/0.022, 0, 1)**0.7
    gold = np.array([1.0, 0.70, 0.08])
    out = []
    for i in range(N):
        col = np.clip(opt(i), 0, 1)
        prem = col * m[..., None]; a = m.copy()
        prem = prem * (1 - g[..., None]) + gold * g[..., None]; a = a * (1 - g) + g
        rgba = np.concatenate([prem, a[..., None]], -1)
        rgba = rgba.reshape(n, K, n, K, 4).mean((1, 3))      # box-filter down to 1x
        out.append(rgba)
    return (x0, y0, n), out

def disc_mask(shape, ox, oy, discs):
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32)
    m = np.zeros(shape, np.float32)
    for bx, by, br in discs:
        d = np.hypot(xx + .5 + ox - bx, yy + .5 + oy - by)
        m = np.maximum(m, np.clip(br - d + .5, 0, 1))
    return m

OPTS = [('Now', None), ('A  ocean, as is', 'A'), ('B  ocean, brighter', 'B'),
        ('C  clear, Aether blue', 'C'), ('D  dark glass torus', 'D')]
if __name__ == '__main__':
    pre = {}
    for lab, k in OPTS:
        if k is None: continue
        pre[k] = [ring_patches(cx, cy, R, (lambda kk: (lambda i: W4.opt(kk, i)))(k)) for cx, cy, R, _ in CRESTS]
    bx0, by0, bx1, by1 = BOX; bw, bh = bx1 - bx0, by1 - by0
    keep = disc_mask((bh, bw), bx0, by0, [d for c in CRESTS for d in c[3]])[..., None]
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
    GW, GH = 3, 2; TW, TH_ = bw + 6, bh + 26
    W, H = GW * TW + 6, GH * TH_ + 6
    fps = 30
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', CLIP, '-vf', f'fps={fps},crop={bw}:{bh}:{bx0}:{by0}',
                            '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16',
                            '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
    labels = Image.new('RGB', (W, H), (20, 20, 24)); d = ImageDraw.Draw(labels)
    for j, (lab, k) in enumerate(OPTS):
        x = 3 + (j % GW) * TW; y = 3 + (j // GW) * TH_
        d.text((x + 4, y + 4), lab + ('  (shipped, 7 px)' if k is None else ''), fill=(240, 220, 150), font=F)
    d.text((3 + 2*TW + 8, 3 + TH_ + 30), 'Actual size, 1:1 pixels.\nRing 9.4 px on the options.\nWater loops on its own clock.', fill=(200, 200, 200), font=F)
    labels = np.array(labels)
    fi = 0
    while True:
        raw = dec.stdout.read(bw * bh * 3)
        if len(raw) < bw * bh * 3: break
        fr = np.frombuffer(raw, np.uint8).reshape(bh, bw, 3).astype(np.float32) / 255
        canvas = labels.copy()
        wi = int(fi / fps / 0.14) % N
        for j, (lab, k) in enumerate(OPTS):
            img = fr.copy()
            if k is not None:
                for (x0, y0, n), patches in pre[k]:
                    p = patches[wi]; sx, sy = x0 - bx0, y0 - by0
                    sub = img[sy:sy+n, sx:sx+n]
                    sub[:] = sub * (1 - p[..., 3:]) + p[..., :3]
                img = img * (1 - keep) + fr * keep
            x = 3 + (j % GW) * TW + 3; y = 3 + (j // GW) * TH_ + 23
            canvas[y:y+bh, x:x+bw] = (np.clip(img, 0, 1) * 255).astype(np.uint8)
        enc.stdin.write(canvas.tobytes()); fi += 1
    enc.stdin.close(); enc.wait(); print('frames', fi, W, H)
