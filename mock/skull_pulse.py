# The rare skull's blood star (M) heats up to the burning one (K) and back
# (user Dec 23 09:35). In game: two textures, the second one's alpha pulses.
#   python3 mock/skull_pulse.py <frame.png> <out.mp4>
import sys, os, math, subprocess, numpy as np, cv2
out = sys.argv[2]; sys.argv = [sys.argv[0], sys.argv[1]]
import skull_marks as S
from PIL import Image, ImageDraw, ImageFont
m, k = S.render('m1', .4, 2, 2, 2, 0, 3), S.render('r1', .4, 2, 2, 2, 0, 1)
W, HH = 760, 1130; FPS = 30; f, f2 = ImageFont.truetype(S.FB, 40), ImageFont.truetype(S.FB, 25)
cx0 = round((S.CX - 104) * S.Z); fw = S.A.shape[1] * S.Z - cx0; fh = S.A.shape[0] * S.Z; s = 640 / fw
def cell(im):
    c = Image.new('RGBA', (W, HH), (11, 14, 22, 255)); c.alpha_composite(im.resize((600, 600), Image.LANCZOS).crop((0, 60, 600, 540)), (80, 90))
    fr = S.place(im, 64, 2).crop((cx0, 0, cx0 + fw, fh)); sm = S.place(im, 64, 2).resize((round(S.A.shape[1] * 1.111), round(S.A.shape[0] * 1.111)), Image.LANCZOS)
    c.paste(fr.resize((640, round(fh * s)), Image.LANCZOS), (60, 590)); t = sm.crop((round((S.CX - 62) * 1.111), 0, sm.width, sm.height)); c.paste(t, (68, 590 + round(fh * s) - t.height - 8)); return np.asarray(c.convert('RGB'))[..., ::-1].copy()
a, b = cell(m), cell(k)
def text(t, u): p = Image.new('RGB', (W, 90), (11, 14, 22)); d = ImageDraw.Draw(p); d.text((60, 8), t, font=f, fill=(255, 176, 0)); d.text((60, 56), u, font=f2, fill=(205, 212, 226)); return np.asarray(p)[..., ::-1]
def breath(t): return (.5 - .5 * math.cos(2 * math.pi * t / 3)) ** 1.25
def heart(t):
    t %= 2.0; g = lambda c, w, h: h * math.exp(-((t - c) / w) ** 2) if t < c else h * math.exp(-((t - c) / (w * 2.2)) ** 2)
    return min(1, g(.25, .07, 1) + g(.62, .07, .75))
P = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (2 * W, HH), '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
T = [text('Slow burn', 'one long breath, every 3 seconds'), text('Heartbeat', 'two quick beats, then a rest, every 2 seconds')]
for n in range(FPS * 12):
    c = []
    for fn, tx in ((breath, T[0]), (heart, T[1])):
        g = fn(n / FPS); i = cv2.addWeighted(a, 1 - g, b, g, 0); i[:90] = tx; c.append(i)
    P.stdin.write(np.hstack(c).tobytes())
P.stdin.close(); P.wait()
