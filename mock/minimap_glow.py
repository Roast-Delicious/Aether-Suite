# Minimap: the narrowest solid gold ring (C, ~4 px) with the chevrons moved
# out to just a few pixels off it, and a soft animated glow around the map
# (user, Dec 1 06:58): gold by day, shimmering like heat rising; white by
# night (to match the moon), slower and crisper, implying cold (no snow or
# icicles). Animated GIFs on the user's screenshot.
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
SRC = '/mnt/user-data/uploads/28cce186-image.png'
FS = '../AetherHub/Media/Fonts/FiraSans-SemiBold.ttf'
GOLD, NAVY, DARK = (255, 176, 0), (14, 26, 48), (10, 12, 16)
SS = 4
shot = Image.open(SRC).convert('RGB')
a = np.asarray(shot).astype(float)
H, W = a.shape[:2]
cx, cy, r_in, r_out = 261.0, 225.0, 150.6, 159.6
RING_W = 4.0
r_ring = r_in - 0.3 + RING_W                      # the new ring's outer edge
ys, xs = np.mgrid[0:H, 0:W]
d = np.hypot(xs - cx, ys - cy)

# the round buttons stay as they are
buttons = np.zeros((H, W), bool)
for bx, by, br in ((155, 117, 22.5), (368, 117, 22.5), (150, 334, 22.5)):
    buttons |= np.hypot(xs - bx, ys - by) <= br
waypoint = np.hypot(xs - 390, ys - 238) <= 20

# take out the old band and the old chevrons (gold + their dark edges)
R, G, B = a[..., 0], a[..., 1], a[..., 2]
old = (d >= r_in - 0.5) & (d <= r_out + 1.0)
for x0, y0, x1, y1 in ((240, 50, 282, 80), (240, 372, 282, 410), (84, 205, 112, 245), (410, 205, 438, 245)):
    sub = np.zeros((H, W), bool)
    sub[y0:y1, x0:x1] = (R[y0:y1, x0:x1] > 120) & (B[y0:y1, x0:x1] < 90)
    old |= cv2.dilate(sub.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
old &= ~buttons & ~waypoint
old[400:, :] = False                                 # leave the coordinates pill alone
world = cv2.inpaint(cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2BGR), old.astype(np.uint8) * 255, 6, cv2.INPAINT_TELEA)
world = cv2.cvtColor(world, cv2.COLOR_BGR2RGB).astype(float)

def layer(): return Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))
def composite(base, L, mask=None):
    ov = np.asarray(L.resize((W, H), Image.LANCZOS)).astype(float)
    al = ov[..., 3:4] / 255
    if mask is not None: al = al * (~mask)[..., None]
    return base * (1 - al) + ov[..., :3] * al

def ring_layer():
    L = layer(); dr = ImageDraw.Draw(L); r0, r1 = r_in - 0.3, r_ring
    dr.ellipse(((cx - r1) * SS, (cy - r1) * SS, (cx + r1) * SS, (cy + r1) * SS), fill=GOLD + (255,))
    dr.ellipse(((cx - r0) * SS, (cy - r0) * SS, (cx + r0) * SS, (cy + r0) * SS), fill=(0, 0, 0, 0))
    return L

def chevrons_layer(gap=3.0):
    # flat double chevrons pointing out, their nearest point `gap` px off the ring
    L = layer(); dr = ImageDraw.Draw(L)
    for ang, big in ((90, False), (270, True), (180, False), (0, False)):
        w, h, t, step = (16, 13, 4.2, 9) if big else (11, 8, 3.2, 6)
        ux, uy = math.cos(math.radians(ang)), -math.sin(math.radians(ang))   # outward
        vx, vy = -uy, ux                                                     # along the ring
        base = r_ring + gap + t / 2
        for k in range(2):
            u0 = base + k * step
            pts = []
            for s in (-1, 0, 1):
                u = u0 + (h if s == 0 else 0); v = s * w
                pts.append(((cx + ux * u + vx * v) * SS, (cy + uy * u + vy * v) * SS))
            dr.line(pts, fill=DARK + (255,), width=int((t + 2.2) * SS), joint='curve')
            dr.line(pts, fill=GOLD + (255,), width=int(t * SS), joint='curve')
    return L

# ---------------- the glow ----------------
GLOW_W = 22.0
outside = np.clip((d - r_ring) / GLOW_W, 0, None)
falloff = np.where(d >= r_ring - 0.5, np.exp(-3.2 * outside), 0.0)     # soft, fading outward
theta = np.arctan2(-(ys - cy), xs - cx)

def periodic_noise(shape, sigma, seed):
    rng = np.random.default_rng(seed)
    n = rng.standard_normal(shape)
    f = np.fft.fft2(n)
    ky = np.fft.fftfreq(shape[0])[:, None]; kx = np.fft.fftfreq(shape[1])[None, :]
    f *= np.exp(-2 * (math.pi * sigma) ** 2 * (kx ** 2 + ky ** 2))
    n = np.real(np.fft.ifft2(f)); n = (n - n.mean()) / n.std()
    return n

HEAT = periodic_noise((H, W), 6.0, 3)          # tileable: scroll it up and it loops
FINE = periodic_noise((H, W), 2.2, 9)
FRAMES = 30

def day_frame(i):
    t = i / FRAMES
    sh = int(round(t * H))                     # heat rises: the noise scrolls up one full height per loop
    n = np.roll(HEAT, -sh, axis=0) * 0.7 + np.roll(FINE, -2 * sh, axis=0) * 0.3
    # stronger heat over the top half, like air rising off the ring
    lift = 0.75 + 0.35 * np.clip((cy - ys) / 160, -1, 1)
    inten = falloff * lift * np.clip(0.55 + 0.45 * n, 0, 1.4)
    # heat haze: the world wavers a little where the glow is
    disp = (np.sin((ys + sh * 0.6) * 0.45 + n * 1.5) * 1.3 * np.clip(falloff * 1.6, 0, 1)).astype(np.float32)
    disp[buttons | waypoint] = 0                 # the buttons stay still
    mapx = (xs + disp).astype(np.float32); mapy = ys.astype(np.float32)
    hazy = cv2.remap(world.astype(np.float32), mapx, mapy, cv2.INTER_LINEAR).astype(float)
    col = np.array([255, 176, 0], float)
    hot = np.array([255, 226, 150], float)                         # hotter flecks
    c = col + (hot - col) * np.clip(n, 0, 1)[..., None] * 0.6
    al = np.clip(inten * 0.85, 0, 0.9)[..., None] * (~buttons)[..., None]
    return hazy * (1 - al) + c * al

def night_frame(i):
    t = i / FRAMES
    breath = 0.72 + 0.28 * math.sin(2 * math.pi * t)                # slow, steady breathing
    # a faint band of pale light drifting slowly round the ring, like cold air
    drift = np.cos(theta - 2 * math.pi * t) * 0.5 + 0.5
    n = np.roll(FINE, int(round(t * W)), axis=1)                     # crisp, fine, sideways drift
    tight = np.where(d >= r_ring - 0.5, np.exp(-4.6 * outside), 0.0)  # closer to the ring: crisper
    inten = tight * breath * (0.6 + 0.35 * drift ** 3) * np.clip(0.8 + 0.2 * n, 0, 1.2)
    col = np.array([214, 232, 255], float)                            # white with a cold blue tint
    edge = np.array([255, 255, 255], float)
    c = col + (edge - col) * (drift ** 4)[..., None]
    al = np.clip(inten * 0.9, 0, 0.9)[..., None] * (~buttons)[..., None]
    return world * (1 - al) + c * al

RING, CHEV = ring_layer(), chevrons_layer()
def finish(base):
    out = composite(base, RING, buttons | waypoint)
    out = composite(out, CHEV)
    return out

CROP = (55, 25, 467, 470)
def frame_img(arr, scale=1.25):
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).crop(CROP)
    return im.resize((int(im.size[0] * scale), int(im.size[1] * scale)), Image.LANCZOS)

day = [frame_img(finish(day_frame(i))) for i in range(FRAMES)]
night = [frame_img(finish(night_frame(i))) for i in range(FRAMES)]
def gif(frames, path, ms):
    q = [f.quantize(colors=160, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for f in frames]
    q[0].save(path, save_all=True, append_images=q[1:], duration=ms, loop=0, optimize=True)
gif(day, 'out_minimap_day.gif', 70)
gif(night, 'out_minimap_night.gif', 110)

# a still sheet: the ring and chevrons with no glow, a day frame, a night frame
def titled(im, t, sub):
    o = Image.new('RGB', (im.size[0], im.size[1] + 56), (8, 12, 22)); o.paste(im, (0, 56))
    dr = ImageDraw.Draw(o); dr.text((14, 6), t, font=ImageFont.truetype(FS, 24), fill=GOLD)
    dr.text((14, 34), sub, font=ImageFont.truetype(FS, 15), fill=(160, 166, 178)); return o
P = [titled(frame_img(finish(world)), 'C  Narrow gold ring', 'Chevrons moved out, 3 px off the ring'),
     titled(day[8], 'Day glow (still)', 'Gold, heat rising: see the day GIF'),
     titled(night[8], 'Night glow (still)', 'White, cold and slow: see the night GIF')]
sheet = Image.new('RGB', (P[0].size[0] * 3 + 20, P[0].size[1]), (8, 12, 22))
for k, p in enumerate(P): sheet.paste(p, (k * (p.size[0] + 10), 0))
sheet.save('out_minimap_glow_still.png')
print('ok')
