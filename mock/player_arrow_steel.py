# The burning player arrow, round 3 (user Dec 27 05:33-05:34: a riveted steel
# pointer, its core glowing red and blue, with tongues of flame). All drawn here; nothing is
# taken from his clip or picture, whose source we don't know.
# python3 player_arrow_steel.py <his 03:15 Ratchet shot> <out.gif> <still.png> <his pointer picture>
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
shot, out = sys.argv[1], sys.argv[2]
im = Image.open(shot).convert('RGB'); K = im.size[0] / 2419
S, R = 7, 27
cx, cy = 2239.5 * K, 222 * K; r = round(R * K); x0, y0 = round(cx) - r, round(cy) - r
nat = im.crop((x0, y0, x0 + 2 * r, y0 + 2 * r)); bg = nat.resize((2 * r * S, 2 * r * S), Image.LANCZOS)
W = bg.width; CX, CY = (cx - x0) * S, (cy - y0) * S
L = 20 * 1.41 * K * S; F0 = math.radians(205)
fw, sd = (math.sin(F0), -math.cos(F0)), (math.cos(F0), math.sin(F0))
def P(a, b): return (CX + fw[0] * a * L + sd[0] * b * L, CY + fw[1] * a * L + sd[1] * b * L)
A2 = 3; up = lambda p: (p[0] * A2, p[1] * A2)
INK = (10, 14, 26, 255); RED, BLU = (226, 58, 22), (40, 128, 240)
def art(outline, polys, edge=.10, lines=()):
    l = Image.new('RGBA', (W * A2, W * A2)); d = ImageDraw.Draw(l); q = [up(P(*p)) for p in outline]; e = edge * L * A2
    d.line(q + q[:2], fill=INK, width=int(e))
    for p in q: d.ellipse([p[0] - e / 2, p[1] - e / 2, p[0] + e / 2, p[1] + e / 2], fill=INK)
    for pts, c in polys: d.polygon([up(P(*p)) for p in pts], fill=c + (255,))
    for pts, c, w in lines: d.line([up(P(*p)) for p in pts], fill=c + (255,), width=int(w * L * A2), joint='curve')
    return l.resize((W, W), Image.LANCZOS)
TIP, LE, RI, NO = (.46, 0), (-.42, -.31), (-.42, .31), (-.23, 0)
yy, xx = np.mgrid[0:W, 0:W].astype(np.float32)
AL = ((xx - CX) * fw[0] + (yy - CY) * fw[1]) / L; AC = ((xx - CX) * sd[0] + (yy - CY) * sd[1]) / L
def scale(pts, k, c): return [(c[0] + (a - c[0]) * k, c[1] + (b - c[1]) * k) for a, b in pts]
def mix(a, b, t): return tuple(int(x + (y - x) * t) for x, y in zip(a, b))
def dark(outline, facets, rim, c, k):
    """A steel plate, a dark groove, and a faceted dark center lit red and blue by its flames."""
    n = len(outline); tint = lambda p, q: (150, 92, 80) if p[1] + q[1] < 0 else (92, 120, 160)
    plate = [([outline[i], outline[(i + 1) % n], c], mix((rim,) * 3, tint(outline[i], outline[(i + 1) % n]), .45)) for i in range(n)]
    return art(outline, plate + [(scale(outline, k + .08, c), (10, 13, 22))] + facets, edge=.085)
DART = [TIP, (-.44, .33), (-.24, 0), (-.44, -.33)]
PTR = [(.50, 0), (-.20, .37), (-.13, .13), (-.46, .13), (-.46, -.13), (-.13, -.13), (-.20, -.37)]
def build(outline, c, k):
    """Steel frame, dark groove, then a core that glows red on the left and blue on the right."""
    base = dark(outline, [], 168, c, k); n = len(outline)
    core = Image.new('L', (W * A2, W * A2)); ImageDraw.Draw(core).polygon([up(P(*p)) for p in scale(outline, k, c)], fill=255)
    core = np.asarray(core.resize((W, W), Image.LANCZOS), np.float32) / 255
    vein = lambda ph: np.exp(-(np.sin(AL * 13 + 2.2 * np.sin(AC * 15 + ph) + ph) / .30) ** 2)      # glowing cracks
    out = []
    for f in range(12):
        t = 2 * math.pi * f / 12; v = np.clip(.75 * vein(1 + .5 * math.sin(t)) + .55 * vein(3.6 + .5 * math.cos(t)), 0, 1)
        far = np.clip(np.abs(AC) / .16, .25, 1); side = np.clip((AC + .012) / .024, 0, 1)[..., None]
        red = np.stack([np.interp(v * far, [0, .5, 1], q) for q in ((178, 236, 255), (26, 84, 176), (12, 18, 30))], -1)
        blu = np.stack([np.interp(v * far, [0, .5, 1], q) for q in ((18, 40, 170), (72, 140, 226), (230, 238, 255))], -1)
        i = np.asarray(base, np.float32).copy(); i[..., :3] = i[..., :3] * (1 - core[..., None]) + (red * (1 - side) + blu * side) * core[..., None]
        out.append(Image.fromarray(np.uint8(np.clip(i, 0, 255))))
    return out
# tongues of flame: a tapered curl from the edge, out and back, that grows, sways, and lets go
def tongues(edge, seed, n=5):
    rnd = random.Random(seed)
    return [(edge[0][0] + (edge[1][0] - edge[0][0]) * (k + .5) / n, edge[0][1] + (edge[1][1] - edge[0][1]) * (k + .5) / n,
             rnd.random(), rnd.uniform(.30, .44), rnd.uniform(.07, .10), rnd.choice((1, 2)), rnd.uniform(0, 6.28)) for k in range(n)]
def flame(img, ts, side, t, cols):
    for w_, shrink, col, al in ((1.5, 1.08, cols[0], .55), (1.0, 1.0, cols[1], .95), (.62, .84, cols[2], 1), (.30, .62, cols[3], 1)):
        l = Image.new('L', (W * 2, W * 2)); d = ImageDraw.Draw(l)
        for a, b, ph, ln, wd, sp, sw in ts:
            u = (ph + t * sp) % 1; grow = math.sin(math.pi * u) ** .6; length = ln * (.45 + .55 * grow) * shrink; x, y = a - .02, b - .05
            ang = math.radians(118 + 10 * math.sin(2 * math.pi * t + sw)); L1, R1 = [], []; m = 14
            for q in range(m + 1):
                v = q / m; an = ang + .95 * math.sin(3.4 * v - 2 * math.pi * t * sp + sw) * v
                wid = wd * w_ * (1 - v) ** .8 * (.55 + .45 * grow) * .5
                nx, ny = -math.sin(an), math.cos(an)
                L1.append((x + nx * wid, y + ny * wid)); R1.append((x - nx * wid, y - ny * wid))
                x += math.cos(an) * length / m; y += math.sin(an) * length / m
            d.polygon([(lambda z: (z[0] * 2, z[1] * 2))(P(p[0], p[1] * side)) for p in L1 + R1[::-1]], fill=int(255 * al))
        l = l.resize((W, W), Image.LANCZOS).filter(ImageFilter.GaussianBlur(L * (.035 if w_ > 1.2 else .012)))
        img.paste(Image.new('RGB', img.size, col), (0, 0), l)
    return img
HOT = [(150, 20, 8), (226, 58, 16), (255, 128, 10), (255, 176, 0)]           # ends at Aether gold: no yellow
COLD = [(14, 50, 170), (30, 112, 240), (96, 190, 255), (206, 238, 255)]
fD = (tongues([(.22, .10), (-.40, .32)], 5), tongues([(.22, .10), (-.40, .32)], 8))
fP = (tongues([(.28, .13), (-.18, .36)], 5), tongues([(.28, .13), (-.18, .36)], 8))
def mk(frames, fl):
    def f(t):
        i = flame(flame(bg.copy(), fl[0], -1, t, HOT), fl[1], 1, t, COLD); s_ = frames[int(t * 12) % 12]; i.paste(s_, (0, 0), s_); return i
    return f
his = Image.open(sys.argv[4]).convert('RGBA'); h = np.asarray(his, np.float32).copy()
if h[..., 3].min() > 250:                                      # on white: take the white out
    al = np.clip((255 - h[..., :3].min(-1)) / 60, 0, 1); al[1000:] *= (h[1000:, :, :3].max(-1) - h[1000:, :, :3].min(-1) > 12); h[..., 3] = al * 255
h[1028:, :, 3] = 0                                             # its floor shadow
his = Image.fromarray(np.uint8(h)); k_ = .96 * L / 980
sq = Image.new('RGBA', (1800, 1800)); sq.paste(his, (900 - 545, 900 - 601)); sq = sq.rotate(-(math.degrees(F0) + 37), Image.BICUBIC).resize((round(1800 * k_),) * 2, Image.LANCZOS)
def yours(t):
    i = bg.copy(); i.paste(sq, (round(CX - sq.width / 2), round(CY - sq.height / 2)), sq); return i
COL = [('YOURS', 'Your picture, shrunk to fit', yours), ('1  Pointer', 'Redrawn for this size', mk(build(PTR, (0, 0), .66), fP)), ('2  Arrowhead', 'The same without the stem', mk(build(DART, (-.04, 0), .64), fD))]
FT = lambda s: ImageFont.truetype('/home/claude/brand/AetherHub/Media/Fonts/FiraSans-Bold.ttf', s)
N, g, top, bot = 48, 16, 84, 150; fr = []
for f in range(N):
    sh = Image.new('RGB', (W * 3 + g * 4, W + top + g + bot), (19, 40, 74)); d = ImageDraw.Draw(sh)
    for k, (a, b, fn) in enumerate(COL):
        x = g + k * (W + g); p = fn(f / N)
        d.text((x, 8), a, font=FT(32), fill=(255, 176, 0)); d.text((x, 48), b, font=FT(22), fill='white'); sh.paste(p, (x, top))
        n1 = p.resize(nat.size, Image.LANCZOS); y = top + W + 12
        sh.paste(n1, (x, y)); sh.paste(n1.resize((n1.width * 2, n1.height * 2), Image.LANCZOS), (x + n1.width + 14, y))
        d.text((x + n1.width * 3 + 30, y + 12), 'Real size,', font=FT(20), fill='white'); d.text((x + n1.width * 3 + 30, y + 38), 'then doubled', font=FT(20), fill='white')
    fr.append(sh)
mx = Image.new('RGB', (fr[0].width, fr[0].height * 2))
for k, n in enumerate((12, 30)): mx.paste(fr[n], (0, k * fr[0].height))
pal = mx.quantize(255, dither=0); q = [f.quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG) for f in fr]
q[0].save(out, save_all=True, append_images=q[1:], duration=50, loop=0)
if len(sys.argv) > 3: mx.save(sys.argv[3])
