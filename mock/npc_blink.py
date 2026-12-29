# The trainer glow is too quiet (user Dec 29 07:26: "still no relevant NPC
# blinking"; Lumak was glowing in his clip, on a blue lake). On that clip's
# own Orgrimmar map: the shaman trainers (left) and Lumak (right).
# Not used: "we're going with the glow I picked previously" (07:38).
# usage: npc_blink.py <clip frame 2304x1440> <out dir>
import sys, os, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
F = os.path.dirname(os.path.realpath(__file__)) + '/../AetherHub/Media/Fonts/FiraSans-SemiBold.ttf'
im = np.asarray(Image.open(sys.argv[1]).convert('RGB'), np.float32) / 255
X0, Y0, W, H = 326, 372, 460, 240; base = im[Y0:Y0 + H, X0:X0 + W]
PINS = [(386.4 - X0, 475 - Y0), (681.6 - X0, 433.6 - Y0)]; R = 8.2
BLUE, HOT = np.float32((.30, .65, 1)), np.float32((.80, .93, 1))
def paint(c, kind, t, z, px, py):
    n, m = c.shape[:2]; yy, xx = np.mgrid[0:n, 0:m].astype(np.float32); x, y = (xx + .5) / z - px, (yy + .5) / z - py; d = np.hypot(x, y)
    def lay(col, a): a = np.clip(a, 0, 1)[..., None]; c[:] = c + (col - c) * a
    halo = lambda reach, a: lay(BLUE, np.exp(-np.maximum(d - R, 0) / reach) * (d > R - .6) * a)
    if kind == 0: halo(3.0, .40 + .35 * (.5 + .5 * math.cos(t * 2 * math.pi / 3.2)))
    if kind == 1:                                                    # A: a blink, like the undiscovered flight masters
        on = 1 if t % (3.2 / 3) < .6 else 0; halo(4.2, on); lay(HOT, np.exp(-((d - R) / 1.5) ** 4) * on)
    if kind == 2:                                                    # B: strong glow, and a ring going out from it
        halo(4.4, .75 + .25 * math.cos(t * 2 * math.pi / 1.6)); lay(HOT, np.exp(-((d - R) / 1.1) ** 4) * .9); p = t / 1.6 % 1
        lay(BLUE, np.exp(-((d - R - 15 * p) / (1.5 + .6 * p)) ** 2) * (1 - p) ** .8)
    if kind == 3:                                                    # C: it swells and lights up, then settles
        b = .5 - .5 * math.cos(t * 2 * math.pi / 1.6); s = 1 + .45 * b
        mat = np.float32([[1 / s, 0, px * z * (1 - 1 / s)], [0, 1 / s, py * z * (1 - 1 / s)]]); big = cv2.warpAffine(c, mat, (m, n), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)
        lay(BLUE, np.exp(-np.maximum(d - R * s, 0) / 4.6) * (d > R * s - .6) * (.55 + .45 * b)); a = np.clip((R * s - d) * z, 0, 1)[..., None]; c[:] = big * a + c * (1 - a); lay(HOT, np.exp(-((d - R * s) / 1.2) ** 4) * (.35 + .65 * b))
NAMES = ['Now', 'A  Blink', 'B  Glow and a ring going out', 'C  Swells and lights up']
def cell(k, t):
    c = base.copy()
    for p in PINS: paint(c, k, t, 1, *p)
    z = 4; px, py = PINS[0]; a = 30; q = base[int(py) - a:int(py) + a, int(px) - a:int(px) + a]; q = np.clip(cv2.resize(q, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC), 0, 1); paint(q, k, t, z, px - int(px) + a, py - int(py) + a)
    lab = Image.new('RGB', (W + H, 34), (10, 18, 32)); ImageDraw.Draw(lab).text((10, 17), NAMES[k], (255, 176, 0) if k else (170, 176, 190), ImageFont.truetype(F, 19), anchor='lm')
    return np.vstack([np.asarray(lab), (np.clip(np.hstack([c, q]), 0, 1) * 255 + .5).astype(np.uint8)])
def frame(t): return np.vstack([np.hstack([cell(0, t), cell(1, t)]), np.hstack([cell(2, t), cell(3, t)])])
fps = 20; p = None
for i in range(int(3.2 * fps)):                                      # they all come round at 3.2 s
    f = frame(i / fps)
    if p is None: p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (f.shape[1], f.shape[0]), '-r', str(fps), '-i', '-', '-vf', 'split[a][b];[a]palettegen=stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle', sys.argv[2] + '/trainer_blink_options.gif'], stdin=subprocess.PIPE)
    p.stdin.write(f.tobytes())
    if i == 7: Image.fromarray(f).save(sys.argv[2] + '/trainer_blink_still.png')
p.stdin.close(); p.wait()
