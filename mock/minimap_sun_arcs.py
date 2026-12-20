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
    for _ in range(n):
        a0 = r.uniform(0, 2 * math.pi)
        size = 0.2 + 0.8 * r.uniform(0, 1) ** 2.0
        tall = size > TALL
        span = math.radians(4 + 15 * size)
        h = 6 + 30 * size
        lean = r.uniform(-0.5, 0.5); skew = r.uniform(-0.35, 0.35)
        nf = 5 + int(6 * size)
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
def draw(t, mode):
    if mode == 'now': return frame_len(t, 0.5)
    light = light_with(t, h1) * vis
    img = plate + 255 * np.minimum(np.clip(light, 0, 1.2)[..., None] * SUN, 1.0)
    if mode not in ('p3', 'p4', 'p5', 'p6', 'p7'): img = img + 255 * (np.clip(long_rays(t) * vis, 0, 1))[..., None] * SUN
    if mode in ('p5', 'p7'):
        c, g = arcs(t)
        CC, GG = (COL_P7_C, COL_P7_G) if mode == 'p7' else (COL_P5_C, COL_P5_G)
        img = img + 255 * (np.clip(g * 0.7 * vis, 0, 1))[..., None] * GG
        img = img + 255 * (np.clip(c * 0.85 * vis, 0, 1))[..., None] * CC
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
if P7_ARG: P5 = True; OPTS_A = [('P5 Red tops', 'p5'), ('P7 Red tops, P6 shading', 'p7'), ('P6 Big arcs red', 'p6')]
font = ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf', 19)
T = 380; W, H = T * 2 + 6, T * 2 + 6
if P4 or P5: W, H = T * 3 + 12, T
FPS, SECS = 24, 12
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                       '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', OUT_A], stdin=subprocess.PIPE)
for i in range(FPS * SECS):
    t = i / FPS
    canvas = Image.new('RGB', (W, H))
    for kk, (name, mode) in enumerate(OPTS_A):
        tl = Image.fromarray(draw(t, mode).astype(np.uint8)).crop((10, 0, 390, 380))
        d = ImageDraw.Draw(tl); d.rectangle((0, 0, T, 27), fill=(8, 16, 34)); d.text((8, 3), name, font=font, fill=(255, 176, 0))
        canvas.paste(tl, ((kk * (T + 6), 0) if (P4 or P5) else ((kk % 2) * (T + 6), (kk // 2) * (T + 6))))
        if P4 and mode == 'p4':
            z = Image.fromarray(draw(t, mode).astype(np.uint8)).crop((200, 0, 390, 190)).resize((T, T), Image.BICUBIC)
            dz = ImageDraw.Draw(z); dz.rectangle((0, 0, T, 27), fill=(8, 16, 34)); dz.text((8, 3), 'P4, 2x', font=font, fill=(255, 176, 0))
            canvas.paste(z, (2 * (T + 6), 0))
    ff.stdin.write(np.asarray(canvas).tobytes())
    if i == int(FPS * 2.5): canvas.save(OUT_A.rsplit('.', 1)[0] + '.png')
ff.stdin.close(); ff.wait()
