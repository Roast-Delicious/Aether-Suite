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
for i in range(FPS * SECS):
    t = i / FPS
    a, b = frame(t, 1.0), frame(t, 1.25)
    out = Image.new('RGB', (a.width * 2 + 30, a.height + 50), (10, 11, 14)); dr = ImageDraw.Draw(out)
    out.paste(a.convert('RGB'), (10, 50)); out.paste(b.convert('RGB'), (a.width + 20, 50))
    dr.text((20, 12), "Now", font=F(24, 'SemiBold'), fill=GOLD)
    dr.text((a.width + 30, 12), "25% faster", font=F(24, 'SemiBold'), fill=GOLD)
    out.save('%s/f%03d.png' % (d, i))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', d + '/f%03d.png', '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2',
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', '/home/claude/mk/mist_speed_compare.mp4'], check=True)
print('ok')
