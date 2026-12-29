# The breath bubble's start, dimmer (user Dec 29 04:48: "I think the bubble
# starting point is a bit too bright"). Draws the addon's own calls and art on
# his screenshot. Only a full breath changes: every version ends where 1.31.1
# does (k = 1).   usage: breath_dim.py <his 2560x1600 screenshot> <out.png>
import sys, os; sys.path.insert(0, '/home/claude/tools')
import numpy as np, cv2; from PIL import Image, ImageDraw, ImageFont
SHOT, OUT = sys.argv[1:3]; sys.argv = ['x']
import skins_breath_test as T
import subprocess
SRC = subprocess.check_output(['git', '-C', T.B + 'AetherSkins', 'show', '671913c:AetherSkins/AetherSkins_Breath.lua'], text=True)      # 1.31.1
# name: sun, light, rays, halo, haze at a full breath
V = [('Now', None), ('A  Softer sun only', (.45, 1, .8, 1, .55)), ('B  Softer sun and water', (.42, .62, .5, .6, .5)), ('C  Deep water', (.30, .38, .32, .35, .4))]
def variant(p):
    s = SRC
    if p:
        sun, li, ray, halo, haze = p
        def r(a, b):
            nonlocal s; assert s.count(a) >= 1, a; s = s.replace(a, b)
        r('Color(v.sun, SUN, SUN_LOW, low, 1 - 0.55 * k)', 'Color(v.sun, SUN, SUN_LOW, low, %g + (0.45 - %g) * k)' % (sun, sun))
        r('Color(v.light, LIGHT, LIGHT_LOW, low, 1 - 0.62 * k)', 'Color(v.light, LIGHT, LIGHT_LOW, low, %g + (0.38 - %g) * k)' % (li, li))
        r('0.8 * (1 - 0.7 * k)', '(%g + (0.24 - %g) * k)' % (ray, ray))
        r('Color(v.glow, AIR, BLOOD, low);', 'Color(v.glow, AIR, BLOOD, low, %g + (1 - %g) * k);' % (halo, halo))
        r('min(1, (1 - p) * 3) * 0.9', 'min(1, (1 - p) * 3) * (%g + (0.9 - %g) * k)' % (haze, haze))
    return s
full = np.asarray(Image.open(SHOT).convert('RGB'), np.float32) / 255
CX, CY, S = 1280, 163, 1600 / 1066
clean = full.copy(); yy, xx = np.mgrid[0:1600, 0:2560]; w = np.clip((86 - np.hypot(xx - CX, yy - CY)) / 14, 0, 1)[..., None]
clean = clean * (1 - w) + np.roll(full, 190, 1) * w                       # his water, without the bubble
def shot(z, wu, hu):
    a, b = int(wu * S), int(hu * S); q = clean[CY - b // 2:CY - b // 2 + b, CX - a // 2:CX - a // 2 + a]
    q = cv2.resize(q, (int(a * z), int(b * z)), interpolation=cv2.INTER_CUBIC).copy()
    return (T.draw(q, 1705.6 / 2, 1066 - 109, q.shape[1], q.shape[0], S * z) * 255 + .5).astype(np.uint8)
F = lambda n: ImageFont.truetype(T.B + 'AetherHub/Media/Fonts/FiraSans-SemiBold.ttf', n)
rows, real = [], []
for name, p in V:
    T.x('E("MIRROR_TIMER_STOP", "BREATH"); RUN(10, .1); MARK = #ALL'); T.x(variant(p))
    T.x('EV = ALL[MARK + 1]; E("PLAYER_LOGIN"); H = ALL[MARK + 2]'); T.start('BREATH', 60000, 60000, 'Breath'); T.x('T(1)')
    cells = []
    for f in (55, 40, 25, 8):
        T.x('MS.BREATH = %d; RUN(90, 1/30)' % (f * 1000)); cells.append(shot(2.7, 82, 82))
        if f == 55:
            r_ = shot(1, 210, 100); real.append(r_); g_ = r_[75 - 45:75 + 45, 157 - 45:157 + 45] / 255 @ [.2126, .7152, .0722]
            print(name, 'mean %.2f  near-white share %.0f%%' % (g_.mean(), 100 * (g_ > .8).mean()))
    row = np.hstack(cells); lab = Image.new('RGB', (row.shape[1], 40), (10, 18, 32)); ImageDraw.Draw(lab).text((12, 20), name, (255, 176, 0), F(24), anchor='lm'); rows += [np.asarray(lab), row]
W = rows[0].shape[1]; head = Image.new('RGB', (W, 34), (10, 18, 32)); d = ImageDraw.Draw(head)
for i, t in enumerate(('0:55', '0:40', '0:25', '0:08')): d.text((W / 4 * (i + .5), 17), t, (150, 190, 230), F(19), anchor='mm')
strip = np.hstack(real); strip = np.pad(strip, ((0, 0), (0, max(0, W - strip.shape[1])), (0, 0)))[:, :W]
foot = Image.new('RGB', (W, 40), (10, 18, 32)); ImageDraw.Draw(foot).text((12, 20), 'Actual size at 0:55:  Now, A, B, C', (150, 190, 230), F(19), anchor='lm')
Image.fromarray(np.vstack([np.asarray(head)] + rows + [np.asarray(foot), strip])).save(OUT)
