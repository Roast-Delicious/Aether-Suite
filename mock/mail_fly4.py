# Mail fly-in, take 4 (08:38: the same gold glow flashes on landing, then fades)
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
POPX = 5
def ease_out_back(t, k=1.7): t -= 1; return 1 + t * t * ((k + 1) * t + k)
def ease_in_out(t): return t * t * (3 - 2 * t)
def lerp(a, b, u): return tuple(int(round(a[i] + (b[i] - a[i]) * u)) for i in range(4))
FPS = 30
LEAD, POP, HOLD, FLY, LAND, REST = 0.5, 0.25, 0.55, 0.7, 0.22, 1.2
FLASH = 0.7      # the landing glow fades over this long
START = (W / 2, H * 0.38)
CTRL = ((START[0] + TARGET[0]) / 2 + 120, min(START[1], TARGET[1]) - 160)
total = LEAD + POP + HOLD + FLY + LAND + REST
tmp = '/home/claude/vid/fly4'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
for i in range(int(total * FPS)):
    t = i / FPS
    frame = bg.copy().convert('RGBA')
    pos, scale, alpha, mix, gl = None, 1, 1, 1, 0
    if t < LEAD: pass
    elif t < LEAD + POP:
        u = (t - LEAD) / POP; pos, scale, alpha, mix, gl = START, POPX * max(0.05, ease_out_back(u)), min(1, u * 2), 0, min(1, u * 2)
    elif t < LEAD + POP + HOLD: pos, scale, mix, gl = START, POPX, 0, 1
    elif t < LEAD + POP + HOLD + FLY:
        raw = (t - LEAD - POP - HOLD) / FLY; u = ease_in_out(raw)
        pos = tuple((1 - u) ** 2 * START[k] + 2 * (1 - u) * u * CTRL[k] + u * u * TARGET[k] for k in (0, 1))
        scale = POPX + (1 - POPX) * u
        mix = min(1, max(0, (u - 0.15) / 0.7))
        gl = 1 - raw                       # the glow fades over the flight, gone on landing
    elif t < LEAD + POP + HOLD + FLY + LAND:
        u = (t - LEAD - POP - HOLD - FLY) / LAND; pos, scale = TARGET, 1 + 0.25 * math.sin(u * math.pi)
        gl = 1                              # flash: full glow the moment it lands
    else:
        pos = TARGET
        since = t - (LEAD + POP + HOLD + FLY + LAND)
        gl = max(0, 1 - since / FLASH) ** 1.5   # ... then fades
    if pos:
        w, h = max(2, EW * scale), max(2, EH * scale)
        art = envelope(w, h, lerp(GOLD, BLUE, mix))
        if gl > 0:
            pad = max(14, h * 0.45)
            g = glow(art.size[0], art.size[1], pad)
            g.putalpha(g.getchannel('A').point(lambda a: min(255, int(a * gl * alpha * (0.9 if scale > 1.5 else 1.6)))))
            frame.alpha_composite(g, (int(pos[0] - g.size[0] / 2), int(pos[1] - g.size[1] / 2)))
        if alpha < 1: art.putalpha(art.getchannel('A').point(lambda a: int(a * alpha)))
        frame.alpha_composite(art, (int(pos[0] - art.size[0] / 2), int(pos[1] - art.size[1] / 2)))
    frame.convert('RGB').resize((1152, 720), Image.LANCZOS).save('%s/f%04d.png' % (tmp, i))
for name, vf in (('', 'null'), ('_landing', 'crop=288:150:864:150,scale=864:-2:flags=lanczos')):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', tmp + '/f%04d.png', '-vf', vf,
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'veryfast', OUT + name + '.mp4'], check=True)
# a still of the envelope at its biggest, zoomed, to check the lines
f = Image.open(tmp + '/f%04d.png' % int((LEAD + POP + 0.2) * FPS))
f.crop((456, 200, 696, 340)).resize((960, 560), Image.LANCZOS).save(OUT + '_hold_zoom.png')
print("ok")
