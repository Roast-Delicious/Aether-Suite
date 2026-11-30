# Mail reminder glow (user, Nov 30 08:44-08:46): every 20 minutes while mail
# is unread, the resting envelope glows gold for 1.5 s, then fades.
# Same art as take 4 (08:38: the same gold glow flashes on landing, then fades)
# Based on take 3 (user, Nov 30 08:35): folds meet the flap cleanly, no
# dark halo, and a gold glow on arrival that fades out by the landing.
# Starts gold at 5x, turns blue during the flight (08:27).
import subprocess, os, math, shutil, sys
sys.path.insert(0, '/home/claude/aether-suite/tools')
from PIL import Image
from mail_art import envelope, glow, GOLD, BLUE
BG = '/home/claude/vid/bg_full_keep.png'
OUT = '/home/claude/aether-suite/mock/out_mail_fly4'
PX = 1.35
PILL_LEFT, PILL_MID = 2060, 424
EW, EH = 30 * PX, 20 * PX
TARGET = (PILL_LEFT - 4 * PX - EW / 2, PILL_MID)
bg = Image.open(BG).convert('RGB')
import numpy as np, cv2                                   # Blizzard's envelope out: inpaint it
_a = np.asarray(bg)[..., ::-1].copy(); _m = np.zeros(_a.shape[:2], np.uint8); _m[408:442, 2008:2054] = 255
bg = Image.fromarray(cv2.inpaint(_a, _m, 9, cv2.INPAINT_TELEA)[..., ::-1])
W, H = bg.size

OUT = '/home/claude/aether-suite/mock/out_mail_remind'
FPS = 30
IDLE, RISE, ON, FADE, AFTER = 0.8, 0.15, 1.35, 0.6, 0.8   # glow: 0.15 up + 1.35 held = 1.5 s, then fades
tmp = '/home/claude/vid/remind'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
art = envelope(EW, EH, BLUE)
pad = 18
g0 = glow(art.size[0], art.size[1], pad)
n = int((IDLE + RISE + ON + FADE + AFTER) * FPS)
for i in range(n):
    t = i / FPS
    if t < IDLE: gl = 0
    elif t < IDLE + RISE: gl = (t - IDLE) / RISE
    elif t < IDLE + RISE + ON: gl = 1
    elif t < IDLE + RISE + ON + FADE: gl = (1 - (t - IDLE - RISE - ON) / FADE) ** 1.5
    else: gl = 0
    frame = bg.copy().convert('RGBA')
    if gl > 0:
        g = g0.copy(); g.putalpha(g.getchannel('A').point(lambda a: min(255, int(a * gl * 2.4))))
        frame.alpha_composite(g, (int(TARGET[0] - g.size[0] / 2), int(TARGET[1] - g.size[1] / 2)))
    frame.alpha_composite(art, (int(TARGET[0] - art.size[0] / 2), int(TARGET[1] - art.size[1] / 2)))
    frame.convert('RGB').save('%s/f%04d.png' % (tmp, i))
for name, vf in (('', 'scale=1152:-2:flags=lanczos'), ('_close', 'crop=576:300:1728:300,scale=1152:-2:flags=lanczos')):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', tmp + '/f%04d.png', '-vf', vf,
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'veryfast', OUT + name + '.mp4'], check=True)
Image.open(tmp + '/f%04d.png' % int((IDLE + 0.8) * FPS)).crop((1728, 300, 2304, 600)).save(OUT + '_still.png')
print("ok")
