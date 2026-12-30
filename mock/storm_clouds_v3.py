# B2 (user Dec 30 05:29): no round cloud mask. Each cloud is its own sprite
# (storm_sprites.py) that forms, drifts behind the map, and comes apart at its
# own place. Only the map's face and the labels hide a cloud. As the game would
# draw it: shade coat + lit coats per stage, crossfaded by alpha.
# Usage: python3 -I mock/storm_clouds_v3.py clip vol.npz spr.npz out.mp4 sheet.png [still]
import sys, math, subprocess, numpy as np, cv2
clip, vol, spr, OUT, SHEET = sys.argv[1:6]; STILL = len(sys.argv) > 6
src = open('/home/claude/aether-suite/mock/storm_clouds_v2.py').read()
sys.argv = ['x', clip, vol, 'x', 'x', 'x']
_still, _out = STILL, OUT
exec(src.split("Image.fromarray(np.hstack([F[60]")[0]); STILL, OUT = _still, _out
P = np.load(spr); A = [P['a%d' % s] for s in range(3)]; LT = [[P['a%d' % s] * P['l%d_%d' % (s, k)] for k in (1, 2, 3, 4)] for s in range(3)]
SZ = 1.95; CROSS = 80.0; V = 2 / CROSS; N = 9                       # map radii per second; clouds alive at once
def rnd(i, k): s = math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return s - math.floor(s)
LANES = (-.30, .34, -.62, .06, .60, -.12, .46, -.46, .20)
def life(n):
    # cloud number n: when it's born, its lane, where it forms and comes apart
    y = LANES[n % 9] + .10 * (rnd(n, 1) - .5); ch = math.sqrt(1 - y * y)
    size = .95 + .4 * rnd(n, 2)
    x0 = ch - .02 + .16 * rnd(n, 3); x1 = -(ch - .04 + .20 * rnd(n, 4))
    fi, fo = .24 + .16 * rnd(n, 5), .42 + .20 * rnd(n, 6)     # how far it drifts while forming / coming apart
    return y, size, x0, x1, fi, fo, int(rnd(n, 7) * 16)
GAP = 2.25 / V / N
def ss(v): v = min(1, max(0, v)); return v * v * (3 - 2 * v)
def alive(t):
    out = []
    for n in range(int(t / GAP) - N - 3, int(t / GAP) + 1):
        y, size, x0, x1, fi, fo, cell = life(n); x = x0 - V * (t - (n + .5 * rnd(n, 8)) * GAP)
        if x > x0 or x < x1: continue
        p = min(ss((x0 - x) / fi), ss((x - x1) / fo)); grow = 1 + .10 * (1 - ss((x - x1) / fo))
        out.append((x, y - .03 * (1 - ss((x - x1) / fo)), size * grow, p, cell))
    return out
hide = (np.clip((r - 1.0) * R, 0, 1) * (1 - labels) * (1 - np.where(r > 1.036, keep[..., 0], 0))).astype(np.float32)
def cloudlayer(img, t):
    sh, li = (.115, .125, .15), (.60, .63, .675)
    for x, y, size, p, cell in alive(t):
        j, i = divmod(cell, 4); wd = SZ * R * size; hg = wd / 2; x_, y_ = CX + x * R - wd / 2, CY + y * R - hg / 2
        m, n = ((xx - x_) / wd * 256 - .5), ((yy - y_) / hg * 128 - .5)
        def q(T): return cv2.remap(T[j * 128:j * 128 + 128, i * 256:i * 256 + 256], m, n, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) * hide
        # which stage shows: wisps first, then thinning, then whole (and back)
        s = p * 3; ws = (0, 0, s) if s < 1 else ((0, s - 1, 2 - s) if s < 2 else (s - 2, 3 - s, 0))
        an = math.atan2(-y, x)                            # the light comes from the map's ring: blend the two nearest sides
        lw = [max(0, 1 - abs((an - k * math.pi / 2 + math.pi) % (2 * math.pi) - math.pi) / (math.pi / 2)) for k in range(4)]
        for st in (2, 1, 0):
            if ws[st] <= .003: continue
            img = over(img, sh, .90 * ws[st] * q(A[st]))
            for k in range(4):
                if lw[k] > .01: img = over(img, li, .95 * ws[st] * lw[k] * q(LT[st][k]))
    return img
def frame2(t, live, tm=None, ma=.13):
    img = over(bg, (.05, .07, .10), shadow * .75); q = (t if tm is None else tm) * .2 + 3
    for span, u, w in ((2, q / 12, .3), (3.5, 2 * q / 12, .1)): img = over(img, (.58, .63, .69), ma * lay(mist, KG, u, w, span, span, True) * glow)
    img = img * (1 - keep) + live * keep; img = cloudlayer(img, t)
    b = np.maximum.reduce([disc(173, 93, 20), disc(365, 93, 20), disc(161, 277, 18.5), pill(368, 96, 393, 116)])[..., None]
    return (img * (1 - b) + live * b).clip(0, 255)
T0 = 400
sheet = Image.new('RGB', (704 * 3 + 12, 640 * 2 + 6))
for i in range(6): sheet.paste(tile(frame2(T0 + i * 8, F[60]), 'B2, %d s' % (i * 8)), ((i % 3) * 710, (i // 3) * 646))
sheet.save(SHEET)
# is there a circle? how strong the clouds are at each distance, over a long run
prof = np.zeros((14,)); base0 = np.zeros((H, W, 3), np.float32)
side = np.abs(py) < .6
for i in range(60):
    c = cloudlayer(base0, T0 + i * 7.3)[..., 1]
    prof += [c[side & (r > 1.0 + b * .05) & (r <= 1.05 + b * .05)].mean() for b in range(14)]
print('clouds by distance (1.00.. R):', (prof / 60).round(1))
# drawing cost: textures shown and area painted (in map radii squared), against the shipped 10 sheets of 3.2 x 3.2
tx, ar = [], []
for i in range(4000):
    n_ = a_ = 0
    for x, y, size, p, cell in alive(T0 + i * .37):
        hw, hh = SZ * size * .36, SZ * size * .13
        if math.hypot(abs(x) + hw, abs(y) + hh) < 1.0: continue          # all behind the map: hidden
        st = 1 if (p >= .999 or p * 3 < 1) else 2; k_ = st * 3; n_ += k_; a_ += k_ * (SZ * size) ** 2 / 2
    tx.append(n_); ar.append(a_)
print('textures: now 10, B2 avg %.1f max %d; area: now %.0f, B2 avg %.0f max %.0f' % (np.mean(tx), max(tx), 10 * 3.2 ** 2, np.mean(ar), max(ar)))
if STILL: sys.exit()
OF, SEC = 25, 36; CW, CH = TW * 2 + 6, TH * 2 + 6
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{CW}x{CH}', '-r', str(OF), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(OF * SEC):
    t = i / OF; live = F[int(t * FPS) % len(F)]; c = Image.new('RGB', (CW, CH)); f2 = frame2(T0 + t, live)
    z = Image.fromarray(f2.astype(np.uint8)).crop((60, 95, 225, 245))
    for k, tl in enumerate((tile(frame(t, OPTS[2][1], live), 'B, last round (the circle shows)'), tile(f2, 'B2  Clouds form and dissolve, real speed'),
                            tile(np.asarray(z), 'B2, left side up close, real speed'), tile(frame2(T0 + 5 * t, live), 'B2, sped up 5x to show whole lives'))):
        c.paste(tl, ((k % 2) * (TW + 6), (k // 2) * (TH + 6)))
    ff.stdin.write(np.asarray(c).tobytes())
ff.stdin.close(); ff.wait()
