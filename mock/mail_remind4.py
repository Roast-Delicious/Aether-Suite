# Mail reminder glow, take 4 (08:54): 75% and 50% of the minimap.
# Take 3 (08:51): starts big but see-through, and as it
# shrinks its strength comes up to today's level. Take 2 (user, Nov 30 08:48): the glow starts big and
# shrinks to its normal size, then fades. A: starts half the compass's width;
# B: a quarter of it. Take 1: (user, Nov 30 08:44-08:46): every 20 minutes while mail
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


from PIL import ImageDraw, ImageFont
OUT = '/home/claude/aether-suite/mock/out_mail_remind4'
FONT = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-Bold.ttf'
COMPASS = 279                    # the minimap ring's width in this capture, px
START_STRENGTH = 1.0            # the big glow is see-through (today's level is 2.4)
FPS = 30
IDLE, RISE, SHRINK, FADE, AFTER = 0.8, 0.15, 1.35, 0.6, 0.8
art = envelope(EW, EH, BLUE)
g0 = glow(art.size[0], art.size[1], 18)
def ease_out(u): return 1 - (1 - u) ** 3
def frame_at(t, start_w):
    end_w = g0.size[0]
    if t < IDLE: return None
    if t < IDLE + RISE: return start_w, (t - IDLE) / RISE, 0
    if t < IDLE + RISE + SHRINK:
        u = ease_out((t - IDLE - RISE) / SHRINK); return start_w + (end_w - start_w) * u, 1, u
    if t < IDLE + RISE + SHRINK + FADE: return end_w, (1 - (t - IDLE - RISE - SHRINK) / FADE) ** 1.5, 1
    return None
tmp = '/home/claude/vid/remind4'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
crop = (1728, 260, 2304, 560)
lab = ImageFont.truetype(FONT, 26)
opts = [("A  starts at 75% of the minimap", COMPASS * 0.75), ("B  starts at 50% of the minimap", COMPASS * 0.5)]
n = int((IDLE + RISE + SHRINK + FADE + AFTER) * FPS)
for i in range(n):
    t = i / FPS
    panels = []
    for name, sw in opts:
        frame = bg.copy().convert('RGBA')
        st = frame_at(t, max(sw, g0.size[0]))
        if st:
            w, a, u = st
            # see-through while big; today's strength (x2.4) once back to normal size
            strength = START_STRENGTH + (2.4 - START_STRENGTH) * u
            h = w * g0.size[1] / g0.size[0]
            g = g0.resize((int(w), int(h)), Image.LANCZOS)
            g.putalpha(g.getchannel('A').point(lambda v: min(255, int(v * a * strength))))
            frame.alpha_composite(g, (int(TARGET[0] - g.size[0] / 2), int(TARGET[1] - g.size[1] / 2)))
        frame.alpha_composite(art, (int(TARGET[0] - art.size[0] / 2), int(TARGET[1] - art.size[1] / 2)))
        p = frame.convert('RGB').crop(crop)
        ImageDraw.Draw(p).text((14, 262), name, font=lab, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
        panels.append(p)
    out = Image.new('RGB', (crop[2] - crop[0], 2 * (crop[3] - crop[1]) + 6), (24, 26, 32))
    out.paste(panels[0], (0, 0)); out.paste(panels[1], (0, crop[3] - crop[1] + 6))
    out.save('%s/f%04d.png' % (tmp, i))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', tmp + '/f%04d.png', '-vf', 'scale=1152:-2:flags=lanczos',
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'veryfast', OUT + '.mp4'], check=True)
Image.open(tmp + '/f%04d.png' % int((IDLE + RISE + 0.05) * FPS)).save(OUT + '_start.png')
print("ok", g0.size)
