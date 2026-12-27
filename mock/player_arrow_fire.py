# The player arrow in fire and frost flame (user Dec 27 05:26: a shield clip
# with red and blue flames, "some cursor ideas"). All drawn here; nothing is
# taken from his clip or picture, whose source we don't know.
# python3 player_arrow_fire.py <his 03:15 Ratchet shot> <out.gif> [still.png]
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
shot, out = sys.argv[1], sys.argv[2]
im = Image.open(shot).convert('RGB'); K = im.size[0] / 2419
S, R = 7, 27
cx, cy = 2239.5 * K, 222 * K; r = round(R * K); x0, y0 = round(cx) - r, round(cy) - r
nat = im.crop((x0, y0, x0 + 2 * r, y0 + 2 * r)); bg = nat.resize((2 * r * S, 2 * r * S), Image.LANCZOS)
W = bg.width; CX, CY = (cx - x0) * S, (cy - y0) * S
L = 16 * 1.41 * K * S; F0 = math.radians(205)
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
steel = art([TIP, RI, NO, LE], [((TIP, NO, LE), (196, 178, 176)), ((TIP, RI, NO), (176, 190, 214))],
            lines=[((TIP, LE), (255, 120, 60), .035), ((TIP, RI), (110, 195, 255), .035)])
split = art([TIP, RI, NO, LE], [((TIP, NO, LE), (240, 84, 30)), ((TIP, RI, NO), (58, 150, 255))], lines=[((TIP, NO), (250, 250, 255), .035)])
# the shield: its point leads, its shoulders trail
def half(s): return [(.50, 0), (.22, .23 * s), (-.05, .335 * s), (-.36, .35 * s), (-.33, .17 * s), (-.45, 0)]
HL, HR = half(-1), half(1); OUT = HR + HL[::-1][1:-1]
def inner(h, k=.72): return [(.03 + (a - .03) * k, b * k) for a, b in h]
shield = art(OUT, [(HL, (150, 140, 142)), (HR, (128, 140, 160)), (inner(HL), (92, 22, 14)), (inner(HR), (16, 44, 100))],
             lines=[((((.42, 0)), (-.40, 0)), (214, 220, 232), .05)])
yy, xx = np.mgrid[0:W, 0:W].astype(np.float32)
AL = ((xx - CX) * fw[0] + (yy - CY) * fw[1]) / L; AC = ((xx - CX) * sd[0] + (yy - CY) * sd[1]) / L
# flame: puffs leave the edge, stream back and out, shrink, and cool
def puffs(edge, seed, n=70):
    rnd = random.Random(seed); o = []
    for _ in range(n):
        k = rnd.random() * (len(edge) - 1); i = int(k); f = k - i
        o.append((edge[i][0] * (1 - f) + edge[i + 1][0] * f, abs(edge[i][1] * (1 - f) + edge[i + 1][1] * f), rnd.random(), rnd.uniform(.28, .62),
                  rnd.uniform(.02, .17), rnd.uniform(.045, .085), rnd.uniform(0, 6.28), rnd.choice((2, 2, 3))))
    return o
def flame(img, ps, side, t, cols):
    heat = np.zeros((W, W), np.float32)
    for a, b, ph, run, outw, sz, w, sp in ps:
        u = (ph + t * sp) % 1
        A, B = a - run * u, side * (b + outw * u + .035 * math.sin(w + 7 * u)); s = sz * (1 - .72 * u)
        heat += np.exp(-(((AL - A) / (s * 1.7)) ** 2 + ((AC - B) / s) ** 2)) * (1 - u) * min(1, u * 8) * .75
    a = np.asarray(img, np.float32); h = np.clip(heat, 0, 1.6)
    stops = np.array([0, .25, .6, 1.0, 1.6]); al = np.interp(h, stops, [0, .45, .85, .95, 1])[..., None]
    c = np.stack([np.interp(h, stops, [q[i] for q in cols]) for i in range(3)], -1)
    return Image.fromarray(np.uint8(a * (1 - al) + c * al))
HOT = [(120, 14, 6), (190, 30, 10), (240, 84, 16), (255, 140, 0), (255, 176, 0)]      # ends at Aether gold: no yellow
COLD = [(8, 30, 120), (16, 70, 210), (40, 140, 255), (120, 205, 255), (214, 242, 255)]
eA = [(.30, .10), LE]; eS = [(.22, .23), (-.05, .335), (-.36, .35), (-.40, .12)]
fA = (puffs(eA, 1, 60), puffs(eA, 2, 60)); fS = (puffs(eS, 3), puffs(eS, 4))
fA = tuple([(a, abs(b) , *z) for a, b, *z in f] for f in fA)
def mk(sprite, fl):
    def f(t):
        i = bg.copy()
        if fl: i = flame(i, fl[0], -1, t, HOT); i = flame(i, fl[1], 1, t, COLD)
        i.paste(sprite, (0, 0), sprite); return i
    return f
def ember(t):                                                   # C: no flames, light runs to the tip
    i = bg.copy(); i.paste(split, (0, 0), split); m = np.exp(-((AL - (-.7 + 2.6 * t)) / .1) ** 2) * (np.asarray(split.getchannel('A'), np.float32) / 255)
    i.paste(Image.new('RGB', i.size, 'white'), (0, 0), Image.fromarray(np.uint8(m * 200))); return i
FT = lambda s: ImageFont.truetype('/home/claude/brand/AetherHub/Media/Fonts/FiraSans-Bold.ttf', s)
COL = [('A  Burning arrow', 'Steel, flames on both edges', mk(steel, fA)), ('B  Shield', 'Its point shows your way', mk(shield, fS)), ('C  Fire and frost', 'Two colors and a glint', ember)]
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
mix = Image.new('RGB', (fr[0].width, fr[0].height * 2))
for k, n in enumerate((12, 30)): mix.paste(fr[n], (0, k * fr[0].height))
pal = mix.quantize(255, dither=0); q = [f.quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG) for f in fr]
q[0].save(out, save_all=True, append_images=q[1:], duration=50, loop=0)
if len(sys.argv) > 3: mix.save(sys.argv[3])
