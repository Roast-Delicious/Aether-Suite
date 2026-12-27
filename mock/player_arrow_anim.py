# The player arrow (mock/player_arrow.py, silver) animated three ways (user
# Dec 27 05:07: "can it be animated?").
# python3 player_arrow_anim.py <his 03:15 Ratchet shot> <out.gif> [still.png]
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
shot, out = sys.argv[1], sys.argv[2]
im = Image.open(shot).convert('RGB'); K = im.size[0] / 2419
S, R = 7, 27                                      # zoom; half the view, in 2419-wide units
cx, cy = 2239.5 * K, 222 * K; r = round(R * K)
x0, y0 = round(cx) - r, round(cy) - r
bg = im.crop((x0, y0, x0 + 2 * r, y0 + 2 * r)).resize((2 * r * S, 2 * r * S), Image.LANCZOS)
W = bg.width; CX, CY = (cx - x0) * S, (cy - y0) * S
L = 15 * 1.41 * K * S; F0 = math.radians(205)     # arrow length; facing is a guess
fw, sd = (math.sin(F0), -math.cos(F0)), (math.cos(F0), math.sin(F0))
def P(a, b): return (CX + fw[0] * a * L + sd[0] * b * L, CY + fw[1] * a * L + sd[1] * b * L)   # along, across
TIP, LE, RI, NO = P(.46, 0), P(-.42, -.31), P(-.42, .31), P(-.23, 0)
A2 = 3
def shape(polys, w=0, edge=None):
    l = Image.new('RGBA', (W * A2, W * A2)); d = ImageDraw.Draw(l); up = lambda p: (p[0] * A2, p[1] * A2)
    if edge:
        q = [up(p) for p in (TIP, RI, NO, LE)]; e = w * A2
        d.line(q + q[:2], fill=edge, width=int(e))
        for p in q: d.ellipse([p[0] - e / 2, p[1] - e / 2, p[0] + e / 2, p[1] + e / 2], fill=edge)
    for pts, c in polys: d.polygon([up(p) for p in pts], fill=c)
    return l.resize((W, W), Image.LANCZOS)
ARROW = shape([((TIP, NO, LE), (168, 176, 190, 255)), ((TIP, RI, NO), (246, 248, 252, 255))], L * .115, (14, 22, 44, 255))
FILL = shape([((TIP, RI, NO, LE), (255,) * 4)]).getchannel('A')
SIL = ARROW.getchannel('A')
yy, xx = np.mgrid[0:W, 0:W].astype(np.float32)
AL = ((xx - CX) * fw[0] + (yy - CY) * fw[1]) / L; AC = ((xx - CX) * sd[0] + (yy - CY) * sd[1]) / L
BLUE = (110, 190, 255)
def lay(img, mask, col):
    m = Image.fromarray(np.uint8(np.clip(mask, 0, 1) * 255)) if isinstance(mask, np.ndarray) else mask
    img.paste(Image.new('RGB', img.size, col), (0, 0), m)
wide = np.asarray(SIL.filter(ImageFilter.GaussianBlur(L * .13)), np.float32) / 255
near = np.asarray(SIL.filter(ImageFilter.GaussianBlur(L * .05)), np.float32) / 255
def pulse(t):
    i = bg.copy(); k = .5 - .5 * math.cos(2 * math.pi * t)
    lay(i, wide * (.25 + .85 * k), BLUE); lay(i, near * (.15 + .55 * k), (190, 228, 255)); i.paste(ARROW, (0, 0), ARROW); return i
def glint(t):
    i = bg.copy(); i.paste(ARROW, (0, 0), ARROW)
    c = -.7 + 2.6 * t                              # crosses in the first half, then rests
    m = np.exp(-((AL - c) / .10) ** 2) * (np.asarray(FILL, np.float32) / 255)
    lay(i, m * .95, (77, 166, 255)); return i
# three thin strands off the back, waving as they stream away and fade
ST = [(-.17, 0.0, 1, .085), (.0, 2.1, 2, .10), (.17, 4.2, 1, .085)]
def mist(t):
    i = bg.copy(); m = np.zeros((W, W), np.float32); u = np.clip((-.2 - AL) / .85, 0, 1)
    for off, ph, sp, amp in ST:
        c = off * (1 - .35 * u) + amp * u * np.sin(7 * u - 2 * math.pi * t * sp + ph) * 1.5
        w = .022 + .045 * u
        puff = .65 + .35 * np.sin(11 * u - 2 * math.pi * t * 2 + ph * 2)
        m += np.exp(-((AC - c) / w) ** 2) * (1 - u) ** 1.2 * puff * (AL < -.2)
    lay(i, np.clip(m, 0, .9), (150, 208, 255)); i.paste(ARROW, (0, 0), ARROW); return i
FT = lambda s: ImageFont.truetype('/home/claude/brand/AetherHub/Media/Fonts/FiraSans-Bold.ttf', s)
COL = [('1  Pulse', 'A blue glow breathes', pulse), ('2  Glint', 'Light runs to the tip', glint), ('3  Mist', 'A trail while you move', mist)]
N, g, top = 48, 16, 84; fr = []
for f in range(N):
    sh = Image.new('RGB', (W * 3 + g * 4, W + top + g), (19, 40, 74)); d = ImageDraw.Draw(sh)
    for k, (a, b, fn) in enumerate(COL):
        x = g + k * (W + g); d.text((x, 8), a, font=FT(32), fill=(255, 176, 0)); d.text((x, 48), b, font=FT(22), fill='white'); sh.paste(fn(f / N), (x, top))
    fr.append(sh)
mix = Image.new('RGB', (fr[0].width, fr[0].height * 3))
for k, n in enumerate((6, 14, 24)): mix.paste(fr[n], (0, k * fr[0].height))
pal = mix.quantize(255, dither=0)
q = [f.quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG) for f in fr]
q[0].save(out, save_all=True, append_images=q[1:], duration=50, loop=0)
if len(sys.argv) > 3:
    st = Image.new('RGB', (fr[0].width, fr[0].height * 3))
    for k, n in enumerate((6, 14, 24)): st.paste(q[n].convert('RGB'), (0, k * fr[0].height))
    st.save(sys.argv[3])
