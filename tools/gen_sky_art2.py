# Art for the Dec 20 sky (user 12:45 "Go ahead with all changes!"), from the
# approved mocks. Colored art is premultiplied for ADD (rgb = color / alpha).
#  * mm_arcs_1..2 (1024, +-1.5 map radii): the sun's plasma arcs (P3's arcs
#    with P7's shading and P8's less-red tops, mock/minimap_sun_arcs.py):
#    bundles of fine filaments with both feet on the ring, colored by height
#    (sunlight low, hot orange higher, red-orange only on the tall tops); the
#    legs run on under the ring from .8 R, so they rise out of it in game.
#    Also writes AetherSkins/AetherSkins_SkyData.lua: each sheet's tall arcs.
#  * mm_erupt (1024, 4 x 4 cells of 256): P10, an arc erupting over 5 s in 16
#    frames: its top balloons into a loop, lets go of its legs, rises, fades.
#    Local frame: the arc's feet on the cell's center line, outward = up.
#  * mm_cloud_puff (1024 x 512), mm_cloud_big (2048 x 1024): fair-weather
#    cloud shapes (mock/minimap_sky_clouds.py): small puffs, and big clouds
#    5x larger with fine billows on them. mm_cloud_storm (1024 x 512): rain's
#    C7 banks (mock/minimap_rain_clouds.py c7hd). All tileable.
#  * mm_cloud_out (512, +-1.6): outside the map's face (clouds pass behind the
#    map, over the ring); mm_cloud_sec_1..4: the same in four soft sectors
#    (right, top, left, bottom), for the light that comes from the ring.
#  (The emblem was to be recolored E3; the user dropped it at 12:50: "Let's
#  get rid of the shield and swords".)
import math, struct, numpy as np, cv2
from PIL import Image
ROOT = '/home/claude/aether-suite/'
MEDIA = ROOT + 'AetherHub/Media/'
def write_rgba(n, rgba):
    a = np.clip(np.round(rgba * 255), 0, 255).astype(np.uint8)
    h, w = a.shape[:2]
    with open(MEDIA + n + '.tga', 'wb') as fh:
        fh.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8))
        fh.write(a[::-1][..., [2, 1, 0, 3]].tobytes())
def write(n, alpha):
    a = np.ones(alpha.shape + (4,), np.float32); a[..., 3] = np.clip(alpha, 0, 1); write_rgba(n, a)
def write_add(n, rgb):
    al = np.clip(rgb.max(2), 0, 1)
    out = np.zeros(rgb.shape[:2] + (4,), np.float32)
    out[..., :3] = np.where(al[..., None] > 1e-4, np.clip(rgb, 0, 1) / np.maximum(al[..., None], 1e-4), 0); out[..., 3] = al
    write_rgba(n, out)
RCR = 409.5 / 399.3
MPX = 147.7                                      # the mocks' map radius in pixels
def smooth(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)

# ------------------------------------------------------------- the arcs
N, SPAN, SS = 1024, 1.5, 2
P = N / 2 / SPAN / MPX                           # texels per mock pixel (2.31)
C = N * SS / 2; RC = RCR * MPX                   # canvas center; the ring's line in mock px
def cpt(rad, ang): return (C + rad * P * SS * math.cos(ang), C - rad * P * SS * math.sin(ang))
TALL = 0.38
def arc_sheet(n, seed):
    r = np.random.default_rng(seed)
    core = np.zeros((N * SS, N * SS), np.float32); glow = np.zeros_like(core); tall = []
    for _ in range(n):
        a0 = r.uniform(0, 2 * math.pi)
        size = 0.2 + 0.8 * r.uniform(0, 1) ** 2.0
        span = math.radians(4 + 15 * size); h = 6 + 30 * size
        lean = r.uniform(-0.5, 0.5); skew = r.uniform(-0.35, 0.35)
        nf = 5 + int(6 * size)
        if size > TALL: tall.append((a0 + lean * span * 0.5, h))
        for f in range(nf):
            hf = h * r.uniform(0.7, 1.15); df = r.uniform(-0.18, 0.18) * span
            tw = r.uniform(-1, 1) * 0.12 * span; ph = r.uniform(0, 6.3)
            cut = r.uniform(0.75, 1.0) if r.uniform() < 0.35 else 1.0
            pts, val = [], []
            for u in np.linspace(-0.3, 1.3, 160):
                uu = min(max(u, 0), 1)
                ang = a0 - span / 2 + span * uu + df * math.sin(math.pi * uu) + lean * span * math.sin(math.pi * uu) ** 2 \
                      + tw * math.sin(3 * math.pi * uu + ph)
                env = math.sin(math.pi * uu) ** 0.8 * (1 + skew * (uu - 0.5) * 2)
                rad = RC + hf * env
                if u < 0 or u > 1: rad = RC - abs(u - uu) * 0.6 * RC
                rad = max(rad, 0.8 * RC)
                pts.append(cpt(rad, ang))
                b = (0.55 + 0.45 * math.sin(uu * 9 + ph) * math.sin(uu * 4.3 + 2 * ph)) * (1.0 if uu <= cut else 0.0)
                b *= 1.0 + 0.5 * math.exp(-(uu / 0.12) ** 2) + 0.5 * math.exp(-((uu - 1) / 0.12) ** 2)
                val.append(max(0.0, b))
            Q = np.array(pts)
            wpx = max(1, int(r.uniform(0.4, 0.8) * 4)) / 4 * P * SS
            for j in range(len(Q) - 1):
                v = (val[j] + val[j + 1]) / 2
                if v <= 0.02: continue
                p0 = tuple(np.round(Q[j] * 16).astype(int)); p1 = tuple(np.round(Q[j + 1] * 16).astype(int))
                cv2.line(core, p0, p1, float(min(1.0, v)), max(1, int(round(wpx))), cv2.LINE_AA, 4)
                cv2.line(glow, p0, p1, float(min(1.0, v)) * 0.6, int(round(3.0 * P * SS)), cv2.LINE_AA, 4)
    core = cv2.resize(cv2.GaussianBlur(core, (0, 0), 0.5 * P * SS), (N, N), interpolation=cv2.INTER_AREA)
    glow = cv2.resize(cv2.GaussianBlur(glow, (0, 0), 4.0 * P * SS), (N, N), interpolation=cv2.INTER_AREA)
    return np.clip(core, 0, 1), np.clip(glow * 1.3, 0, 1), tall
yy, xx = np.mgrid[0:N, 0:N] + 0.5
rr = np.hypot(xx - N / 2, yy - N / 2) / (N / 2) * SPAN
dd = np.clip(rr - RCR, 0, None) * MPX
m1 = np.clip((dd - 13) / 11, 0, 1)[..., None]; m2 = np.clip((dd - 24) / 12, 0, 1)[..., None]
def hmix(a, b, c): a, b, c = map(np.array, (a, b, c)); return (a * (1 - m1) + b * m1) * (1 - m2) + c * m2
CORE_S, GLOW_S = (1.0, 0.96, 0.80), (1.0, 0.88, 0.48)
CORE_F, GLOW_F = (1.0, 0.90, 0.62), (1.0, 0.42, 0.10)
RED_G8 = (0.98, 0.34, 0.11)
CC, GG = hmix(CORE_S, CORE_F, CORE_F), hmix(GLOW_S, GLOW_F, RED_G8)
lua = ['-- Generated by tools/gen_sky_art2.py: the tall arcs on each of mm_arcs_1..2',
       '-- (angle on the art in radians, height above the ring in map radii), for the eruptions.',
       'AetherSkins_ARC_TALL = {']
# Dec 20 20:01 (user: "there are way too many active arcs ... no more than two
# active ones at a time"): two sheets of one arc each (a tall one, where the
# eruptions start); in game they take turns, so one or two show, never more.
for k in range(2):
    seed = 300 + 10 * k
    while True:
        c, g, tall = arc_sheet(1, seed)
        if tall: break
        seed += 1
    write_add('mm_arcs_%d' % (k + 1), g[..., None] * 0.7 * GG + c[..., None] * 0.85 * CC)
    lua.append('    { ' + ', '.join('{ %.4f, %.4f }' % (a % (2 * math.pi), h / MPX) for a, h in tall) + ' },')
lua.append('}')
open(ROOT + 'AetherSkins/AetherSkins_SkyData.lua', 'w', newline='\n').write('\n'.join(lua) + '\n')

# ------------------------------------------------------------- the eruption (P10)
CELL, FR, H0 = 256, 16, 28.0                     # 16 frames over 5 s; drawn for an arc 28 px tall
UPX = CELL / (2 * 73.5)                          # texels per mock px: content within 52 px of (0, 48)
def sm(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
atlas = np.zeros((1024, 1024, 3), np.float32)
for fi in range(FR):
    q = fi / (FR - 1) * 0.98 + 0.01
    S2 = 2; Z = CELL * S2
    core = np.zeros((Z, Z), np.float32); glow = np.zeros_like(core)
    grow = sm(q / 0.65); w0 = 2 * RC * math.radians(4.5)
    neck = H0 * (0.3 + 0.35 * grow); Rb = w0 * (0.45 + 0.85 * grow)
    lift = 22 * sm((q - 0.5) / 0.5); legs = 1 - sm((q - 0.5) / 0.3)
    e = min(1, q * 5.0 / 0.4) * (1 - sm((q - 0.62) / 0.38))
    rng_ = np.random.default_rng(66)
    def to_px(x, y): return (Z / 2 + x * UPX * S2, Z / 2 - (y - 48) * UPX * S2)
    for f in range(10):
        off = rng_.uniform(-0.12, 0.12); sz = rng_.uniform(0.9, 1.08); w = rng_.uniform(0.5, 0.9); ph = rng_.uniform(0, 6.3)
        pts, val = [], []
        for u in np.linspace(0, 1, 200):
            if u < 0.18: k = u / 0.18; x = -w0 / 2 * (1 - 0.35 * k); y = neck * k; leg = True
            elif u > 0.82: k = (1 - u) / 0.18; x = w0 / 2 * (1 - 0.35 * k); y = neck * k; leg = True
            else:
                k = (u - 0.18) / 0.64; th = math.pi * (1.25 - 1.5 * k)
                x = Rb * sz * math.cos(th); y = neck + Rb * 0.75 + Rb * sz * math.sin(th) + lift; leg = False
            x += off * w0 + 0.8 * math.sin(7 * u * math.pi + ph) * grow
            pts.append(to_px(x, y)); val.append(legs if leg else 1.0)
        Q = np.array(pts)
        for j in range(len(Q) - 1):
            v = (val[j] + val[j + 1]) / 2 * e
            if v < 0.02: continue
            p0 = tuple(np.round(Q[j] * 16).astype(int)); p1 = tuple(np.round(Q[j + 1] * 16).astype(int))
            cv2.line(core, p0, p1, float(v), max(1, int(round(w * UPX * S2))), cv2.LINE_AA, 4)
            cv2.line(glow, p0, p1, float(v) * 0.7, int(round(3 * UPX * S2)), cv2.LINE_AA, 4)
    core = cv2.resize(cv2.GaussianBlur(core, (0, 0), 0.35 * UPX * S2), (CELL, CELL), interpolation=cv2.INTER_AREA)
    glow = cv2.resize(cv2.GaussianBlur(glow, (0, 0), 2.5 * UPX * S2), (CELL, CELL), interpolation=cv2.INTER_AREA)
    rgb = np.clip(glow * 1.4, 0, 1)[..., None] * 0.8 * np.array(RED_G8) + np.clip(core, 0, 1)[..., None] * 0.95 * np.array(CORE_F)
    cy, cx = divmod(fi, 4)
    atlas[cy * CELL:(cy + 1) * CELL, cx * CELL:(cx + 1) * CELL] = rgb
write_add('mm_erupt', atlas)

# ------------------------------------------------------------- clouds
def fbm(seed, w, h, octs):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32)
    for sx, sy, amp in octs:
        n = r.normal(0, 1, (h, w)).astype(np.float32)
        n = cv2.GaussianBlur(np.tile(n, (3, 3)), (0, 0), sx, sigmaY=sy)[h:2 * h, w:2 * w]
        out += amp * n / (n.std() + 1e-6)
    return (out - out.min()) / np.ptp(out)
PUFF_O = ((18, 11, 1.0), (9, 6.5, 0.5), (4.5, 3.5, 0.22), (2.2, 2.0, 0.07), (36, 3.5, 0.42))
LO, HI = 0.62, 0.78
def shape(f, lo, hi, base, top):
    return smooth(f, lo, hi) * (base + (1 - base) * smooth(f, hi, hi + 0.12))
# Dec 20 13:45 / 15:14 / 15:20 (user, in game: "much too numerous ... a bit low
# def"; "fewer, sharper still, and slower"; "the clouds look like white
# smudges, not clouds ... Compare to the video you made of the day, night,
# dusk, dawn clouds"): the approved mock shades every cloud: lit toward the
# ring, blue-gray on the far side, thin wisps see-through. A flat shape in two
# flat colors is a smudge. So the shading is baked, as in the mock:
#   <name>       the cloud (alpha): its shadow-colored coat;
#   <name>_l1..4 its lit coat (alpha = the cloud x how lit, at half size: the
#                light changes slowly), lit from the map's middle as seen from
#                the right, top, left and bottom quarters (masks sec_1..4).
# Fewer: only the strongest of each field shows. Detail: the big clouds' art
# covers less sky (game span .36 of a 2048 art: 230 texels per map radius,
# ~1.6 per screen pixel; it repeats after ~4 map widths, ~8 minutes).
# Dec 20 15:29 (user: "get rid of spec size clouds. they're just noise"): any
# separate bit of cloud smaller than min_area texels is taken out (counted on
# the art tiled 3 x 3, so a cloud across its seam counts whole).
def despeck(a, min_area):
    h, w = a.shape
    big3 = np.tile((a > 0.06).astype(np.uint8), (3, 3))
    n, lab, st, _ = cv2.connectedComponentsWithStats(big3, connectivity=8)
    keep = (st[:, cv2.CC_STAT_AREA] >= min_area); keep[0] = False
    k = keep[lab][h:2 * h, w:2 * w].astype(np.float32)
    k = cv2.GaussianBlur(cv2.dilate(k, np.ones((5, 5), np.uint8)), (0, 0), 1.2)
    return a * np.clip(k, 0, 1)
# Dec 20 18:44 (user: "The cloud should dissipate, not fade out"): each cloud
# also has a frayed version, <name>_e (half size, with its own lit coats
# <name>_e_l1..4): thinner (a higher cut-off) and eaten at the edges by fine
# noise, so only wisps and the cores are left. The game blends the clouds
# from whole to frayed to gone as they drift out (masks mm_cloud_out / _oute).
def fine_noise(seed, w, h, s, sy=None):
    n = np.random.default_rng(seed).normal(0, 1, (h, w)).astype(np.float32)
    n = cv2.GaussianBlur(np.tile(n, (3, 3)), (0, 0), s, sigmaY=sy or s)[h:2 * h, w:2 * w]
    return n / (n.std() + 1e-6)
def bake(name, f, lo, hi, base, d, gain=6, min_area=0, erode=None):
    if erode:
        dlo, eat, seed = erode
        # (Dec 21 02:47 "terrible clouds": fine grit at half size made a speckled smear;
        # now wisps pulled out sideways, as a cloud thins: noise 12 texels across, 2.5
        # up/down (was 1.6 round), and the frayed cloud full size)
        fe = f - dlo - eat * np.clip(fine_noise(seed, f.shape[1], f.shape[0], 12.0, 2.5), 0, None)
        bake(name + '_e', fe, lo, hi, base, d, gain, 0, None)
        return bake(name, f, lo, hi, base, d, gain, min_area, None)
    a = shape(f, lo, hi, base, 0)
    if min_area: a = despeck(a, min_area)
    h, w = f.shape
    half = name.endswith('_e')
    write(name, a)
    for k in range(4):
        ph = k * math.pi / 2
        du, dv = -math.cos(ph) * d, math.sin(ph) * d          # a step toward the light (the map), in texels
        yy_, xx_ = np.mgrid[0:h, 0:w].astype(np.float32)
        fs = cv2.remap(f.astype(np.float32), xx_ + du, yy_ + dv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        lf = np.clip(0.5 + (f - fs) * gain, 0, 1)
        lit = cv2.resize(a * lf, (w // (4 if half else 2), h // (4 if half else 2)), interpolation=cv2.INTER_AREA)
        write('%s_l%d' % (name, k + 1), lit)
puff = fbm(11, 1024, 512, PUFF_O + ((1.1, 1.0, 0.05),))
bake('mm_cloud_puff', puff - 0.035, 0.74, 0.86, 0.8, 6.5, min_area=1500, erode=(0.06, 0.05, 31))
# the big ones: the same kind of field 5x larger, with the small field's
# billows laid on. Texels per map radius: puffs 1024 / (3.2 / .6) = 192, big
# 2048 / (3.2 / .36) = 230, so sizes x 5 x 230/192 = x6, billows x1.2
big = fbm(12, 2048, 1024, tuple((sx * 6.0, sy * 6.0, a) for sx, sy, a in PUFF_O))
fine = fbm(13, 2048, 1024, tuple((max(0.6, sx * 1.2), max(0.6, sy * 1.2), a) for sx, sy, a in PUFF_O + ((1.1, 1.0, 0.05),)))
# Dec 21 02:19 (user, at night in Dun Morogh: "'release' should be more varied
# with a stack of three clouds being very rare"): the clouds came out from
# behind the map in stacks (the noise put two or three in one column). Now a
# cloud that would be the third in a column (within what shows at once, about
# 420 texels up and down) is dropped, but for about 1 in 12; the clouds keep
# their shapes. In game the layer also wanders up and down.
def thin_stacks(f, lo, seed, reach_x=170, reach_y=420, triple=0.08, min_area=3000):
    # the field's clouds (above the cut-off), each kept unless it would be the
    # third in a column (within reach_x across and reach_y up/down, as the art
    # wraps); a third is kept only now and then (triple)
    h, w = f.shape
    big3 = np.tile((f > lo).astype(np.uint8), (3, 3))
    n, lab, st, cen = cv2.connectedComponentsWithStats(big3, connectivity=8)
    lab = lab[h:2 * h, w:2 * w]
    ids = [i for i in np.unique(lab) if i != 0 and st[i][cv2.CC_STAT_AREA] >= min_area]   # real clouds; specks go anyway
    # Dec 21 05:40 (user: "strangely angular cloud"): a cloud across the art's
    # seam shows up in the tiled copy as two pieces (one each side); each got its
    # own keep/drop, so a cloud could be cut dead straight along the seam. Now a
    # cloud is known by where it sits on the art (its centre, wrapped), and both
    # its pieces share one decision.
    def key(i): return (int(round(cen[i][0])) % w, int(round(cen[i][1])) % h)
    clouds = {}
    for i in ids: clouds.setdefault(key(i), []).append(i)
    keys = sorted(clouds); r = np.random.default_rng(seed); r.shuffle(keys)
    kept = []; keep_ids = []
    for k in keys:
        x, y = k
        near = sum(1 for (px, py) in kept if min(abs(px - x), w - abs(px - x)) < reach_x and min(abs(py - y), h - abs(py - y)) < reach_y)
        if near < 2 or r.uniform() < triple:
            kept.append((x, y)); keep_ids += clouds[k]
    keep = np.isin(lab, keep_ids).astype(np.float32)
    keep = cv2.GaussianBlur(cv2.dilate(keep, np.ones((9, 9), np.uint8)), (0, 0), 3)
    print('big clouds kept %d of %d' % (len(kept), len(keys)))
    return f * (0.5 + 0.5 * np.clip(keep, 0, 1))      # a dropped cloud's field falls well under the cut-off
fb = thin_stacks(0.8 * big + 0.2 * fine + 0.02, 0.675, 41)
# (their field changes slowly, so a tighter edge and a stronger light gain to match the puffs)
bake('mm_cloud_big', fb, 0.675, 0.735, 0.8, 7.8, 16, min_area=3000, erode=(0.035, 0.03, 32))
def fbm_hd(seed, w, h):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1
    for sx, sy in ((52, 22), (26, 12), (13, 7), (7, 4.5), (3.5, 2.8), (1.8, 1.5)):
        n = r.normal(0, 1, (h, w)).astype(np.float32)
        n = cv2.GaussianBlur(np.tile(n, (3, 3)), (0, 0), sx, sigmaY=sy)[h:2 * h, w:2 * w]
        out += amp * n / (n.std() + 1e-6); amp *= 0.52
    return (out - out.min()) / np.ptp(out)
storm = fbm_hd(3, 1024, 512)
bake('mm_cloud_storm', storm, 0.50, 0.66, 0.75, 4.0, min_area=800, erode=(0.08, 0.06, 33))
# masks, +-3.0 radii (Dec 20: 1.6 -> 2.6, the clouds go well past the corona; 18:45
# "horizontal plane can be a bit wider": 2.6 -> 3.0)
M, MS = 1024, 1.6     # Dec 21 02:47: back to 1.6, the clouds now end by ~1.43
yy, xx = np.mgrid[0:M, 0:M] + 0.5
x = (xx - M / 2) / (M / 2) * MS; y = (M / 2 - yy) / (M / 2) * MS
r = np.hypot(x, y); th = np.arctan2(y, x)
out = np.clip((r - (1 - 0.5 / MPX)) / (1.5 / MPX), 0, 1)
# not over the labels under the ring (the coordinates and zone pills), as in the mocks
labels = smooth(-y, RCR + 0.02, RCR + 0.05) * (1 - smooth(np.abs(x), 0.43, 0.47))
out = out * (1 - labels)
# Dec 20 13:41 (user, in game: "that, my friend, is a solid square"): the clouds
# ran to the layer's square edge and stopped there. Now they thin out well
# inside it, over a ragged edge (its reach changes round the map, so the
# fade is no circle either): thinning from ~1.1, gone by 1.41-1.59 radii.
def edge_noise(th):
    return sum(np.cos(j * th + p) * w for j, p, w in ((3, 0.7, .5), (5, 2.1, .35), (7, 4.4, .25), (11, 1.3, .15))) / 1.25
# Dec 20 13:53 (user: "Wait, so the clouds disappear just past the corona? That's
# not good"): the layer is +-2.6 radii; clouds reach out to ~2.1-2.5.
# Dec 20 18:44 (user: "about as heavy as I'd like to go ... There should be no
# clouds above/below the minimap. The cloud should dissipate, not fade out"):
# clouds pass only to the map's sides (gone above/below: |y| past ~1.0-1.2);
# how far out a point is (o: 0 whole, 1 gone) runs out sideways as before and
# up/down from .7 R; whole clouds give way to their frayed version
# (o .25-.55), which gives way to nothing (o .7-1).
# Dec 21 02:47 (user: "reduce horizontal cloud distance limit ... set the limit at 50% the
# distance between the minimap and the leftmost cloud"; measured on their shot: the ring
# 147 px out, that cloud 246 px, so the limit 197 px = ~1.38 map radii): clouds end by
# 1.33-1.43 (was 2.45-2.85), fraying over the last .35.
reach = 1.38 + 0.05 * edge_noise(th)
o_r = np.clip((r - (reach - 0.35)) / 0.35, 0, 1)
ytop = 0.95 + 0.06 * edge_noise(th * 2 + 1.0)
o_y = np.clip((np.abs(y) - (ytop - 0.30)) / 0.45, 0, 1)
o = np.maximum(o_r, o_y)
whole = 1 - smooth(o, 0.25, 0.55)
frayed = smooth(o, 0.25, 0.55) * (1 - smooth(o, 0.70, 1.0))
def sectors(base_mask, stem):
    for k in range(4):
        d = np.abs((th - k * math.pi / 2 + math.pi) % (2 * math.pi) - math.pi)
        wgt = 1 - smooth(d, math.radians(35), math.radians(55))      # 1 within 35 deg, 0 past 55: overlaps sum to 1
        write('%s_%d' % (stem, k + 1), cv2.resize(wgt * base_mask, (512, 512), interpolation=cv2.INTER_AREA))
write('mm_cloud_out', cv2.resize(out * whole, (512, 512), interpolation=cv2.INTER_AREA))
write('mm_cloud_oute', cv2.resize(out * frayed, (512, 512), interpolation=cv2.INTER_AREA))
sectors(out * whole, 'mm_cloud_sec')
sectors(out * frayed, 'mm_cloud_sece')

print('ok')
