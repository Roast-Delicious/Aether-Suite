# Minimap bottom: a flat gold flaming sword pointing down, in place of the
# chevron (user Dec 1 15:53, "pointing down, of course"). Flat art: Aether
# gold + navy only, flames in gold with a pale core.
import math, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import importlib.util
R = '/home/claude/Aether-Suite/'
spec = importlib.util.spec_from_file_location('mb', R + 'mock/minimap_bottom.py'); mb = importlib.util.module_from_spec(spec); spec.loader.exec_module(mb)
GOLD = (255, 176, 0); NAVY = (14, 30, 60); DARK = (6, 8, 12); PALE = (255, 226, 150)
FB = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'
S = 8
def flame(d, x, y, h, w, lean, col, a, phase=0.0):
    # a curving tongue rooted at (x, y): wide, round base, tapering and
    # swaying to a sharp tip h px above, leaning sideways by `lean`
    left, right = [], []
    N = 28
    for k in range(N + 1):
        t = k / N
        mid = x + lean * t ** 1.3 + 0.6 * S * math.sin(phase + t * 4) * t
        hw = (w / 2) * (1 - t) ** 0.85 * (0.55 + 0.45 * math.sin(math.pi * min(1.0, 0.35 + t * 1.6)))
        yy = y - h * t
        left.append((mid - hw, yy)); right.append((mid + hw, yy))
    base = [(x + (w / 2) * math.cos(math.pi * u), y + (w / 3) * math.sin(math.pi * u)) for u in [i / 10 for i in range(11)]]
    d.polygon(left + right[::-1] + base, fill=col + (a,))
def sword(L, flames='edges', seed=5, guard_w=21, tt=None):
    """Pointing down. L = total length in screen px. Returns RGBA at 1x, and
    the y of the guard (for placing it on the ring)."""
    W, H = int(56 * S), int((L + 14) * S); cx = W / 2
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    y0 = 6 * S
    pom, grip, guard = 3.2 * S, 9 * S, 3 * S
    gy = y0 + 2 * pom + grip            # guard top
    by0 = gy + guard; by1 = y0 + L * S; bw = 3.6 * S
    if flames:
        fl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(fl)
        rnd = random.Random(seed)
        n = 3
        for side in (-1, 1):
            for i in range(n):
                t = (i + 0.5) / n
                y = by0 + (by1 - by0 - 4 * S) * t + 4 * S
                big = 0.55 + 0.45 * math.sin(math.pi * min(1, 0.2 + t))   # bigger near the hilt
                h = (9 + 6 * big) * S * rnd.uniform(0.9, 1.1)
                ph = rnd.uniform(0, 6.283); fr = rnd.choice((1, 2, 3))
                if tt is not None:   # flicker: each tongue grows, shrinks and sways on its own loop
                    h *= 0.78 + 0.32 * (0.5 + 0.5 * math.sin(6.283 * fr * tt + ph)) + 0.08 * math.sin(6.283 * 5 * tt + ph * 2)
                w = rnd.uniform(6.0, 7.0) * S
                x = cx + side * (bw + 1.0 * S)
                lean = side * rnd.uniform(5.0, 7.0) * S
                p1, p2 = rnd.uniform(0, 6), rnd.uniform(0, 6)
                if tt is not None:
                    lean *= 0.85 + 0.25 * math.sin(6.283 * fr * tt + ph + 1.3)
                    p1 += 6.283 * 2 * tt; p2 += 6.283 * 3 * tt
                flame(fd, x, y, h, w, lean, GOLD, 255, phase=p1)
                flame(fd, x + side * 0.3 * S, y, h * 0.55, w * 0.45, lean * 0.6, PALE, 240, phase=p2)
        em = Image.new('RGBA', (W, H), (0, 0, 0, 0)); emd = ImageDraw.Draw(em)
        if tt is not None:   # embers: small gold sparks drifting up and out, looping
            er = random.Random(seed + 99)
            for j in range(7):
                side = er.choice((-1, 1)); off = er.uniform(0, 1); sp = er.choice((1, 2))
                u = (tt * sp + off) % 1.0
                ex = cx + side * (bw + (2 + 9 * u) * S) + er.uniform(-1, 1) * S
                ey = by1 - (by1 - by0) * er.uniform(0.2, 0.9) - u * 16 * S
                rr = (1.1 - 0.7 * u) * S
                emd.ellipse([ex - rr, ey - rr, ex + rr, ey + rr], fill=PALE + (int(255 * (1 - u)),))
        glow = fl.filter(ImageFilter.GaussianBlur(2.5 * S))
        g = np.array(glow); g[..., 3] = (g[..., 3] * (0.45 if tt is None else 0.38 + 0.14 * math.sin(6.283 * 2 * tt))).astype(np.uint8)
        # flat-art outline: a dark rim around the flame shapes, so gold flames
        # read against the gold blade and the busy map
        al = np.array(fl)[..., 3]
        import cv2
        k = int(1.3 * S) * 2 + 1
        rim = cv2.dilate((al > 60).astype(np.uint8) * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
        ol = np.zeros(al.shape + (4,), np.uint8); ol[..., :3] = DARK; ol[..., 3] = rim
        im = Image.alpha_composite(im, Image.fromarray(g)); im = Image.alpha_composite(im, Image.fromarray(ol)); im = Image.alpha_composite(im, fl); im = Image.alpha_composite(im, em)
    d = ImageDraw.Draw(im); o = 1.4 * S
    tipL = 6 * S
    d.polygon([(cx - bw - o, by0 - o), (cx + bw + o, by0 - o), (cx + bw + o, by1 - tipL), (cx, by1 + o * 1.6), (cx - bw - o, by1 - tipL)], fill=DARK + (255,))
    d.polygon([(cx - bw, by0), (cx + bw, by0), (cx + bw, by1 - tipL), (cx, by1), (cx - bw, by1 - tipL)], fill=GOLD + (255,))
    d.line([(cx, by0 + 2 * S), (cx, by1 - 8 * S)], fill=NAVY + (255,), width=int(1.1 * S))     # fuller
    gh = guard_w / 2 * S
    d.rounded_rectangle([cx - gh - o, gy - o, cx + gh + o, gy + guard + o], 1.5 * S + o, fill=DARK + (255,))
    d.rounded_rectangle([cx - gh, gy, cx + gh, gy + guard], 1.5 * S, fill=GOLD + (255,))
    hy = y0 + 2 * pom
    d.rectangle([cx - 2.2 * S - o, hy - o, cx + 2.2 * S + o, gy + o], fill=DARK + (255,))
    d.rectangle([cx - 2.2 * S, hy, cx + 2.2 * S, gy], fill=NAVY + (255,))
    for k in range(1, 3):
        yy = hy + (gy - hy) * k / 3
        d.line([(cx - 2.2 * S, yy - 1.1 * S), (cx + 2.2 * S, yy + 1.1 * S)], fill=GOLD + (255,), width=int(1.0 * S))
    d.ellipse([cx - pom - o, y0 - o, cx + pom + o, y0 + 2 * pom + o], fill=DARK + (255,))
    d.ellipse([cx - pom, y0, cx + pom, y0 + 2 * pom], fill=GOLD + (255,))
    return im.resize((W // S, H // S), Image.LANCZOS), (gy / S)
CX, RB = mb.CX, mb.RING_BOT
def build(k):
    im = mb.clean.copy()
    if k == 'A':   # hilt tucked in the ring's glow, tip at the pill (chevron's size)
        sw, gy = sword(40)
        im.alpha_composite(sw, (int(CX - sw.width / 2), int(RB - gy + 3)))
        im = Image.alpha_composite(im, mb.pill(RB + 40))
    elif k == 'B': # pommel overlapping the ring, longer blade
        sw, gy = sword(50)
        im.alpha_composite(sw, (int(CX - sw.width / 2), int(RB - gy - 6)))
        im = Image.alpha_composite(im, mb.pill(RB + 40))
    elif k == 'C': # tip runs into the pill (sword "planted" in the plate)
        sw, gy = sword(46)
        im = Image.alpha_composite(im, mb.pill(RB + 36))
        im.alpha_composite(sw, (int(CX - sw.width / 2), int(RB - gy + 2)))
    elif k == 'D': # no flames, for comparison
        sw, gy = sword(40, flames=None)
        im.alpha_composite(sw, (int(CX - sw.width / 2), int(RB - gy + 3)))
        im = Image.alpha_composite(im, mb.pill(RB + 40))
    return im.convert('RGB')
labels = {'A': 'Hilt at the ring, tip at the coordinates', 'B': 'Longer, pommel over the ring',
          'C': 'Tip planted in the coordinates', 'D': 'Same as A, no flames'}
crop = (120, 230, 345, 411)
tiles = []
for k in 'ABCD':
    im = build(k); im.save(R + 'mock/out_mmsword_%s_full.png' % k)
    c = im.crop(crop); z = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
    t = Image.new('RGB', (c.width + z.width + 30, z.height + 40), (20, 22, 28))
    t.paste(c, (10, 40)); t.paste(z, (c.width + 20, 40))
    ImageDraw.Draw(t).text((10, 8), '%s  %s   (actual size, then 2x)' % (k, labels[k]), font=ImageFont.truetype(FB, 18), fill=(230, 230, 235))
    tiles.append(t)
sheet = Image.new('RGB', (tiles[0].width * 2 + 10, tiles[0].height * 2 + 10), (10, 10, 12))
for i, t in enumerate(tiles): sheet.paste(t, ((i % 2) * (t.width + 10), (i // 2) * (t.height + 10)))
sheet.save(R + 'mock/out_minimap_sword.png'); print(sheet.size)
# the art alone, big, on navy
sw, _ = sword(40); z = sw.resize((sw.width * 6, sw.height * 6), Image.LANCZOS)
bg = Image.new('RGBA', z.size, (20, 26, 40, 255)); bg.alpha_composite(z); bg.convert('RGB').save(R + 'mock/out_sword_art.png')

# ---- animated (user Dec 1 16:15): B placement, 24 frames at 12 fps (2 s loop)
def frame_B(tt):
    im = mb.clean.copy()
    sw, gy = sword(50, tt=tt)
    im.alpha_composite(sw, (int(CX - sw.width / 2), int(RB - gy - 6)))
    im = Image.alpha_composite(im, mb.pill(RB + 40))
    return im.convert('RGB')
crop = (150, 280, 315, 411)
frames = []
for i in range(24):
    im = frame_B(i / 24); c = im.crop(crop)
    z = c.resize((c.width * 3, c.height * 3), Image.LANCZOS)
    t = Image.new('RGB', (c.width + z.width + 30, z.height + 20), (20, 22, 28))
    t.paste(c, (10, 10 + (z.height - c.height) // 2)); t.paste(z, (c.width + 20, 10))
    frames.append(t)
frames[0].save(R + 'mock/out_sword_anim.gif', save_all=True, append_images=frames[1:], duration=83, loop=0, optimize=False)
big = []
for i in range(24):
    sw, _ = sword(50, tt=i / 24); z = sw.resize((sw.width * 6, sw.height * 6), Image.LANCZOS)
    bg = Image.new('RGBA', z.size, (20, 26, 40, 255)); bg.alpha_composite(z); big.append(bg.convert('RGB'))
big[0].save(R + 'mock/out_sword_anim_art.gif', save_all=True, append_images=big[1:], duration=83, loop=0)
print('gifs done')
