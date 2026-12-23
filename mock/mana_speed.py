# Mana's out-of-combat speed (user Dec 23 07:15: "seems very slow. can we speed
# it up a bit?"): the shipped art on the user's own bar, five speeds at once.
#   python3 mock/mana_speed.py <clip> <out.mp4>
import sys, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(H, '..', 'AetherHub', 'Media')
FB = os.path.join(M, 'Fonts', 'FiraSans-Bold.ttf'); Z = 3; FPS = 30; SEC = 12
ROWS = [('Now', '12%', .12), ('A', '25%', .25), ('B', '40%', .40), ('C', '60%', .60), ('In a fight', '100%', 1.0)]
c = cv2.VideoCapture(sys.argv[1]); F = []
while True:
    ok, f = c.read()
    if not ok: break
    F.append(f[1040:1125, 780:1130])
F = np.array(F); base = F[0].copy(); y0, y1, x0, x1 = 56, 73, 108, 332
sub = F[:, y0:y1, x0:x1].astype(int); blue = ((sub[..., 0] - sub[..., 2]) > 38).mean(0) > .5
m = np.zeros(base.shape[:2], np.uint8); m[y0:y1, x0:x1] = blue * 255
h = cv2.convexHull(cv2.findNonZero(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)))); m[:] = 0; cv2.fillConvexPoly(m, h, 255)
bx, by, bw, bh = cv2.boundingRect(m); print('bar', bx, by, bw, bh)
big = cv2.resize(base, None, fx=Z, fy=Z, interpolation=cv2.INTER_CUBIC); mk = cv2.resize(m, (big.shape[1], big.shape[0]), interpolation=cv2.INTER_LINEAR)[..., None] / 255.
at = np.asarray(Image.open(os.path.join(M, 'liq_mana.tga')).convert('RGBA')); W, HH = bw * Z, bh * Z
cells = [cv2.resize(at[i // 8 * 16:i // 8 * 16 + 16, i % 8 * 256:i % 8 * 256 + 256, 2::-1], (W, HH), interpolation=cv2.INTER_CUBIC).astype(np.float32) for i in range(128)]
t = Image.new('RGBA', (big.shape[1], big.shape[0])); d = ImageDraw.Draw(t); f = ImageFont.truetype(FB, 32)
for x, s in ((402, '100%'), (828, '1515')): d.text((x, 175), s, font=f, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
tx = np.asarray(t); ta = tx[..., 3:] / 255.; tc = tx[..., 2::-1].astype(np.float32)
RH = 250; LW = 260; P = Image.new('RGB', (LW + big.shape[1], RH * len(ROWS)), (11, 14, 22)); d = ImageDraw.Draw(P)
for i, (a, b, _) in enumerate(ROWS): d.text((24, i * RH + 70), a, font=ImageFont.truetype(FB, 44), fill=(255, 176, 0)); d.text((24, i * RH + 126), b, font=ImageFont.truetype(FB, 32), fill=(220, 225, 235))
bg = np.asarray(P)[..., ::-1].copy(); S = bg.shape; S0 = (S[1] // 2 * 2, S[0] // 2 * 2)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (S[1], S[0]), '-r', str(FPS), '-i', '-', '-vf', 'crop=%d:%d' % S0, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-movflags', '+faststart', sys.argv[2]], stdin=subprocess.PIPE)
for n in range(FPS * SEC):
    o = bg.copy()
    for i, (_, _, sp) in enumerate(ROWS):
        pos = (n / FPS * sp / 8.93 % 1) * 128; k = int(pos); liq = cells[k] * (1 - pos + k) + cells[(k + 1) % 128] * (pos - k)
        im = big.astype(np.float32); L = im.copy(); L[by * Z:by * Z + HH, bx * Z:bx * Z + W] = liq
        im = im * (1 - mk) + L * mk; im = im * (1 - ta) + tc * ta; o[i * RH:i * RH + RH, LW:] = np.clip(im[:RH], 0, 255)
    p.stdin.write(o.tobytes())
p.stdin.close(); p.wait()
