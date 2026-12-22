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
# round 4 (user 16:25: "you got the animation right, but not the texture"):
# the liquid and the glass wall are cut from the user's impact GIF and
# recolored to ours. Frame 6: the surface band (rows 136-300, lit streaks),
# its dark underside (300-310) and the body (310-512, bubbles, lighter
# toward the floor). Frame 8: the thick glass wall (columns 110-310),
# mirrored so the liquid is on its left.
_G = Image.open('/home/claude/aether-suite/mock/ref/green_tank_impact.gif')
_G.seek(6); F6 = np.array(_G.convert('RGB')).astype(np.float32)
_G.seek(8); F8 = np.array(_G.convert('RGB')).astype(np.float32)
STRIP = F6[136:512]                    # 0..164 band, 164..174 underside, 174..376 body
WALLT = F8[:, 110:310][:, ::-1]
PALS = {'hp': ((6, 34, 12), (57, 173, 71), (190, 245, 180)), 'mp': ((6, 22, 70), (35, 113, 205), (185, 215, 255))}

def recolor(img, kind):
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    L = np.clip((0.3 * r + 0.59 * g + 0.11 * b) / 255 * 1.35, 0, 1)
    white = np.clip((np.minimum(r, b) / 255 - 0.35) / 0.5, 0, 1)            # the near-white highlights stay white
    lo, mid, hi = (np.array(c, np.float32) for c in PALS[kind])
    c = np.where((L < 0.5)[..., None], lo + (mid - lo) * (L * 2)[..., None], mid + (hi - mid) * (L * 2 - 1)[..., None])
    return c * (1 - white[..., None]) + np.array([235, 245, 240], np.float32) * white[..., None]
STRIPC = {k: recolor(STRIP, k) for k in PALS}
_bodies = []
for _k in (9, 10, 20, 21):             # frames that are all liquid body (checked: no glass, no white): three different stretches, side by side
    _G.seek(_k); _f = np.array(_G.convert('RGB')).astype(np.float32); _bodies += [_f, _f[:, ::-1]]
BODY2 = np.concatenate(_bodies, 1)
BODYC = {k: recolor(BODY2, k) for k in PALS}
WALLC = {k: recolor(WALLT, k) for k in PALS}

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
    """User 20:16: the instant a hit lands, a small portion flies off the
    value end to the right, into the emptied track; the rest is pushed left.
    Returns (x, y, radius, alpha): drops fade as they fly."""
    pts = []
    for t0, a, d in live:
        dt = t - t0
        if dt > 0.9 or a < 0.5: continue
        r = np.random.default_rng(int(t0 * 100) + seed)
        for n in range(10):
            ts = r.uniform(0.0, 0.06)                          # at the moment of impact
            if dt < ts: continue
            tt = dt - ts
            x0 = X - r.uniform(0.5, 2.5); y0 = r.uniform(h * 0.3, h * 0.8)
            vx = r.uniform(40, 150); vy = -r.uniform(6, 26)
            x = x0 + vx * tt; y = y0 + vy * tt + 0.5 * 110 * tt * tt
            al = max(0.0, 1 - tt / 0.75)
            if 0 < x < X + 80 and 0.5 < y < h - 0.5 and al > 0: pts.append((x, y, r.uniform(1.0, 1.6) * (0.6 + 0.4 * al), al))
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
    # the sampled liquid: depth below the surface picks the strip's row
    d = np.clip(y - surf, 0, None); BAND_PX, UNDER_PX = 3.0, 0.35
    body = np.maximum(h - surf - BAND_PX - UNDER_PX, 0.5)
    row = np.where(d < BAND_PX, d / BAND_PX * 164,
          np.where(d < BAND_PX + UNDER_PX, 164 + (d - BAND_PX) / UNDER_PX * 10, 174 + np.clip((d - BAND_PX - UNDER_PX) / body, 0, 1) * 201))
    sw = STRIP.shape[1]
    uu = (x * 30.0 + t * 40.0) % (2 * sw); uu = np.where(uu > sw, 2 * sw - uu, uu)
    col = L2.FL_bilinear(STRIPC[kind], uu, np.minimum(row, 173))
    bw2 = BODY2.shape[1]; ub = (x * 30.0 + t * 40.0 + seed * 400) % bw2
    colb = L2.FL_bilinear(BODYC[kind], ub, np.clip((row - 174) / 201, 0, 1) * 511)
    col = np.where((row >= 174)[..., None], colb, col)
    col = col * 0.82 + bk * 0.18                                          # a little of the back shows through
    band = np.clip(1 - (y - surf) / 3.0, 0, 1) * (y >= surf)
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
    WW = 3.6                                                                   # the sampled glass wall, 3.6 px thick
    inw = (x > edge_x - WW) & (x <= edge_x + 0.3)
    wc = np.clip((x - (edge_x - WW)) / (WW + 0.3), 0, 0.999) * (WALLT.shape[1] - 1)
    wr = np.clip(y / h, 0, 0.999) * (WALLT.shape[0] - 1) * 0.5 + WALLT.shape[0] * 0.25
    wcol = L2.FL_bilinear(WALLC[kind], wc, wr)
    out = np.where(inw[..., None], wcol, out)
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
    E1 = enc('/home/claude/v3/slosh4_zoom.mp4', zw, zh); E2 = enc('/home/claude/v3/slosh4_actual.mp4', w, h)
    frames = []
    for i in range(NFR):
        im = frame(base, full, src, sims, i, meds, w, h); frames.append(im)
        E1.stdin.write(np.array(Image.fromarray(im[ZC[1]:ZC[3], ZC[0]:ZC[2]]).resize((zw, zh), Image.LANCZOS)).tobytes())
        E2.stdin.write(im.tobytes())
    for E in (E1, E2): E.stdin.close(); E.wait()
    # slow motion close-up of your health bar's hit at 1.0 s: 6x, quarter speed
    SC = (115, 60, 340, 90); S = 6
    E3 = enc('/home/claude/v3/slosh4_hit_slowmo.mp4', (SC[2] - SC[0]) * S, (SC[3] - SC[1]) * S)
    for i in range(int(0.8 * FPS), int(2.6 * FPS)):
        for rep in range(4):
            E3.stdin.write(np.array(Image.fromarray(frames[i][SC[1]:SC[3], SC[0]:SC[2]]).resize(((SC[2] - SC[0]) * S, (SC[3] - SC[1]) * S), Image.LANCZOS)).tobytes())
    E3.stdin.close(); E3.wait()
