# Cast bar in the unit frames (user Dec 15 14:45: "a glowing yellow strip that
# matches the green and blue bars right above the character name. animated
# mockup"). Drawn on the user's screenshot (player and target frames). The
# strip has the bars' shape: its crest end follows the ring 8 units out,
# sits 3 units above the capsule, 13 units tall, rounded at the far end, and
# fills from the crest outward (the target's mirrored, like its bars).
import numpy as np, cv2, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
SHOT = Image.open('/mnt/user-data/uploads/526336c3-image.png').convert('RGB')
BOX = (860, 1105, 1700, 1275)
K = 2                                   # output px per screen px
U = 53 / 40.0 * K                       # output px per UI unit
BG = np.array(SHOT.crop(BOX).resize(((BOX[2] - BOX[0]) * K, (BOX[3] - BOX[1]) * K), Image.LANCZOS)).astype(np.float32)
H, W = BG.shape[:2]
FD = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-'
FONT = ImageFont.truetype(FD + 'SemiBold.ttf', int(10.5 * U))
FRAMES = {'player': dict(cx=77.7 * K, cy=96.7 * K, d=1), 'target': dict(cx=761.6 * K, cy=96.7 * K, d=-1)}
CAP_TOP, GAP, BH, LIFT, END = -27.5, 43.0, 13.0, 3.0, 212.0
def strip_mask(fr, inner=False):
    SS = 4
    ys, xs = np.mgrid[0:H * SS, 0:W * SS].astype(np.float32) / SS + 0.5 / SS
    ux = (xs - fr['cx']) / U * fr['d']; uy = (ys - fr['cy']) / U
    e = 1.0 if inner else 0.0
    y1, y0 = CAP_TOP - LIFT - e, CAP_TOP - LIFT - BH + e
    r = BH / 2 - e; ecx = END - BH / 2; ecy = (y0 + y1) / 2
    m = (uy >= y0) & (uy <= y1) & (np.hypot(ux, uy) >= GAP + 5 + e) & (ux >= 0) & ((ux <= ecx) | (np.hypot(ux - ecx, uy - ecy) <= r))
    return m.astype(np.float32).reshape(H, SS, W, SS).mean(axis=(1, 3)), ux.reshape(H, SS, W, SS).mean(axis=(1, 3))
M = {k: strip_mask(f) for k, f in FRAMES.items()}
MS = {k: cv2.GaussianBlur(M[k][0], (0, 0), 1.6 * U) for k in FRAMES}
MI = {k: strip_mask(f, True)[0] for k, f in FRAMES.items()}
# the fill's span in units (left edge at the ring gap, along the strip's middle row)
X0 = math.sqrt((GAP + 5) ** 2 - (CAP_TOP - LIFT - BH / 2) ** 2) - 3
def comp(img, alpha, color, a=1.0):
    al = (alpha * a)[..., None]
    return img * (1 - al) + np.array(color, np.float32) * al
def text(img, fr, s, at_end, col=(255, 255, 255), a=1.0):
    if a <= 0: return img
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    cy = fr['cy'] + (CAP_TOP - LIFT - BH / 2) * U
    ux = (END - 9) if at_end else (X0 + 4)
    x = fr['cx'] + ux * U * fr['d']
    anchor = ('r' if at_end else 'l') if fr['d'] > 0 else ('l' if at_end else 'r')
    d.text((x, cy), s, font=FONT, fill=col + (255,), anchor=anchor + 'm', stroke_width=max(1, K), stroke_fill=(0, 0, 0, 255))
    t = np.array(L).astype(np.float32)
    return comp(img, t[..., 3] / 255, (0, 0, 0), 0) * 1 + 0 if False else img * (1 - t[..., 3:4] / 255 * a) + t[..., :3] * (t[..., 3:4] / 255 * a)
# Smoke for the shadow's leading edge (user Dec 15 15:34: "can the black
# background grow slightly ahead of the cast bar, in a shadowy/wispy sort of
# way"): two octaves of soft noise, tiled, drifting outward with the cast.
rng = np.random.default_rng(7)
def octave(n, blur):
    t = rng.random((n, n)).astype(np.float32)
    t = cv2.GaussianBlur(np.tile(t, (3, 3)), (0, 0), blur)[n:2 * n, n:2 * n]
    return (t - t.min()) / (t.max() - t.min())
SMOKE = 0.65 * octave(128, 6) + 0.35 * octave(128, 2.5)
REACH = 36.0                            # units the shadow runs ahead of the head
def shadow(key, ux, head, t):
    fr = FRAMES[key]
    ahead = (ux - head)                 # units past the head
    ys = np.arange(H, dtype=np.float32)[:, None] - fr['cy']
    # smoke coordinates in units, drifting outward (away from the crest) over time
    sx = ((ux - t * 14.0) * 0.9).astype(np.int32) % 128
    sy = ((ys / U + t * 1.5) * 5.0).astype(np.int32) % 128
    n = SMOKE[sy % 128, sx % 128]
    reach = REACH * (0.55 + 0.9 * n)    # wisps of different lengths
    a = np.clip(1 - ahead / reach, 0, 1) ** 1.2
    return np.where(ahead <= 0, 1.0, a).astype(np.float32)
YEL, YEL_HI, RED, GREEN_FLASH = (255, 190, 30), (255, 236, 150), (215, 40, 30), (255, 245, 200)
def bar(img, key, prog, state, a, name, remain, t, school='fire'):
    """prog 0..1; state 'cast' | 'done' | 'interrupted'"""
    if a <= 0: return img
    fr = FRAMES[key]; m, ux = M[key]; mi = MI[key]
    span = END - X0
    head = X0 + span * prog
    fill = np.clip((head - ux) * U, 0, 1) * mi
    col = YEL if state != 'interrupted' else RED
    # track, then the edge (the bars' dark rim), then the fill with a lit top
    sh = shadow(key, ux, head, t)
    ahead = ux > head
    soft = MS[key] * (0.75 + 0.5 * SMOKE[(np.arange(H)[:, None] * 3 + int(t * 20)) % 128, (np.arange(W)[None, :] // 3) % 128])
    body = np.where(ahead, np.clip(soft, 0, 1), m)
    img = comp(img, body * sh, (6, 8, 14), 0.92 * a)
    img = comp(img, (m - mi) * np.clip(sh * 1.4 - 0.4, 0, 1), (60, 52, 20), a)
    if STYLE == 'flame':
        if state == 'interrupted':
            img = flame(img, key, head, a * 0.9, t, dying=0.75, school=school)
            img = comp(img, fill, RED, 0.45 * a)
        else:
            img = flame(img, key, head, a, t, school=school)
            if state == 'done': img = comp(img, mi, SCHOOLS[school][4], 0.45 * a)
        img = text(img, fr, name, False, (255, 255, 255), a)
        if remain:
            ta = float(np.clip((head + REACH - (END - 18)) / 10, 0, 1))
            img = text(img, fr, remain, True, (255, 255, 255), a * ta)
        return img
    ys = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    # glow: the fill, blurred wide, pulsing while casting
    pulse = 0.85 + 0.3 * math.sin(t * 2 * math.pi * 1.6) if state == 'cast' else (0.9 if state == 'done' else 0.6)
    g = cv2.GaussianBlur(fill, (0, 0), 3.0 * U) * 1.6 + cv2.GaussianBlur(fill, (0, 0), 1.0 * U) * 0.5
    img = img + (np.array(col, np.float32) * (np.clip(g, 0, 1.2) * pulse * a)[..., None])
    top = fr['cy'] + (CAP_TOP - LIFT - BH) * U
    shade = np.clip((ys * H - top) / (BH * U), 0, 1)
    c_lo = np.array(col, np.float32) * 0.82; c_hi = np.array(YEL_HI if state != 'interrupted' else (255, 120, 100), np.float32)
    colimg = c_hi * (1 - shade[..., None] ** 0.7) + c_lo * shade[..., None] ** 0.7
    img = img * (1 - (fill * a)[..., None]) + colimg * (fill * a)[..., None]
    if state == 'cast':                 # the spark at the head
        sp = np.exp(-((ux - head) * U / (1.2 * U)) ** 2) * mi
        img = img + np.array((255, 250, 220), np.float32) * (sp * 0.9 * a)[..., None]
    if state == 'done':                 # finish: a bright flash over the strip
        img = comp(img, mi, GREEN_FLASH, 0.5 * a)
    img = np.clip(img, 0, 255)
    img = text(img, fr, name, False, (255, 255, 255), a)
    if remain:
        ta = float(np.clip((head + REACH - (END - 18)) / 10, 0, 1))
        img = text(img, fr, remain, True, (255, 255, 255), a * ta)
    return img
FIRE_N = 0.6 * octave(128, 3.0) + 0.4 * octave(128, 1.4)
# Flame colors by spell school (user 15:38 "colored by type"), dark to bright.
SCHOOLS = {
    'fire':     [(90, 10, 0), (200, 50, 5), (250, 130, 15), (255, 205, 60), (255, 245, 200)],
    'physical': [(80, 50, 5), (190, 120, 10), (255, 176, 0), (255, 215, 90), (255, 245, 210)],
    'arcane':   [(70, 10, 60), (180, 40, 150), (245, 100, 210), (255, 170, 235), (255, 235, 250)],
    'nature':   [(10, 50, 5), (40, 140, 20), (110, 210, 40), (190, 250, 110), (240, 255, 220)],
    'frost':    [(5, 30, 80), (20, 90, 190), (70, 170, 255), (160, 220, 255), (235, 250, 255)],
    'shadow':   [(20, 0, 40), (60, 10, 110), (110, 40, 190), (160, 100, 240), (225, 200, 255)],
    'holy':     [(90, 70, 20), (210, 170, 60), (255, 225, 120), (255, 245, 190), (255, 255, 245)],
}
def ramp(v, school='fire'):
    pts = np.array([0, 0.35, 0.6, 0.85, 1.0], np.float32)
    cols = np.array(SCHOOLS[school], np.float32)
    return np.stack([np.interp(v, pts, cols[:, i]) for i in range(3)], -1)
def flame(img, key, head, a, t, dying=0.0, school='fire'):
    fr = FRAMES[key]; m, ux = M[key]; mi = MI[key]
    ys = np.arange(H, dtype=np.float32)[:, None] - fr['cy']; uy = ys / U
    top = CAP_TOP - LIFT - BH
    # fire texture: rising (y moves up fast), drifting outward
    sx = ((ux - t * 6) * 2.2).astype(np.int32) % 128
    sy = ((uy + t * 22) * 2.6).astype(np.int32) % 128
    n = FIRE_N[sy, sx]
    along = np.clip((ux - X0) / max(1, head - X0), 0, 1)          # 0 at the crest end .. 1 at the head
    heat = np.clip(0.25 + 0.55 * along + 0.55 * (n - 0.5) + 0.15 * (uy - top) / BH, 0, 1) * (1 - dying)
    rag = head + 3.5 * (n - 0.5) * 2 - 1.0                     # a ragged, flickering head
    fill = np.clip((rag - ux) * U / 2, 0, 1) * mi
    # tongues: above the strip, over the last part of the fill, taller near the head
    h_t = 14.0 * np.clip(1 - (head - ux) / 45, 0, 1) ** 1.2 * np.clip(n * 2.2 - 0.3, 0, 1.5)
    tong = ((uy < top + 2) & (uy > top - h_t) & (ux <= rag) & (ux >= X0)).astype(np.float32)
    tong *= np.clip((uy - (top - h_t)) / np.maximum(h_t, 0.01), 0, 1) ** 0.8 * (1 - dying)
    tong = cv2.GaussianBlur(tong, (0, 0), 0.6 * U)
    al = np.clip(fill + tong * (1 - fill), 0, 1) * a
    col = ramp(np.clip(np.maximum(heat, tong * (0.45 + 0.5 * n)), 0, 1), school)
    glow = cv2.GaussianBlur(al, (0, 0), 3.0 * U) * (0.9 + 0.25 * math.sin(t * 13) * math.sin(t * 7.3))
    img = img + np.array(SCHOOLS[school][2], np.float32) * (glow * 0.9)[..., None]
    return np.clip(img * (1 - al[..., None]) + col * al[..., None], 0, 255)
STYLE = os.environ.get('STYLE', 'glow')
FPS, DUR = 30, 7.0
# player: Aimed Shot 0.5-3.5, done flash; target: Frost Bolt 2.0-5.0, interrupted at 4.0
def player(t):
    s, e = 0.5, 3.5
    if t < s - 0.15: return None
    if t < s: return (0, 'cast', (t - s + 0.15) / 0.15, 'Aimed Shot', '3.0')
    if t < e: return ((t - s) / (e - s), 'cast', 1, 'Aimed Shot', '%.1f' % (e - t))
    if t < e + 0.5: return (1, 'done', 1 - max(0, t - e - 0.15) / 0.35, 'Aimed Shot', '')
    return None
def target(t):
    s, e, cut = 2.0, 5.0, 4.0
    if t < s - 0.15: return None
    if t < s: return (0, 'cast', (t - s + 0.15) / 0.15, 'Frostbolt', '3.0')
    if t < cut: return ((t - s) / (e - s), 'cast', 1, 'Frostbolt', '%.1f' % (e - t))
    if t < cut + 1.0: return ((cut - s) / (e - s), 'interrupted', 1 - max(0, t - cut - 0.6) / 0.4, 'Interrupted', '')
    return None
def frame(t):
    img = BG.copy()
    for key, fn in (('player', player), ('target', target)):
        st = fn(t)
        if st: img = bar(img, key, st[0], st[1], st[2], st[3], st[4], t)
    return img.astype(np.uint8)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/mk/castbar_%s.mp4' % ('flame' if STYLE == 'flame' else 'wisp')
    if out.endswith('.png'):
        Image.fromarray(np.vstack([frame(x) for x in (2.6, 4.3)])).save(out); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(int(FPS * DUR)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print(out)
