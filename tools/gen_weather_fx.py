# Minimap weather art (user Dec 2 08:33-08:38, mockup mock/weather.py):
# fx_dot (soft round dot), fx_streak (soft vertical line, for raindrops and
# sand), and the badges that join the sun/moon button: ico_wx_rain (cloud),
# ico_wx_snow (flake), ico_wx_sand (dust lines). White art is tinted in game.
import struct, math, numpy as np
from PIL import Image, ImageDraw
M = '/home/claude/aether-suite/AetherHub/Media/'
def write(n, a):
    h, w = a.shape[:2]
    with open(M + n + '.tga', 'wb') as f:
        f.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8))
        f.write(a[::-1][..., [2, 1, 0, 3]].tobytes())
yy, xx = np.mgrid[0:64, 0:64]
d = np.hypot(xx - 31.5, yy - 31.5) / 31.5
dot = np.zeros((64, 64, 4), np.uint8); dot[..., :3] = 255; dot[..., 3] = (np.clip(1 - d, 0, 1) ** 1.3 * 255).astype(np.uint8)
write('fx_dot', dot)
yy, xx = np.mgrid[0:128, 0:16]
across = np.clip(1 - np.abs(xx - 7.5) / 7.5, 0, 1) ** 1.2
along = np.clip(np.minimum(yy, 127 - yy) / 20, 0, 1)
st = np.zeros((128, 16, 4), np.uint8); st[..., :3] = 255; st[..., 3] = (across * along * 255).astype(np.uint8)
write('fx_streak', st)
S = 4; N = 32 * S; c = 16
def canvas(): return Image.new('RGBA', (N, N), (0, 0, 0, 0))
NAVY = (10, 20, 42, 255)
im = canvas(); dr = ImageDraw.Draw(im)
for cx, cy, r in ((-6, 1, 7), (2, -4, 8.5), (9, 2, 6.5)):
    dr.ellipse([(c - 1.5 + cx - r) * S, (c + 1.75 + cy - r) * S, (c - 1.5 + cx + r) * S, (c + 1.75 + cy + r) * S], fill=NAVY)
for cx, cy, r in ((-6, 1, 5.6), (2, -4, 7), (9, 2, 5)):
    dr.ellipse([(c - 1.5 + cx - r) * S, (c + 1.75 + cy - r) * S, (c - 1.5 + cx + r) * S, (c + 1.75 + cy + r) * S], fill=(200, 222, 245, 255))
write('ico_wx_rain', np.asarray(im.resize((64, 64), Image.LANCZOS)))
im = canvas(); dr = ImageDraw.Draw(im)
dr.ellipse([(c - 11) * S, (c - 11) * S, (c + 11) * S, (c + 11) * S], fill=NAVY)
for k in range(3):
    a = k * math.pi / 3
    dr.line([((c - 8 * math.cos(a)) * S, (c - 8 * math.sin(a)) * S), ((c + 8 * math.cos(a)) * S, (c + 8 * math.sin(a)) * S)], fill=(240, 248, 255, 255), width=2 * S)
write('ico_wx_snow', np.asarray(im.resize((64, 64), Image.LANCZOS)))
im = canvas(); dr = ImageDraw.Draw(im)
dr.ellipse([(c - 11) * S, (c - 11) * S, (c + 11) * S, (c + 11) * S], fill=NAVY)
for k, y in enumerate((-4.5, 0, 4.5)):
    dr.line([((c - 8 + 1.5 * k) * S, (c + y) * S), ((c + 8 - 1.5 * k) * S, (c + y) * S)], fill=(240, 200, 140, 255), width=2 * S)
write('ico_wx_sand', np.asarray(im.resize((64, 64), Image.LANCZOS)))
print('ok')
