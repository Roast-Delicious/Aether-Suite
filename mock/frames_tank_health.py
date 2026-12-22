"""Health bars with the clear tank's look (user 18:39: "the reason I gave you
the last video was the texture, not the liquid movement"). The motion stays
round 3's (approved: 3/4 full, rocking, glass wall at the value, a hit throws
a wave that crashes on the far end). The look is cut from the calm first frame
of mock/ref/water_hit2.gif: the empty tank above the water (rows 60-145), the
surface line (145-160), the water (160-285), the bright floor (285-300), and
the right-hand glass wall (columns 515-565). Its own clear cyan, or tinted green."""
import numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/aether-suite/mock')
import frames_crisp as FC, frames_liquid as FL, frames_liquid2 as L2, frames_slosh2 as S2
K, FPS, NFR, BOX = FL.K, FL.FPS, FL.NFR, FL.BOX
_G = Image.open('/home/claude/aether-suite/mock/ref/water_hit2.gif'); _G.seek(0)
T0 = np.array(_G.convert('RGB')).astype(np.float32)
EMPTY = T0[60:145, 140:515]; SURF = T0[145:160, 140:515]; WATER = T0[160:285, 140:515]; FLOOR = T0[285:300, 140:515]
WALL = T0[60:330, 515:565]

def look(c, tint):
    c = np.clip((c - 40) * 1.55 + 40, 0, 255)                     # its contrast, lifted for a small bar
    if tint == 'green':
        L = c.mean(-1, keepdims=True)
        c = c * 0.45 + L * np.array([0.55, 1.15, 0.62], np.float32) * 0.55
    return np.clip(c, 0, 255)

def strip_sample(img, u, v):                                      # u along the bar (mirrored tiling), v 0..1 down
    hh, ww = img.shape[:2]
    uu = u % (2 * ww); uu = np.where(uu > ww, 2 * ww - uu, uu)
    return L2.FL_bilinear(img, np.clip(uu, 0, ww - 1.001), v * (hh - 1))

def bar_patch(w, h, rev, wall, s, live, t, kind, seed, tint):
    W, H = w * K, h * K
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x = (xx + .5) / K; y = (yy + .5) / K
    if rev: x = w - x
    X = max(wall * w, 0.01); u = np.clip(x / X, 0, 1)
    rest = h * (1 - S2.FILL)
    tilt = np.clip(s, -1.2, 1.2) * h * 0.38 * (u - 0.5)
    rz, foam = S2.surge_profile(u, t, live)
    menis = 0.5 * (np.exp(-np.clip(x, 0, 50) / 0.9) + np.exp(-np.clip(X - x, 0, 50) / 0.9))
    surf = np.clip(rest + tilt - rz * h - menis, 0.3, h - 1.0)
    sc = 20.0; U = x * sc + t * 6.0
    # above the water: the empty tank; the surface line; the water; the bright floor
    empty = look(strip_sample(EMPTY, U, np.clip(y / max(rest, 0.5), 0, 1)), tint)
    d = y - surf
    SURF_PX, FLOOR_PX = 0.9, 1.2
    vw = np.clip((d - SURF_PX) / np.maximum(h - FLOOR_PX - surf - SURF_PX, 0.5), 0, 1)
    water = look(strip_sample(WATER, U, vw), tint)
    surfc = look(strip_sample(SURF, U, np.clip(d / SURF_PX, 0, 1)), tint)
    floor = look(strip_sample(FLOOR, U, np.clip((y - (h - FLOOR_PX)) / FLOOR_PX, 0, 1)), tint)
    col = np.where((d < SURF_PX)[..., None], surfc, water)
    col = np.where((y > h - FLOOR_PX)[..., None], floor, col)
    fw = (np.clip(foam, 0, 1) * np.clip(1 - d / 2.2, 0, 1))[..., None]
    col = col * (1 - fw * 0.85) + np.array([235, 245, 240], np.float32) * fw * 0.85
    liq = np.clip(d * K * 0.5, 0, 1)[..., None]
    inside = (x < X - 1.0)[..., None]
    out = empty * (1 - liq) + col * liq
    out = np.where(inside, out, np.array([8, 8, 14], np.float32))
    for px, py, pr in S2.drops(t, live, X, h, seed):
        dd = np.hypot(x - px, y - py); a_ = np.clip(1 - dd / pr, 0, 1)[..., None]; out = out * (1 - a_) + np.array([225, 240, 235]) * a_
    # the glass wall, cut from the tank's right side
    WW = 3.4
    inw = (x > X - WW) & (x <= X + 0.2)
    wc = np.clip((x - (X - WW)) / (WW + 0.2), 0, 0.999) * (WALL.shape[1] - 1)
    wcol = look(L2.FL_bilinear(WALL, wc, np.clip(y / h, 0, 0.999) * (WALL.shape[0] - 1)), tint)
    out = np.where(inw[..., None], wcol, out)
    return np.array(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS))

def render(VAR, prefix, patch):
    full = FC.load()
    base = np.array(FC.coins(Image.fromarray(FC.clear_text(full)).crop(BOX)))
    sims = [S2.simulate(ev) for _, _, _, ev in FL.SCRIPT]
    h, w = base.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    meds = [np.hypot(xx + BOX[0] + .5 - bx, yy + BOX[1] + .5 - by) < br for bx, by, br in ((892.5, 1083.5, 13.5), (931.5, 1196.5, 10.5))]
    src = full[BOX[1]:BOX[3], BOX[0]:BOX[2]]
    F = ImageFont.truetype(FC.FIRA % 'SemiBold', 18)
    ZC = (40, 20, 340, 240); Z = 3; zw, zh = (ZC[2] - ZC[0]) * Z, (ZC[3] - ZC[1]) * Z
    ZW, ZH = 2 * (zw + 10) + 10, zh + 40
    RW, RH = w + 20, 2 * (h + 30) + 10
    enc = lambda path, Wd, Hd: subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', f'{Wd}x{Hd}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15',
        '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    E1 = enc(prefix + '_zoom.mp4', ZW, ZH); E2 = enc(prefix + '_actual.mp4', RW, RH)
    l1 = Image.new('RGB', (ZW, ZH), (20, 20, 24)); d1 = ImageDraw.Draw(l1)
    l2 = Image.new('RGB', (RW, RH), (20, 20, 24)); d2 = ImageDraw.Draw(l2)
    for j, (lab, _t) in enumerate(VAR):
        d1.text((10 + j * (zw + 10), 8), lab + '  (3x)', fill=(240, 220, 150), font=F)
        d2.text((10, 6 + j * (h + 30)), lab + '  (actual size)', fill=(240, 220, 150), font=F)
    l1, l2 = np.array(l1), np.array(l2)
    for i in range(NFR):
        t = i / FPS; c1, c2 = l1.copy(), l2.copy()
        for j, (lab, tint) in enumerate(VAR):
            img = base.copy(); items = []
            for bi, (idx, kind, mx, ev) in enumerate(FL.SCRIPT):
                y0, y1, x0, x1, lt, rt, lx, rx, pct, rev, _c = FC.BARS[idx]
                if kind != 'hp': continue                     # health only; mana keeps its bar
                wall, s, live = sims[bi][i]
                img[y0 - BOX[1]:y1 + 1 - BOX[1], x0 - BOX[0]:x1 + 1 - BOX[0]] = patch(x1 - x0 + 1, y1 - y0 + 1, rev, wall, s, live, t, kind, bi * 7, tint)
                v = FL.target(ev, t); fs = 15 if y1 - y0 > 12 else 14; cy = (y0 + y1 + 1) / 2 - BOX[1]
                pc, num = '%d%%' % round(v * 100), '%d' % round(v * mx)
                a, b = (num, pc) if rev else (pc, num)
                items += [(lx - BOX[0], cy, a, 'lm', fs), (rx - BOX[0], cy, b, 'rm', fs)]
            for idx in (1, 3):                                # the mana bars as they are (flat), with their numbers
                y0, y1, x0, x1, lt, rt, lx, rx, pct, rev, _c = FC.BARS[idx]
                cy = (y0 + y1 + 1) / 2 - BOX[1]
                a, b = (rt, lt) if rev else (lt, rt)
                items += [(lx - BOX[0], cy, a if not rev else lt, 'lm', 14), (rx - BOX[0], cy, b if not rev else rt, 'rm', 14)]
            for m in meds: img[m] = src[m]
            im = Image.fromarray(img).convert('RGBA'); im.alpha_composite(FL.text_layer((w, h), items)); im = np.array(im.convert('RGB'))
            c2[30 + j * (h + 30):30 + j * (h + 30) + h, 10:10 + w] = im
            c1[36:36 + zh, 10 + j * (zw + 10):10 + j * (zw + 10) + zw] = np.array(Image.fromarray(im[ZC[1]:ZC[3], ZC[0]:ZC[2]]).resize((zw, zh), Image.LANCZOS))
        E1.stdin.write(c1.tobytes()); E2.stdin.write(c2.tobytes())
    for E in (E1, E2): E.stdin.close(); E.wait()

if __name__ == '__main__':
    render([("The tank's own clear water", 'clear'), ('The same, tinted green', 'green')], '/home/claude/v3/tank', bar_patch)
