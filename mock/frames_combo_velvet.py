"""Smooth glossy health (from the user's tube) with the approved mana bar
(B: the Pixabay energy clip in our blue), together (user 19:12). Two rows:
mana with its plain end, and with strands sinking into darkness."""
import numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/aether-suite/mock')
import frames_velvet as FV, frames_crisp as FC, frames_liquid as FL, frames_slosh2 as S2, frames_blood_health as BH, frames_mana as FM
BOX = FL.BOX; FPS = FL.FPS; NFR = FL.NFR
if __name__ == '__main__':
    full = FC.load()
    base = np.array(FC.coins(Image.fromarray(FC.clear_text(full)).crop(BOX)))
    hsims = {bi: S2.simulate(ev) for bi, (idx, kind, mx, ev) in enumerate(FL.SCRIPT) if kind == 'hp'}
    msim = FL.simulate(FM.EV, 70, 10)
    h, w = base.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    meds = [np.hypot(xx + BOX[0] + .5 - bx, yy + BOX[1] + .5 - by) < br for bx, by, br in ((892.5, 1083.5, 13.5), (931.5, 1196.5, 10.5))]
    src = full[BOX[1]:BOX[3], BOX[0]:BOX[2]]
    VAR = [('Health: your red waves clip, true scale + mana B', 'true'), ('Health: your red waves clip, squeezed 3x + mana B', 'squash')]
    F = ImageFont.truetype(FC.FIRA % 'SemiBold', 18)
    ZC = (40, 20, 340, 240); Z = 3; zw, zh = (ZC[2] - ZC[0]) * Z, (ZC[3] - ZC[1]) * Z
    ZW, ZH = 2 * (zw + 10) + 10, zh + 40
    RW, RH = w + 20, 2 * (h + 30) + 10
    enc = lambda path, Wd, Hd: subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', f'{Wd}x{Hd}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15',
        '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    E1 = enc('/home/claude/blood/velvet_zoom.mp4', ZW, ZH); E2 = enc('/home/claude/blood/velvet_actual.mp4', RW, RH)
    l1 = Image.new('RGB', (ZW, ZH), (20, 20, 24)); d1 = ImageDraw.Draw(l1)
    l2 = Image.new('RGB', (RW, RH), (20, 20, 24)); d2 = ImageDraw.Draw(l2)
    for j, (lab, _look) in enumerate(VAR):
        d1.text((10 + j * (zw + 10), 8), lab + '  (3x)', fill=(240, 220, 150), font=F)
        d2.text((10, 6 + j * (h + 30)), lab + '  (actual size)', fill=(240, 220, 150), font=F)
    l1, l2 = np.array(l1), np.array(l2)
    for i in range(NFR):
        t = i / FPS; c1, c2 = l1.copy(), l2.copy()
        fill = msim[min(i, len(msim) - 1)][0]; mfi = int(t * FM.FPS)
        for j, (lab, look) in enumerate(VAR):
            fray = 'dark'; FV.MODE = look
            img = base.copy(); items = []
            for bi, (idx, kind, mx, ev) in enumerate(FL.SCRIPT):
                y0, y1, x0, x1, lt, rt, lx, rx, pct, rev, _c = FC.BARS[idx]
                cy = (y0 + y1 + 1) / 2 - BOX[1]; fs = 15 if y1 - y0 > 12 else 14
                if kind == 'hp':
                    wall, s, live = hsims[bi][i]
                    img[y0 - BOX[1]:y1 + 1 - BOX[1], x0 - BOX[0]:x1 + 1 - BOX[0]] = BH.bar_patch(x1 - x0 + 1, y1 - y0 + 1, rev, wall, s, live, t, kind, bi * 7, 'redclip')
                    v = FL.target(ev, t)
                else:
                    f_ = fill if idx == 1 else 0.0
                    img[y0 - BOX[1]:y1 + 1 - BOX[1], x0 - BOX[0]:x1 + 1 - BOX[0]] = FM.bar('B', x1 - x0 + 1, y1 - y0 + 1, f_, mfi, rev, fray)
                    v = FL.target(FM.EV, t) if idx == 1 else 0.0; mx = 1370 if idx == 1 else 0
                pc, num = '%d%%' % round(v * 100), '%d' % round(v * mx)
                a, b = (num, pc) if rev else (pc, num)
                items += [(lx - BOX[0], cy, a, 'lm', fs), (rx - BOX[0], cy, b, 'rm', fs)]
            for m in meds: img[m] = src[m]
            im = Image.fromarray(img).convert('RGBA'); im.alpha_composite(FL.text_layer((w, h), items)); im = np.array(im.convert('RGB'))
            c2[30 + j * (h + 30):30 + j * (h + 30) + h, 10:10 + w] = im
            c1[36:36 + zh, 10 + j * (zw + 10):10 + j * (zw + 10) + zw] = np.array(Image.fromarray(im[ZC[1]:ZC[3], ZC[0]:ZC[2]]).resize((zw, zh), Image.LANCZOS))
        E1.stdin.write(c1.tobytes()); E2.stdin.write(c2.tobytes())
    for E in (E1, E2): E.stdin.close(); E.wait()
