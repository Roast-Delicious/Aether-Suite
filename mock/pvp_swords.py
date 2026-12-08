# PvP flag timer (user, Dec 8 11:22): "the two crossed swords, burning, with
# a number over them". Flat art badge, on the user's frame shot
# mock/ref_frames_pvp.png (game size), placements A-D, plus 4x zooms and an
# animated GIF of the pick. Aether gold is the only yellow (flame tips).
from PIL import Image, ImageDraw, ImageFont
import math, random
R = '/home/claude/aether-suite/'
FB = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'
GOLD = (255, 176, 0); ORANGE = (255, 112, 24); RED = (214, 52, 28)
NAVY = (14, 30, 58); STEEL = (206, 214, 228); STEEL_D = (120, 132, 150); DARK = (8, 10, 16)

def flame(d, cx, base, h, w, col, wob):
    # one flat tongue: round bottom, curling tip that leans with wob
    left, right = [], []
    for k in range(31):
        t = k / 30
        hw = w * (math.sin(math.pi * min(1, (1 - t) * 1.25)) ** 0.7) * (1 - t) ** 0.35
        x = cx + wob * w * 1.4 * t * t
        y = base - h * t
        left.append((x - hw, y)); right.append((x + hw, y))
    bot = [(cx + w * math.cos(math.pi * (1 + k / 12)) * 0.98, base - w * 0.55 * math.sin(math.pi * (1 + k / 12))) for k in range(13)]
    d.polygon(bot + right + left[::-1], fill=col)

def sword(d, cx, cy, L, ang, s):
    # blade from the crossing outward; point up-left or up-right
    ca, sa = math.cos(ang), math.sin(ang)
    def P(u, v): return (cx + u * ca - v * sa, cy + u * sa + v * ca)
    bw = 0.075 * L
    blade = [P(-0.42 * L, -bw), P(0.40 * L, -bw), P(0.52 * L, 0), P(0.40 * L, bw), P(-0.42 * L, bw)]
    d.polygon(blade, fill=STEEL, outline=DARK, width=max(1, int(s)))
    d.line([P(-0.40 * L, 0), P(0.42 * L, 0)], fill=STEEL_D, width=max(1, int(s * 0.8)))
    gw = 0.22 * L
    d.polygon([P(-0.44 * L, -gw), P(-0.40 * L, -gw), P(-0.40 * L, gw), P(-0.44 * L, gw)], fill=GOLD, outline=DARK, width=max(1, int(s * 0.7)))
    d.line([P(-0.44 * L, 0), P(-0.60 * L, 0)], fill=(150, 96, 40), width=int(0.09 * L))
    r = 0.07 * L; px, py = P(-0.64 * L, 0)
    d.ellipse([px - r, py - r, px + r, py + r], fill=GOLD, outline=DARK, width=max(1, int(s * 0.7)))

def badge(D, t, text, disc=True, ring=True):
    # D = diameter in px at game size; drawn at 8x then shrunk
    K = 8; N = D * K; im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = N / 2
    if disc:
        d.ellipse([0, 0, N - 1, N - 1], fill=GOLD)
        g = 0.09 * N; d.ellipse([g, g, N - 1 - g, N - 1 - g], fill=NAVY)
    rnd = random.Random(int(t * 7))
    # fire: tongues rising off both blades (behind), then a few in front
    L = 0.80 * N
    spots = []
    for sgn in (-1, 1):
        for u in (0.08, 0.24, 0.40):
            spots.append((c + sgn * u * L * 0.707, c + 0.02 * N - u * L * 0.707, 1 - u * 0.9))
    for j, (fx, fy, sc) in enumerate(spots):
        ph = t * 2 * math.pi + j * 1.7
        for col, hs, ws in ((RED, 0.50, 0.11), (ORANGE, 0.38, 0.08), (GOLD, 0.22, 0.048)):
            h = N * hs * sc * (0.85 + 0.2 * math.sin(ph + hs * 9))
            flame(d, fx, fy + N * 0.03, h, N * ws * sc, col, 0.35 * math.sin(ph * 1.3 + 1))
    sword(d, c, c + 0.02 * N, L, math.radians(-45 - 90), K)   # point up-left
    sword(d, c, c + 0.02 * N, L, math.radians(-45), K)        # point up-right
    if disc and ring:
        g = 0.09 * N
        mask = Image.new('L', (N, N), 0); ImageDraw.Draw(mask).ellipse([g, g, N - 1 - g, N - 1 - g], fill=255)
        inner = Image.new('RGBA', (N, N), (0, 0, 0, 0)); inner.paste(im, (0, 0), mask)
        outer = Image.new('RGBA', (N, N), (0, 0, 0, 0)); od = ImageDraw.Draw(outer)
        od.ellipse([0, 0, N - 1, N - 1], fill=GOLD); od.ellipse([g, g, N - 1 - g, N - 1 - g], fill=(0, 0, 0, 0))
        inner.alpha_composite(outer); im = inner
    if not disc:
        # a dark edge round the whole sprite, so the fire reads on bright ground
        from PIL import ImageFilter
        a = im.split()[3].point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(2 * K - 1 if K % 2 else 2 * K + 1))
        edge = Image.new('RGBA', (N, N), DARK + (0,)); edge.putalpha(a.point(lambda v: int(v * 0.9)))
        edge.alpha_composite(im); im = edge
    im = im.resize((D, D), Image.LANCZOS)
    if text:
        dd = ImageDraw.Draw(im); f = ImageFont.truetype(FB, 13 if D >= 40 else 12)
        dd.text((D / 2, D * 0.58), text, font=f, fill=(255, 255, 255), anchor='mm', stroke_width=2, stroke_fill=DARK)
    return im

def beside(D, t, text):
    # swords at the left, the time in a navy pill to the right
    b = badge(D, t, '', False)
    if not text: return b
    f = ImageFont.truetype(FB, 12); w = int(f.getlength(text)) + 10
    im = Image.new('RGBA', (D + w - 4, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([D - 8, D // 2 - 9, D + w - 5, D // 2 + 8], radius=8, fill=NAVY, outline=GOLD, width=1)
    im.alpha_composite(b, (0, 0))
    d.text((D - 8 + (w + 3) / 2 + 1, D // 2), text, font=f, fill=(255, 255, 255), anchor='mm')
    return im

SHOT = R + 'mock/ref_frames_pvp.png'
# measured on the shot: portrait center/radius, level badge, flame badge, name
PC, PR = (98, 113), 47
OPTS = {
    'A': ('A  Burning swords, time over them, top of the portrait (my pick)', (98, 46), 48, 'free'),
    'B': ('B  In a gold-ringed disc like the level badge', (98, 58), 36, 'disc'),
    'C': ('C  Swords, time in a pill beside them', (90, 48), 44, 'beside'),
    'D': ('D  Like A, left of the portrait', (34, 104), 48, 'free'),
}
def scene(opt, t, text):
    im = Image.open(SHOT).convert('RGBA')
    _, (x, y), D, kind = OPTS[opt]
    b = beside(D, t, text) if kind == 'beside' else badge(D, t, text, kind == 'disc')
    im.alpha_composite(b, (int(x - D / 2), int(y - D / 2)))
    return im

if __name__ == '__main__':
    F = lambda s: ImageFont.truetype(FB, s)
    states = [('4:32', 'Wearing off: time left'), ('0:45', 'Last minute'), ('', 'PvP on / PvP zone: no timer')]
    W = 469; H = 301
    tiles = []
    for o in 'ABCD':
        row = [scene(o, 0.1, s[0]) for s in states]
        tiles.append((OPTS[o][0], row))
    pad = 16; lab = 26
    out = Image.new('RGB', (pad + 3 * (W + pad), 40 + len(tiles) * (H + lab + pad)), (24, 26, 32)); d = ImageDraw.Draw(out)
    d.text((pad, 10), 'PvP flag timer: crossed burning swords, game size (your shot is 1:1). Columns: ' + '; '.join(s[1] for s in states), font=F(14), fill=(220, 224, 232))
    y = 40
    for name, row in tiles:
        d.text((pad, y), name, font=F(16), fill=GOLD if 'pick' in name else (220, 224, 232))
        for i, im in enumerate(row): out.paste(im.convert('RGB'), (pad + i * (W + pad), y + lab))
        y += H + lab + pad
    out.save(R + 'mock/out_pvp_swords.png')
    # 4x zoom: each design in its three states, then A in place
    rows = []
    for o in 'ABC':
        D, kind = OPTS[o][2], OPTS[o][3]
        rr = []
        for st in states:
            b = beside(D, 0.1, st[0]) if kind == 'beside' else badge(D, 0.1, st[0], kind == 'disc')
            bg = Image.new('RGBA', b.size, (24, 26, 32, 255)); bg.alpha_composite(b); rr.append(bg.convert('RGB').resize((b.width * 4, b.height * 4), Image.NEAREST))
        rows.append((o, rr))
    big = scene('A', 0.1, '4:32').crop((30, 25, 260, 140)).convert('RGB'); big = big.resize((big.width * 4, big.height * 4), Image.NEAREST)
    z = Image.new('RGB', (900 + big.width, 60 + max(big.height, 3 * 190) + 20), (24, 26, 32)); d = ImageDraw.Draw(z)
    d.text((20, 10), 'Zoom 4x: A, B, and C (4:32, 0:45, no timer), then A in place', font=F(18), fill=(220, 224, 232))
    for i, (o, rr) in enumerate(rows):
        d.text((20, 60 + i * 190 + 60), o, font=F(26), fill=GOLD if o == 'A' else (220, 224, 232))
        x = 60
        for im in rr: z.paste(im, (x, 60 + i * 190)); x += im.width + 16
    z.paste(big, (880, 60))
    z.save(R + 'mock/out_pvp_swords_zoom.png')
    # animated pick (fire flickers; timer counts)
    frames = []
    for k in range(24):
        sec = 272 - k // 8
        im = scene('A', k / 24, '%d:%02d' % (sec // 60, sec % 60)).crop((30, 20, 260, 170)).convert('RGB')
        frames.append(im.resize((im.width * 2, im.height * 2), Image.NEAREST))
    frames[0].save(R + 'mock/out_pvp_swords_anim.gif', save_all=True, append_images=frames[1:], duration=125, loop=0)
