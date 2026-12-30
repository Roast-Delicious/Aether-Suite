# Rain clouds round the minimap, redone (user Dec 30 05:09, clip 05-08-55, The
# Barrens in rain, Skins 1.31.2: "the clouds around the minimap move too
# quickly. also, some of the purplish bits don't quite look like clouds. any
# high-res textures we can use?"). Rebuilds the game's own layers (wet shadow,
# mist, clouds and their masks) over the clip, so "Now" is the shipped art.
# (The old storm art it compares with is in art-archive/2026-12-30_AetherSkins-1.31.2
# now; copy it into AetherHub/Media to run this or storm_clouds_v3.py again.)
# Usage: python3 -I mock/storm_clouds_v2.py clip.mp4 vol.npz out.mp4 zoom.png check.png
import sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
clip, vol, OUT, ZOOM, CHECK = sys.argv[1:6]
ROOT = '/home/claude/aether-suite/'; M = ROOT + 'AetherHub/Media/'
def al(n): return np.asarray(Image.open(M + n + '.tga').convert('RGBA'))[..., 3].astype(np.float32) / 255
X0, Y0, W, H = 1864, 20, 440, 400; CX, CY, R = 270.0, 190.7, 132.4
v = cv2.VideoCapture(clip); FPS = v.get(5); F = []
while True:
    ok, f = v.read()
    if not ok: break
    F.append(f[Y0:Y0 + H, X0:X0 + W, ::-1].astype(np.float32))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) + 0.5
px, py = (xx - CX) / R, (yy - CY) / R; r = np.hypot(px, py)
def disc(x, y, rad): return np.clip(rad - np.hypot(xx - x, yy - y) + 0.5, 0, 1)
def pill(x0, y0, x1, y1):
    rad = (y1 - y0) / 2; qx = np.clip(xx, x0 + rad, x1 - rad); return np.clip(rad - np.hypot(xx - qx, yy - (y0 + y1) / 2) + 0.5, 0, 1)
keep = np.maximum.reduce([np.clip((1.036 - r) * R, 0, 1), disc(40 + 133, 93, 20), disc(40 + 325, 93, 20), disc(40 + 121, 277, 18.5),
    pill(40 + 328, 96, 40 + 353, 116), pill(40 + 175, 335, 40 + 283, 365), pill(40 + 146, 370, 40 + 313, 399), (xx < 100) * (yy < 60) * 1.0])[..., None]
# the plain background: the clip's median, with everything round the map filled in from outside it
med = np.median(np.stack(F[::6]), 0)
hole = ((r < 1.62) | (keep[..., 0] > 0)); known = (~hole).astype(np.float32)
num, den = cv2.GaussianBlur(med * known[..., None], (0, 0), 45), cv2.GaussianBlur(known, (0, 0), 45)
bg = np.where(hole[..., None], num / np.maximum(den, 1e-4)[..., None], med); bg = cv2.GaussianBlur(bg, (0, 0), 6)
def lay(tex, span, u0=0., v0=0., su=1., sv=1., wrap=False):
    h, w = tex.shape; u = px / (2 * span) + .5; q = py / (2 * span) + .5
    m = (((u0 + u * su) * w - .5) % w if wrap else (u * w - .5)); n = (((v0 + q * sv) * h - .5) % h if wrap else (q * h - .5))
    return cv2.remap(tex, m.astype(np.float32), n.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP if wrap else cv2.BORDER_CONSTANT)
KG, SP = 2.2, 1.6
STILL = len(sys.argv) > 6
shadow, glow, mist = lay(al('mm_rain_shadow'), KG), lay(al('mm_glow_night'), KG), al('mm_mist')
mo, me = lay(al('mm_cloud_out'), SP), lay(al('mm_cloud_oute'), SP)
so = [lay(al('mm_cloud_sec_%d' % k), SP) for k in (1, 2, 3, 4)]; se = [lay(al('mm_cloud_sece_%d' % k), SP) for k in (1, 2, 3, 4)]
# the new clouds stay whole further out (same end, ~1.38 radii; same above/below limit), then thin softly
def smooth(v, a, b): v = np.clip((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v)
th = np.arctan2(-py, px)
def en(t): return sum(np.cos(j * t + p) * w for j, p, w in ((3, .7, .5), (5, 2.1, .35), (7, 4.4, .25), (11, 1.3, .15))) / 1.25
o_ = np.maximum(np.clip((r - (1.38 + .05 * en(th) - .35)) / .35, 0, 1), np.clip((np.abs(py) - (.95 + .06 * en(th * 2 + 1) - .30)) / .45, 0, 1))
labels = smooth(py, 1.0456, 1.0756) * (1 - smooth(np.abs(px), .43, .47)); base = 1 - labels
wh = base * (1 - smooth(o_, .45, .85)); fr = base * smooth(o_, .45, .85) * (1 - smooth(o_, .80, 1.0))
sc = [1 - smooth(np.abs((th - k * math.pi / 2 + math.pi) % (2 * math.pi) - math.pi), math.radians(35), math.radians(55)) for k in range(4)]
OLDM = ((mo, so), (me, se)); NEWM = ((wh, [wh * q for q in sc]), (fr, [fr * q for q in sc]))
def over(img, c, a): return img * (1 - a[..., None]) + np.array(c, np.float32) * 255 * a[..., None]
old = {s: (al('mm_cloud_storm' + s), [al('mm_cloud_storm%s_l%d' % (s, k)) for k in (1, 2, 3, 4)]) for s in ('', '_e')}
V = np.load(vol); a = np.maximum(V['a'], 0.30 * cv2.GaussianBlur(np.tile(V['a'], (3, 3)), (0, 0), 7)[512:1024, 1024:2048])
def rn(s, sg):
    n = np.random.default_rng(s).normal(size=(512, 1024)).astype(np.float32); n = cv2.GaussianBlur(np.tile(n, (3, 3)), (0, 0), sg)[512:1024, 1024:2048]; return n / n.std()
thin = np.clip(0.5 + 0.40 * rn(4, 22) + 0.15 * rn(5, 9), 0, 1); soft = cv2.GaussianBlur(np.tile(a, (3, 3)), (0, 0), 3)[512:1024, 1024:2048]
ae = np.clip(soft ** 1.2 * (0.35 + 0.65 * thin), 0, 1); L = [cv2.GaussianBlur(V['l%d' % k], (0, 0), .6) for k in (1, 2, 3, 4)]
new = {'': (a, [a * l for l in L]), '_e': (ae, [ae * l for l in L])}
NAVY = ((.06, .08, .15), (.34, .39, .50), .88); SLATE = ((.115, .125, .15), (.60, .63, .675), .90)
def drift(su, cross): return su / (SP * cross)            # u per second for a map width in `cross` s
OPTS = [
 ('Now: 11 s across the map', dict(art=old, su=1.1, sv=1.1, v0=.3, sp=1 / 16, pal=NAVY, mist=1.0)),
 ('A  Same art, fixed: 80 s', dict(art=old, su=.8, sv=1.6, v0=.3, sp=drift(.8, 80), pal=SLATE, mist=.2)),
 ('B  New clouds: 80 s (my pick)', dict(art=new, su=.5, sv=1.0, v0=.05, sp=drift(.5, 80), pal=SLATE, mist=.2, ma=.22)),
 ('C  New clouds: 45 s', dict(art=new, su=.5, sv=1.0, v0=.05, sp=drift(.5, 45), pal=SLATE, mist=.3, ma=.22))]
def frame(t, o, live, t0=6.0):
    img = over(bg, (.05, .07, .10), shadow); tm = t * o['mist'] + 3
    for span, u, w in ((2, tm / 12, .3), (3.5, 2 * tm / 12, .1)): img = over(img, (.58, .63, .69), o.get('ma', .4) * lay(mist, KG, u, w, span, span, True) * glow)
    img = img * (1 - keep) + live * keep
    sh, li, A = o['pal']; u = (t0 * o['su'] / 10 + t * o['sp']) % 1
    face = np.clip((r - 1.0) * R, 0, 1); ui = 1 - np.where(r > 1.036, keep[..., 0], 0)
    for s, (m, sec) in zip(('', '_e'), NEWM if o['art'] is new else OLDM):
        b, lits = o['art'][s]; q = lambda T: lay(T, SP, u, o['v0'], o['su'], o['sv'], True)
        img = over(img, sh, A * q(b) * m * face * ui)
        for k in range(4): img = over(img, li, .95 * q(lits[k]) * sec[k] * face * ui)
    b = np.maximum.reduce([disc(173, 93, 20), disc(365, 93, 20), disc(161, 277, 18.5), pill(368, 96, 393, 116)])[..., None]
    return (img * (1 - b) + live * b).clip(0, 255)
font = ImageFont.truetype(ROOT + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf', 22); S = 1.6; TW, TH = int(W * S), int(H * S)
def tile(img, name, s=(TW, TH)):
    t = Image.fromarray(img.astype(np.uint8)).resize(s, Image.LANCZOS); d = ImageDraw.Draw(t); d.rectangle((0, s[1] - 34, s[0], s[1]), fill=(8, 16, 34)); d.text((10, s[1] - 31), name, font=font, fill=(255, 176, 0)); return t
Image.fromarray(np.hstack([F[60], frame(2.4, OPTS[0][1], F[60])]).astype(np.uint8)).resize((1760, 800), Image.LANCZOS).save(CHECK)
z = Image.new('RGB', (1766, 1606))
for i, (n, o) in enumerate(OPTS): z.paste(tile(frame(4, o, F[60]), n, (880, 800)), ((i % 2) * 886, (i // 2) * 806))
z.save(ZOOM)
if STILL: sys.exit()
OF, SEC = 25, 24; CW, CH = TW * 2 + 6, TH * 2 + 6
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{CW}x{CH}', '-r', str(OF), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(OF * SEC):
    c = Image.new('RGB', (CW, CH)); live = F[int(i / OF * FPS) % len(F)]
    for k, (n, o) in enumerate(OPTS): c.paste(tile(frame(i / OF, o, live), n), ((k % 2) * (TW + 6), (k // 2) * (TH + 6)))
    ff.stdin.write(np.asarray(c).tobytes())
ff.stdin.close(); ff.wait()
