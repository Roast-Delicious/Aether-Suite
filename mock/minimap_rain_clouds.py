# Rain clouds, redone (user Dec 20 10:50, clip 10-48-57, Wetlands in rain,
# Skins 1.28.0: "rain clouds dont look good"). In game they read as gray
# blotches all over the face (a dirty lens): the game fades each cloud layer
# on its own and adds them, so they break into many small blobs; they have
# no shape (no lit tops, no shadows) and tint the whole face gray. On the
# R3 base (refs/minimap_rain_src.png), everything else as built (drops,
# beads, drips, mist, sheen):
#   Now  as built (two thresholded layers, dark + lit)
#   C1   Cloud banks: a few big soft banks stretched along the wind, lit
#        tops, their shadows on the map below them, drifting right to left
#        with clear map between them (my pick)
#   C2   Scud: thin streaks of low cloud racing across
#   C3   Haze: no clouds; the map's edge goes gray, the middle stays clear
# Usage: python3 -I minimap_rain_clouds.py out.mp4
import sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
OUT_C = sys.argv[1]
src = open(R + 'mock/minimap_rain_anim.py').read()
C4ARG = len(sys.argv) > 2 and sys.argv[2] in ('c4', 'c5', 'c6', 'c7', 'c7hd')
BEHIND = False
RINGFRONT = False
OVERRING = False
C7ARG = len(sys.argv) > 2 and sys.argv[2] in ('c7', 'c7hd')
HDARG = len(sys.argv) > 2 and sys.argv[2] == 'c7hd'
C6ARG = len(sys.argv) > 2 and sys.argv[2] == 'c6'
C5ARG = len(sys.argv) > 2 and sys.argv[2] == 'c5'
sys.argv = ['x', R + 'refs/minimap_rain_src.png', '/dev/null']
exec(src.split("OPTS = [")[0])
R3 = dict(dark=0.9, mist=0.8, clear=0.32, cloud=0.6, cloud_dark=0.28, wet=0.26, ring=0.10, sheen=0.3,
          drops=make_drops(18, 7, 1.1), beads=make_beads(40, 8, 1.05), rbeads=14, drips=make_drips(26, 21))
# the cloud field: tileable fbm, stretched along the wind
def fbm(seed, w, h, sx, sy, octs=4):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1
    for o in range(octs):
        n = r.normal(0, 1, (h, w)).astype(np.float32)
        n = cv2.GaussianBlur(np.tile(n, (3, 3)), (0, 0), sx / 2 ** o, sigmaY=sy / 2 ** o)[h:2 * h, w:2 * w]
        out += amp * n / (n.std() + 1e-6); amp *= 0.5
    return (out - out.min()) / np.ptp(out)
BANK = fbm(3, 512, 256, 26, 11)
# Dec 20 12:10 (user: "let's make sure the clouds are high def"): twice the resolution, six octaves
# down to fine billows (the fine ones less stretched, so the edges curl), a crisper edge and thin rims
def fbm_hd(seed, w, h):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1
    for o, (sx, sy) in enumerate(((52, 22), (26, 12), (13, 7), (7, 4.5), (3.5, 2.8), (1.8, 1.5))):
        n = r.normal(0, 1, (h, w)).astype(np.float32)
        n = cv2.GaussianBlur(np.tile(n, (3, 3)), (0, 0), sx, sigmaY=sy)[h:2 * h, w:2 * w]
        out += amp * n / (n.std() + 1e-6); amp *= 0.52
    return (out - out.min()) / np.ptp(out)
BANK_HD = fbm_hd(3, 1024, 512)
HD = False
SCUD = fbm(5, 512, 256, 34, 2.5, 3)
def field(F, t, speed, span_x, span_y, v0):
    # the field laid over the map face (2 x MAPR square), scrolled right to left
    fx2 = ((xx - CX) / (2 * MAPR) + 0.5); fy2 = ((yy - CY) / (2 * MAPR) + 0.5)
    mx = ((t * speed + fx2 * span_x) % 1) * F.shape[1]; my = ((v0 + fy2 * span_y) % 1) * F.shape[0]
    return cv2.remap(F, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
def smooth(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
LIT = np.array([0.80, 0.83, 0.88]); BODY = np.array([0.56, 0.60, 0.66]); SHADOW = np.array([0.05, 0.07, 0.10])
def clouds(img, t, mode):
    fm = face * vis * pinv
    if mode == 'c1':
        sp = 1 / 14
        c = smooth(field(BANK, t, sp, 0.9, 0.9, 0.3), 0.55, 0.78)
        # the shadow on the map, offset down-right (light from the upper left)
        sh = smooth(field(BANK, t - 0.25 / (sp * 0.9 * 2 * MAPR) * 6 * 14, sp, 0.9, 0.9, 0.3 - 7 / (2 * MAPR) / 0.9), 0.55, 0.8)
        img = img * (1 - (sh * 0.30 * fm)[..., None]) + SHADOW * 255 * (sh * 0.30 * fm)[..., None]
        top = np.clip(c - smooth(field(BANK, t + 0.4, sp, 0.9, 0.9, 0.3 + 4 / (2 * MAPR) / 0.9), 0.55, 0.78), 0, 1)
        img = img * (1 - (c * 0.62 * fm)[..., None]) + BODY * 255 * (c * 0.62 * fm)[..., None]
        img = img + 255 * (top * 0.35 * fm)[..., None] * LIT
    elif mode == 'c4':
        # Dec 20 10:51 (user sent three photos of the moon behind clouds,
        # refs/rain_clouds_inspiration_1-3.png): dark blue-gray bodies, the edges
        # facing the light lit silver, passing in front of the ring and its glow;
        # over the map they're thinner so it stays readable
        sp = 1 / 16
        FD2 = 2 * 1.6 * MAPR
        gx = ((xx - CX) / FD2 + 0.5); gy = ((yy - CY) / FD2 + 0.5)
        FLD = BANK_HD if HD else BANK
        lo, hi = (0.50, 0.66) if HD else (0.50, 0.72)
        def fld(dx=0.0, dy=0.0):
            mx = ((t * sp + (gx + dx) * 1.1) % 1) * FLD.shape[1]; my = ((0.3 + (gy + dy) * 1.1) % 1) * FLD.shape[0]
            return cv2.remap(FLD, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)
        f0 = fld()
        c = smooth(f0, lo, hi)
        # rim light: the side facing the ring's light (toward the ring line) and close to it
        ux, uy = -(xx - CX) / np.maximum(rpx, 1), -(yy - CY) / np.maximum(rpx, 1)
        toward = np.sign(rpx - RC)                           # outside: light is inward; inside: outward
        d = (1.6 if HD else 3.0) / FD2
        fl = fld(ux * d * toward, uy * d * toward)
        rim = np.clip(smooth(f0, lo, hi) - smooth(fl, lo, hi), 0, 1)
        near = np.exp(-np.abs(rpx - RC) / 34)
        if OVERRING:
            # Dec 20 12:08 (user: "I meant the other way: clouds pass behind the minimap, but not
            # its outer ring"): C7 = the clouds hide behind the map's face but drift in front of the
            # ring (drawn after the ring), covering its line as they pass
            behind = np.clip((rpx - (MAPR - 0.5)) / 1.5, 0, 1) * vis
            body_a = c * 0.88 * behind
        elif RINGFRONT:
            # Dec 20 12:08 (user: "over the map but not the outer ring?"): C6 = C4 with the ring
            # in front: the clouds cross the map (thinner there) and the outside, but slip under
            # the ring as they pass in and out
            ringgap = 1 - np.exp(-((rpx - RC) / 4.0) ** 4)
            body_a = c * np.where(rpx < MAPR - 1, 0.42 * fm, 0.88 * vis) * ringgap
            behind = np.where(rpx < MAPR - 1, 0.6 * fm, vis) * ringgap
        elif BEHIND:
            # Dec 20 12:05 (user: "let the clouds hide behind the minimap as they pass through"):
            # C5 = C4 with the map and its ring in front: nothing over the map, the clouds start
            # just outside the ring's outer edge
            behind = np.clip((rpx - (RC + 4.5)) / 2.5, 0, 1) * vis
            body_a = c * 0.88 * behind
        else:
            body_a = c * np.where(rpx < MAPR - 1, 0.42 * fm, 0.88 * vis)
        if HD:
            # volume: thicker toward the middle, and billows facing the light lighter (gray-blue),
            # the far sides dark (self-shadow, from the field offset toward the light)
            fl6 = fld(ux * 6.0 / FD2 * toward, uy * 6.0 / FD2 * toward)
            Lf = np.clip(0.5 + (fl6 - f0) * -5.0, 0, 1)[..., None]
            col = np.array([0.06, 0.08, 0.15]) * (1 - Lf) + np.array([0.34, 0.39, 0.50]) * Lf
            body_a = body_a * (0.75 + 0.25 * smooth(f0, hi, hi + 0.15))
            img = img * (1 - body_a[..., None]) + col * 255 * body_a[..., None]
        else:
            img = img * (1 - body_a[..., None]) + np.array([0.09, 0.12, 0.20]) * 255 * body_a[..., None]
        edge = np.clip(c * (1 - c) * 4, 0, 1)
        lit = np.clip(rim * 2.2 + edge * 0.35, 0, 1) * (0.35 + 0.65 * near) * (behind if (BEHIND or RINGFRONT or OVERRING) else np.where(rpx < MAPR - 1, 0.6 * fm, vis))
        img = img + 255 * lit[..., None] * np.array([0.78, 0.84, 0.95]) * 0.9
    elif mode == 'c2':
        c = smooth(field(SCUD, t, 1 / 6, 0.8, 1.2, 0.6), 0.55, 0.85)
        c2 = smooth(field(SCUD, t, 1 / 4, 1.3, 1.8, 0.1), 0.6, 0.9) * 0.6
        a = np.clip(c + c2, 0, 1) * 0.42 * fm
        img = img * (1 - a[..., None]) + LIT * 255 * a[..., None]
    elif mode == 'c3':
        edge = smooth(rpx / MAPR, 0.55, 1.0) * 0.45 * fm
        img = img * (1 - edge[..., None]) + np.array([0.40, 0.44, 0.50]) * 255 * edge[..., None]
    return img
def rain_c(t, o, mode):
    if mode == 'now': return rain(t, o)
    img = plate.copy()
    h = np.clip(halo * 2 * o['dark'], 0, 1) * vis * outside
    img = img * (1 - h[..., None]) + SLATE * 255 * h[..., None]
    n1 = scroll(NOISE_SOFT, 2, t / SECS, 0.3); n2 = scroll(NOISE_SOFT, 3.5, 2 * t / SECS, 0.1)
    mist = np.clip((0.6 * n1 + 0.4 * n2 - 0.3) * 1.9, 0, 1) * wide * o['mist'] * vis * outside
    img = img * (1 - mist[..., None]) + MIST * 255 * mist[..., None]
    if not OVERRING: img = clouds(img, t, mode)
    wetf = o['wet'] * 0.6 * face * vis * pinv
    img = img * (1 - wetf[..., None]) + (img * np.array([0.78, 0.86, 1.0])) * wetf[..., None]
    sh_ = np.clip(np.cos(angc - math.radians(125 + 6 * math.sin(t * 2 * math.pi / 6))), 0, 1) ** 3
    img = img + 255 * (ring * (o['ring'] + o['sheen'] * sh_ * (0.85 + 0.15 * math.sin(t * 2 * math.pi / 3))) * vis)[..., None] * STEEL
    if OVERRING: img = clouds(img, t, mode)
    water(img, t, o['drops'], o['beads'])
    ring_beads(img, t, o['rbeads'], 11)
    if o.get('drips'): drips(img, t, o['drips'])
    return np.clip(img * (1 - btn[..., None]) + frame * btn[..., None], 0, 255)
OPTS_C = [('Now (as built)', 'now'), ('C1 Cloud banks (my pick)', 'c1'), ('C2 Scud', 'c2'), ('C3 Haze, no clouds', 'c3')]
C4V = C4ARG
if C4V: OPTS_C = [('Now (as built)', 'now'), ('C1 Cloud banks', 'c1'), ('C4 Moonlit clouds (your photos)', 'c4'), ('C4, 2x', 'c4z')]
if HDARG: OPTS_C = [('C7', 'c7'), ('C7, high def', 'c7hd'), ('C7, 2x', 'c7z'), ('C7 high def, 2x', 'c7zhd')]
elif C7ARG: OPTS_C = [('C5 Behind the minimap', 'c5'), ('C7 Behind the map, over the ring', 'c7'), ('C5, 2x', 'c5z'), ('C7, 2x', 'c7z')]
elif C6ARG: OPTS_C = [('C5 Behind the minimap', 'c5'), ('C6 Over the map, under the ring', 'c6'), ('C5, 2x', 'c5z'), ('C6, 2x', 'c6z')]
elif C5ARG: OPTS_C = [('C4 (over the map)', 'c4'), ('C5 Behind the minimap', 'c5'), ('C4, 2x', 'c4z'), ('C5, 2x', 'c5z')]
font = ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf', 19)
def label(tile, name):
    d = ImageDraw.Draw(tile); d.rectangle((0, 0, 380, 28), fill=(8, 16, 34)); d.text((8, 3), name, font=font, fill=(255, 176, 0))
W, H = 380 * 2 + 6, 380 * 2 + 6
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                       '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', OUT_C], stdin=subprocess.PIPE)
for i in range(FPS * SECS):
    t = i / FPS
    canvas = Image.new('RGB', (W, H))
    for k, (name, mode) in enumerate(OPTS_C):
        HD = mode.endswith('hd'); mode = mode.replace('hd', '')
        BEHIND = mode in ('c5', 'c5z'); RINGFRONT = mode in ('c6', 'c6z'); OVERRING = mode in ('c7', 'c7z')
        if mode in ('c5', 'c5z', 'c6', 'c6z', 'c7', 'c7z'): mode = {'c5': 'c4', 'c5z': 'c4z', 'c6': 'c4', 'c6z': 'c4z', 'c7': 'c4', 'c7z': 'c4z'}[mode]
        if mode == 'c4z':
            tl = Image.fromarray(rain_c(t, R3, 'c4').astype(np.uint8)).crop((0, 150, 190, 340)).resize((380, 380), Image.BICUBIC); label(tl, name)
        else:
            tl = Image.fromarray(rain_c(t, R3, mode).astype(np.uint8)).crop((10, 10, 390, 390)); label(tl, name)
        canvas.paste(tl, ((k % 2) * 386, (k // 2) * 386))
    ff.stdin.write(np.asarray(canvas).tobytes())
    if i == FPS * 4: canvas.save(OUT_C.rsplit('.', 1)[0] + '.png')
ff.stdin.close(); ff.wait()
