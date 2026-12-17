# Billows on a normal cast (user Dec 17 11:08: "I love the way the interrupt
# bar billows. We should have something similar on skill/spell cast, the
# billowing moving in the direction of the cast"). The interrupt's round puff
# sprites (cast_billow1/2), lit in the cast's color, born at the head as it
# moves. Game-doable: a small pool of puff textures, each placed from the
# head's spot when it's born (the head's x comes from the cast's own elapsed
# time, as the flares do), then moved, sized, turned and faded each frame.
#   Now  as in game (Frames 1.19.9)
#   A    bow wave: puffs burst out just ahead of the head, roll forward,
#        then fall behind and darken into smoke
#   B    wake: puffs bloom at the head and roll gently forward in its trail,
#        cooling to dark smoke along the burned part
#   C    rolling crest: a churning ball of billows rides with the head,
#        shedding smoke behind it
# Background: the user's own screenshot (WoWScrnShot_121626_120917, Stormwind,
# Sauce's frame), same layout and scale as the earlier cast mocks.
import os, sys, math, subprocess
SHOT_PATH = os.environ.get('SHOT', '/mnt/user-data/uploads/Screenshots/WoWScrnShot_121626_120917.jpg')
src = open('/home/claude/aether-suite/mock/castbar_ingame_preview.py').read().split("def frame(")[0]
src = src.replace("'/mnt/user-data/uploads/526336c3-image.png'", repr(SHOT_PATH))
s2 = open('/home/claude/aether-suite/mock/castbar_smoke.py').read().split("ROWS = [")[0]
s2 = s2.split("_roof = Image.open")[0] + "_place" + s2.split("BG = np.where(_above[..., None], _roof[:H], BG)\n_place", 1)[1]
s2 = s2.replace("exec(open('/home/claude/aether-suite/mock/castbar_ingame_preview.py').read().split(\"def frame(\")[0])", "exec(src)")
exec(s2)
from PIL import Image as _I, ImageDraw
B1, B2 = art('cast_billow1'), art('cast_billow2')
_rot = {}
def rot(a, deg):
    k = (id(a), int(round(deg / 5)) % 72)
    if k not in _rot:
        _rot[k] = np.array(_I.fromarray((a * 255).astype(np.uint8)).rotate(k[1] * 5, _I.BILINEAR)).astype(np.float32) / 255
    return _rot[k]
def puff(a, x, y, s, deg): return place(rot(a, deg), x - s / 2, y - s / 2, s, s)
DUR, GAP = 3.0, 0.5
GOLD = np.array((1, 0.69, 0)); AMBER = np.array((0.95, 0.47, 0.04)); DARK = np.array((0.02, 0.027, 0.05))
DT = 0.09                                  # a new puff every 0.09 s (about 11 alive at once)
def headx(k): return X0 + W0 * min(1, max(0, k) / DUR)

def billow(kind, k, t, img):
    """k: time since the cast began (keeps going past the end so the last puffs finish)."""
    c = GOLD; hot = c + (1 - c) * 0.4
    smokes, lits = [], []
    L = {'A': 0.95, 'B': 0.9, 'C': 0.8}[kind]
    j0 = max(0, int((k - L) / DT)); j1 = int(min(k, DUR) / DT)
    for j in range(j0, j1 + 1):
        tb = j * DT; a = k - tb
        if a < 0 or a > L or tb > DUR: continue
        xb = headx(tb); d = 1 if j % 2 == 0 else -1          # alternate: up, down
        q = a / L
        if kind == 'A':     # thrown ahead, then left behind
            x = xb + 110 * (1 - math.exp(-3 * a)) / 3
            s = 12 + 26 * min(1, a / 0.25) ** 0.7
            y = MID - d * 13 * (1 - math.exp(-2.5 * a))
        elif kind == 'B':   # blooms at the head, rolls gently forward
            x = xb + 4 + 16 * (1 - math.exp(-2 * a))
            s = 10 + 24 * min(1, a / 0.3) ** 0.7
            y = MID - d * 11 * (1 - math.exp(-2.2 * a)) - 4 * a
        else:               # rides with the head, then drops off behind it
            ride = max(0, 1 - a / 0.35)
            x = headx(tb + a * ride) + 6 * ride - 10 * a
            s = 12 + 20 * min(1, a / 0.3) ** 0.7 * (1 + 0.3 * q)
            y = MID - d * (5 + 9 * q) + 2.5 * math.sin(a * 12 + j)
        y += 1.2 * math.sin(t * 5 + j)
        deg = -d * a * 160 + j * 41                         # turning the way it rolls
        art_ = B1 if j % 2 else B2
        lit = math.exp(-a / (0.55 if kind != 'C' else 0.4))  # hot when born, cooling
        fade = (1 - q ** 1.5)
        if q > 0.3:
            smokes.append((puff(art_, x - 2, y - 2, s * 1.2, deg + 30), min(1, (q - 0.3) / 0.25) * fade))
        lits.append((puff(art_, x, y, s, deg), puff(B2 if j % 2 else B1, x + 0.1 * s, y - 0.05 * s, s * 0.7, -deg), lit, fade))
    for sm, sa in smokes:
        img = img * (1 - (sm * 0.9 * sa)[..., None]) + DARK * (sm * 0.8 * sa)[..., None]
    for o, core, lit, fade in lits:
        col = AMBER * lit + (DARK + (AMBER - DARK) * 0.25) * (1 - lit)   # ember orange, cooling to smoke
        img = img * (1 - (o * 0.85 * fade)[..., None]) + col * (o * 0.85 * fade)[..., None]
        if lit > 0.05:
            img = img * (1 - (core * 0.95 * lit * fade)[..., None]) + hot * (core * 0.95 * lit * fade)[..., None]
    return img

def strip(kind, t):
    k = t % (DUR + GAP)
    prog = min(1, k / DUR)
    if k > DUR + 0.25 and kind == 'now': return BG.copy()
    if k > DUR + 0.25:
        img = BG.copy()
    else:
        img = frame(prog, tuple(GOLD), t, 'B')
        if k > DUR: img = BG + (img - BG) * max(0, 1 - (k - DUR) / 0.25)
    if kind != 'now':
        img = billow(kind, k, t, img)
        if k <= DUR:                                      # the head stays on top
            h = headx(k)
            img = img + GOLD * (place(art('cast_head'), h - 17, MID - 13, 34, 26) * 0.45)[..., None]
            img = img + (GOLD + (1 - GOLD) * 0.85) * (place(art('cast_head'), h - 7.5, MID - 6.5, 15, 13) * 0.8)[..., None]
    return np.clip(img, 0, 1)

ROWSB = [('now', 'Now'), ('A', 'A: bow wave'), ('B', 'B: wake'), ('C', 'C: rolling crest')]
Y0C, Y1C, X0C = 0, 150, 150
def compose(t, zoom=False):
    tiles = []
    for kk, title in ROWSB:
        im = _I.fromarray((strip(kk, t)[Y0C:Y1C, X0C:] * 255).astype(np.uint8))
        if zoom: im = im.resize((im.width * 2, im.height * 2), _I.LANCZOS)
        d = ImageDraw.Draw(im)
        d.text((8, 4), title, font=CAPF, fill=(255, 176, 0), stroke_width=2, stroke_fill=(0, 0, 0))
        tiles.append(np.array(im))
    return np.vstack(tiles)
OUT = '/home/claude/mk/'
if os.environ.get('STILL'):
    _I.fromarray(np.vstack([compose(t) for t in (0.8, 1.9, 2.9)])).save(OUT + 'castbar_cast_billow.png')
    _I.fromarray(compose(1.9, True)).save(OUT + 'castbar_cast_billow_zoom.png'); sys.exit()
def render(path, times, zoom=False):
    f0 = compose(times[0], zoom)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (f0.shape[1], f0.shape[0]), '-r', '30', '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for tt in times: p.stdin.write(compose(tt, zoom).tobytes())
    p.stdin.close(); p.wait()
render(OUT + 'castbar_cast_billow.mp4', [i / 30 for i in range(int(30 * (DUR + GAP) * 2))])
render(OUT + 'castbar_cast_billow_zoom_slow.mp4', [0.9 + i / 30 * 0.35 for i in range(30 * 6)], True)
print('ok')
