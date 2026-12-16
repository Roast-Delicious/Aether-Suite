# Interrupted cast: a red flame bursting out (user Dec 15 18:01: "the interrupt
# should be a red flame exploding from the center of the bar ... mockups are
# welcome"). Shipped art + billowing smoke (castbar_smoke.py B), on the user's
# red-roof scene. Only game-doable pieces: a scaled glow, a starburst texture
# growing and fading, a dozen ember sprites on simple paths, the strip fading.
#   Now  turns red, says Interrupted, fades
#   A    a red flame bursts from the middle of the strip: starburst + glow,
#        embers flying out, the flame torn apart from the middle outward
#   B    the same burst, from the head (where the cast stopped)
import numpy as np, math, subprocess, os, sys
exec(open('/home/claude/aether-suite/mock/castbar_smoke.py').read().split("ROWS = [")[0])
from PIL import Image, ImageDraw, ImageFont, ImageFilter
RED = (0.95, 0.16, 0.08)
# starburst art: flame tongues radiating from the middle, uneven lengths
N = 256
yy, xx = np.mgrid[0:N, 0:N] / (N - 1) * 2 - 1
r = np.hypot(xx, yy); ang = np.arctan2(yy, xx)
rng = np.random.default_rng(3)
L = np.zeros_like(r)
for k in range(14):
    a0 = rng.uniform(-np.pi, np.pi); ln = rng.uniform(0.45, 1.0); wd = rng.uniform(0.10, 0.2)
    d = np.angle(np.exp(1j * (ang - a0)))
    L = np.maximum(L, np.exp(-(d / (wd * (1.05 - r / ln).clip(0.15))) ** 2) * (r < ln) * (1 - r / ln) ** 0.6)
STAR = np.clip(L + np.exp(-(r / 0.25) ** 2), 0, 1)
STAR = np.array(Image.fromarray((STAR * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32) / 255
EMB = [(rng.uniform(-np.pi, np.pi), rng.uniform(25, 55), rng.uniform(0.6, 1.0)) for _ in range(14)]
def burst(img, px, py, k):
    """k: 0..1 through the burst"""
    out = img
    def add(a, col, s=1.0):
        nonlocal out; out = out + np.array(col) * (a * s)[..., None]
    # starburst grows fast, fades
    size = 12 + 80 * (1 - (1 - min(1, k / 0.45)) ** 2)
    a = max(0.0, 1 - k / 0.7)
    st = place(STAR, px - size / 2, py - size / 2, size, size)
    add(st, (1.0, 0.35, 0.12), 1.3 * a)
    add(st ** 2, (1.0, 0.85, 0.6), 0.9 * a)
    # glow
    g = 16 + 50 * min(1, k / 0.3)
    add(place(art('cast_head'), px - g, py - g * 0.6, 2 * g, 1.2 * g), RED, 0.9 * max(0, 1 - k / 0.55))
    # embers
    for (an, sp, life) in EMB:
        if k > life: continue
        kk = k / life
        ex = px + math.cos(an) * sp * kk * 1.4
        ey = py + math.sin(an) * sp * kk * 0.8 + 18 * kk * kk     # drift down a little
        s = 3.2 * (1 - kk) + 0.8
        add(place(art('cast_head'), ex - s, ey - s, 2 * s, 2 * s), (1.0, 0.55, 0.2), 1.4 * (1 - kk))
    return out
CAP = ImageFont.truetype(FD + 'SemiBold.ttf', 22)
TXT = ImageFont.truetype(FD + 'Bold.ttf', int(9.5 * U))
CUT, LOOP, PROG = 1.7, 3.6, 0.62
def strip(kind, t):
    lt = t % LOOP
    if lt < CUT:
        return frame(PROG * lt / CUT, (1, 0.69, 0), t, 'B'), 'Small Silk Pack', (1, 0.84, 0.47), 1.0
    k = (lt - CUT) / 1.2
    if k >= 1: return BG.copy(), '', None, 0
    head = X0 + W0 * PROG
    col = tuple(np.array((1, 0.69, 0)) * max(0, 1 - k * 6) + np.array(RED) * min(1, k * 6))
    if kind == 'now':
        base = frame(PROG, col, t, 'B')
        fade = max(0, 1 - max(0, k - 0.3) / 0.7)
        return BG * (1 - fade) + base * fade, 'Interrupted', (1, 0.35, 0.3), fade
    px = (X0 + head) / 2 if kind == 'A' else head
    base = frame(PROG, col, t, 'B')
    # the flame is torn apart from the burst point outward
    tear = np.clip((np.abs(xs - px) - 70 * k ** 0.8) / 12, 0, 1)[None, :]
    fade = max(0, 1 - max(0, k - 0.25) / 0.6)
    img = BG * (1 - tear[..., None] * fade) + base * (tear[..., None] * fade)
    img = burst(img, px, MID, k)
    return np.clip(img, 0, 1), 'Interrupted', (1, 0.35, 0.3), max(0, 1 - max(0, k - 0.5) / 0.5)
def label(img, s, col, a):
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    if s and a > 0:
        L2 = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L2)
        d.text((CX + (X0 + 4) * U, CY + (CAP_TOP - 4.5 - 13) * U), s, font=TXT, anchor='ls', fill=tuple(int(c * 255) for c in col) + (255,), stroke_width=2, stroke_fill=(0, 0, 0, 255))
        arr = np.array(L2).astype(np.float32); arr[..., 3] *= a
        im = Image.alpha_composite(im.convert('RGBA'), Image.fromarray(arr.astype(np.uint8))).convert('RGB')
    return np.array(im)
ROWS2 = [('now', 'Now'), ('A', 'A: red flame bursts from the middle'), ('B', 'B: bursts from the head')]
def compose(t):
    tiles = []
    for k, title in ROWS2:
        img, s, col, a = strip(k, t)
        im = label(img, s, col, a)[20:166, 120:700]
        im2 = Image.fromarray(im); ImageDraw.Draw(im2).text((8, 4), title, font=CAP, fill=(255, 176, 0), stroke_width=2, stroke_fill=(0, 0, 0))
        tiles.append(np.array(im2))
    return np.vstack(tiles)
if os.environ.get('STILL'):
    Image.fromarray(np.vstack([compose(CUT + d) for d in (0.12, 0.3, 0.55)])).save('/home/claude/mk/castbar_interrupt.png'); sys.exit()
f0 = compose(0)
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (f0.shape[1], f0.shape[0]), '-r', '30', '-i', '-',
                      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '/home/claude/mk/castbar_interrupt.mp4'], stdin=subprocess.PIPE)
for i in range(int(30 * LOOP * 2)): p.stdin.write(compose(i / 30).tobytes())
p.stdin.close(); p.wait()
# a slow-motion pass of the burst itself
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (f0.shape[1], f0.shape[0]), '-r', '30', '-i', '-',
                      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '/home/claude/mk/castbar_interrupt_slow.mp4'], stdin=subprocess.PIPE)
for i in range(30 * 5): p.stdin.write(compose(CUT - 0.3 + i / 30 * 0.3).tobytes())
p.stdin.close(); p.wait(); print('ok')
