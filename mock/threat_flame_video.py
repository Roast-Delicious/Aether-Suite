"""Flames from the user's reference ring (Dec 21 15:00), actual size on the
14:56 clip, beside the shipped flames and the picked water (A, 15:01).
Flames animate by a periodic noise warp that carries them outward over a
slow churn (seamless loop). Band 0.80R..R is opaque (dark ember bed + the
fire screened on); the 'spill' options let the flame tips run past the rim
as light added over the background."""
import numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/aether-suite/mock')
import threat_water4 as W4
import threat_water_video as WV
CLIP = WV.CLIP; OUT = '/home/claude/wv/flame_actual.mp4'
K, RIN, NF = 3, 0.80, 32
FL = np.array(Image.open('/mnt/user-data/uploads/faf5a484-image.png').convert('RGB')).astype(np.float32) / 255
FCX, FCY, F_IN, F_OUT = 522.0, 532.5, 225.0, 385.0
SHIP = np.array(Image.open('/home/claude/aether-suite/AetherHub/Media/thr_fire.tga').convert('RGBA')).astype(np.float32) / 255

def pnoise(h, w, cu, cv, seed):
    r = np.random.default_rng(seed); n = r.standard_normal((h, w))
    f = np.sqrt((np.fft.fftfreq(w)[None, :] * w / cu)**2 + (np.fft.fftfreq(h)[:, None] * h / cv)**2)
    o = np.real(np.fft.ifft2(np.fft.fft2(n) * np.exp(-f**2)))
    return (o - o.mean()) / o.std()

NOISE_T = pnoise(256, 512, 9, 6, 5)       # (radial-period, angle-period)
NOISE_A = pnoise(256, 512, 9, 6, 6)

def sample_noise(n, th, rho):
    h, w = n.shape
    u = (th / (2*np.pi) % 1) * w; v = (rho % 1) * h
    u0 = u.astype(int) % w; v0 = v.astype(int) % h; fu = u - np.floor(u); fv = v - np.floor(v)
    u1 = (u0 + 1) % w; v1 = (v0 + 1) % h
    return (n[v0, u0]*(1-fu) + n[v0, u1]*fu)*(1-fv) + (n[v1, u0]*(1-fu) + n[v1, u1]*fu)*fv

def fire_rgb(RR, TH, i, outer, red=False, amp=1.0):
    span = (F_OUT if outer <= 1.0 else 440.0)
    """the reference fire, warped outward over time; RR in crest radii"""
    ph = i / NF
    t = (RR - RIN) / (outer - RIN)                              # 0 at inner, 1 at the flame tips
    rho = t * 0.5 - ph                                          # noise scrolls outward
    wt = sample_noise(NOISE_T, TH * 1.0, rho) * 0.16 * amp
    wa = sample_noise(NOISE_A, TH * 1.0, rho * 0.7 + 0.3) * 0.05 * amp
    ts = np.clip(t - wt * (0.4 + 0.6 * np.clip(t, 0, 1)), -0.2, 2.0)
    sr = F_IN + (span - F_IN) * ts
    a = TH + wa
    c = W4.bilinear(FL, FCX + sr*np.cos(a), FCY + sr*np.sin(a))
    if red:
        lum = c.max(-1, keepdims=True)
        c = np.concatenate([lum*1.05, c[..., 1:2]*0.55, c[..., 2:3]*0.35], -1)
    return c

def patches(cx, cy, R, kind):
    spill = {'in': 1.0, 'spill': 1.22, 'spillred': 1.22, 'big': 1.40}.get(kind, 1.0)
    s = int(np.ceil(R * spill)) + 3
    x0, y0 = int(cx) - s, int(cy) - s; n = 2*s
    yy, xx = np.mgrid[0:n*K, 0:n*K].astype(np.float32)
    dx = (xx + .5)/K + x0 - cx; dy = (yy + .5)/K + y0 - cy
    RR = np.hypot(dx, dy)/R; TH = np.arctan2(dy, dx)
    aa = 1/(R*K)
    band = np.clip((RR - RIN)/aa + .5, 0, 1) * np.clip((1 - RR)/aa + .5, 0, 1)
    g = np.clip(1 - np.abs(RR - RIN)/0.022, 0, 1)**0.7
    gold = np.array([1.0, 0.70, 0.08])
    bed = np.array([0.10, 0.02, 0.01])
    out = []
    for i in range(NF):
        if kind == 'ship':                                   # shipped flipbook, 2 frames cross-faded
            f = (i / NF) * 16; a_, b_ = int(f) % 16, (int(f) + 1) % 16; w = f - int(f)
            def cell(k):
                cxp = (k % 4) * 128 + 64; cyp = (k // 4) * 128 + 64
                # shipped art spans 0.85..1 of the cell radius: stretch to 0.80..1
                tt = np.clip((RR - RIN)/(1 - RIN), 0, 1); sr = (0.85 + 0.15*tt) * 64
                return W4.bilinear(SHIP, cxp + sr*np.cos(TH), cyp + sr*np.sin(TH))
            c = cell(a_)*(1 - w) + cell(b_)*w
            rgb = c[..., :3]; al = c[..., 3:]
            col = bed*(1 - al) + rgb*al                        # over the ember bed
            add = np.zeros(col.shape[:2] + (4,), np.float32)
        else:
            fire = fire_rgb(RR, TH, i, spill, red=(kind == 'spillred'))
            col = 1 - (1 - bed)*(1 - fire)                    # fire screened on the bed
            if spill > 1:      # tips past the rim: drawn as flame (alpha from brightness), not as added light
                outside = np.clip((RR - 1)/aa + .5, 0, 1)
                fa = np.clip(fire.max(-1)*1.6 - 0.15, 0, 1) * outside
                add = np.concatenate([fire*fa[..., None], fa[..., None]], -1)
            else:
                add = np.zeros(fire.shape[:2] + (4,), np.float32)
        prem = col*band[..., None]; al = band
        prem = prem*(1 - g[..., None]) + gold*g[..., None]; al = al*(1 - g) + g
        add = add * (1 - band)[..., None]
        rgba = np.concatenate([prem, al[..., None], add], -1).reshape(n, K, n, K, 8).mean((1, 3))
        out.append(rgba)
    return (x0, y0, n), out

if __name__ == '__main__':
    OPTS = [('Shipped flames (stretched to 9.4 px)', 'ship'), ('A  yours, inside the ring', 'in'),
            ('B  yours, tips spill past the rim', 'spill'), ('C  yours, big billow', 'big'),
            ('D  yours, deep aggro red, spill', 'spillred'), ('Water A (picked)', 'waterA')]
    pre = {}
    for lab, k in OPTS:
        if k == 'waterA':
            pre[k] = []
            for cx, cy, R, _ in WV.CRESTS:
                (x0, y0, n), ps = WV.ring_patches(cx, cy, R, lambda i: W4.opt('A', i))
                pre[k].append(((x0, y0, n), [np.concatenate([p, np.zeros(p.shape[:2] + (4,), np.float32)], -1) for p in ps]))
        else:
            pre[k] = [patches(cx, cy, R, k) for cx, cy, R, _ in WV.CRESTS]
    bx0, by0, bx1, by1 = WV.BOX; bw, bh = bx1 - bx0, by1 - by0
    keep = WV.disc_mask((bh, bw), bx0, by0, [d for c in WV.CRESTS for d in c[3]])[..., None]
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
    GW = 3; TW, TH_ = bw + 6, bh + 26; W, H = GW*TW + 6, 2*TH_ + 6; fps = 30
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', CLIP, '-vf', f'fps={fps},crop={bw}:{bh}:{bx0}:{by0}',
                            '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16',
                            '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
    labels = Image.new('RGB', (W, H), (20, 20, 24)); d = ImageDraw.Draw(labels)
    for j, (lab, k) in enumerate(OPTS):
        d.text((3 + (j % GW)*TW + 4, 3 + (j // GW)*TH_ + 4), lab, fill=(240, 220, 150), font=F)
    labels = np.array(labels); fi = 0
    while True:
        raw = dec.stdout.read(bw*bh*3)
        if len(raw) < bw*bh*3: break
        fr = np.frombuffer(raw, np.uint8).reshape(bh, bw, 3).astype(np.float32)/255
        canvas = labels.copy()
        for j, (lab, k) in enumerate(OPTS):
            img = fr.copy()
            idx = int(fi/fps/0.14) % W4.N if k == 'waterA' else int(fi/fps/0.055) % NF
            for (x0, y0, n), ps in pre[k]:
                p = ps[idx]; sx, sy = x0 - bx0, y0 - by0
                ys0, xs0 = max(0, -sy), max(0, -sx)
                sub = img[sy+ys0:sy+n, sx+xs0:sx+n]; pp = p[ys0:ys0+sub.shape[0], xs0:xs0+sub.shape[1]]
                sub[:] = sub*(1 - pp[..., 7:8]) + pp[..., 4:7]     # spilled tips (under the band)
                sub[:] = sub*(1 - pp[..., 3:4]) + pp[..., :3]
            img = img*(1 - keep) + fr*keep
            x = 3 + (j % GW)*TW + 3; y = 3 + (j // GW)*TH_ + 23
            canvas[y:y+bh, x:x+bw] = (np.clip(img, 0, 1)*255).astype(np.uint8)
        enc.stdin.write(canvas.tobytes()); fi += 1
    enc.stdin.close(); enc.wait(); print('frames', fi, W, H)
