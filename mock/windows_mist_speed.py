# Mist speed (user Dec 15 10:43: "the fog is a bit too slow ... sped up by
# 25%"): today's drift next to 1.25x, side by side, real time.
import os, subprocess
from PIL import Image, ImageDraw
src = open('/home/claude/aether-suite/mock/windows_mist_anim.py').read().split('import os, subprocess')[0]
src = src.replace('ay.astype(int), ax.astype(int)', 'ay.astype(int) % N, ax.astype(int) % N').replace('by.astype(int), bx.astype(int)', 'by.astype(int) % N, bx.astype(int) % N')
exec(src)
d = '/home/claude/mk/mists'; os.makedirs(d, exist_ok=True)
FPS, SECS = 24, 12
def frame(t, speed):
    globals()['SPEED'] = speed
    globals()['mist'] = make_mist(t)
    return window('mist')
SPEEDS = [(1.0, "Now"), (1.25, "25% faster"), (2.0, "2x"), (3.0, "3x")]
for i in range(FPS * SECS):
    t = i / FPS
    fr = [frame(t, sp) for sp, _ in SPEEDS]
    w, h = fr[0].width, fr[0].height
    out = Image.new('RGB', (w * 2 + 30, (h + 50) * 2 + 10), (10, 11, 14)); dr = ImageDraw.Draw(out)
    for k, (im, (sp, lab)) in enumerate(zip(fr, SPEEDS)):
        x = 10 + (k % 2) * (w + 10); y = (k // 2) * (h + 60)
        out.paste(im.convert('RGB'), (x, y + 50))
        dr.text((x + 10, y + 12), lab, font=F(24, 'SemiBold'), fill=GOLD)
    out.save('%s/f%03d.png' % (d, i))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', d + '/f%03d.png', '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2',
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', '/home/claude/mk/mist_speeds.mp4'], check=True)
print('ok')
