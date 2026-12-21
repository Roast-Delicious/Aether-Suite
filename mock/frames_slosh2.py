"""Sloshing bars, round 3 (user 16:16: two references, a hammer hitting a
water tank and a close-up of liquid in a thick-walled glass tank). A loss
now throws a surge wave off the glass wall: it runs left, climbs the left
end with foam and spray, and sloshes back. The surface shows as a lighter
band (seen a little from above), the liquid creeps up the glass where it
meets it, and the wall is thick glass with rounded corners and bright edges.
Clear liquid in a smoked glass tube, in our green and blue."""
import numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/aether-suite/mock')
import frames_crisp as FC, frames_liquid as FL, frames_liquid2 as L2
K, FPS, NFR, BOX = FL.K, FL.FPS, FL.NFR, FL.BOX
FILL = 0.75

def simulate(events):
    out = []; wall, wv, s, sv = FL.target(events, 0), 0.0, 0.0, 0.0
    surges = []
    for rep in range(2):
        for i in range(NFR):
            t = i / FPS; dt = 1 / FPS / 4
            for _ in range(4):
                tgt = FL.target(events, t)
                wa = 900 * (tgt - wall) - 60 * wv; wv += wa * dt; wall += wv * dt
                drive = 0.22 * np.sin(2 * np.pi * t / 2.6)
                sa = -(2 * np.pi / 0.9) ** 2 * (s - drive) - 1.6 * sv - 25 * wv
                sv += sa * dt; s += sv * dt
            for te, ve in events:
                if te > 0 and abs(t - te) < 0.5 / FPS:
                    prev = FL.target(events, te - 0.01)
                    surges.append((te, 1.0 if ve < prev else 0.35, -1 if ve < prev else 1, rep))
            live = [(t0, a, d) for t0, a, d, r in surges if r == rep and 0 <= t - t0 < 3.0]
            if rep == 1: out.append((wall, s, live))
    return out

def surge_profile(u, t, live):
    """height raise (in bar heights) of the surge waves at u (0 left .. 1 wall)"""
    raise_ = np.zeros_like(u); foam = np.zeros_like(u)
    for t0, a, d in live:
        dt = t - t0
        travel = dt / 0.45                                     # crosses the bar in 0.45 s
        pos = 1 - travel if d < 0 else travel                  # starts at the wall for a loss
        k = int(np.floor(pos)); fr = pos - k                   # reflect off the ends
        xc = fr if k % 2 == 0 else 1 - fr
        amp = a * 0.42 * np.exp(-dt / 0.8)
        ahead = (u - xc) * (1 if ((k % 2 == 0) == (d < 0)) else -1)       # + behind the crest, - in front
        g = np.where(ahead < 0, np.exp(-(ahead / 0.05) ** 2), np.exp(-(ahead / 0.16) ** 2))   # steep front, long back
        trough = -0.45 * np.exp(-((u - (xc + 0.18 * (1 if (k % 2 == 0) == (d < 0) else -1))) / 0.14) ** 2)
        raise_ += amp * (g + trough)
        # climbing the end it runs into
        near = xc < 0.12 or xc > 0.88
        if near: raise_ += amp * 1.1 * np.exp(-((u - (0 if xc < 0.5 else 1)) / 0.05) ** 2)
        foam += np.clip(amp * 3.0 - 0.2, 0, 1) * np.maximum(g, near * np.exp(-((u - (0 if xc < 0.5 else 1)) / 0.07) ** 2))
    return raise_, foam

def drops(t, live, X, h, seed):
    pts = []
    for t0, a, d in live:
        dt = t - t0
        if dt > 1.4 or a < 0.5: continue
        r = np.random.default_rng(int(t0 * 100) + seed)
        for n in range(16):
            ts = r.uniform(0.25, 0.6)                          # flung off as the wave climbs the left end
            if dt < ts: continue
            tt = dt - ts
            x0 = r.uniform(0.0, 0.10) * X; y0 = r.uniform(1.0, 3.0)
            vx = r.uniform(8, 40); vy = -r.uniform(6, 18)
            x = x0 + vx * tt; y = y0 + vy * tt + 0.5 * 90 * tt * tt
            if y < 0.7: y = 0.7 + (0.7 - y) * 0.3                 # the tube's top keeps them in
            if 0 < x < X - 2 and y < h * 0.6: pts.append((x, y, r.uniform(0.7, 1.1)))
    return pts

def bar_patch(w, h, rev, wall, s, live, t, kind, seed):
    W, H = w * K, h * K
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x = (xx + .5) / K; y = (yy + .5) / K
    if rev: x = w - x
    X = max(wall * w, 0.01); u = np.clip(x / X, 0, 1)
    rest = h * (1 - FILL)
    tilt = np.clip(s, -1.2, 1.2) * h * 0.38 * (u - 0.5)
    rz, foam = surge_profile(u, t, live)
    menis = 0.5 * (np.exp(-x / 0.9) + np.exp(-(X - x) / 0.9))     # creeping up the glass
    surf = np.clip(rest + tilt - rz * h - menis, 0.3, h - 1.0)
    inside = np.clip((X - 1.2 - x) * K * 0.6, 0, 1)               # the liquid stops at the glass's inner face
    liq = inside * np.clip((y - surf) * K * 0.5, 0, 1)
    v = np.clip((y - surf) / (h - surf), 0, 1)
    # the tube's back wall (smoked glass): what shows through the liquid
    bk = np.zeros((H, W, 3), np.float32) + np.array([18, 22, 28], np.float32)
    bk += (np.exp(-((y - h * 0.62) / (h * 0.22)) ** 2) * 24)[..., None]
    bk += (np.clip(np.sin((x + y * 0.6) * 0.32) * 2 - 1.2, 0, 1) * 30)[..., None]    # glass reflections on the back wall
    tint = np.array(L2.PAL[kind][0][1], np.float32)
    col = bk * 0.58 + tint * 0.42 + (v * 18)[..., None]                    # a little brighter toward the floor
    band = np.clip(1 - (y - surf) / 1.7, 0, 1) * (y >= surf)             # the surface, seen from a little above
    col = col + band[..., None] * (np.array([70, 90, 90], np.float32) + tint * 0.25)
    col = col + (np.exp(-((y - surf) / 0.4) ** 2) * 110)[..., None]      # its bright front edge
    col = col + (np.exp(-((y - (h - 1.3)) / 0.5) ** 2) * 55)[..., None] * (tint / 255 + 0.3)   # light on the floor
    fw = (np.clip(foam, 0, 1) * np.clip(1 - (y - surf) / 2.2, 0, 1))[..., None]
    col = col * (1 - fw * 0.85) + np.array([235, 245, 240], np.float32) * fw * 0.85     # white foam on the crest
    out = np.zeros((H, W, 3), np.float32) + np.array([8, 8, 14], np.float32)
    out = out * (1 - (x < X)[..., None]) + (bk * 0.95)[...] * (x < X)[..., None]
    out = out * (1 - liq[..., None]) + col * liq[..., None]
    for px, py, pr in drops(t, live, X, h, seed):
        d = np.hypot(x - px, y - py); a_ = np.clip(1 - d / pr, 0, 1)[..., None]; out = out * (1 - a_) + np.array([225, 240, 235]) * a_
    # the glass wall: thick, rounded top and bottom corners, bright outer and inner edges, a dark core line
    cr = 1.8
    yc = np.clip(y, cr, h - cr)
    dwall = np.hypot(np.maximum(x - (X - cr), 0), y - yc) if False else None
    edge_x = X - 0.4 - np.where(y < cr, cr - np.sqrt(np.clip(cr**2 - (cr - y)**2, 0, None)), 0) - np.where(y > h - cr, cr - np.sqrt(np.clip(cr**2 - (y - (h - cr))**2, 0, None)), 0)
    wl = np.clip(1 - np.abs(x - edge_x) / 0.75, 0, 1)[..., None]
    out = out * (1 - wl * 0.85) + np.array([225, 235, 240]) * wl * 0.85              # the outer glass edge
    out -= (np.clip(1 - np.abs(x - (edge_x - 1.2)) / 0.4, 0, 1) * 50)[..., None]
    out += (np.clip(1 - np.abs(x - (edge_x - 1.8)) / 0.5, 0, 1) * 80)[..., None]   # the inner face
    past = x > edge_x + 0.3
    out = np.where(past[..., None], np.array([8, 8, 14], np.float32), out)
    # the tube's top and bottom glass
    out += (np.exp(-((y - 0.5) / 0.45) ** 2) * 100 + np.exp(-((y - (h - 0.5)) / 0.45) ** 2) * 60)[..., None] * (~past)[..., None]
    return np.array(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS))

def frame(base, full, src, sims, i, meds, w, h, t=None):
    t = i / FPS if t is None else t
    img = base.copy(); items = []
    for bi, (idx, kind, mx, ev) in enumerate(FL.SCRIPT):
        y0, y1, x0, x1, lt, rt, lx, rx, pct, rev, _c = FC.BARS[idx]
        wall, s, live = sims[bi][i]
        img[y0 - BOX[1]:y1 + 1 - BOX[1], x0 - BOX[0]:x1 + 1 - BOX[0]] = bar_patch(x1 - x0 + 1, y1 - y0 + 1, rev, wall, s, live, t, kind, bi * 7)
        v = FL.target(ev, t); fs = 15 if y1 - y0 > 12 else 14; cy = (y0 + y1 + 1) / 2 - BOX[1]
        pc, num = '%d%%' % round(v * 100), '%d' % round(v * mx)
        a, b = (num, pc) if rev else (pc, num)
        items += [(lx - BOX[0], cy, a, 'lm', fs), (rx - BOX[0], cy, b, 'rm', fs)]
    for m in meds: img[m] = src[m]
    im = Image.fromarray(img).convert('RGBA'); im.alpha_composite(FL.text_layer((w, h), items))
    return np.array(im.convert('RGB'))

if __name__ == '__main__':
    full = FC.load()
    base = np.array(FC.coins(Image.fromarray(FC.clear_text(full)).crop(BOX)))
    sims = [simulate(ev) for _, _, _, ev in FL.SCRIPT]
    h, w = base.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    meds = [np.hypot(xx + BOX[0] + .5 - bx, yy + BOX[1] + .5 - by) < br for bx, by, br in ((892.5, 1083.5, 13.5), (931.5, 1196.5, 10.5))]
    src = full[BOX[1]:BOX[3], BOX[0]:BOX[2]]
    enc = lambda path, W, H, r=FPS: subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', f'{W}x{H}', '-r', str(r), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15',
        '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    ZC = (40, 20, 340, 240); Z = 3; zw, zh = (ZC[2] - ZC[0]) * Z, (ZC[3] - ZC[1]) * Z
    E1 = enc('/home/claude/v3/slosh3_zoom.mp4', zw, zh); E2 = enc('/home/claude/v3/slosh3_actual.mp4', w, h)
    frames = []
    for i in range(NFR):
        im = frame(base, full, src, sims, i, meds, w, h); frames.append(im)
        E1.stdin.write(np.array(Image.fromarray(im[ZC[1]:ZC[3], ZC[0]:ZC[2]]).resize((zw, zh), Image.LANCZOS)).tobytes())
        E2.stdin.write(im.tobytes())
    for E in (E1, E2): E.stdin.close(); E.wait()
    # slow motion close-up of your health bar's hit at 1.0 s: 6x, quarter speed
    SC = (115, 60, 340, 90); S = 6
    E3 = enc('/home/claude/v3/slosh3_hit_slowmo.mp4', (SC[2] - SC[0]) * S, (SC[3] - SC[1]) * S)
    for i in range(int(0.8 * FPS), int(2.6 * FPS)):
        for rep in range(4):
            E3.stdin.write(np.array(Image.fromarray(frames[i][SC[1]:SC[3], SC[0]:SC[2]]).resize(((SC[2] - SC[0]) * S, (SC[3] - SC[1]) * S), Image.LANCZOS)).tobytes())
    E3.stdin.close(); E3.wait()
