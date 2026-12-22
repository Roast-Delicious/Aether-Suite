"""Open options (user 21:05 "show me options"):
  focus   A with the mana bar's long ending / B with the rounded glossy end
  rage    with a fireball rolling from the full end to the new value
  combo   five blood-drop gems: A in a row under the target frame,
          B set into the target portrait's ring
"""
import numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/home/claude/aether-suite/mock')
import frames_crisp as FC, frames_liquid as FL, frames_slosh2 as S2, frames_blood_health as BH, frames_resources as R
BOX = FL.BOX; FPS = FL.FPS; NFR = FL.NFR
CP = [(0, 0), (0.5, 1), (1.2, 2), (1.9, 3), (2.6, 4), (3.3, 5), (4.6, 0), (5.4, 1), (6.1, 2), (6.8, 3), (7.6, 0)]
SS = 8                                                     # supersampling for the gems

def cp_at(t):
    n, since, fin = 0, 9.0, 9.0
    prev = 0
    for te, v in CP:
        if t >= te:
            if v > prev: since = t - te
            if v < prev: fin = t - te; fin_from = prev
            n, prev = v, v
    return n, since, fin, (locals().get('fin_from', 0))

def drop_mask(size, shape):
    """an upright blood drop (or a round gem) on a size x size canvas at SS"""
    S = size * SS; im = Image.new('L', (S, S), 0); d = ImageDraw.Draw(im)
    if shape == 'drop':
        r = S * 0.30; cx, cy = S / 2, S * 0.64
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
        d.polygon([(cx - r * 0.93, cy - r * 0.35), (cx, S * 0.06), (cx + r * 0.93, cy - r * 0.35)], fill=255)
    else:
        r = S * 0.36; d.ellipse((S / 2 - r, S / 2 - r, S / 2 + r, S / 2 + r), fill=255)
    return np.array(im).astype(np.float32) / 255

def gem(size, shape, filled, pop, t, k):
    """RGBA gem at size x size (supersampled then reduced)"""
    S = size * SS; m = drop_mask(size, shape)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    rim = np.clip(m - np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(2 * (SS // 2) + 1))).astype(np.float32) / 255, 0, 1)
    if filled > 0:
        shade = np.clip(1.15 - yy * 0.9 + 0.15 * np.sin(t * 2 + k), 0, 1)[..., None]
        col = np.array([70, 0, 4], np.float32) + (np.array([215, 20, 30], np.float32) - np.array([70, 0, 4], np.float32)) * shade
        hl = np.exp(-(((xx - 0.40) / 0.09) ** 2 + ((yy - 0.47) / 0.07) ** 2))[..., None]
        col = col + hl * (np.array([255, 225, 225], np.float32) - col) * 0.9
        col = col * filled + np.array([22, 12, 14], np.float32) * (1 - filled)
    else:
        col = np.broadcast_to(np.array([22, 12, 14], np.float32), (S, S, 3)).copy()
    col = col * (1 - rim[..., None] * 0.8) + np.array([140, 105, 60], np.float32) * rim[..., None] * 0.8   # a thin gold rim
    col = col + pop * np.array([255, 120, 100], np.float32)
    rgba = np.dstack([np.clip(col, 0, 255), np.clip(m, 0, 1) * 255]).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA').resize((size, size), Image.LANCZOS)

# positions in screen coordinates (the 2304x1440 shot)
CA = [(1215 + 17 * i, 1131) for i in range(5)]             # A: a row under the target frame
CB = []                                                    # B: set into the portrait's ring, lower left
for i in range(5):
    a = np.radians(184 - i * 16.5); CB.append((1459 + 41 * np.cos(a), 1085 + 41 * np.sin(a)))

def draw_combo(img, style, t):
    n, since, fin, ffrom = cp_at(t)
    im = Image.fromarray(img).convert('RGBA')
    pts, size, shape = (CA, 12, 'drop') if style == 'A' else (CB, 9, 'round')
    for k, (px, py) in enumerate(pts):
        filled = 1.0 if k < n else 0.0
        pop = 0.0; scale = 1.0
        if k == n - 1 and since < 0.25:                       # the newest one lands with a pop
            q = since / 0.25; scale = 1 + 0.45 * (1 - q) * np.cos(q * 3); pop = 0.5 * (1 - q)
        if fin < 0.35 and k < ffrom:                          # spent: they drain and flash
            q = fin / 0.35; filled = 1 - q; pop = 0.6 * (1 - q)
        sz = max(4, int(round(size * scale)))
        g = gem(sz, shape, filled, pop, t, k)
        im.alpha_composite(g, (int(round(px - BOX[0] - sz / 2)), int(round(py - BOX[1] - sz / 2))))
    return np.array(im.convert('RGB'))

def render(name, variants, ZC):
    full = FC.load()
    base = np.array(FC.coins(Image.fromarray(FC.clear_text(full)).crop(BOX)))
    hsims = {bi: S2.simulate(ev) for bi, (idx, kind, mx, ev) in enumerate(FL.SCRIPT) if kind == 'hp'}
    rsims = {k: FL.simulate(ev, 70, 10) for k, ev in R.EVENTS.items()}
    h, w = base.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    meds = [np.hypot(xx + BOX[0] + .5 - bx, yy + BOX[1] + .5 - by) < br for bx, by, br in ((892.5, 1083.5, 13.5), (931.5, 1196.5, 10.5))]
    src = full[BOX[1]:BOX[3], BOX[0]:BOX[2]]
    F = ImageFont.truetype(FC.FIRA % 'SemiBold', 18); F2 = ImageFont.truetype(FC.FIRA % 'SemiBold', 15)
    Z = 3; zw, zh = (ZC[2] - ZC[0]) * Z, (ZC[3] - ZC[1]) * Z
    nv = len(variants)
    ZW, ZH = zw + 20, nv * (zh + 34) + 10
    RW, RH = nv * (w + 10) + 10, h + 40
    enc = lambda path, Wd, Hd: subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', f'{Wd}x{Hd}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15',
        '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    E1 = enc(f'/home/claude/blood/{name}_zoom.mp4', ZW, ZH); E2 = enc(f'/home/claude/blood/{name}_actual.mp4', RW, RH)
    l1 = Image.new('RGB', (ZW, ZH), (20, 20, 24)); d1 = ImageDraw.Draw(l1)
    l2 = Image.new('RGB', (RW, RH), (20, 20, 24)); d2 = ImageDraw.Draw(l2)
    for j, v in enumerate(variants):
        d1.text((10, 8 + j * (zh + 34)), v['label'] + '  (3x)', fill=(240, 220, 150), font=F)
        d2.text((10 + j * (w + 10), 8), v['short'] + '  (actual size)', fill=(240, 220, 150), font=F2)
    l1, l2 = np.array(l1), np.array(l2)
    for i in range(NFR):
        t = i / FPS; c1, c2 = l1.copy(), l2.copy()
        for j, v in enumerate(variants):
            v['setup']()
            k = v['res']
            img = base.copy(); items = []
            for bi, (idx, kind, mx, ev) in enumerate(FL.SCRIPT):
                y0, y1, x0, x1, lt, rt, lx, rx, pct, rev, _c = FC.BARS[idx]
                cy = (y0 + y1 + 1) / 2 - BOX[1]; fs = 15 if y1 - y0 > 12 else 14
                bw, bh = x1 - x0 + 1, y1 - y0 + 1
                if kind == 'hp':
                    wall, s, live = hsims[bi][i]
                    patch = BH.bar_patch(bw, bh, rev, wall, s, live, t, kind, bi * 7, 'redclip'); val = FL.target(ev, t)
                elif idx == 1:
                    patch = R.DRAW[k](bw, bh, rsims[k][i][0], t, rev, R.EVENTS[k]); val = FL.target(R.EVENTS[k], t); mx = 100
                else:
                    patch = R.DRAW[k](bw, bh, 0.0, t, rev, R.EVENTS[k]); val = 0.0; mx = 0
                img[y0 - BOX[1]:y1 + 1 - BOX[1], x0 - BOX[0]:x1 + 1 - BOX[0]] = patch
                pc, num = '%d%%' % round(val * 100), '%d' % round(val * mx)
                a, b = (num, pc) if rev else (pc, num)
                items += [(lx - BOX[0], cy, a, 'lm', fs), (rx - BOX[0], cy, b, 'rm', fs)]
            for m in meds: img[m] = src[m]
            im = Image.fromarray(img).convert('RGBA'); im.alpha_composite(FL.text_layer((w, h), items)); im = np.array(im.convert('RGB'))
            if v.get('combo'): im = draw_combo(im, v['combo'], t)
            c2[32:32 + h, 10 + j * (w + 10):10 + j * (w + 10) + w] = im
            c1[36 + j * (zh + 34):36 + j * (zh + 34) + zh, 10:10 + zw] = np.array(Image.fromarray(im[ZC[1]:ZC[3], ZC[0]:ZC[2]]).resize((zw, zh), Image.LANCZOS))
        E1.stdin.write(c1.tobytes()); E2.stdin.write(c2.tobytes())
    for E in (E1, E2): E.stdin.close(); E.wait()

def sf(**kw):
    def f():
        for k, v in kw.items(): setattr(R, k, v)
    return f

if __name__ == '__main__':
    which = sys.argv[1]
    P = (40, 20, 340, 120)                                  # the player frame
    T = (395, 15, 739, 160)                                 # the target frame
    if which == 'focus':
        render('opt_focus', [dict(res='focus', label='Focus A: honey with the long ending', short='Focus A', setup=sf(FOCUS_SOFT=True)),
                             dict(res='focus', label='Focus B: honey with a rounded glossy end', short='Focus B', setup=sf(FOCUS_SOFT=False))], P)
    elif which == 'fireball':
        render('opt_fireball', [dict(res='rage', label='Rage with a fireball each time rage comes in', short='Rage + fireball', setup=sf(FIREBALL=True))], P)
    else:
        render('opt_combo', [dict(res='energy', combo='A', label='Combo A: blood drops in a row under the target', short='Combo A', setup=sf()),
                             dict(res='energy', combo='B', label='Combo B: gems set into the target ring', short='Combo B', setup=sf())], T)
