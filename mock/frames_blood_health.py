"""Health as blood in a glass tube (user 18:47: a Vecteezy stock clip of a
test tube of blood, filmed at 1000 fps). The clip is Pro-licensed and
watermarked, so nothing is cut from it: the look is drawn from scratch after
it. Deep crimson liquid, a glossy highlight along the glass, fine specks that
glint, a darker underside; the approved slosh and hit motion (round 3)."""
import numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/aether-suite/mock')
import frames_crisp as FC, frames_liquid as FL, frames_slosh2 as S2, frames_tank_health as TH
K, FPS, NFR, BOX = FL.K, FL.FPS, FL.NFR, FL.BOX
LOOKS = {'deep':  ((40, 0, 4), (120, 6, 14), (235, 60, 70)),
         'bright': ((70, 2, 8), (190, 14, 26), (255, 110, 115))}

def bar_patch(w, h, rev, wall, s, live, t, kind, seed, look):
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
    lo, mid, hi = (np.array(c, np.float32) for c in LOOKS[look])
    d = y - surf; v = np.clip(d / np.maximum(h - surf, 0.5), 0, 1)
    # the tube's light: brightest a little below the surface, dark underneath
    lit = np.exp(-((v - 0.28) / 0.30) ** 2)
    col = lo + (mid - lo) * np.clip(0.35 + 0.9 * lit, 0, 1)[..., None]
    col = col + (np.exp(-(d / 0.55) ** 2) * 1.0)[..., None] * (hi - mid) * 0.9          # the bright surface line
    # fine specks drifting with the liquid, glinting
    r = np.random.default_rng(seed)
    n = 70; px = r.uniform(0, 1, n); py = r.uniform(0.15, 0.95, n); ph = r.uniform(0, 2 * np.pi, n)
    for k in range(n):
        sx = (px[k] * X + t * 3.0 * (1 + k % 3)) % max(X, 1); sy = surf.mean() + py[k] * (h - surf.mean())
        tw = 0.5 + 0.5 * np.sin(t * 6 + ph[k])
        g = np.clip(1 - np.hypot(x - sx, y - sy) / 0.45, 0, 1)[..., None] * tw
        col = col + g * (hi - col) * 0.9
    fw = (np.clip(foam, 0, 1) * np.clip(1 - d / 2.2, 0, 1))[..., None]
    col = col * (1 - fw * 0.6) + hi * fw * 0.6                                           # froth stays red, lighter
    liq = np.clip(d * K * 0.5, 0, 1)[..., None]
    empty = np.array([22, 14, 16], np.float32) + (np.exp(-((y - rest * 0.45) / 1.0) ** 2) * 18)[..., None]
    out = empty * (1 - liq) + col * liq
    inside = (x < X - 1.0)[..., None]
    out = np.where(inside, out, np.array([8, 8, 14], np.float32))
    for qx, qy, pr in S2.drops(t, live, X, h, seed):
        dd = np.hypot(x - qx, y - qy); a_ = np.clip(1 - dd / pr, 0, 1)[..., None]; out = out * (1 - a_) + hi * a_
    # glass: a glossy streak along the top, a soft one along the bottom, the thick wall at the value
    gl = (np.exp(-((y - 1.6) / 0.55) ** 2) * 0.55 + np.exp(-((y - (h - 1.2)) / 0.5) ** 2) * 0.25)[..., None] * inside
    out = out * (1 - gl) + np.array([255, 235, 235], np.float32) * gl
    WW = 3.0
    wl = np.clip(1 - np.abs(x - (X - 0.5)) / 0.7, 0, 1)[..., None]
    wi = np.clip(1 - np.abs(x - (X - 2.2)) / 0.6, 0, 1)[..., None]
    out = out * (1 - wl * 0.8) + np.array([235, 225, 228], np.float32) * wl * 0.8
    out = out + wi * 45
    return np.array(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS))

if __name__ == '__main__':
    TH.render([('Blood, deep', 'deep'), ('Blood, brighter crimson', 'bright')], '/home/claude/blood/blood', bar_patch)
