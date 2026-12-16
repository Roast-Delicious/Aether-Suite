# Interrupted cast, take 2 (user Dec 15 18:05: "I'm not looking for an
# explosion. more of a flame quickly spreading from the middle towards the
# side then glooming away"). A red flame runs out from the middle both ways in
# ~0.3 s, each front a bright tip, then the fire darkens to embers and smoke
# and fades (~0.8 s). Game-doable: the red flame layer under a symmetric mask
# anchored at a center and widened each frame; two head spots riding the fronts;
# then the color dims toward dark red and the alpha falls.
#   A  spreads from the middle of the strip to its whole length
#   B  spreads from the middle of the burned part, only as far as the cast got
import numpy as np, math, subprocess, os, sys
exec(open('/home/claude/aether-suite/mock/castbar_interrupt.py').read().split("CAP = ImageFont")[0])
from PIL import Image, ImageDraw, ImageFont
CAP = ImageFont.truetype(FD + 'SemiBold.ttf', 22)
TXT = ImageFont.truetype(FD + 'Bold.ttf', int(9.5 * U))
CUT, LOOP, PROG = 1.7, 3.6, 0.55
def red_fire(t, lo, hi, cx, R, glow_k, col, alpha):
    """the red flame between max(lo, cx-R) and min(hi, cx+R), soft fronts, bright tips"""
    img = np.zeros((H, W, 3), np.float32); a = np.zeros((H, W), np.float32)
    span = W0 / 64
    edge = np.clip((R - np.abs(xs - cx)) / 6.0, 0, 1)[None, :] * (xs >= lo)[None, :] * np.clip((hi + 6 - xs) / 12, 0, 1)[None, :]
    body = place(art('cast_flame'), X0, MID - 8, W0, 16, t * 0.9, t * 0.9 + span, True) * edge * TAIL
    fl = place(art('cast_flares'), X0, MID - 16, W0, 32, t * 0.3, t * 0.3 + span, True) * edge * TAIL
    gl = place(art('cast_glow'), X0, MID - 13, W0, 26, 0, span, True) * edge * TAIL
    return body, fl, gl
def billows(t, lo, hi, cx, R):
    """billowy red fire: the smoke puffs' shapes, lit red-orange, swelling and rolling"""
    edge = np.clip((R - np.abs(xs - cx)) / 8.0, 0, 1)[None, :] * (xs >= lo - 4)[None, :] * np.clip((hi + 8 - xs) / 14, 0, 1)[None, :]
    out = []
    for P, sp, ph in ((P1, 0.35, 0.0), (P2, -0.25, 1.7)):
        h = 26 * (1 + 0.15 * math.sin(t * 6 + ph)); bob = 2.0 * math.sin(t * 5 + ph)
        out.append(place(P, X0, MID - h / 2 + bob, W0, h, t * sp, t * sp + W0 / 64, True) * edge * TAIL)
    return out
def strip(kind, t):
    lt = t % LOOP
    if lt < CUT:
        return frame(PROG * lt / CUT, (1, 0.69, 0), t, 'B'), 'Small Silk Pack', (1, 0.84, 0.47), 1.0
    k = lt - CUT
    head = X0 + W0 * PROG
    if kind == 'now':
        if k > 1.2: return BG.copy(), '', None, 0
        kk = k / 1.2
        col = tuple(np.array((1, 0.69, 0)) * max(0, 1 - kk * 6) + np.array(RED) * min(1, kk * 6))
        base = frame(PROG, col, t, 'B'); fade = max(0, 1 - max(0, kk - 0.3) / 0.7)
        return BG * (1 - fade) + base * fade, 'Interrupted', (1, 0.35, 0.3), fade
    lo, hi = (X0, X0 + W0) if kind == 'A' else (X0, head)
    b1 = b2 = None
    cx = (lo + hi) / 2
    SPREAD, GLOOM = 0.3, 0.9
    if k > SPREAD + GLOOM: return BG.copy(), '', None, 0
    # the gold flame and smoke as they were, fading out fast under the red
    base = frame(PROG, (1, 0.69, 0), t, 'B')
    gold = max(0, 1 - k / 0.25)
    img = BG * (1 - gold) + base * gold
    R = (hi - lo) / 2 * min(1, (k / SPREAD) ** 0.7) + 2
    body, fl, gl = red_fire(t, lo, hi, cx, R, 1, RED, 1)
    if kind == 'Bb':
        b1, b2 = billows(t, lo, hi, cx, R)
        fl = np.zeros_like(fl)
    # gloom: the red dims toward dark ember, then fades away into smoke
    g = max(0, (k - SPREAD) / GLOOM)
    col = np.array(RED) * (1 - 0.65 * g) + np.array((0.25, 0.03, 0.02)) * 0.65 * g
    a = 1 - g ** 1.4
    smoke = (place(P1, X0, MID - 17, W0, 34, t * -0.1, t * -0.1 + W0 / 64, True) * TAIL
             * np.clip((R - np.abs(xs - cx)) / 6.0, 0, 1)[None, :] * ((xs >= lo) & (xs <= hi + 20))[None, :])
    sm = min(1, k / 0.2) * (1 - g ** 2)
    img = img * (1 - (smoke * 0.85 * sm)[..., None]) + np.array((0.02, 0.02, 0.03)) * (smoke * 0.85 * sm)[..., None]
    img = img + col * (gl * 0.55 * a)[..., None]
    if b1 is not None:                               # the billows: dark red outside, hot orange inside
        hot = col + (np.array((1.0, 0.55, 0.15)) - col) * (1 - g) * 0.7
        img = img * (1 - (b1 * 0.8 * a)[..., None]) + col * (b1 * 0.8 * a)[..., None]
        img = img * (1 - (b2 * 0.7 * a)[..., None]) + hot * (b2 * 0.7 * a)[..., None]
    img = img * (1 - (body * a)[..., None]) + (col + (1 - col) * 0.3 * (1 - g)) * (body * a)[..., None]
    img = img * (1 - (fl * 0.9 * a)[..., None]) + col * (fl * 0.9 * a)[..., None]
    # bright tips riding the two fronts while it spreads
    if k < SPREAD + 0.1:
        tip = max(0, 1 - max(0, k - SPREAD) / 0.1)
        for x in (max(lo, cx - R), min(hi, cx + R)):
            img = img + np.array((1, 0.5, 0.3)) * (place(art('cast_head'), x - 9, MID - 7, 18, 14) * 1.1 * tip)[..., None]
    return np.clip(img, 0, 1), 'Interrupted', (1, 0.35, 0.3), max(0, 1 - max(0, k - 0.6) / 0.6)
def label(img, s, col, a):
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    if s and a > 0:
        L2 = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L2)
        d.text((CX + (X0 + 4) * U, CY + (CAP_TOP - 4.5 - 13) * U), s, font=TXT, anchor='ls', fill=tuple(int(c * 255) for c in col) + (255,), stroke_width=2, stroke_fill=(0, 0, 0, 255))
        arr = np.array(L2).astype(np.float32); arr[..., 3] *= a
        im = Image.alpha_composite(im.convert('RGBA'), Image.fromarray(arr.astype(np.uint8))).convert('RGB')
    return np.array(im)
ROWS2 = [('now', 'Now'), ('B', 'B as it was'), ('Bb', 'B, billowy')]
def compose(t):
    tiles = []
    for k, title in ROWS2:
        img, s, col, a = strip(k, t)
        im = label(img, s, col, a)[20:166, 120:700]
        im2 = Image.fromarray(im); ImageDraw.Draw(im2).text((8, 4), title, font=CAP, fill=(255, 176, 0), stroke_width=2, stroke_fill=(0, 0, 0))
        tiles.append(np.array(im2))
    return np.vstack(tiles)
if os.environ.get('STILL'):
    Image.fromarray(np.vstack([compose(CUT + d) for d in (0.1, 0.25, 0.6, 0.95)])).save('/home/claude/mk/castbar_interrupt3.png'); sys.exit()
f0 = compose(0)
def render(path, times):
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (f0.shape[1], f0.shape[0]), '-r', '30', '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for tt in times: p.stdin.write(compose(tt).tobytes())
    p.stdin.close(); p.wait()
render('/home/claude/mk/castbar_interrupt3.mp4', [i / 30 for i in range(int(30 * LOOP * 2))])
render('/home/claude/mk/castbar_interrupt3_slow.mp4', [CUT - 0.2 + i / 30 * 0.33 for i in range(30 * 5)])
print('ok')
