# The end of a cast (user Dec 15 21:00 clip, First Aid Kit x3 with Create
# All: "black smoke starts out great but ends badly"). Two faults: the smoke
# running ahead of the head is cut flat at the strip's far end (the smoke
# tiles stop at the strip's RIGHT), and when the next cast starts at once the
# whole bar of smoke vanishes in one frame.
#   Now       as in game
#   Proposed  the smoke runs past the end and fades there; a finished cast's
#             smoke breaks into dark puffs that rise and drift off (0.9 s),
#             over the next cast if it starts at once
src = open('/home/claude/aether-suite/mock/castbar_smoke.py').read().split("ROWS = [")[0]
src = src.replace("reach = (xs <= head + 34)[None, :] * run", "reach = (xs <= head + 34)[None, :] * run * (1 if not CUTEND[0] else (xs <= X0 + W0)[None, :])")
src = src.replace("ramp = np.clip((xs - (head - 50)) / 50, 0, 1)[None, :] * (xs <= head)[None, :]",
    "ramp = RAMP(xs, head) if not CUTEND[0] else np.clip((xs - (head - 50)) / 50, 0, 1)[None, :] * (xs <= head)[None, :]")
def RAMP(xs, head):                     # the new flare mask: up over 3/4, tapering to 0 at the head
    rx = np.clip((xs - (head - 50)) / 50, 0, 1); rd = np.clip((1 - rx) / 0.25, 0, 1)
    return (np.minimum(rx / 0.75, 1) * rd * rd * (3 - 2 * rd) * (xs > head - 50) * (xs <= head))[None, :]
CUTEND = [False]
exec(src)
import os, sys, subprocess
from PIL import Image as _I
B1, B2 = art('cast_billow1'), art('cast_billow2')
_rot = {}
def rot(a, deg):
    k = (id(a), int(deg) % 360 // 5)
    if k not in _rot:
        _rot[k] = np.array(_I.fromarray((a * 255).astype(np.uint8)).rotate(k[1] * 5, _I.BILINEAR)).astype(np.float32) / 255
    return _rot[k]
def puff(a, x, y, s, deg): return place(rot(a, deg), x - s / 2, y - s / 2, s, s)
DUR = 3.0
DARK = np.array((0.02, 0.027, 0.05))
def strip(kind, t):
    n, k = divmod(t, DUR)
    prog = k / DUR
    CUTEND[0] = (kind == 'now')
    global BG
    bg0 = BG; img = BG.copy()
    name, tleft = 'First Aid Kit', DUR - k
    if kind == 'prop' and n > 0 and k < 0.9:          # the last cast's smoke rolls off (behind the new flame)
        age = k
        fade = 1 - age / 0.9
        for i in range(12):
            p = (2 * i + 1) / 24; x = X0 + p * W0
            d = 1 if i % 2 == 0 else -1
            s = 38 * (0.9 + 0.6 * age) * min(1, 0.45 + p * 1.2)          # small at the comet's tail
            y = MID - 14 * age ** 0.8 - d * 3 * age + 1.2 * math.sin(t * 4 + i)   # rising (screen up)
            a_ = puff(B1 if i % 2 else B2, x + d * 4 * age, y, s, i * 47 + age * 60 * d)
            img = img * (1 - (a_ * 0.9 * fade ** 1.1)[..., None]) + DARK * (a_ * 0.9 * fade ** 1.1)[..., None]
        if age < 0.25:                                  # the finish flash at the far end
            fl = place(art('cast_head'), X0 + W0 - 17, MID - 13, 34, 26) * (1 - age / 0.25)
            img = img + np.array((1, 0.85, 0.5)) * (fl * 0.9)[..., None]
    BG = np.clip(img, 0, 1)
    img = frame(prog, (1, 0.69, 0), t, 'B')
    BG = bg0
    return np.clip(img, 0, 1), name, tleft
ROWSE = [('now', 'Now'), ('prop', 'Proposed')]
def compose(t):
    tiles = []
    for kk, title in ROWSE:
        img, name, tl = strip(kk, t)
        im = _I.fromarray((img[20:165, 120:] * 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        d.text((8, 4), title, font=CAPF, fill=(255, 176, 0), stroke_width=2, stroke_fill=(0, 0, 0))
        tiles.append(np.array(im))
    return np.vstack(tiles)
if os.environ.get('STILL'):
    _I.fromarray(np.vstack([compose(t) for t in (2.85, 3.1, 3.4, 3.7)])).save('/home/claude/mk/castbar_end.png'); sys.exit()
f0 = compose(0)
def render(path, times):
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (f0.shape[1], f0.shape[0]), '-r', '30', '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for tt in times: p.stdin.write(compose(tt).tobytes())
    p.stdin.close(); p.wait()
render('/home/claude/mk/castbar_end.mp4', [i / 30 for i in range(int(30 * DUR * 3))])
render('/home/claude/mk/castbar_end_slow.mp4', [DUR - 0.6 + i / 30 * 0.3 for i in range(30 * 5)])
print('ok')
