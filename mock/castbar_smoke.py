# The dark backdrop behind the cast flame (user Dec 15 17:43: "the black
# background doesn't look great. Can you make it slightly larger, less uniform,
# and maybe billowing?"). Built only from what the game can do: wrapping
# textures scrolled by texture coordinates, a vertical bob, alpha pulses, masks.
#   Now  the shipped strip (cast_smoke, 18 units, one layer)
#   A    larger and patchy: two layers of puffy smoke (26 units), drifting apart
#   B    billowing: A, plus each layer rolls up and down out of step and swells,
#        and soft puffs spill past the strip's edges
#   C    smoke rising: B, plus thin plumes curling up off the flame
import numpy as np, subprocess, math
exec(open('/home/claude/aether-suite/mock/castbar_ingame_preview.py').read().split("def frame(")[0])
from PIL import Image, ImageDraw, ImageFont
# The user's scene (17:36 clip): the bright red roof where the backdrop looked
# bad, put behind the strip; the frame itself from the base screenshot.
_roof = Image.open('/home/claude/mk/vid/clipframe.png').convert('RGB').crop((1130, 1125, 1370, 1250))
_roof = np.array(_roof.resize((W, int(W * 125 / 240)), Image.LANCZOS)).astype(np.float32) / 255
_yy, _xx = np.mgrid[0:H, 0:W]
_above = (_yy < CY + (-27.5) * U - 2) & (np.hypot(_xx - CX, _yy - CY) > 41 * U)
BG = np.where(_above[..., None], _roof[:H], BG)
_place = place
def place(a, x0, y0, w, h, u0=0.0, u1=1.0, tile=False):
    room = (W - CX) / U - x0 - 1
    if w > room:
        u1 = u0 + (u1 - u0) * max(room, 0.01) / w; w = max(room, 0.01)
    return _place(a, x0, y0, w, h, u0, u1, tile)
FD = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-'
CAPF = ImageFont.truetype(FD + 'SemiBold.ttf', 22)
def noise(h, w, seed, cy, cx):
    rng = np.random.default_rng(seed)
    f = np.fft.fft2(rng.standard_normal((h, w)))
    ky, kx = np.meshgrid(np.fft.fftfreq(h), np.fft.fftfreq(w), indexing='ij')
    f *= np.exp(-((kx / cx) ** 2 + (ky / cy) ** 2) / 2)
    n = np.real(np.fft.ifft2(f)); return (n - n.min()) / (n.max() - n.min())
def rows_(h): return (np.arange(h) + 0.5)[:, None] / h * 2 - 1
# puffy smoke tiles (wrap left-right): round billows, torn soft edges, holes
def puffs(seed):
    n = 0.65 * noise(64, 256, seed, 0.045, 0.03) + 0.35 * noise(64, 256, seed + 1, 0.1, 0.07)
    edge = noise(64, 256, seed + 2, 0.04, 0.025)
    half = 0.55 + 0.45 * edge                                 # billows of different heights
    prof = np.clip((half - np.abs(rows_(64))) / 0.35, 0, 1)
    return prof * np.clip(0.35 + (n - 0.3) / 0.35, 0, 1)      # patchy: thin spots, thick puffs, never bare
P1, P2 = puffs(11), puffs(21)
plumes = np.zeros((128, 256))
rng = np.random.default_rng(5)
yy = (np.arange(128) + 0.5)[:, None] / 128               # 0 top .. 1 bottom
for i in range(9):
    x0 = rng.uniform(0, 256); amp = rng.uniform(4, 10); wid = rng.uniform(4, 8)
    cx = x0 + amp * np.sin(yy * 7 + i)                         # curling
    dx = np.minimum(np.abs(np.arange(256)[None, :] - cx), 256 - np.abs(np.arange(256)[None, :] - cx))
    plumes = np.maximum(plumes, np.exp(-(dx / (wid * (0.4 + yy))) ** 2) * np.clip(yy * 1.6 - 0.1, 0, 1) * (yy < 0.98))
xs = (np.arange(W) - CX) / U
ys = (np.arange(H)[:, None] - CY) / U
def tail():
    t = np.clip((xs - X0) / 30.0, 0, 1)[None, :]
    half = 1.5 + 18.5 * t ** 0.8
    return (t ** 1.3) * np.clip((half - np.abs(ys - MID)) / 2.0, 0, 1)
TAIL = tail()
def frame(prog, color, t, kind):
    img = BG.copy()
    head = X0 + W0 * prog; span = W0 / 64
    upto = (xs <= head)[None, :] * np.ones((H, 1))
    ramp = np.clip((xs - (head - 50)) / 50, 0, 1)[None, :] * (xs <= head)[None, :]
    c = np.array(color, np.float32)
    def over(a, col, k=1.0):
        nonlocal img; img = img * (1 - (a * k)[..., None]) + np.array(col) * (a * k)[..., None]
    def add(a, col, k=1.0):
        nonlocal img; img = img + np.array(col) * (a * k)[..., None]
    dark = (0.02, 0.027, 0.05)
    run = np.clip(1 - (xs - head) / 34, 0, 1)[None, :] ** 1.2      # the smoke runs a little ahead
    if kind == 'now':
        over(place(art('cast_smoke'), X0, MID - 9, W0, 18, -t * 0.12, -t * 0.12 + span, True) * upto * TAIL, dark, 0.95)
        over(place(art('cast_lead'), head, MID - 9, 32, 18), dark, 0.95)
    else:
        big = 28 if kind == 'A' else 34
        bob1 = 0 if kind == 'A' else 2.2 * math.sin(t * 1.3)
        bob2 = 0 if kind == 'A' else 2.2 * math.sin(t * 1.0 + 2.1)
        sw1 = 1 if kind == 'A' else 1 + 0.12 * math.sin(t * 0.9)      # swelling
        sw2 = 1 if kind == 'A' else 1 + 0.12 * math.sin(t * 1.1 + 1.0)
        reach = (xs <= head + 34)[None, :] * run
        for P, sp, bob, sw, k in ((P1, -0.10, bob1, sw1, 0.85), (P2, 0.06, bob2, sw2, 0.7)):
            h = big * sw
            over(place(P, X0, MID - h / 2 + bob, W0 + 34, h, t * sp, t * sp + span * 1.18, True) * reach * TAIL, dark, k)
        if kind == 'C':
            pl = place(plumes, X0, MID - 30, W0, 26, t * 0.03, t * 0.03 + span, True) * upto * TAIL
            pl = pl * np.clip(1 - (head - xs) / 90, 0, 1)[None, :]       # rising mostly near the head
            over(pl, dark, 0.55)
    add(place(art('cast_glow'), X0, MID - 13, W0, 26, 0, span, True) * upto * TAIL, c, 0.45)
    body = place(art('cast_flame'), X0, MID - 8, W0, 16, t * 0.55, t * 0.55 + span, True) * upto * TAIL
    over(body * np.clip(0.12 + 0.88 * (xs - X0) / W0, 0.12, 1)[None, :], c)
    add(place(art('cast_trail'), head - 50, MID - 6, 50, 12) * upto * TAIL, c + (1 - c) * 0.45)
    over(place(art('cast_flares'), X0, MID - 16, W0, 32, t * 0.07, t * 0.07 + span, True) * upto * ramp * TAIL, c + (1 - c) * 0.15, 1.0)
    add(place(art('cast_head'), head - 17, MID - 13, 34, 26), c, 0.55)
    add(place(art('cast_head'), head - 7.5, MID - 6.5, 15, 13), c + (1 - c) * 0.85, 0.9)
    return np.clip(img, 0, 1)
ROWS = [('now', 'Now'), ('A', 'A: larger, patchy'), ('B', 'B: billowing'), ('C', 'C: billowing, smoke rising')]
def compose(t):
    prog = (t % 3.4) / 3.0
    prog = min(prog, 1.0)
    tiles = []
    for k, title in ROWS:
        im = Image.fromarray((frame(prog, (1, 0.69, 0), t, k)[20:165, 120:700] * 255).astype(np.uint8))
        d = ImageDraw.Draw(im); d.text((8, 4), title, font=CAPF, fill=(255, 176, 0), stroke_width=2, stroke_fill=(0, 0, 0))
        tiles.append(np.array(im))
    a = np.vstack(tiles[:2]); b = np.vstack(tiles[2:])
    return np.hstack([a, b])
f0 = compose(1.5)
Image.fromarray(f0).save('/home/claude/mk/castbar_smoke.png')
import os, sys
if os.environ.get('STILL'): sys.exit()
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (f0.shape[1], f0.shape[0]), '-r', '30', '-i', '-',
                      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '/home/claude/mk/castbar_smoke.mp4'], stdin=subprocess.PIPE)
for i in range(30 * 7): p.stdin.write(compose(i / 30).tobytes())
p.stdin.close(); p.wait(); print(f0.shape)
