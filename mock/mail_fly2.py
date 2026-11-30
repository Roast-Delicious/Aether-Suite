# Mail fly-in mockup (user, Nov 30 08:19/08:25): a blue A1 envelope pops up
# above the middle of the screen, holds, flies in an arc to its spot left of
# the zone pill, and lands with a small pulse. Background: a frame of the
# user's 07:57 video (2304x1440, about 1.35 px per UI unit).
import subprocess, os, math, shutil
from PIL import Image, ImageDraw
BG = '/home/claude/vid/bg_full_keep.png'
OUT = '/home/claude/aether-suite/mock/out_mail_fly2'
S = 8
NAVY, BLUE, GOLD = (19, 38, 70, 255), (77, 166, 255, 255), (255, 176, 0, 255)
PX = 1.35                                   # px per UI unit in this capture
PILL_LEFT, PILL_MID = 2060, 424
EW, EH = 30 * PX, 20 * PX                   # resting size, 30x20 units
TARGET = (PILL_LEFT - 4 * PX - EW / 2, PILL_MID)

bg = Image.open(BG).convert('RGB')
bg.paste(bg.crop((1966, 404, 2010, 446)), (2010, 404))   # Blizzard's envelope out
bg.paste(bg.crop((1966, 404, 1972, 446)), (2054, 404))
W, H = bg.size

def envelope_art(w, h, BLUE=BLUE):
    """The A1 envelope (edge color BLUE), drawn at w x h px (supersampled)."""
    L = Image.new('RGBA', (int(w * S), int(h * S)), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    lw = max(1.6, h / 30 * 1.6) * S; r = h * S * 0.14
    x0, y0, x1, y1 = lw / 2, lw / 2, w * S - 1 - lw / 2, h * S - 1 - lw / 2
    d.rounded_rectangle((x0, y0, x1, y1), r, fill=NAVY, outline=BLUE, width=int(lw))
    bw, bh = x1 - x0, y1 - y0
    d.line((x0 + r * 0.5, y1 - r * 0.5, x0 + bw * 0.40, y0 + bh * 0.54), fill=BLUE, width=int(lw * 0.8))
    d.line((x1 - r * 0.5, y1 - r * 0.5, x0 + bw * 0.60, y0 + bh * 0.54), fill=BLUE, width=int(lw * 0.8))
    tri = [(x0 + lw * 0.6, y0 + lw * 0.6), (x1 - lw * 0.6, y0 + lw * 0.6), (x0 + bw / 2, y0 + bh * 0.62)]
    d.line(tri + [tri[0]], fill=BLUE, width=int(lw), joint="curve")
    return L
POPX = 5                                    # pop-up size: 5x the resting size (user, 08:27: larger)
BIG = envelope_art(EW * 5.5, EH * 5.5)      # drawn big once, scaled down per frame
BIGG = envelope_art(EW * 5.5, EH * 5.5, GOLD)   # starts gold, turns blue during the flight

def ease_out_back(t, k=1.7): t -= 1; return 1 + t * t * ((k + 1) * t + k)
def ease_in_out(t): return t * t * (3 - 2 * t)

FPS = 30
LEAD, POP, HOLD, FLY, LAND, REST = 0.5, 0.25, 0.55, 0.7, 0.22, 1.2
START = (W / 2, H * 0.38)
CTRL = ((START[0] + TARGET[0]) / 2 + 120, min(START[1], TARGET[1]) - 160)   # arc up and over
total = LEAD + POP + HOLD + FLY + LAND + REST
tmp = '/home/claude/vid/fly'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
n = int(total * FPS)
for i in range(n):
    t = i / FPS
    frame = bg.copy()
    pos, scale, alpha, mix = None, 1, 1, 1
    if t < LEAD: pos = None
    elif t < LEAD + POP:
        mix = 0; u = (t - LEAD) / POP; pos, scale, alpha = START, POPX * max(0.05, ease_out_back(u)), min(1, u * 2)
    elif t < LEAD + POP + HOLD: pos, scale, mix = START, POPX, 0
    elif t < LEAD + POP + HOLD + FLY:
        u = ease_in_out((t - LEAD - POP - HOLD) / FLY)
        pos = tuple((1 - u) ** 2 * START[k] + 2 * (1 - u) * u * CTRL[k] + u * u * TARGET[k] for k in (0, 1))
        scale = POPX + (1 - POPX) * u
        mix = min(1, max(0, (u - 0.15) / 0.7))   # gold -> blue over the middle of the flight
    elif t < LEAD + POP + HOLD + FLY + LAND:
        u = (t - LEAD - POP - HOLD - FLY) / LAND; pos, scale = TARGET, 1 + 0.25 * math.sin(u * math.pi)
    else: pos = TARGET
    if pos:
        w, h = max(2, int(EW * scale)), max(2, int(EH * scale))
        art = Image.blend(BIGG, BIG, mix).resize((w, h), Image.LANCZOS)
        if alpha < 1: art.putalpha(art.getchannel('A').point(lambda a: int(a * alpha)))
        frame.paste(art, (int(pos[0] - w / 2), int(pos[1] - h / 2)), art)
    frame.resize((1152, 720), Image.LANCZOS).save('%s/f%04d.png' % (tmp, i))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', tmp + '/f%04d.png',
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'veryfast', OUT + '.mp4'], check=True)
# a close-up of the landing, at full size
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', tmp + '/f%04d.png',
                '-vf', 'crop=288:150:864:150,scale=864:-2:flags=lanczos', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                '-crf', '18', '-preset', 'veryfast', OUT + '_landing.mp4'], check=True)
print(n, "frames")
