# Solar arcs (user Dec 20 09:26, in-game screenshot + a search for "solar plasma
# arcs" and NASA SVS flareF: "change the shorter rays that look stumpy into
# solar plasma arcs/solar prominence of various sizes"). The long R2b rays stay;
# the short strands go and arcs of plasma loop off the ring instead: each a
# bundle of fine filaments, both feet on the ring, various sizes (mostly small,
# a few big), leaning a little. In game they'd be sheets like the streamers:
# the arcs' legs run on under the ring, so as a sheet grows (1 -> 1.10) and
# fades over its beat the arcs rise out of the sun, a new set each time.
#   Now   R2b as built (Skins 1.28.0)
#   P1    Sunlight arcs + the long rays
#   P2    Fiery arcs (orange, white-hot cores) + the long rays
#   P3    Sunlight arcs, no rays
# Usage: python3 -I minimap_sun_arcs.py out.mp4
import sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
OUT_A = sys.argv[1]
src = open(R + 'mock/minimap_sun_r2b_len.py').read()
P4_ARG = len(sys.argv) > 2 and sys.argv[2] == 'p4'
P5_ARG = len(sys.argv) > 2 and sys.argv[2] == 'p5'
P7_ARG = len(sys.argv) > 2 and sys.argv[2] == 'p7'
P8_ARG = len(sys.argv) > 2 and sys.argv[2] in ('p8', 'p9', 'p10')
P10_ARG = len(sys.argv) > 2 and sys.argv[2] == 'p10'
P9_ARG = len(sys.argv) > 2 and sys.argv[2] == 'p9'
sys.argv = ['x', '/dev/null']
exec(src.split("OPTS_L = [")[0])
for s_, L in zip(STREAM, BASE): s_['L'] = L * 0.5
GROW_NOW = 0.11
LONG = [s_ for s_ in STREAM if s_['L'] >= 0.06 * MAPR]          # the long rays stay
# ---- arc sheets, drawn once at 4x, in this frame's pixels
SS = 4
rng = np.random.default_rng(42)
def arc_sheet(n, seed):
    # plasma, not rings: many fine filaments per arc, each its own height, foot
    # spread, lean and twist, brightness changing along it (some strands break
    # off), one leg often higher than the other; a soft glow round the bundle
    r = np.random.default_rng(seed)
    core = np.zeros((S * SS, S * SS), np.float32); glow = np.zeros_like(core)
    coreT = np.zeros_like(core); glowT = np.zeros_like(core)        # the tall arcs only (size > TALL)
    ARCS_OF.append([])
    for _ in range(n):
        a0 = r.uniform(0, 2 * math.pi)
        size = 0.2 + 0.8 * r.uniform(0, 1) ** 2.0
        tall = size > TALL
        span = math.radians(4 + 15 * size)
        h = 6 + 30 * size
        lean = r.uniform(-0.5, 0.5); skew = r.uniform(-0.35, 0.35)
        nf = 5 + int(6 * size)
        ARCS_OF[-1].append((a0 + lean * span * 0.5, h, size))
        for f in range(nf):
            hf = h * r.uniform(0.7, 1.15); df = r.uniform(-0.18, 0.18) * span
            tw = r.uniform(-1, 1) * 0.12 * span; ph = r.uniform(0, 6.3)
            cut = r.uniform(0.75, 1.0) if r.uniform() < 0.35 else 1.0    # some strands break off
            N = 120
            us = np.linspace(-0.3, 1.3, N)
            pts, val = [], []
            for u in us:
                uu = min(max(u, 0), 1)
                ang = a0 - span / 2 + span * uu + df * math.sin(math.pi * uu) + lean * span * math.sin(math.pi * uu) ** 2 \
                      + tw * math.sin(3 * math.pi * uu + ph)
                env = math.sin(math.pi * uu) ** 0.8 * (1 + skew * (uu - 0.5) * 2)
                rad = RC + hf * env
                if u < 0 or u > 1: rad = RC - abs(u - uu) * 0.6 * RC
                rad = max(rad, 0.8 * RC)
                pts.append((CX + rad * math.cos(ang), CY - rad * math.sin(ang)))
                b = (0.55 + 0.45 * math.sin(uu * 9 + ph) * math.sin(uu * 4.3 + 2 * ph)) * (1.0 if uu <= cut else 0.0)
                b *= 1.0 + 0.5 * math.exp(-((uu - 0) / 0.12) ** 2) + 0.5 * math.exp(-((uu - 1) / 0.12) ** 2)   # bright feet
                val.append(max(0.0, b))
            P = (np.array(pts) * SS)
            w = max(1, int(r.uniform(0.4, 0.8) * SS))
            for j in range(N - 1):
                v = (val[j] + val[j + 1]) / 2
                if v <= 0.02: continue
                p0 = tuple(P[j].astype(int)); p1 = tuple(P[j + 1].astype(int))
                cv2.line(coreT if tall else core, p0, p1, float(min(1.0, v)), w, cv2.LINE_AA)
                cv2.line(glowT if tall else glow, p0, p1, float(min(1.0, v)) * 0.6, int(3.0 * SS), cv2.LINE_AA)
    def fin(c, g):
        c = cv2.resize(cv2.GaussianBlur(c, (0, 0), 0.5 * SS), (S, S), interpolation=cv2.INTER_AREA)
        g = cv2.resize(cv2.GaussianBlur(g, (0, 0), 4.0 * SS), (S, S), interpolation=cv2.INTER_AREA)
        return np.clip(c, 0, 1), np.clip(g * 1.3, 0, 1)
    return fin(core, glow) + fin(coreT, glowT)
TALL = 0.38
ARCS_OF = []
SHEETS = [arc_sheet(4, 100 + k) for k in range(3)]
def warp(a, sc, rot):
    M = cv2.getRotationMatrix2D((CX, CY), math.degrees(rot), sc)
    return cv2.warpAffine(a, M, (S, S), flags=cv2.INTER_LINEAR, borderValue=0)
def long_rays(t):
    out = np.zeros_like(rpx)
    for k in range(3):
        group = [s_ for j, s_ in enumerate(STREAM) if j % 3 == k and s_ in LONG]
        u = t / 4 + k / 3; cyc = math.floor(u); p = u - cyc
        e = 0.75 * math.sin(math.pi * p) ** 1.2
        out += e * sum(strand_in(s_, rpx / (1 + GROW_NOW * p), (cyc * 3 + k + 1) * 2.39996) for s_ in group)
    return out * outm
CORE_S, GLOW_S = np.array([1.0, 0.96, 0.80]), np.array([1.0, 0.88, 0.48])
CORE_F, GLOW_F = np.array([1.0, 0.90, 0.62]), np.array([1.0, 0.42, 0.10])
def arcs(t, split=False):
    L = [np.zeros_like(rpx) for _ in range(4)]
    for k in range(3):
        u = t / 6 + k / 3; cyc = math.floor(u); p = u - cyc
        e = math.sin(math.pi * p) ** 1.1
        rot = (cyc * 3 + k + 1) * 2.39996
        for j in range(4): L[j] += e * warp(SHEETS[k][j], 1 + 0.10 * p, rot)
    L = [x * outm for x in L]
    if split: return L
    return L[0] + L[2], L[1] + L[3]
# Dec 20 10:10 (user: "assume we're going with P3, but show me p4 where only arcs over a certain
# threshold reach the red color. the ones that stay close to the surface of the sun should keep
# the sun color"):
#   P5 red tops: color by height above the ring: sunlight to ~13 px, then orange, red by ~36 px,
#      so only tall arcs reach red, and only up top
#   P6 big arcs red: the tall arcs (size > .38) fiery, the low ones sunlight
RED_C, RED_G = np.array([1.0, 0.55, 0.40]), np.array([0.95, 0.18, 0.06])
def height_mix(cs, cf, cr):
    dd = np.clip(rpx - RC, 0, None)
    m1 = np.clip((dd - 13) / 11, 0, 1); m2 = np.clip((dd - 24) / 12, 0, 1)
    c = cs[None, None] * (1 - m1[..., None]) + cf[None, None] * m1[..., None]
    return c * (1 - m2[..., None]) + cr[None, None] * m2[..., None]
COL_P5_C = height_mix(CORE_S, CORE_F, RED_C); COL_P5_G = height_mix(GLOW_S, GLOW_F, RED_G)
# Dec 20 10:14 (user: "I like your pick, but I like the shading in P6. Can you show me P5 with P6
# shading?"): P7 = P5's rule (red only high up) with P6's shading: the strands stay white-hot
# (sunlight-white low, P6's hot core higher), only the glow round them goes orange, then red
COL_P7_C = height_mix(CORE_S, CORE_F, CORE_F); COL_P7_G = COL_P5_G
# Dec 20 10:20 (user: "i like p7, but slightly less red. also, can we seldomly have a piece of
# plasma break away, then disappear?"): P8 = P7 with the tops red-orange instead of deep red, and
# now and then (in game: once every 15-30 s somewhere; here twice in 12 s) a blob of plasma tears
# off the top of a tall rising arc, drifts out, stretches and fades in ~2 s.
RED_G8 = np.array([0.98, 0.34, 0.11])
COL_P8_C = COL_P7_C; COL_P8_G = height_mix(GLOW_S, GLOW_F, RED_G8)
BREAKS = [2.2, 8.4]
BREAK_LIFE = 2.0
def break_origin(te):
    best = None
    for k in range(3):
        u = te / 6 + k / 3; cyc = math.floor(u); p = u - cyc
        if not (0.2 < p < 0.6): continue
        e = math.sin(math.pi * p) ** 1.1
        sc = 1 + 0.10 * p
        rot = (cyc * 3 + k + 1) * 2.39996
        # (in the mock, a tall arc that's in view: not behind the bottom labels)
        cands = [(h, a0 + rot) for a0, h, size in ARCS_OF[k] if math.sin(a0 + rot) > -0.35 and math.cos(a0 + rot) < 0.55 and h > 12]
        if not cands: continue
        h, ang0 = max(cands)
        rad = (RC + h * 0.95) * sc
        if best is None or e * h > best[0]: best = (e * h, ang0, rad)
    return best
def first_origin(te0):
    # the first moment at/after te0 with a tall arc in view
    for d in np.arange(0, 3, 0.1):
        o = break_origin(te0 + d)
        if o: return te0 + d, o
    return te0, None
BREAKS, ORIG = [], {}
for te0 in ((1.0, 6.6) if (len(sys.argv) > 2 and sys.argv[2] == 'p10') else (1.8, 7.6)):
    te, o = first_origin(te0); BREAKS.append(te); ORIG[te] = o
print('breakaways', [(round(te, 1), None if ORIG[te] is None else (round(math.degrees(ORIG[te][1]) % 360), round(ORIG[te][2]))) for te in BREAKS])
# Dec 20 10:26 (user on P8: "the breakaway plasma looks more like a firebolt than what it is",
# pointing at NOAA GOES-West's eruptive prominence, Mar 30-31 2021, SUVI 304 A): an eruption is
# a tangle of filaments lifting off the top of the prominence, swelling, thinning into wisps as
# it rises and dissolving, while some threads drain back down to the surface. P9: that, slowly
# (4.5 s), at the top of a tall arc.
def eruption_sprite(seed):
    # a loose tangle of filament loops, drawn once at 4x: 1 unit = 64 px, centered
    r = np.random.default_rng(seed)
    N = 256 * SS // 2
    img = np.zeros((N, N), np.float32)
    c = N / 2; U = N / 4
    for f in range(16):
        cx_, cy_ = r.normal(0, 0.28), r.normal(0, 0.22)
        ax, ay = r.uniform(0.35, 0.9), r.uniform(0.25, 0.7)
        ph = r.uniform(0, 6.3); turns = r.uniform(0.5, 1.0); w = r.uniform(0.5, 1.0)
        pts, val = [], []
        for u in np.linspace(0, turns, 120):
            th = 2 * math.pi * u + ph
            wob = 1 + 0.18 * math.sin(5 * th + ph) + 0.1 * math.sin(9 * th)
            pts.append((c + U * (cx_ + ax * wob * math.cos(th)), c - U * (cy_ + ay * wob * math.sin(th))))
            val.append(max(0, 0.5 + 0.5 * math.sin(7 * u * 6.28 + ph)) * math.sin(math.pi * u / turns))
        P = np.array(pts)
        for j in range(len(P) - 1):
            v = (val[j] + val[j + 1]) / 2
            if v < 0.03: continue
            cv2.line(img, tuple(P[j].astype(int)), tuple(P[j + 1].astype(int)), float(v), max(1, int(w * SS)), cv2.LINE_AA)
    # threads hanging down from it (they drain back to the surface)
    drains = np.zeros_like(img)
    for f in range(5):
        x0 = c + U * r.normal(0, 0.35); pts = []
        for u in np.linspace(0, 1, 60):
            pts.append((x0 + U * 0.25 * math.sin(u * 4 + f), c + U * (0.2 + 1.4 * u)))
        P = np.array(pts).astype(np.int32).reshape(-1, 1, 2)
        cv2.polylines(drains, [P], False, 0.7, max(1, int(0.6 * SS)), cv2.LINE_AA)
    return img, drains
SPR = {}
def sprite_at(te):
    if te not in SPR: SPR[te] = eruption_sprite(int(te * 10) + 7)
    return SPR[te]
def place_sprite(spr, x, y, unit, ang, blur):
    # unit: screen px per sprite unit; ang: outward direction (math angle); the sprite's up = outward
    N = spr.shape[0]; U = N / 4
    k = unit / U
    rot = math.degrees(ang - math.pi / 2)
    M = cv2.getRotationMatrix2D((N / 2, N / 2), rot, k)
    M[0, 2] += x - N / 2; M[1, 2] += y - N / 2
    out = cv2.warpAffine(spr, M, (S, S), flags=cv2.INTER_AREA, borderValue=0)
    if blur > 0.3: out = cv2.GaussianBlur(out, (0, 0), blur)
    return out
ERUPT_LIFE = 4.5
def eruption(t):
    core = np.zeros_like(rpx); glow = np.zeros_like(rpx); at = None
    for te in BREAKS:
        tau = t - te; o = ORIG[te]
        if o is None or not (0 <= tau <= ERUPT_LIFE): continue
        _, ang0, rad0 = o
        q = tau / ERUPT_LIFE
        rad = rad0 - 4 + 58 * q ** 1.3                 # lifts slowly, then faster
        ang = ang0 + 0.04 * q
        x, y = CX + rad * math.cos(ang), CY - rad * math.sin(ang)
        unit = 10 + 22 * q                              # swells
        e = min(1, tau / 0.5) * (1 - q) ** 1.1          # fades as it thins
        spr, dr = sprite_at(te)
        c1 = place_sprite(spr, x, y, unit, ang, 0.4 + 1.6 * q)
        d1 = place_sprite(dr, x, y, unit, ang, 0.6 + 1.2 * q) * max(0, 1 - q * 1.8)   # drains go first
        core += e * c1 + e * 0.7 * d1
        glow += e * cv2.GaussianBlur(c1, (0, 0), 3 + 3 * q) * 1.6
        at = (x, y)
    return core * outm, glow * outm, at
# Dec 20 10:53 (user: "P9 looks like it's shooting out sparkles. examine the images again"): P9's
# strands switched on and off along their length, so as the tangle blurred and faded it broke into
# specks. In GOES-West's eruption the prominence itself erupts: the arc's top balloons out into a
# big loop of continuous, ropey strands, its legs anchored and stretching, then the loop lets go
# and fades as it drifts out. P10: that, over 5 s, drawn as one arc.
ERUPT2 = 5.0
def eruption2(t):
    # a keyhole loop in the arc's own frame: legs from the feet up to a narrow neck, then a round
    # balloon on top that swells (radius x3), rises, lets go of the legs and drifts out, fading
    core = np.zeros((S * 2, S * 2), np.float32); glow = np.zeros_like(core); at = None
    for te in BREAKS:
        tau = t - te; o = ORIG[te]
        if o is None or not (0 <= tau <= ERUPT2): continue
        _, ang0, rad0 = o
        q = tau / ERUPT2
        h0 = rad0 - RC
        grow = smooth_(q / 0.65)
        w0 = 2 * RC * math.radians(4.5)                   # the feet's spread (px)
        neck = h0 * (0.3 + 0.35 * grow)                  # where the legs meet the balloon
        Rb = w0 * (0.45 + 0.85 * grow)                   # the balloon's radius
        lift = 22 * smooth_((q - 0.5) / 0.5)             # it rises off once it lets go
        legs = 1 - smooth_((q - 0.5) / 0.3)
        e = min(1, tau / 0.4) * (1 - smooth_((q - 0.62) / 0.38))
        nx, ny = math.cos(ang0), -math.sin(ang0)         # outward, screen coords
        tx, ty = math.sin(ang0), math.cos(ang0)          # along the ring
        bx, by = CX + RC * nx, CY + RC * ny
        rng_ = np.random.default_rng(int(te * 10))
        for f in range(10):
            off = rng_.uniform(-0.12, 0.12); sz = rng_.uniform(0.9, 1.08); w = rng_.uniform(0.5, 0.9); ph = rng_.uniform(0, 6.3)
            pts, val = [], []
            for u in np.linspace(0, 1, 160):
                if u < 0.18:                               # left leg: foot -> neck
                    k = u / 0.18; x = -w0 / 2 * (1 - 0.35 * k); y = neck * k; leg = True
                elif u > 0.82:                             # right leg: neck -> foot
                    k = (1 - u) / 0.18; x = w0 / 2 * (1 - 0.35 * k); y = neck * k; leg = True
                else:                                      # the balloon, round from the left neck over the top
                    k = (u - 0.18) / 0.64
                    th = math.radians(-120 - 300 * k) if False else math.pi * (1.25 - 1.5 * k)
                    cy_b = neck + Rb * 0.75
                    x = Rb * sz * math.cos(th); y = cy_b + Rb * sz * math.sin(th) + lift; leg = False
                x += off * w0 + 0.8 * math.sin(7 * u * math.pi + ph) * grow
                pts.append((bx + x * tx + y * nx, by + x * ty + y * ny))
                val.append(legs if leg else 1.0)
            P = np.array(pts) * 2
            for j in range(len(P) - 1):
                v = (val[j] + val[j + 1]) / 2 * e
                if v < 0.02: continue
                cv2.line(core, tuple(P[j].astype(int)), tuple(P[j + 1].astype(int)), float(v), max(1, int(w * 2)), cv2.LINE_AA)
                cv2.line(glow, tuple(P[j].astype(int)), tuple(P[j + 1].astype(int)), float(v) * 0.7, 6, cv2.LINE_AA)
        at = (bx + (neck + Rb) * nx, by + (neck + Rb) * ny)
    core = cv2.resize(cv2.GaussianBlur(core, (0, 0), 0.7), (S, S), interpolation=cv2.INTER_AREA)
    glow = cv2.resize(cv2.GaussianBlur(glow, (0, 0), 5), (S, S), interpolation=cv2.INTER_AREA)
    return np.clip(core, 0, 1) * outm, np.clip(glow * 1.4, 0, 1) * outm, at
def smooth_(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def breakaway(t):
    core = np.zeros_like(rpx); glow = np.zeros_like(rpx); at = None
    for te in BREAKS:
        tau = t - te
        o = ORIG[te]
        if o is None or not (0 <= tau <= BREAK_LIFE): continue
        _, ang0, rad0 = o
        q = tau / BREAK_LIFE
        rad = rad0 + 42 * q ** 0.8
        ang = ang0 + 0.05 * q
        x, y = CX + rad * math.cos(ang), CY - rad * math.sin(ang)
        L = 3 + 8 * q; Wd = 2.2 - 0.9 * q
        e = min(1, tau / 0.25) * (1 - q) ** 1.2
        ux, uy = math.cos(ang), -math.sin(ang)
        dx, dy = xx - x, yy - y
        along = dx * ux + dy * uy; across = -dx * uy + dy * ux
        core += e * np.exp(-(along / L) ** 2 - (across / Wd) ** 2)
        glow += e * 0.8 * np.exp(-(along / (L * 1.8)) ** 2 - (across / (Wd * 3)) ** 2)
        at = (x, y)
    return core, glow, at

def draw(t, mode):
    if mode == 'now': return frame_len(t, 0.5)
    light = light_with(t, h1) * vis
    img = plate + 255 * np.minimum(np.clip(light, 0, 1.2)[..., None] * SUN, 1.0)
    if mode not in ('p3', 'p4', 'p5', 'p6', 'p7', 'p8', 'p9', 'p10'): img = img + 255 * (np.clip(long_rays(t) * vis, 0, 1))[..., None] * SUN
    if mode in ('p5', 'p7', 'p8', 'p9', 'p10'):
        c, g = arcs(t)
        CC, GG = {'p7': (COL_P7_C, COL_P7_G), 'p8': (COL_P8_C, COL_P8_G), 'p9': (COL_P8_C, COL_P8_G), 'p10': (COL_P8_C, COL_P8_G)}.get(mode, (COL_P5_C, COL_P5_G))
        img = img + 255 * (np.clip(g * 0.7 * vis, 0, 1))[..., None] * GG
        img = img + 255 * (np.clip(c * 0.85 * vis, 0, 1))[..., None] * CC
        if mode == 'p10':
            bc, bg, _ = eruption2(t)
            img = img + 255 * (np.clip(bg * 0.8 * vis, 0, 1))[..., None] * RED_G8 + 255 * (np.clip(bc * 0.95 * vis, 0, 1))[..., None] * CORE_F
        if mode == 'p9':
            bc, bg, _ = eruption(t)
            img = img + 255 * (np.clip(bg * 0.9 * vis, 0, 1))[..., None] * RED_G8 + 255 * (np.clip(bc * 1.35 * vis, 0, 1))[..., None] * np.array([1.0, 0.72, 0.5])
        if mode == 'p8':
            bc, bg, _ = breakaway(t)
            img = img + 255 * (np.clip(bg * 0.8 * vis, 0, 1))[..., None] * RED_G8 + 255 * (np.clip(bc * 0.9 * vis, 0, 1))[..., None] * CORE_F
    elif mode == 'p6':
        cs_, gs_, ct_, gt_ = arcs(t, True)
        img = img + 255 * (np.clip(gs_ * 0.7 * vis, 0, 1))[..., None] * GLOW_S + 255 * (np.clip(gt_ * 0.7 * vis, 0, 1))[..., None] * GLOW_F
        img = img + 255 * (np.clip(cs_ * 0.85 * vis, 0, 1))[..., None] * CORE_S + 255 * (np.clip(ct_ * 0.85 * vis, 0, 1))[..., None] * CORE_F
    else:
        c, g = arcs(t)
        cg, gg = (CORE_F, GLOW_F) if mode in ('p2', 'p4') else (CORE_S, GLOW_S)
        img = img + 255 * (np.clip(g * 0.7 * vis, 0, 1))[..., None] * gg
        img = img + 255 * (np.clip(c * 0.85 * vis, 0, 1))[..., None] * cg
    img = np.clip(img, 0, 255)
    return np.clip(img * (1 - btn[..., None]) + frame * btn[..., None], 0, 255)
OPTS_A = [('Now (as built)', 'now'), ('P1 Sunlight arcs + long rays (my pick)', 'p1'), ('P2 Fiery arcs + long rays', 'p2'), ('P3 Sunlight arcs, no rays', 'p3')]
# Dec 20 10:07 (user: "Can you show me the last option but with the fiery arcs"): P4, fiery arcs, no rays
P4 = P4_ARG
if P4: OPTS_A = [('P3 Sunlight arcs, no rays', 'p3'), ('P4 Fiery arcs, no rays', 'p4')]
P5 = P5_ARG
if P5: OPTS_A = [('P3 Sunlight arcs', 'p3'), ('P5 Red tops (my pick)', 'p5'), ('P6 Big arcs red', 'p6')]
if P8_ARG: P5 = True; OPTS_A = [('P7', 'p7'), ('P8 Less red + breakaways', 'p8')]
if P9_ARG: OPTS_A = [('P8 (the firebolt)', 'p8'), ('P9 Eruptions', 'p9')]
if P10_ARG: OPTS_A = [('P9 (sparkles)', 'p9'), ('P10 The arc erupts', 'p10')]
if P7_ARG: P5 = True; OPTS_A = [('P5 Red tops', 'p5'), ('P7 Red tops, P6 shading', 'p7'), ('P6 Big arcs red', 'p6')]
font = ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf', 19)
T = 380; W, H = T * 2 + 6, T * 2 + 6
if P4 or P5: W, H = T * 3 + 12, T
FPS, SECS = 24, 12
ZC = (CX, CY - RC)
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                       '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', OUT_A], stdin=subprocess.PIPE)
for i in range(FPS * SECS):
    t = i / FPS
    canvas = Image.new('RGB', (W, H))
    for kk, (name, mode) in enumerate(OPTS_A):
        tl = Image.fromarray(draw(t, mode).astype(np.uint8)).crop((10, 0, 390, 380))
        d = ImageDraw.Draw(tl); d.rectangle((0, 0, T, 27), fill=(8, 16, 34)); d.text((8, 3), name, font=font, fill=(255, 176, 0))
        canvas.paste(tl, ((kk * (T + 6), 0) if (P4 or P5) else ((kk % 2) * (T + 6), (kk // 2) * (T + 6))))
        if P8_ARG and mode == ('p10' if P10_ARG else 'p9' if P9_ARG else 'p8'):
            _, _, at = (eruption2(t) if P10_ARG else eruption(t) if P9_ARG else breakaway(t))
            if at is not None: ZC = at
            zx, zy = ZC
            x0 = int(min(max(zx - 95, 10), 390 - 190)); y0 = int(min(max(zy - 95, 0), 380 - 190))
            z = Image.fromarray(draw(t, mode).astype(np.uint8)).crop((x0, y0, x0 + 190, y0 + 190)).resize((T, T), Image.BICUBIC)
            dz = ImageDraw.Draw(z); dz.rectangle((0, 0, T, 27), fill=(8, 16, 34)); dz.text((8, 3), ('P10' if P10_ARG else 'P9' if P9_ARG else 'P8') + ', 2x (follows the eruptions)', font=font, fill=(255, 176, 0))
            canvas.paste(z, (2 * (T + 6), 0))
        if P4 and mode == 'p4':
            z = Image.fromarray(draw(t, mode).astype(np.uint8)).crop((200, 0, 390, 190)).resize((T, T), Image.BICUBIC)
            dz = ImageDraw.Draw(z); dz.rectangle((0, 0, T, 27), fill=(8, 16, 34)); dz.text((8, 3), 'P4, 2x', font=font, fill=(255, 176, 0))
            canvas.paste(z, (2 * (T + 6), 0))
    ff.stdin.write(np.asarray(canvas).tobytes())
    if i == int(FPS * 2.5): canvas.save(OUT_A.rsplit('.', 1)[0] + '.png')
ff.stdin.close(); ff.wait()
