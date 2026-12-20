# Minimap in rain, animated (user Dec 19 20:10: "go ahead with your
# mockups, animated"; 20:11: "rain, there should be more water, maybe some
# clouds getting blown across the face of the minimap, but the corona is
# too bright"). Base: refs/minimap_rain_src.png, the Dec 18 Redridge rain
# shot as cut for mock/minimap_rain.py (rebuilt from that mock's "Now"
# tile; its top strip is inpainted). The sun's light goes; a dark wet
# shadow and drifting mist take the corona's place (dim), the ring is a
# faint steel line with a wet sheen, gray clouds blow across the map face
# right to left, drops bead, grow and run down the map's face leaving wet
# trails, and beads slide down the ring and drip off the bottom.
# Usage: python3 -I minimap_rain_anim.py refs/minimap_rain_src.png out.mp4
import sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
src, OUT = sys.argv[1], sys.argv[2]
frame = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
S = 400
CX, CY = 209.4, 200.6
MAPR = 152.7 * 399.3 / 409.5                 # the map face's edge
RC = MAPR * 409.5 / 399.3                    # the ring's line
yy, xx = np.mgrid[0:S, 0:S] + 0.5
rpx = np.hypot(xx - CX, yy - CY)
X0, Y0 = 2160, 34
btn = np.zeros((S, S), np.float32)          # the buttons' own discs (tight: no old glow round them)
for bx, by, br in ((103, 91, 20), (314, 92, 21), (333, 108, 13), (90, 296, 20), (208, 18, 16)):
    btn[np.hypot(xx - bx, yy - by) < br] = 1
btn[(yy > 361) & (np.abs(xx - 200) < 56)] = 1
vis = 1 - cv2.GaussianBlur(btn, (0, 0), 0.8)
# icons on the map face (pins, player arrow) stay on top of drops and clouds
pins = np.zeros((S, S), np.float32)
for px, py, pr in ((232, 116, 10), (251, 111, 11), (187, 213, 10), (214, 201, 12), (134, 254, 11),
                   (181, 262, 12), (209, 262, 10), (176, 305, 10), (229, 240, 8)):
    pins[np.hypot(xx - px, yy - py) < pr] = 1
pinv = 1 - cv2.GaussianBlur(pins, (0, 0), 0.8)
# ground under the glow: a smooth fit to the foggy ground just outside it
RB = MAPR + 82
band = (rpx > MAPR - 0.5) & (rpx < RB)
fitm = (rpx > RB) & (rpx < RB + 60) & (btn < 0.5) & (yy > 40) & (xx > 10) & (xx < 390)
A = np.stack([np.ones_like(xx), xx, yy, xx * yy, xx ** 2, yy ** 2], -1)
plate = frame.copy()
rng = np.random.default_rng(1)
grain = cv2.GaussianBlur(rng.normal(0, 6, (S, S)).astype(np.float32), (0, 0), 1.2)
for c in range(3):
    coef = np.linalg.lstsq(A[fitm], frame[..., c][fitm], rcond=None)[0]
    plate[..., c] = np.where(band & (btn < 0.5), A @ coef + grain, frame[..., c])
plate = np.clip(plate, 0, 255)
MED = R + 'AetherHub/Media/'
def art(n): return np.asarray(Image.open(MED + n + '.tga'))[..., 3].astype(np.float32) / 255
def place(a, span):
    size = 2 * span * MAPR; h = a.shape[0]; k = h / size
    u = (xx - CX) * k + h / 2; v = (yy - CY) * k + h / 2
    return cv2.remap(a, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
ring = place(art('mm_ring_light'), 1.2821)
halo = place(art('mm_night_halo'), 2.2)
wide = place(art('mm_glow_night'), 2.2)
heat = art('mm_heat')
def blurwrap(a, s): return cv2.GaussianBlur(np.tile(a, (3, 3)), (0, 0), s)[256:512, 256:512]
NOISE_SOFT, NOISE_CLOUD = blurwrap(heat, 5), blurwrap(heat, 9)
NOISE_SOFT = (NOISE_SOFT - NOISE_SOFT.min()) / np.ptp(NOISE_SOFT)
NOISE_CLOUD = (NOISE_CLOUD - NOISE_CLOUD.min()) / np.ptp(NOISE_CLOUD)
FD = 2 * 2.2 * MAPR
fx = ((xx - CX) / FD + 0.5).astype(np.float32); fy = ((yy - CY) / FD + 0.5).astype(np.float32)
def scroll(n, span, u0, v0):
    # SetTexCoord(u0, u0+span, v0, v0+span) over the glow frame, REPEAT
    mx = ((u0 + fx * span) % 1) * 256; my = ((v0 + fy * span) % 1) * 256
    return cv2.remap(n, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
face = np.clip((MAPR - 1 - rpx) / 6, 0, 1)                 # the map's circle mask, soft edge
outside = (rpx > MAPR - 1).astype(np.float32)
angc = np.arctan2(-(yy - CY), xx - CX)
SLATE = np.array([0.05, 0.07, 0.10]); MIST = np.array([0.58, 0.63, 0.69])
STEEL = np.array([0.62, 0.72, 0.84]); CLOUD = np.array([0.50, 0.55, 0.61]); CLOUD_DK = np.array([0.22, 0.25, 0.30])

FPS, SECS = 24, 12

# ---- water on the map face: drops that bead, grow, then run down
def make_drops(n, seed, big):
    r = np.random.default_rng(seed); out = []
    while len(out) < n:
        a = r.uniform(0, 2 * math.pi); d = MAPR * math.sqrt(r.uniform(0, 0.85))
        x, y = CX + d * math.cos(a), CY - d * math.sin(a)
        if y > CY + MAPR * 0.55: continue
        period = SECS / r.choice([1, 2, 3])
        out.append(dict(x=x, y=y, sz=r.uniform(2.6, 4.2) * big, period=period, ph=r.uniform(0, 1),
                        hold=r.uniform(0.35, 0.6), speed=r.uniform(60, 120), wob=r.uniform(-1, 1)))
    return out
def make_beads(n, seed, big):
    r = np.random.default_rng(seed)
    return [dict(x=CX + d * math.cos(a), y=CY - d * math.sin(a), sz=r.uniform(1.6, 2.8) * big, ph=r.uniform(0, 6.3))
            for a, d in ((r.uniform(0, 2 * math.pi), MAPR * math.sqrt(r.uniform(0, 0.95))) for _ in range(n))]
def stamp(img, x, y, sz, a):
    # a water drop: slightly darker body with a dark rim, a bright glint at
    # the upper left and light gathered at the bottom
    if a <= 0.01: return
    x0, x1 = int(max(0, x - sz * 2 - 2)), int(min(S, x + sz * 2 + 3))
    y0, y1 = int(max(0, y - sz * 2 - 2)), int(min(S, y + sz * 2 + 3))
    if x0 >= x1 or y0 >= y1: return
    gx, gy = xx[y0:y1, x0:x1], yy[y0:y1, x0:x1]
    d = np.hypot((gx - x) / sz, (gy - y) / (sz * 1.12))
    m = (face * vis * pinv)[y0:y1, x0:x1] * a
    body = np.clip(1 - d, 0, 1) ** 0.6 * 0.38 * m
    rim = np.exp(-((d - 0.86) / 0.18) ** 2) * 0.55 * m
    spec = np.exp(-((np.hypot(gx - (x - 0.38 * sz), gy - (y - 0.42 * sz))) / (0.30 * sz + 0.35)) ** 2) * 0.95 * m
    low = np.exp(-((np.hypot(gx - (x + 0.1 * sz), gy - (y + 0.5 * sz))) / (0.38 * sz + 0.3)) ** 2) * 0.45 * m
    p = img[y0:y1, x0:x1]
    p *= (1 - body - rim)[..., None]
    p += 255 * (spec[..., None] * np.array([0.9, 0.95, 1.0]) + low[..., None] * STEEL)
def trail(img, x, ya, yb, w, a):
    if a <= 0.01 or yb <= ya + 1: return
    x0, x1 = int(max(0, x - w - 2)), int(min(S, x + w + 3))
    y0, y1 = int(max(0, ya)), int(min(S, yb))
    if x0 >= x1 or y0 >= y1: return
    gx, gy = xx[y0:y1, x0:x1], yy[y0:y1, x0:x1]
    age = np.clip((yb - gy) / max(1, yb - ya), 0, 1)              # older higher up
    core = np.exp(-((gx - x) / (w * 0.5)) ** 2) * (1 - 0.7 * age) * a * (face * vis * pinv)[y0:y1, x0:x1]
    edge = np.exp(-((gx - x - w * 0.45) / (w * 0.25)) ** 2) * (1 - age) * a * (face * vis * pinv)[y0:y1, x0:x1]
    p = img[y0:y1, x0:x1]
    p *= (1 - 0.24 * core)[..., None]
    p += 255 * 0.30 * edge[..., None] * STEEL
def water(img, t, drops, beads):
    for b in beads:                                         # little beads that just glint
        stamp(img, b['x'], b['y'], b['sz'], 0.75 + 0.25 * math.sin(t * 1.3 + b['ph']))
    for d in drops:
        u = ((t / d['period']) + d['ph']) % 1
        if u < d['hold']:                                   # beading and growing
            g = u / d['hold']; sz = d['sz'] * (0.45 + 0.55 * g)
            stamp(img, d['x'], d['y'], sz, min(1, g * 3))
        else:                                               # running down, faster and faster, a little wobble
            tau = (u - d['hold']) * d['period']
            dy = 0.5 * d['speed'] * tau * tau + 6 * tau
            x = d['x'] + d['wob'] * 2.0 * math.sin(dy / 9)
            y = d['y'] + dy
            fade = np.clip((MAPR - 2 - math.hypot(x - CX, y - CY)) / 8, 0, 1)
            trail(img, d['x'] + d['wob'] * 1.0, d['y'], y - d['sz'] * 0.6, d['sz'] * 0.9, 0.9)
            stamp(img, x, y, d['sz'] * 0.9, fade)
# ---- beads on the ring: slide down either side and drip off the bottom
def ring_beads(img, t, n, seed):
    r = np.random.default_rng(seed)
    for _ in range(n):
        side = r.choice([-1, 1]); per = SECS / r.choice([1, 2, 3, 4]); ph = r.uniform(0, 1); sz = r.uniform(1.4, 2.2)
        u = ((t / per) + ph) % 1
        a0 = math.radians(r.uniform(20, 160))               # start angle from the bottom
        ang = a0 * (1 - u ** 2)                             # slides to the bottom
        th = -math.pi / 2 + side * ang
        x, y = CX + (RC + 0.8) * math.cos(th), CY - (RC + 0.8) * math.sin(th)
        if ang < 0.12:                                      # at the bottom: falls off
            fall = (u - math.sqrt(max(0, 1 - 0.12 / a0))) * per
            y += 60 * fall * fall * 4
        ringstamp(img, x, y, sz, 1.0)
def ringstamp(img, x, y, sz, a):
    x0, x1 = int(max(0, x - sz * 2 - 2)), int(min(S, x + sz * 2 + 3))
    y0, y1 = int(max(0, y - sz * 2 - 2)), int(min(S, y + sz * 2 + 3))
    if x0 >= x1 or y0 >= y1: return
    gx, gy = xx[y0:y1, x0:x1], yy[y0:y1, x0:x1]
    d = np.hypot((gx - x) / sz, (gy - y) / (sz * 1.15))
    m = vis[y0:y1, x0:x1] * a
    body = np.clip(1 - d, 0, 1) ** 0.6 * 0.5 * m
    spec = np.exp(-((np.hypot(gx - (x - 0.35 * sz), gy - (y - 0.4 * sz))) / (0.32 * sz + 0.3)) ** 2) * 0.9 * m
    p = img[y0:y1, x0:x1]
    p *= (1 - body)[..., None]; p += (body[..., None] * np.array([0.10, 0.14, 0.20]) + spec[..., None] * np.array([0.85, 0.9, 1])) * 255

# ---- Dec 19 20:24 (user picked R3): "more water should be dripping down
# from the bottom of the minimap". Along the bottom of the ring, water
# gathers into hanging drops that swell, let go, stretch as they fall and
# fade below; spots along the bottom arc, each on its own beat.
def make_drips(n, seed):
    r = np.random.default_rng(seed); out = []
    for i in range(n):
        a = -math.pi / 2 + r.uniform(-1, 1) * math.radians(62) * (abs(r.normal()) ** 0.5 if i % 3 else 0.6)
        out.append(dict(a=a, per=SECS / r.choice([6, 8, 12]), ph=r.uniform(0, 1), sz=r.uniform(1.5, 2.4),
                        hang=r.uniform(0.45, 0.7), g=r.uniform(500, 800)))
    return out
def dripstamp(img, x, y, sz, stretch, a):
    if a <= 0.01: return
    x0, x1 = int(max(0, x - sz * 2 - 2)), int(min(S, x + sz * 2 + 3))
    y0, y1 = int(max(0, y - sz * 2 * stretch - 2)), int(min(S, y + sz * 2 + 3))
    if x0 >= x1 or y0 >= y1: return
    gx, gy = xx[y0:y1, x0:x1], yy[y0:y1, x0:x1]
    dyv = np.where(gy < y, (gy - y) / (sz * stretch), (gy - y) / sz)      # a tail above when it falls
    d = np.hypot((gx - x) / sz, dyv)
    m = vis[y0:y1, x0:x1] * a
    body = np.clip(1 - d, 0, 1) ** 0.8 * 0.6 * m
    spec = np.exp(-((np.hypot(gx - (x - 0.35 * sz), gy - (y - 0.3 * sz))) / (0.32 * sz + 0.3)) ** 2) * 0.9 * m
    rim = np.exp(-((d - 0.85) / 0.2) ** 2) * 0.25 * m
    p = img[y0:y1, x0:x1]
    p *= (1 - body - rim)[..., None]
    p += (body[..., None] * np.array([0.52, 0.62, 0.76]) + spec[..., None] * np.array([0.9, 0.95, 1])) * 255   # falling water catches the light
def drips(img, t, spots):
    for d in spots:
        u = ((t / d['per']) + d['ph']) % 1
        bx, by = CX + (RC + 1.5) * math.cos(d['a']), CY - (RC + 1.5) * math.sin(d['a'])
        if u < d['hang']:                                    # swelling, hanging under the ring
            g = u / d['hang']; sz = d['sz'] * (0.35 + 0.75 * g)
            dripstamp(img, bx, by + sz * 0.9, sz, 1 + 0.6 * g, min(1, g * 4))
        else:                                                # let go: falls, stretches, fades
            tau = (u - d['hang']) * d['per']
            dy = 0.5 * d['g'] * tau * tau
            st = 1 + min(2.2, d['g'] * tau / 120)
            fade = max(0.0, 1 - dy / 85)
            dripstamp(img, bx, by + d['sz'] + dy, d['sz'] * 0.85, st, fade)
            if tau < 0.12:                                   # what's left on the ring
                dripstamp(img, bx, by + 1.0, d['sz'] * 0.5, 1, 1 - tau / 0.12)

def rain(t, o):
    img = plate.copy()
    # the dim, wet corona: a dark slate shadow and mist drifting right to left
    h = np.clip(halo * 2 * o['dark'], 0, 1) * vis * outside
    img = img * (1 - h[..., None]) + SLATE * 255 * h[..., None]
    n1 = scroll(NOISE_SOFT, 2, t / SECS, 0.3); n2 = scroll(NOISE_SOFT, 3.5, 2 * t / SECS, 0.1)
    mist = np.clip((0.6 * n1 + 0.4 * n2 - 0.3) * 1.9, 0, 1) * wide * o['mist'] * vis * outside
    img = img * (1 - mist[..., None]) + MIST * 255 * mist[..., None]
    # clouds blown across the map's face, right to left (two layers)
    c1 = scroll(NOISE_CLOUD, 1.5, t / SECS, 0.55); c2 = scroll(NOISE_CLOUD, 2.5, 2 * t / SECS, 0.2)
    cl = np.clip((0.55 * c1 + 0.45 * c2 - o['clear']) * 2.4, 0, 1)
    shade = cl * o['cloud_dark'] * face * vis * pinv            # the dark underside first
    img = img * (1 - shade[..., None]) + CLOUD_DK * 255 * shade[..., None]
    lit = np.clip(cl - 0.25, 0, 1) * o['cloud'] * face * vis * pinv
    img = img * (1 - lit[..., None]) + CLOUD * 255 * lit[..., None]
    # the map face looks wet: a little darker, cooler
    wetf = o['wet'] * face * vis * pinv
    img = img * (1 - wetf[..., None]) + (img * np.array([0.78, 0.86, 1.0])) * wetf[..., None]
    # the ring: a faint steel line, a wet sheen catching the light upper left
    sh = np.clip(np.cos(angc - math.radians(125 + 6 * math.sin(t * 2 * math.pi / 6))), 0, 1) ** 3
    img = img + 255 * (ring * (o['ring'] + o['sheen'] * sh * (0.85 + 0.15 * math.sin(t * 2 * math.pi / 3))) * vis)[..., None] * STEEL
    water(img, t, o['drops'], o['beads'])
    ring_beads(img, t, o['rbeads'], 11)
    if o.get('drips'): drips(img, t, o['drips'])
    return np.clip(img * (1 - btn[..., None]) + frame * btn[..., None], 0, 255)

OPTS = [
    ('R1 Drizzle', dict(dark=0.65, mist=0.55, clear=0.52, cloud=0.35, cloud_dark=0.10, wet=0.10, ring=0.12, sheen=0.28,
                        drops=make_drops(7, 3, 0.85), beads=make_beads(14, 4, 0.85), rbeads=5)),
    ('R2 Steady rain (my pick)', dict(dark=0.75, mist=0.7, clear=0.42, cloud=0.5, cloud_dark=0.16, wet=0.18, ring=0.12, sheen=0.3,
                        drops=make_drops(12, 5, 1.0), beads=make_beads(26, 6, 1.0), rbeads=9)),
    ('R3 Downpour', dict(dark=0.9, mist=0.8, clear=0.32, cloud=0.6, cloud_dark=0.28, wet=0.26, ring=0.10, sheen=0.3,
                        drops=make_drops(18, 7, 1.1), beads=make_beads(40, 8, 1.05), rbeads=14)),
]
font = ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf', 20)
def label(tile, name, col=(255, 176, 0)):
    d = ImageDraw.Draw(tile); d.rectangle((0, 0, 380, 28), fill=(8, 16, 34)); d.text((8, 3), name, font=font, fill=col)
ROUND2 = len(sys.argv) > 3 and sys.argv[3] == '2'
if ROUND2:
    OPTS = [('R3 Downpour, more drips', dict(OPTS[2][1], drips=make_drips(26, 21)))]
W, H = 380 * 2 + 6, 380 * 2 + 6
if ROUND2: W, H = 380 * 2 + 6, 380
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                       '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', OUT],
                      stdin=subprocess.PIPE)
now = Image.fromarray(frame.astype(np.uint8)).crop((10, 10, 390, 390)); label(now, 'Now (in game)')
for i in range(FPS * SECS):
    t = i / FPS
    if ROUND2:
        img = rain(t, OPTS[0][1]).astype(np.uint8)
        tl = Image.fromarray(img).crop((10, 10, 390, 390)); label(tl, OPTS[0][0])
        z = Image.fromarray(img).crop((115, 240, 305, 400)).resize((380, 320), Image.BICUBIC)
        zt = Image.new('RGB', (380, 380)); zt.paste(z, (0, 46)); label(zt, 'Bottom, 2x')
        canvas = Image.new('RGB', (W, H)); canvas.paste(tl, (0, 0)); canvas.paste(zt, (386, 0))
        ff.stdin.write(np.asarray(canvas).tobytes())
        if i == FPS * 5: canvas.save(OUT.rsplit('.', 1)[0] + '.png')
        continue
    canvas = Image.new('RGB', (W, H)); canvas.paste(now, (0, 0))
    for k, (name, o) in enumerate(OPTS, 1):
        tl = Image.fromarray(rain(t, o).astype(np.uint8)).crop((10, 10, 390, 390)); label(tl, name)
        canvas.paste(tl, ((k % 2) * 386, (k // 2) * 386))
    ff.stdin.write(np.asarray(canvas).tobytes())
    if i == FPS * 5: canvas.save(OUT.rsplit('.', 1)[0] + '.png')
ff.stdin.close(); ff.wait()
