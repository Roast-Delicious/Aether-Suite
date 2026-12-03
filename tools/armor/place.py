# Lays out the figure exactly as AetherSkins_Armor.lua does (screen px, y up)
# and composites the emulated textures onto a screenshot.
import numpy as np, cv2, re, math, emu
DATA = open('/home/claude/Aether-Suite/AetherSkins/AetherSkins_ArmorData.lua').read()
def fig(k): return {a: float(b) for a, b in re.findall(r'(\w+) = ([\d.\-]+)', re.search(r'  %s = \{ top([^}]*)\}' % k, DATA).group(0))}
def wp(k):
    m = re.search(r'  %s = \{ kind = "(\w+)", ([^}]*)\}' % k, DATA); d = {a: float(b) for a, b in re.findall(r'(\w+) = ([\d.\-]+)', m.group(2))}; d['kind'] = m.group(1); return d
FIG_H, GAP, CLEAR = 0.78, 8, 1.12
def layout(key, shapes, mR, mx, my, pills_left, zone_bottom):
    f = fig(key); H = FIG_H * mR; size = H / (f['bottom'] - f['top'])
    boxes = {}
    for slot, shape in shapes.items():
        if not shape: continue
        d = wp(shape)
        if d['kind'] == 'beside': ax, ay = f['left'] * size - 0.07 * H, f['top'] * size + d['yf'] * H
        elif d['kind'] == 'off': ax, ay = f['lx'] * size, f['ly'] * size
        else: ax, ay = f['cx'] * size, f['top'] * size
        s = d['size'] * H; cx, cy = ax + d['dx'] * H, ay + d['dy'] * H
        boxes[slot] = (shape, cx, cy, s)
    right = min(pills_left) - GAP; bottom = zone_bottom
    left = right - f['right'] * size; top = bottom + f['bottom'] * size
    need = 0
    def Clear(x, y):
        nonlocal need
        px, py = left + x, top - y; rc = CLEAR * mR; dy = my - py
        if abs(dy) < rc:
            maxX = mx - math.sqrt(rc * rc - dy * dy)
            if px > maxX: need = max(need, px - maxX)
    Clear(f['right'] * size, f['top'] * size)
    for shape, cx, cy, s in boxes.values(): Clear(min(cx + s / 2, f['right'] * size), max(cy - s / 2, 0))
    left -= need
    return f, size, left, top, boxes
def draw(img, key, shapes, lit, t, mR, mx, my, pills_left, zone_bottom, H_img):
    f, size, left, top, boxes = layout(key, shapes, mR, mx, my, pills_left, zone_bottom)
    out = img.astype(np.float32) / 255
    X0, Y0 = left, H_img - top          # screen y-down
    def paste(rgba, x, y):
        h, w = rgba.shape[:2]; x, y = int(round(x)), int(round(y))
        sub = out[y:y + h, x:x + w]; a = rgba[:sub.shape[0], :sub.shape[1], 3:4]
        sub[:] = sub * (1 - a) + rgba[:sub.shape[0], :sub.shape[1], :3] * a
    def piece(prefix, name, zname, px_size, st, x, y):
        S_ = int(round(px_size))
        body = emu.stretch(emu.rd(prefix + name), S_)
        layers = [body]
        if st:
            fl = emu.rd('flame')[..., 3]; sp = 1 / 16
            v1, v2 = -t * sp, -t * sp * 1.37 + 0.43
            n1 = emu.tile(fl, S_, 0, 1.6, v1, v1 + 1.6); n2 = emu.tile(fl, S_, 0.31, 1.31, v2, v2 + 1)
            m = emu.stretch(emu.rd(zname), S_)[..., 3]
            c, h = ((.86, .06, .08), (1, .16, .1)) if st == 2 else ((1, .69, 0), (1, .86, .45))
            for n, col, al in ((n1, c, 1), (n2, h, 0.8 if st == 2 else 0.6)):
                a = (m * n * al)[..., None]; L_ = np.zeros((S_, S_, 4), np.float32); L_[..., :3] = col; L_[..., 3:] = a; layers.append(L_)
        for L_ in layers: paste(L_, x, y)
    def weapon(slot):
        if slot not in boxes: return
        shape, cx, cy, s = boxes[slot]
        piece('wp_', shape, 'wz_' + shape, s, lit.get(slot), X0 + cx - s / 2, Y0 + cy - s / 2)
    weapon('ranged')
    S_ = int(round(size)); paste(emu.stretch(emu.rd('fig_' + key), S_), X0, Y0)
    fl = emu.rd('flame')[..., 3]
    for p, st in lit.items():
        if p in ('main', 'off', 'ranged'): continue
        sp = 1 / 16; v1, v2 = -t * sp, -t * sp * 1.37 + 0.43
        n1 = emu.tile(fl, S_, 0, 1.6, v1, v1 + 1.6); n2 = emu.tile(fl, S_, 0.31, 1.31, v2, v2 + 1)
        m = emu.stretch(emu.rd('fz_%s_%s' % (key, p)), S_)[..., 3]
        c, h = ((.86, .06, .08), (1, .16, .1)) if st == 2 else ((1, .69, 0), (1, .86, .45))
        for n, col, al in ((n1, c, 1), (n2, h, 0.8 if st == 2 else 0.6)):
            a = (m * n * al)[..., None]; L_ = np.zeros((S_, S_, 4), np.float32); L_[..., :3] = col; L_[..., 3:] = a; paste(L_, X0, Y0)
    weapon('off'); weapon('main')
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)
