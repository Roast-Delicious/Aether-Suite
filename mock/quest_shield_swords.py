# Quest shield G (riveted gold rim, Aether blue panels) with crossed swords
# behind it, hilts above the top corners, tips below (user 10:40: "I love G,
# but why did you lose the swords?"). J: our minimap flame swords (one frame
# of mm_sword_x_gold). K: plain metal gold swords. L: silver blades, gold hilts.
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from quest_shield import F, R, GOLD, WHITE, BG, DIM, SRC, CROP, ZONES
from quest_shield_metal import metal_shield

SILVER = (205, 212, 222)

def sword(L, blade=GOLD, hilt=GOLD):
    """Upright sword, tip down, length L px (already supersampled)."""
    W = int(L * 0.34); im = Image.new('RGBA', (W, L), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = W / 2; bw = L * 0.045
    def shade(c, k): return tuple(int(min(255, v * k)) for v in c) + (255,)
    top = L * 0.30; tip = L * 0.98
    # blade: two halves around a centre ridge, lit right / shaded left
    d.polygon([(cx - bw, top), (cx, top), (cx, tip), (cx - bw, tip - bw * 2.2)], fill=shade(blade, 0.72))
    d.polygon([(cx, top), (cx + bw, top), (cx + bw, tip - bw * 2.2), (cx, tip)], fill=shade(blade, 1.12))
    d.line([(cx + bw * 0.45, top), (cx + bw * 0.45, tip - bw * 2.6)], fill=(255, 245, 210, 170), width=max(1, int(bw * 0.25)))
    # crossguard
    gy = top - L * 0.015; gh = L * 0.04; gw = L * 0.17
    d.rounded_rectangle([cx - gw, gy - gh / 2, cx + gw, gy + gh / 2], radius=gh / 2, fill=shade(hilt, 0.95))
    d.rounded_rectangle([cx - gw, gy - gh / 2, cx + gw, gy], radius=gh / 2, fill=shade(hilt, 1.15))
    for sx in (-1, 1):
        d.ellipse([cx + sx * gw - gh * 0.75, gy - gh * 0.75, cx + sx * gw + gh * 0.75, gy + gh * 0.75], fill=shade(hilt, 1.05))
    # grip with wraps
    g0, g1 = L * 0.09, gy - gh / 2; gwid = bw * 0.75
    d.rectangle([cx - gwid, g0, cx + gwid, g1], fill=shade(hilt, 0.8))
    n = 6
    for k in range(n):
        y = g0 + (g1 - g0) * (k + 0.5) / n
        d.line([(cx - gwid, y - L * 0.006), (cx + gwid, y + L * 0.006)], fill=shade(hilt, 1.15), width=max(1, int(L * 0.008)))
    # pommel
    pr = L * 0.045
    d.ellipse([cx - pr, g0 - pr * 1.7, cx + pr, g0 + pr * 0.3], fill=shade(hilt, 0.9))
    d.ellipse([cx - pr * 0.5, g0 - pr * 1.45, cx + pr * 0.2, g0 - pr * 0.75], fill=(255, 248, 220, 220))
    # thin dark outline so the swords read on the map
    a = im.getchannel('A')
    edge = Image.new('RGBA', im.size, (30, 22, 6, 0)); edge.putalpha(a.filter(ImageFilter.MaxFilter(3)).point(lambda v: v * 0.8))
    edge.alpha_composite(im)
    return edge

FLAME = None
def flame_pair(L):
    global FLAME
    if FLAME is None:
        at = Image.open(R + 'AetherHub/Media/mm_sword_x_gold.tga').convert('RGBA')
        c = at.crop((0, 0, 205, 205)); FLAME = c.crop(c.getbbox())
    s = FLAME.resize((round(FLAME.width * L / FLAME.height), L), Image.LANCZOS)
    return s.transpose(Image.FLIP_LEFT_RIGHT), s      # left: hilt up-left; right: hilt up-right

def with_swords(h, counts, kind):
    S = max(1, round(120 / h))
    sh = metal_shield(h * S, counts)                  # shield at S x
    sw0 = round(h * 25 / 30) * S
    Wc, Hc = int(h * 1.6 * S), int(h * 1.75 * S)
    can = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0))
    ox, oy = (Wc - sw0) // 2, int(h * 0.36 * S)       # shield position
    mx, my = Wc // 2, oy + int(h * 0.50 * S)          # swords cross behind the shield centre
    if kind == 'flame':
        lft, rgt = flame_pair(int(h * 1.45 * S))
        for im_, sx in ((lft, -1), (rgt, 1)):
            can.alpha_composite(im_, (mx - im_.width // 2 + sx * int(h * 0.02 * S), my - im_.height // 2))
    else:
        blade = GOLD if kind == 'gold' else SILVER
        sp = sword(int(h * 1.72 * S), blade, GOLD)
        for a in (36, -36):
            r = sp.rotate(a, resample=Image.BICUBIC, expand=True)
            can.alpha_composite(r, (mx - r.width // 2, my - r.height // 2))
    can.alpha_composite(sh, (ox, oy))
    out = can.resize((Wc // S, Hc // S), Image.LANCZOS)
    return out

def on_map(h, fn):
    img = SRC.copy().convert('RGBA')
    for (x, y), c in ZONES:
        s = fn(h, c)
        img.alpha_composite(s, (x - s.width // 2, y - s.height // 2))
    return img.convert('RGB')

if __name__ == '__main__':
    opts = [('J', 'G with our minimap flame swords (one frame)', lambda h, c: with_swords(h, c, 'flame')),
            ('K', 'G with solid gold swords, like your picture', lambda h, c: with_swords(h, c, 'gold')),
            ('L', 'G with silver blades, gold hilts', lambda h, c: with_swords(h, c, 'silver'))]
    H0 = 30
    cw, ch = CROP[2] - CROP[0], CROP[3] - CROP[1]
    tiles = []
    for k, lab, fn in opts:
        m = on_map(H0, fn).crop(CROP)
        t = Image.new('RGB', (cw * 2 + 40 + 260, ch + 50), BG); d = ImageDraw.Draw(t)
        d.text((10, 8), k + '  ' + lab + '  (shield %d px tall)' % H0, font=F(17, 'SemiBold'), fill=WHITE)
        t.paste(m, (10, 44))
        z = m.crop((90, 150, 300, 410)).resize((420, 520), Image.LANCZOS)
        t.paste(z.crop((0, 0, 420, ch)), (cw + 20, 44))
        big = fn(170, (1, 2, 3))
        big = big.resize((250, 250), Image.LANCZOS)
        bb = Image.new('RGB', big.size, BG); bb.paste(big, (0, 0), big)
        t.paste(bb, (cw * 2 + 40, 60))
        tiles.append(t)
    key = Image.new('RGB', (tiles[0].width, 40), BG)
    ImageDraw.Draw(key).text((10, 10), 'Left: actual size on the map  ·  middle: 2x  ·  right: close-up.  Shield is G (rivets, gold rim, Aether blue).',
                             font=F(15), fill=DIM)
    out = Image.new('RGB', (tiles[0].width, sum(t.height for t in tiles) + key.height), BG)
    out.paste(key, (0, 0)); y = key.height
    for t in tiles: out.paste(t, (0, y)); y += t.height
    out.save(R + 'mock/out_quest_shield_swords.png'); print(out.size)
