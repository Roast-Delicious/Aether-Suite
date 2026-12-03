# Round 11: per race/sex figures from the user's wow.export models (Stand
# pose, front). Pieces come from the character texture regions each triangle
# maps to (u<0.5 half of the HD atlas): upper arm -> shoulders, lower arm ->
# wrists, hand -> hands, torso -> chest, lower torso + belt band -> waist,
# upper leg -> legs, lower leg + foot -> feet; head geosets (face, hair, ears,
# eyes, headdress) -> head. Hair and facial hair sit behind the body pieces so
# a beard or braid never hides the chest. Weapons are drawn: main hand sword
# in the right hand, off hand dagger along the left forearm, bow behind.
import numpy as np, cv2, math, sys, importlib.util
from gl import G, posed
R = '/home/claude/Aether-Suite/'
sys.argv = ['x']
spec = importlib.util.spec_from_file_location('d8', R + 'mock/durability8.py'); d8 = importlib.util.module_from_spec(spec); spec.loader.exec_module(d8)
d4 = d8.d4; S, PAD, Wp, Hp = d4.S, d4.PAD, d4.Wp, d4.Hp
src = d8.src.replace('over(em * 0.6, (40, 44, 52))', 'pass')
exec(src, d4.__dict__); render = d4.render
NAMES = ['head', 'shoulders', 'chest', 'waist', 'legs', 'feet', 'wrists', 'hands']
ID = {n: i + 1 for i, n in enumerate(NAMES)}
HEADK = ('Hair', 'Facial', 'Ears', 'Eyes', 'HeadSwap', 'Headdress', 'HeadAttach', 'Piercings', 'Jewelry', 'EyeGlow', 'MiscFeature', 'MiscAccessory', 'Eyebrows')
BEHIND = ('Hair', 'Facial')
def uv_piece(u, v):
    if u >= 0.5: return 'head'
    if u < 0.25:
        return 'shoulders' if v < 0.25 else 'wrists' if v < 0.5 else 'hands' if v < 0.64 else 'head'
    return 'chest' if v < 0.31 else 'waist' if v < 0.4375 else 'legs' if v < 0.70 else 'feet'
def labels(path, H=1100):
    g = G(path); ms = [m for m in posed(g) if not (m['node'] or '').startswith('Slot') and 'EyeGlow' not in (m['node'] or '')]
    allP = np.concatenate([m['P'][np.unique(m['I'])] for m in ms])
    xy = np.c_[-allP[:, 2], -allP[:, 1]]; lo = xy.min(0); hi = xy.max(0); sc = (H - 40) / (hi[1] - lo[1])
    W = int((hi[0] - lo[0]) * sc + 40)
    zb = np.full((H, W), -1e9); lab = np.zeros((H, W), np.int16); back = np.zeros((H, W), np.int16)
    def tri_label(m, t):
        nm = m['node'] or ''
        if any(k in nm for k in HEADK): return ID['head']
        if 'Necklace' in nm: return ID['chest']
        if 'HandAttach' in nm: return ID['hands']
        if 'Tail' in nm: return ID['legs']
        if m['UV'] is None: return ID['chest']
        u, v = m['UV'][t].mean(0); return ID[uv_piece(u, v)]
    for m in ms:
        P = m['P']; px = (np.c_[-P[:, 2], -P[:, 1]] - lo) * sc + 20; dz = P[:, 0]
        behind = any(k in (m['node'] or '') for k in BEHIND)
        for t in m['I']:
            pts = px[t]; z = dz[t].mean()
            x0, y0 = np.floor(pts.min(0)).astype(int); x1, y1 = np.ceil(pts.max(0)).astype(int)
            x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W - 1), min(y1, H - 1)
            if x1 < x0 or y1 < y0: continue
            sub = np.zeros((y1 - y0 + 1, x1 - x0 + 1), np.uint8)
            cv2.fillPoly(sub, [np.round((pts - [x0, y0]) * 4).astype(np.int32)], 1, shift=2)
            L = tri_label(m, t)
            if behind: back[y0:y1 + 1, x0:x1 + 1][sub > 0] = L; continue
            mk = (sub > 0) & (z > zb[y0:y1 + 1, x0:x1 + 1])
            zb[y0:y1 + 1, x0:x1 + 1][mk] = z; lab[y0:y1 + 1, x0:x1 + 1][mk] = L
    lab = np.where(lab == 0, back, lab)
    return lab
def build(path):
    lab = labels(path)
    ys, xs = np.where(lab > 0); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    fh = 66 * S; sc = fh / (y1 - y0)
    if (x1 - x0) * sc > Wp - 6 * S: sc = (Wp - 6 * S) / (x1 - x0)
    ox = Wp / 2 - (x0 + x1) / 2 * sc; oy = Hp - PAD * S - y1 * sc + 2 * S
    A = np.float32([[sc, 0, ox], [0, sc, oy]])
    def place(m):
        a = cv2.warpAffine(m.astype(np.float32), A, (Wp, Hp), flags=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR)
        a = cv2.GaussianBlur(a, (0, 0), 0.2 * S); return np.clip((a - 0.5) * 4 + 0.5, 0, 1)
    MS = {n: place(lab == ID[n]) for n in NAMES}
    BODY = np.clip(place(lab > 0), 0, 1)
    # weapons, sized to the figure
    hm = MS['hands'] > 0.5; hy, hx = np.where(hm); cx = Wp / 2
    figh = (y1 - y0) * sc; top = oy + y0 * sc
    def side(right):
        k = hx < cx if right else hx >= cx      # the character's right hand is on the viewer's left
        return hx[k].mean(), hy[k].mean(), hy[k].max()
    L = max(figh * 0.36, 18 * S); w = max(figh * 0.022, 1.3 * S)
    rx, ry, rb = side(True); lx, ly, lb = side(False)
    im = np.zeros((Hp, Wp), np.uint8)
    # main hand: point down and slightly out from the right hand
    ang = math.radians(8); dx, dy = -math.sin(ang), math.cos(ang)
    gx, gy = rx - dx * 0.06 * L, ry
    tip = (gx + dx * L, gy + dy * L); nx, ny = -dy, dx
    blade = [(gx + nx * w, gy + ny * w), (tip[0] + nx * w * 0.6, tip[1] - 0.06 * L), tip, (tip[0] - nx * w * 0.6, tip[1] - 0.06 * L), (gx - nx * w, gy - ny * w)]
    cv2.fillPoly(im, [np.round(np.array(blade) * 4).astype(np.int32)], 1, shift=2)
    cv2.line(im, (int(gx - 2.4 * w), int(gy + 0.04 * L)), (int(gx + 2.4 * w), int(gy + 0.04 * L)), 1, max(2, int(w * 0.9)))
    MAIN = im.copy(); im[:] = 0
    # off hand: dagger reverse-grip, blade up along the outside of the left forearm
    dl = L * 0.68; a2 = math.radians(-12); ux, uy = math.sin(a2), -math.cos(a2)
    bx, by = lx + 1.6 * w, ly + 0.5 * w
    t2 = (bx + ux * dl, by + uy * dl); px_, py_ = -uy, ux
    dag = [(bx + px_ * w * 0.8, by + py_ * w * 0.8), t2, (bx - px_ * w * 0.8, by - py_ * w * 0.8)]
    cv2.fillPoly(im, [np.round(np.array(dag) * 4).astype(np.int32)], 1, shift=2)
    cv2.line(im, (int(bx - 1.8 * w), int(by + 0.3 * w)), (int(bx + 1.8 * w), int(by - 0.3 * w)), 1, max(2, int(w * 0.8)))
    OFF = im.copy(); im[:] = 0
    # bow slung across the back: top limb past the left shoulder, bottom limb past the right hip
    bh = figh * 0.92; P0 = np.array([cx + bh * 0.28, top - bh * 0.02]); P1 = np.array([cx - bh * 0.30, top + bh * 0.86])
    C = (P0 + P1) / 2 + np.array([bh * 0.22, bh * 0.10])
    for u in np.linspace(0, 1, 120):
        p = (1 - u) ** 2 * P0 + 2 * (1 - u) * u * C + u * u * P1; r = w * (0.7 + 0.9 * math.sin(math.pi * u) ** 0.6)
        cv2.circle(im, (int(p[0]), int(p[1])), int(max(2, r)), 1, -1)
    cv2.line(im, tuple(P0.astype(int)), tuple(P1.astype(int)), 1, max(1, int(w * 0.25)))
    RNG = im.astype(np.float32) * (BODY < 0.5)
    MS['mainhand'] = cv2.GaussianBlur(MAIN.astype(np.float32), (0, 0), 0.2 * S)
    MS['offhand'] = cv2.GaussianBlur(OFF.astype(np.float32), (0, 0), 0.2 * S) * (1 - 0.0)
    MS['ranged'] = cv2.GaussianBlur(RNG, (0, 0), 0.2 * S)
    ALL = np.clip(BODY + MS['mainhand'] + MS['offhand'] + MS['ranged'], 0, 1)
    return MS, ALL
def use(MS, ALL):
    d4.MS, d4.ALL, d4.EXTRA = MS, ALL, np.zeros((Hp, Wp), np.float32)
    d4.P_ORDER = ['ranged', 'legs', 'feet', 'waist', 'chest', 'wrists', 'hands', 'shoulders', 'head', 'mainhand', 'offhand']
