"""Preview of the liquid bars AS BUILT (AetherFrames 1.26.0): composited from
the shipped atlases (AetherHub/Media/liq_*.tga) with the same logic as the
Lua (THR.LQ in AetherFrames.lua): flipbook pairs, the ending mask anchored
18 px past the fill's edge, the blood's surface picked from 15 tilts x 8
waves by the spring, drops off the value end on a hit, rage's fireball,
energy's bolts and tick strike, crisp numbers and coin badges.
1 UI unit = 1 screen pixel here (the user's clip)."""
import numpy as np, subprocess, sys, math, random
from PIL import Image, ImageDraw, ImageFont
import cv2
sys.path.insert(0, '/home/claude/aether-suite/mock')
import frames_crisp as FC, frames_liquid as FL, frames_resources as R
BOX = FL.BOX; FPS = FL.FPS; NFR = FL.NFR
MED = '/home/claude/aether-suite/AetherHub/Media/'
def tga(n): return np.array(Image.open(MED + n + '.tga').convert('RGBA')).astype(np.float32)
ART = {'full': ('liq_blood_full', 17, 0.57), 'blood': ('liq_blood', 85, 2.83), 'mana': ('liq_mana', 128, 8.93), 'rage': ('liq_rage', 48, 1.6),
       'energy': ('liq_energy', 64, 2.0), 'focus': ('liq_focus', 64, 6.0)}
ATL = {k: tga(v[0]) for k, v in ART.items()}
BOLTS, BIG, GLASS, RIM, DROP, BALL = tga('liq_bolts'), tga('liq_bolt_big'), tga('liq_glass'), tga('liq_rim'), tga('liq_drop'), tga('liq_fireball')
ENDS = [tga('liq_end_%02d' % k)[..., 3] / 255 for k in range(32)]
ENDH = tga('liq_endh')[..., 3] / 255
def cell(atl, i):
    k, r = i % 8, i // 8; return atl[r * 16:(r + 1) * 16, k * 256:(k + 1) * 256]
def fit(img, w, h): return cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA if img.shape[1] > w else cv2.INTER_LINEAR)
def over(dst, src_rgba, alpha=1.0):
    a = src_rgba[..., 3:4] / 255 * alpha; return dst * (1 - a) + src_rgba[..., :3] * a

class Bar:
    def __init__(s, kind, seed): s.kind = kind; s.s = 0.0; s.v = 0.0; s.seed = seed; s.hit = None; s.spray = None; s.last = None; s.ball = None; s.tick = None; s.prev = None; s.flow = 0.0; s.wclock = 0.0; s.flast = None; s.xs = 0.0; s.xv = 0.0; s.speed = None; s.mflow = 0.0; s.mlast = None; s.pos = 8.5; s.mode = None; s.restT = 0.0; s.out = 1.4; s.full = True; s.fullA = 1.0; s.healAt = None

def draw_bar(B, w, h, fill_px, t, rev, now):
    """the bar's pixels (h x w RGB) over the empty track, as the Lua draws them"""
    base = np.zeros((h, w, 3), np.float32) + np.array(FC.EMPTY, np.float32)
    k, n, loop = ART[B.kind][0], ART[B.kind][1], ART[B.kind][2]
    def alive():
        age = now - B.hit if B.hit is not None else 9
        return 0.0 if age >= 3 else (1 - age / 3) ** 2
    if B.kind == 'blood':                                  # 1.26.1: the tube in order (LQ.Blood)
        fdt = min(0.05, now - (B.flast if B.flast is not None else now)); B.flast = now
        if B.mode == 'out':
            B.pos += fdt * 30 * B.out
            if B.pos >= 65: B.pos, B.mode = 65.0, 'back'
        elif B.mode == 'back':
            B.pos -= fdt * 30 * 1.8
            if B.pos <= 16: B.pos, B.mode, B.restT = 16.0, None, math.pi
        else:
            heal = max(0.0, 1.2 - (now - B.healAt)) if B.healAt is not None else 0.0
            B.restT += fdt * (1 + 3 * heal); B.pos = 8.5 + 7.5 * math.sin(B.restT * 0.5)
        want = 1.0 if (B.full and B.mode is None) else 0.0
        if want > B.fullA: B.fullA = min(1.0, B.fullA + fdt / 0.8)
        elif want < B.fullA: B.fullA = max(0.0, B.fullA - fdt / 0.12)
        t_tex = None
    elif B.kind == 'mana':                                  # 1.26.1: drifts out of combat (first 4 s here), flows in it
        mdt = min(0.05, now - (B.mlast if B.mlast is not None else now)); B.mlast = now
        want = 1.0 if t >= 4.0 else 0.12
        B.speed = want if B.speed is None else B.speed + (want - B.speed) * min(1, mdt * 1.5)
        B.mflow += mdt * B.speed; t_tex = B.mflow
    else:
        t_tex = t
    if t_tex is None: f0 = min(n - 2, int(B.pos)); pos = B.pos
    else: pos = (t_tex / loop % 1) * n; f0 = int(pos)
    A = fit(cell(ATL[B.kind], f0), w, h); Bn = fit(cell(ATL[B.kind], (f0 + 1) % n), w, h)
    liq = A[..., :3] * (1 - (pos - f0)) + Bn[..., :3] * (pos - f0)
    if B.kind == 'blood' and B.fullA > 0:                  # the full bright bar over the vial
        fp = min(16.0, max(0.0, B.pos)); g0 = min(15, int(fp))
        FA = fit(cell(ATL['full'], g0), w, h)[..., :3]; FB = fit(cell(ATL['full'], g0 + 1), w, h)[..., :3]
        full = FA * (1 - (fp - g0)) + FB * (fp - g0)
        liq = liq * (1 - B.fullA) + full * B.fullA
    if B.kind == 'blood':                                  # the vial's struck end rides the value's edge
        sh = int(round(w - fill_px))
        if sh > 0: liq = np.concatenate([liq[:, sh:], np.zeros((h, sh, 3), np.float32)], 1)
    layer = np.dstack([liq, np.full((h, w), 255, np.float32)])
    if False:
        pass
    elif B.kind == 'energy':
        layer[..., :3] = over(layer[..., :3], fit(cell(BOLTS, int((t / 2.0 % 1) * 64)), w, h))
        dg = now - B.tick if B.tick is not None else 9
        if dg < 0.3: layer[..., :3] = over(layer[..., :3], fit(cell(BIG, B.bigc), w, h), math.exp(-dg * 9))
    px = 0.0
    if B.kind == 'blood':
        px = 0.0
    layer[..., :3] = over(layer[..., :3], fit(GLASS, w, h), 1.0 if B.kind == 'blood' else 0.6)
    if B.kind == 'rage':
        dg = now - B.ball if B.ball is not None else 9
        if dg < 0.6:
            prog = 1 - (1 - min(dg / 0.38, 1)) ** 3
            H = int(round(h * 1.7)); W = 2 * H
            fr = int(dg * 20) % 16; kk, rr = fr % 4, fr // 4
            ball = fit(BALL[rr * 64:(rr + 1) * 64, kk * 128:(kk + 1) * 128], W, H)
            off = -(1 - prog) * w + W * 0.275
            right = fill_px + off; x0 = int(round(right - W)); y0 = int(round(h / 2 - H / 2))
            al = 1 if dg < 0.38 else max(0, 1 - (dg - 0.38) / 0.22)
            canvas = np.zeros((h, w, 4), np.float32)
            for yy in range(H):
                ty = y0 + yy
                if 0 <= ty < h:
                    xs = slice(max(0, x0), min(w, x0 + W)); bs = slice(max(0, -x0), max(0, -x0) + (xs.stop - xs.start))
                    if xs.stop > xs.start: canvas[ty, xs] = ball[yy, bs]
            layer[..., :3] = over(layer[..., :3], canvas, al)
    # the ending mask: 256 wide, its right edge 18 px past the fill
    m = ENDH if B.kind == 'blood' else ENDS[int(t / 0.15) % 32]
    m = cv2.resize(m.astype(np.float32), (256, h), interpolation=cv2.INTER_AREA)
    start = int(round(fill_px + px + 18 - 256))
    mask = np.zeros((h, w), np.float32)
    for x in range(w):
        j = x - start
        if 0 <= j < 256: mask[:, x] = m[:, j]
    out = base * (1 - mask[..., None]) + layer[..., :3] * mask[..., None]
    if B.kind == 'blood':                                   # the glass end at the value, and the drops
        rim = fit(RIM, max(2, int(round(h / 2))), h); rx = int(round(fill_px + px)) - rim.shape[1]
        for x in range(rim.shape[1]):
            if 0 <= rx + x < w: out[:, rx + x] = over(out[:, rx + x][None], rim[:, x][None])[0]
        if B.spray:
            for p in B.spray:
                tt = now - B.hit - p['ts']
                if 0 <= tt < 0.75:
                    al = 1 - tt / 0.75; x = fill_px + px + p['x0'] + p['vx'] * tt; y = h / 2 + p['y0'] + p['vy'] * tt + 55 * tt * tt
                    sz = p['r'] * (0.6 + 0.4 * al)
                    yy_, xx_ = np.mgrid[0:h, 0:w].astype(np.float32) + .5
                    a = np.clip(1.25 - np.hypot(xx_ - x, yy_ - y) / (sz * 0.42 * 2), 0, 1) * al
                    out = out * (1 - a[..., None]) + np.array([255, 89, 74], np.float32) * a[..., None]
    if rev: out = out[:, ::-1]
    return np.clip(out, 0, 255).astype(np.uint8)

def hit(B, now, h):
    if B.hit is not None and now - B.hit < 0.15: return
    B.hit = now; B.full = False
    if B.mode != 'out': B.mode = 'out'; B.pos = max(B.pos, 16.0)
    rnd = random.Random(int(now * 100))
    B.spray = [dict(ts=rnd.random() * 0.06, x0=-(0.5 + rnd.random() * 2), y0=(rnd.random() - 0.5) * h * 0.5,
                    vx=40 + rnd.random() * 110, vy=-(6 + rnd.random() * 20), r=(2.2 + rnd.random() * 1.2) * h / 14) for _ in range(10)]

def render(name, power):
    full = FC.load()
    base = np.array(FC.coins(Image.fromarray(FC.clear_text(full)).crop(BOX)))
    h_, w_ = base.shape[:2]
    yy, xx = np.mgrid[0:h_, 0:w_]
    meds = [np.hypot(xx + BOX[0] + .5 - bx, yy + BOX[1] + .5 - by) < br for bx, by, br in ((892.5, 1083.5, 13.5), (931.5, 1196.5, 10.5))]
    src = full[BOX[1]:BOX[3], BOX[0]:BOX[2]]
    hsims = {bi: FL.simulate(ev, 70, 10) for bi, (idx, kind, mx, ev) in enumerate(FL.SCRIPT) if kind == 'hp'}
    pev = R.EVENTS.get(power, FL.SCRIPT[1][3]); psim = FL.simulate(pev, 70, 10)
    bars = {bi: Bar('blood', bi * 1.7) for bi in hsims}; pbar = Bar(power, 3.4)
    Z = 3; ZC = (40, 20, 340, 240); zw, zh = (ZC[2] - ZC[0]) * Z, (ZC[3] - ZC[1]) * Z
    enc = lambda path, Wd, Hd: subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{Wd}x{Hd}', '-r', str(FPS), '-i', '-',
                                                 '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    E1 = enc(f'/home/claude/blood/{name}_zoom.mp4', zw + 20, zh + 46); E2 = enc(f'/home/claude/blood/{name}_actual.mp4', w_ + 20, h_ + 46)
    F = ImageFont.truetype(FC.FIRA % 'SemiBold', 18)
    lab = globals().get('power_label') or 'AS BUILT: blood states (full bar / hit / vial / heal) + %s' % power
    l1 = Image.new('RGB', (zw + 20, zh + 46), (20, 20, 24)); ImageDraw.Draw(l1).text((10, 10), lab + '  (3x)', fill=(240, 220, 150), font=F)
    l2 = Image.new('RGB', (w_ + 20, h_ + 46), (20, 20, 24)); ImageDraw.Draw(l2).text((10, 10), lab + '  (actual size)', fill=(240, 220, 150), font=F)
    l1, l2 = np.array(l1), np.array(l2)
    # two loops so the springs settle, record the second
    for rep in range(2):
        for i in range(NFR):
            t = i / FPS; now = rep * NFR / FPS + t
            img = base.copy(); items = []
            for bi, (idx, kind, mx, ev) in enumerate(FL.SCRIPT):
                y0, y1, x0, x1, lt, rt, lx, rx, pct, rev, _c = FC.BARS[idx]
                cy = (y0 + y1 + 1) / 2 - BOX[1]; fs = 15 if y1 - y0 > 12 else 14
                bw, bh = x1 - x0 + 1, y1 - y0 + 1
                if kind == 'hp':
                    B = bars[bi]; v = FL.target(ev, t)
                    pv = getattr(B, 'pv', None)
                    if pv is not None and v > pv + 1e-6: B.healAt = now
                    if pv is None or abs(v - pv) > 1e-6: B.full = v >= 0.999
                    B.pv = v
                    for te, ve in ev:                                # a hit when the health drops
                        if abs(t - te) < 0.5 / FPS and ve < FL.target(ev, te - 0.01): hit(B, now, bh)
                    patch = draw_bar(B, bw, bh, hsims[bi][i][0] * bw, t, rev, now)
                elif idx == 1:
                    v = FL.target(pev, t); mx = 100 if power != 'mana' else 1370
                    if pbar.prev is not None and v > pbar.prev:
                        if power == 'rage': pbar.ball = now
                        if power == 'energy': pbar.tick = now; pbar.bigc = random.randint(0, 3)
                    pbar.prev = v
                    patch = draw_bar(pbar, bw, bh, psim[i][0] * bw, t, rev, now)
                else:
                    v = 0.0; mx = 0; patch = np.zeros((bh, bw, 3), np.uint8) + np.array(FC.EMPTY, np.uint8)
                img[y0 - BOX[1]:y1 + 1 - BOX[1], x0 - BOX[0]:x1 + 1 - BOX[0]] = patch
                pc, num = '%d%%' % round(v * 100), '%d' % round(v * mx)
                a, b = (num, pc) if rev else (pc, num)
                items += [(lx - BOX[0], cy, a, 'lm', fs), (rx - BOX[0], cy, b, 'rm', fs)]
            if rep == 0: continue
            for m in meds: img[m] = src[m]
            im = Image.fromarray(img).convert('RGBA'); im.alpha_composite(FL.text_layer((w_, h_), items)); im = np.array(im.convert('RGB'))
            c1, c2 = l1.copy(), l2.copy()
            c2[40:40 + h_, 10:10 + w_] = im
            c1[40:40 + zh, 10:10 + zw] = np.array(Image.fromarray(im[ZC[1]:ZC[3], ZC[0]:ZC[2]]).resize((zw, zh), Image.LANCZOS))
            E1.stdin.write(c1.tobytes()); E2.stdin.write(c2.tobytes())
    for E in (E1, E2): E.stdin.close(); E.wait()

if __name__ == '__main__':
    render('built126_6_' + sys.argv[1], sys.argv[1])
