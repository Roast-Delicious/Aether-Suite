# Rain's clouds with more light and dark, and lightning in them (user Dec 30
# 14:55, clip 14-54-31, Valley of Honor: "they seem uniformly gray. it would be
# really cool if we could have a bit of lightning lighting up the clouds").
# Clouds come from the addon's real Lua and art; the background is the clip's
# own rain, just before its clouds came in.
# Usage: python3 -I mock/storm_lightning.py clip.mp4 flashdir out.mp4 sheet.png [still]
import sys, io, math, contextlib, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
clip, FD, OUT, SHEET = sys.argv[1:5]; STILL = len(sys.argv) > 5; ROOT = '/home/claude/aether-suite/'; M = ROOT + 'AetherHub/Media/'
def al(p): return np.asarray(Image.open(p).convert('RGBA'))[..., 3].astype(np.float32) / 255
X0, Y0, W, H = 1784, 0, 520, 420; CX, CY, R = 2135.3 - X0, 211.0 - Y0, 133.0
v = cv2.VideoCapture(clip); F = []
while True:
    ok, f = v.read()
    if not ok: break
    F.append(f[Y0:Y0 + H, X0:X0 + W, ::-1].astype(np.float32))
plate = np.median(np.stack(F[164:180]), 0); LIVE = F[170:500]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) + .5; px, py = (xx - CX) / R, (yy - CY) / R; r = np.hypot(px, py)
def disc(x, y, a): return np.clip(a - np.hypot(xx - x + X0, yy - y + Y0) + .5, 0, 1)
def pill(x0, y0, x1, y1): a = (y1 - y0) / 2; q = np.clip(xx + X0, x0 + a, x1 - a); return np.clip(a - np.hypot(xx + X0 - q, yy + Y0 - (y0 + y1) / 2) + .5, 0, 1)
btn = np.maximum.reduce([disc(2037, 113, 19.5), disc(2229, 113, 19.5), disc(2025, 297, 19), disc(2241, 127, 9), disc(2249, 129, 9)])
lab = np.maximum(pill(2079, 356, 2187, 385), pill(2039, 390, 2228, 418))
face = np.clip((r - 1) * R, 0, 1) * (1 - np.maximum(btn, lab)); inner = np.clip((1.036 - r) * R, 0, 1); keep = np.maximum.reduce([inner, btn, lab])[..., None]
src = open(ROOT + 'tools/skins_minimap_test.py').read().split("L.execute(CL + '.scripts.OnUpdate(' + CL + ', 10)')")[0]; g_ = {}
with contextlib.redirect_stdout(io.StringIO()): exec(src, g_)
L = g_['L']; RL = L.eval('Minimap.w') / 2
L.execute('AetherSkinsClouds.stormSeed = 3127')
READ = L.eval("""function() local o = {}
  for _, s in ipairs(AetherSkinsClouds.clouds or {}) do if s.up then local p = s.box.points[#s.box.points]; local w = {}
    for st = 0, 2 do local t = s.coats[st * 5]; w[st + 1] = t and t.on and t.a / 0.9 or 0 end
    o[#o + 1] = { s.n, p[4], p[5], s.box.w, s.cell, s.mirror and 1 or 0, w[1], w[2], w[3] } end
    s.box.points = { s.box.points[#s.box.points] } end
  return o end""")
def step(dt): L.execute('AetherSkinsClouds.wait = 0; AetherSkinsClouds.scripts.OnUpdate(AetherSkinsClouds, %r)' % dt)
A = [al(M + 'mm_storm_%d.tga' % s) for s in range(3)]; LT = [[al(M + 'mm_storm_%d_l%d.tga' % (s, k)) for k in (1, 2, 3, 4)] for s in range(3)]
FL = [[al(FD + '/mm_storm_f%d_%d.tga' % (k, s)) for s in (0, 1)] for k in (1, 2)]
def rnd(i, k): s = math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return s - math.floor(s)
class C:                                                     # one cloud, ready to paint
    def __init__(s, q):
        s.n, x, y, w, cell, mir, *s.ws = q; s.n = int(s.n); s.x, s.y, s.w = x / RL, -y / RL, w / RL; s.mir = mir > 0; s.cell = int(cell)
        W_ = s.w * R; s.m = (xx - (CX + s.x * R - W_ / 2)) / W_; s.v = (yy - (CY + s.y * R - W_ / 4)) / (W_ / 2); s.on = (s.m >= 0) & (s.m <= 1) & (s.v >= 0) & (s.v <= 1)
        if s.mir: s.m = 1 - s.m
        s.p = s.ws[0] + s.ws[1] + s.ws[2]
        p = 3 * s.ws[0] + 2 * s.ws[1] + s.ws[2] if s.ws[0] + s.ws[1] > .01 else s.ws[2]; p = min(3, p * 1.55)      # A: they fill out sooner, so there's a body to be dark
        s.old, s.new = s.ws, [max(0, p - 2), max(0, 1 - abs(p - 2)), min(p, max(0, 2 - p))]
    def q(s, T):
        h, w = T.shape; cu, cv_ = s.cell % 4, s.cell // 4
        return cv2.remap(T, ((cu + s.m) / 4 * w - .5).astype(np.float32), ((cv_ + s.v) / 2 * h - .5).astype(np.float32), cv2.INTER_LINEAR) * s.on * face
    def side(s, k): return {0: 2, 2: 0}.get(k, k) if s.mir else k
    def lw(s, an): return [max(0, 1 - abs((an - k * math.pi / 2 + math.pi) % (2 * math.pi) - math.pi) / (math.pi / 2)) for k in range(4)]
def over(im, c, a): return im * (1 - a[..., None]) + np.float32(c) * 255 * a[..., None]
def add(im, c, a): return im + np.float32(c) * 255 * a[..., None]
def now(im, c):
    c.ws = c.old
    lw = c.lw(math.atan2(-c.y, c.x))
    for st in (2, 1, 0):
        if c.ws[st] < .004: continue
        im = over(im, (.115, .125, .15), .9 * c.ws[st] * c.q(A[st]))
        for k in range(4):
            if lw[k] > .01: im = over(im, (.60, .63, .675), .95 * c.ws[st] * lw[k] * c.q(LT[st][c.side(k)]))
    return im
def deep(im, c):
    """dark bodies, silver tops: the light comes from above now, each cloud its own shade, and only the brightest part is lit"""
    c.ws = c.new
    t = rnd(c.n, 9); body = np.array([.030, .038, .058]) * (1 - t) + np.array([.085, .095, .120]) * t; rim = np.array([.60, .67, .78]) * (1 - t) + np.array([.90, .93, .97]) * t
    lw = c.lw(math.pi / 2 + (.55 if c.x < 0 else -.55))      # from above, a little from the map's side
    for st in (2, 1, 0):
        if c.ws[st] < .004: continue
        a = c.q(A[st]); im = over(im, body, .94 * c.ws[st] * a); l = sum(lw[k] * c.q(LT[st][c.side(k)]) for k in range(4) if lw[k] > .01)
        # in game: the lit art is remade with its middle tones sunk
        im = over(im, rim, c.ws[st] * np.clip(l * 1.12, 0, 1) ** 2.6)
    return im
ICE, CORE, FAR = (.62, .78, 1.0), (1, 1, 1), (.45, .62, .95)
def glow(im, c, k, e):
    for st in (0, 1):
        w = c.ws[st] + (.5 * c.ws[2] if st == 1 else 0)
        if w > .02: a = c.q(FL[k ^ (1 if c.mir else 0)][st]) * w * e; im = add(im, ICE, a * .95); im = add(im, CORE, a ** 3 * .7)
    return im
def catch(im, c, fx, fy, e):                                  # the clouds round it catch the light on the near side
    d = math.hypot(c.x - fx, c.y - fy); f = e * math.exp(-(d / .75) ** 2) * .55
    if f < .02: return im
    lw = c.lw(math.atan2(-(fy - c.y), fx - c.x))
    for st in (0, 1, 2):
        if c.ws[st] > .02:
            for k in range(4):
                if lw[k] > .01: im = add(im, FAR, f * c.ws[st] * lw[k] * c.q(LT[st][c.side(k)]))
    return im
def env(t):                                                   # a strike: flash, a dip, a second, a last long one
    e = 0
    for at, s, d in ((0, 1, .07), (.15, .55, .06), (.34, .85, .20)):
        u = t - at
        if u >= 0: e = max(e, s * min(1, u / .025) * math.exp(-max(0, u - .025) / d))
    return e
def bolt(seed, a, b, wob=.16):                                # the arrow's bolt: big bends, then small ones, with forks
    g = np.random.default_rng(seed)
    def frac(a, b, amp, lv):
        p = np.array([a, b], float)
        for z in range(lv):
            m = (p[1:] + p[:-1]) / 2; d = np.diff(p, axis=0); m += np.stack([d[:, 1], -d[:, 0]], 1) * g.normal(0, amp, (len(m), 1)).clip(-2 * amp, 2 * amp)
            q = np.empty((len(p) + len(m), 2)); q[::2] = p; q[1::2] = m; p = q
        return p
    a, b = np.array(a, float), np.array(b, float); main = frac(a, b, wob, 6); out = [(main, 1.0)]; L_ = np.hypot(*(b - a))
    for _ in range(5):
        j = int(g.integers(8, 50)); dr = main[j + 6] - main[j - 6]; an = math.atan2(dr[1], dr[0]) + g.choice([-1, 1]) * g.uniform(.4, 1.0); ln = L_ * g.uniform(.15, .38)
        fk = frac(main[j], main[j] + ln * np.array([math.cos(an), math.sin(an)]), .16, 4); out.append((fk, .5))
    return out
def draw_bolt(im, paths, e, grow):
    S = 4; core = np.zeros((H * S, W * S), np.uint8)
    for p, w in paths:
        n = max(2, int(len(p) * min(1, grow))); q = np.int32(np.round((p[:n] * R + [CX, CY]) * S * 16)); cv2.polylines(core, [q], False, int(255 * (.45 + .55 * w)), max(1, round((1.5 if w == 1 else .8) * S * .8)), cv2.LINE_AA, 4)
    core = cv2.resize(core, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 * face
    im = add(over(im, (.10, .16, .32), np.clip(cv2.GaussianBlur(core, (0, 0), 6) * 2.2 * e, 0, .6)), (.35, .60, 1), cv2.GaussianBlur(core, (0, 0), 5) * 1.6 * e); im = add(im, ICE, cv2.GaussianBlur(core, (0, 0), 1.6) * .9 * e); return over(im, (.93, .97, 1), np.clip(core * 1.5 * e, 0, 1))
# strikes for the mock, closer together than in game: (when, left or right, which end, with a bolt)
STRIKES = [(1.0, 1, 0, 1), (4.2, -1, 1, 0), (7.0, -1, 0, 1), (10.4, 1, 1, 0), (13.2, 1, 0, 1), (16.6, -1, 0, 1), (19.6, 1, 1, 0), (22.0, -1, 1, 1)]
CHOSEN = {}
def pick(i, cl):
    if i not in CHOSEN:
        _, sd, k, b = STRIKES[i]; c = [c for c in cl if c.x * sd > .75 and c.x * sd < 1.45 and c.p > .6 and c.ws[0] + c.ws[1] > .5] or [c for c in cl if c.p > .5]
        c = max(c, key=lambda c: c.ws[0] * 2 + c.ws[1] - 1.5 * abs(abs(c.x) - 1.12)); # the end that's clear of the map
        out = [math.hypot(c.x + o * c.w, c.y) for o in (-.16, .14)]; CHOSEN[i] = (c.n, 0 if out[0] > out[1] else 1)
    return CHOSEN[i]
def scene(mode, t, cl, live):
    im = plate * (1 - keep) + live * keep
    hit = None
    if mode >= 2:
        for i, (at, sd, k, b) in enumerate(STRIKES):
            if 0 <= t - at < 1.2:
                n, k = pick(i, cl); c = next((c for c in cl if c.n == n), None)
                if c: hit = (i, c, k, env(t - at), t - at, b)
    for c in cl: im = (now if mode == 0 else deep)(im, c)
    if hit:
        i, c, k, e, u, b = hit; fx, fy = c.x + (-.16 if k == 0 else .14) * c.w, c.y
        for o in cl: im = glow(im, o, k, e) if o is c else catch(im, o, fx, fy, e)
        if mode == 3 and b and u < .62:
            sd = 1 if c.x > 0 else -1; g = rnd(i, 3); z = (fx + sd * (.02 + .06 * g), fy + .62 + .16 * g) if fy < .25 else (fx + sd * .42, fy - .30)
            im = draw_bolt(im, bolt(70 + i, (fx, fy + .02), z), e, u / .05 if u < .15 else 9)
    return (im * (1 - keep) + np.minimum(im, 999) * keep).clip(0, 255) if True else im
NAMES = ['Now', 'A   More light and dark', 'B   A, plus lightning inside the clouds', 'C   B, plus bolts now and then']
font = ImageFont.truetype(M + 'Fonts/FiraSans-Bold.ttf', 23); S_ = 1.6; TW, TH = int(W * S_) // 2 * 2, int(H * S_) // 2 * 2
def tile(im, name):
    t = Image.fromarray(im.astype(np.uint8)).resize((TW, TH), Image.LANCZOS); d = ImageDraw.Draw(t); d.rectangle((0, 0, d.textlength(name, font=font) + 22, 34), fill=(8, 16, 34)); d.text((10, 3), name, font=font, fill=(255, 176, 0)); return t
def grid(t, live): cl = [C(list(q.values())) for q in READ().values()]; g = Image.new('RGB', (TW * 2 + 6, TH * 2 + 6)); [g.paste(tile(scene(m, t, cl, live), NAMES[m]), (m % 2 * (TW + 6), m // 2 * (TH + 6))) for m in range(4)]; return g
if __name__ == '__main__':
    step(20.0); FPS = 30; SEC = 20; ff = None
    if not STILL: ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{TW*2+6}x{TH*2+6}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    for i in range(FPS * SEC):
        step(1 / FPS); t = i / FPS
        if STILL:
            if i in (31, 213, 297, 398): grid(t, LIVE[i % len(LIVE)]).save(SHEET.replace('.png', '_%d.png' % i))
            if i > 398: break
            continue
        g = grid(t, LIVE[int(t * 25.56) % len(LIVE)])
        if i == 213: g.save(SHEET)
        ff.stdin.write(np.asarray(g).tobytes())
    if ff: ff.stdin.close(); ff.wait()
