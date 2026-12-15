# Flame cast strips colored by spell school (user Dec 15 15:38: "colored by
# type. show examples for diff hunter skills, a mage skill, and a warlock
# channeling skill"). Your frame from the user's screenshot, one row a spell;
# channels drain back toward the crest.
import os, sys, subprocess, numpy as np
os.environ['STYLE'] = 'flame'
sys.argv = sys.argv[:1] + ['-']
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'castbar_frames.py')).read().split("if __name__")[0])
from PIL import Image, ImageDraw, ImageFont
CAP = ImageFont.truetype(FD + 'SemiBold.ttf', 26)
ROWS = [  # who, spell, school, cast time, channel
    ('Hunter', 'Aimed Shot', 'physical', 3.0, False),
    ('Hunter', 'Volley', 'arcane', 6.0, True),
    ('Hunter', 'Scare Beast', 'nature', 1.5, False),
    ('Mage', 'Frostbolt', 'frost', 2.5, False),
    ('Warlock', 'Drain Life', 'shadow', 5.0, True),
]
CW = 780
def row_frame(t, who, spell, school, dur, chan):
    s = 0.5; img = BG.copy()
    loop = dur + 1.6
    tt = (t - s) % loop if t >= s else -1
    if 0 <= tt < dur:
        p = tt / dur; prog = 1 - p if chan else p
        img = bar(img, 'player', prog, 'cast', min(1, tt / 0.15), spell, '%.1f' % (dur - tt), t, school)
    elif tt >= dur and tt < dur + 0.5:
        img = bar(img, 'player', 0 if chan else 1, 'done', 1 - max(0, tt - dur - 0.15) / 0.35, spell, '', t, school)
    im = Image.fromarray(img[:, :CW].astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.text((CW - 14, 12), '%s  ·  %s  ·  %s%s' % (who, spell, school, ', channeled' if chan else ''), font=CAP, anchor='ra',
           fill=(255, 176, 0), stroke_width=3, stroke_fill=(0, 0, 0))
    return np.array(im)
def frame(t):
    return np.vstack([row_frame(t, *r) for r in ROWS])
out = '/home/claude/mk/castbar_schools.mp4'
f0 = frame(0)
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (f0.shape[1], f0.shape[0]), '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
for i in range(int(FPS * 8)): p.stdin.write(frame(i / FPS).tobytes())
p.stdin.close(); p.wait()
Image.fromarray(frame(1.7)).save('/home/claude/mk/castbar_schools.png'); print(out, f0.shape)
