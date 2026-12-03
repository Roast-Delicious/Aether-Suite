# Emulates what the game draws for the armor figure: the figure texture, then
# for each lit piece two layers of the flame tile (REPEAT, texcoords as in
# AetherSkins_Armor.lua) masked by the piece's zone texture, bilinear sampled.
import numpy as np, struct, cv2
D = '/home/claude/Aether-Suite/AetherHub/Media/armor/'
def rd(n):
    b = open(D + n + '.tga', 'rb').read(); w, h = struct.unpack('<HH', b[12:16])
    return np.frombuffer(b[18:], np.uint8).reshape(h, w, 4)[::-1][..., [2, 1, 0, 3]].astype(np.float32) / 255
def stretch(a, F): return cv2.resize(a, (F, F), interpolation=cv2.INTER_LINEAR)
def tile(t, F, u0, u1, v0, v1):
    T = t.shape[0]; xs = (u0 + (np.arange(F) + 0.5) / F * (u1 - u0)) * T - 0.5; ys = (v0 + (np.arange(F) + 0.5) / F * (v1 - v0)) * T - 0.5
    X, Y = np.meshgrid(xs, ys); return cv2.remap(t, (X % T).astype(np.float32), (Y % T).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
def frame(key, lit, t, F, speed=1/16, rep1=1.6, cols=None, a1=(0.92, 1.0), a2=(0.55, 0.75), bg=(40, 60, 40)):
    GOLD, GOLDH, RED, REDH = (1, .69, 0), (1, .86, .45), (.86, .06, .08), (1, .16, .1)
    out = np.zeros((F, F, 3), np.float32) + np.array(bg) / 255
    body = stretch(rd('fig_' + key), F); a = body[..., 3:4]; out = out * (1 - a) + body[..., :3] * a
    fl = rd('flame')[..., 3]
    v1, v2 = -t * speed, -t * speed * 1.37 + 0.43
    n1 = tile(fl, F, 0, rep1, v1, v1 + rep1); n2 = tile(fl, F, 0.31, 1.31, v2, v2 + 1)
    for piece, st in lit.items():
        m = stretch(rd('fz_%s_%s' % (key, piece)), F)[..., 3]
        c, h = (RED, REDH) if st == 2 else (GOLD, GOLDH)
        for n, col, al in ((n1, c, a1[st - 1]), (n2, h, a2[st - 1])):
            A = (m * n * al)[..., None]; out = out * (1 - A) + np.array(col) * A
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)
