# Flat-art versions of option L (user 12:02): shield G (rim, rivets, seams)
# with silver-bladed, gold-hilted swords behind, solid fills only.
# M: pure flat. N: two-tone flat (left half a shade darker = the crease).
import numpy as np, cv2
from PIL import Image, ImageDraw
from quest_shield import F, R, GOLD, ABLUE, NAVY, WHITE, BG, DIM, SRC, CROP, ZONES
from quest_shield_metal import metal_pts
from quest_shield_swords import with_swords, on_map

SILVER = (200, 210, 225); SILVER_D = (150, 160, 176)   # our silver (bag sparkles)
GOLD_D = (214, 140, 0); GOLD_L = (255, 214, 110); BLUE_D = (58, 140, 230)
EDGE = NAVY + (255,)
PALETTE_ONLY = True   # user 12:06: M, our colours only
PANEL = ABLUE; PROG = NAVY   # 12:29 try: navy panels, blue in-progress number

def flat_sword(L, two):
    W = int(L * 0.34); im = Image.new('RGBA', (W, L), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = W / 2; bw = L * 0.045; top = L * 0.30; tip = L * 0.98
    d.polygon([(cx - bw, top), (cx + bw, top), (cx + bw, tip - bw * 2.2), (cx, tip), (cx - bw, tip - bw * 2.2)], fill=SILVER)
    if two:
        d.polygon([(cx - bw, top), (cx, top), (cx, tip), (cx - bw, tip - bw * 2.2)], fill=SILVER_D)
    gy = top - L * 0.015; gh = L * 0.04; gw = L * 0.17
    g0, g1 = L * 0.09, gy - gh / 2; gwid = bw * 0.75
    d.rectangle([cx - gwid, g0, cx + gwid, g1], fill=GOLD if PALETTE_ONLY else GOLD_D)
    d.rounded_rectangle([cx - gw, gy - gh / 2, cx + gw, gy + gh / 2], radius=gh / 2, fill=GOLD)
    pr = L * 0.045
    d.ellipse([cx - pr, g0 - pr * 1.7, cx + pr, g0 + pr * 0.3], fill=GOLD)
    a = np.array(im.getchannel('A'))
    k = max(3, int(L * 0.012)) | 1
    grown = cv2.dilate(a, np.ones((k, k), np.uint8))
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    e = np.zeros((L, W, 4), np.uint8); e[..., :3] = EDGE[:3]; e[..., 3] = grown
    out.alpha_composite(Image.fromarray(e, 'RGBA')); out.alpha_composite(im)
    return out

def flat_shield(h, counts, two=False, S=8):
    w = round(h * 25 / 30); Wp, Hp = w * S, h * S
    rim = max(2.0, h / 8.5) * S
    m = Image.new('L', (Wp, Hp), 0); ImageDraw.Draw(m).polygon(metal_pts(Wp, Hp), fill=255)
    M = np.array(m) > 127
    disc = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(r) + 1, 2 * int(r) + 1))
    er = lambda r: cv2.erode(M.astype(np.uint8), disc(r), borderType=cv2.BORDER_CONSTANT, borderValue=0) > 0
    I = er(rim)
    cx, cy = Wp / 2, Hp * 0.53; ly = cy + Wp * 0.26
    col = np.zeros((Hp, Wp, 4), np.uint8)
    col[M] = GOLD + (255,)
    xx = np.arange(Wp)[None, :].repeat(Hp, 0)
    col[I] = PANEL + (255,)
    if two:
        col[I & (xx < cx)] = BLUE_D + (255,)
        col[M & ~I & (xx < cx)] = GOLD_D + (255,)
    im = Image.fromarray(col, 'RGBA'); d = ImageDraw.Draw(im)
    sw = max(2, int(rim * 0.22))
    # seams only on the face
    seam = Image.new('L', (Wp, Hp), 0); sd = ImageDraw.Draw(seam)
    sd.line([(0, ly), (cx, cy), (Wp, ly)], fill=255, width=sw); sd.line([(cx, 0), (cx, cy)], fill=255, width=sw)
    sm = (np.array(seam) > 127) & I
    arr = np.array(im); arr[sm] = GOLD + (255,); im = Image.fromarray(arr, 'RGBA'); d = ImageDraw.Draw(im)
    # thin dark line where the face meets the rim
    inner = cv2.dilate(I.astype(np.uint8), disc(max(1, rim * 0.12))) > 0
    arr = np.array(im)
    if not PALETTE_ONLY: arr[inner & ~I & M] = (150, 96, 0, 255); im = Image.fromarray(arr, 'RGBA'); d = ImageDraw.Draw(im)
    # rivets
    mid = er(rim * 0.5).astype(np.uint8)
    cs, _ = cv2.findContours(mid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=len)[:, 0, :].astype(np.float32)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    gap = Hp * 0.105; rr = rim * 0.22
    for s in np.arange(gap / 2, seg[-1], seg[-1] / round(seg[-1] / gap)):
        px, py = c[np.searchsorted(seg, s)]
        d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=NAVY if PALETTE_ONLY else GOLD_L)
    f = F(int(Hp * 0.31), 'Bold')
    for nm, x, y, cc in ((counts[0], 0.30, 0.33, GOLD), (counts[1], 0.70, 0.33, PROG), (counts[2], 0.5, 0.72, WHITE)):
        if nm > 0:
            d.text((Wp * x, Hp * y), str(nm) if nm < 10 else '9+', font=f, fill=cc, anchor='mm')
    # dark outline around the whole shield
    a = np.array(im.getchannel('A')); k = max(3, int(S * 1.0)) | 1
    grown = cv2.dilate(np.pad(a, k), np.ones((k, k), np.uint8))
    base = np.zeros(grown.shape + (4,), np.uint8); base[..., :3] = EDGE[:3]; base[..., 3] = grown
    out = Image.fromarray(base, 'RGBA'); out.alpha_composite(im, (k, k))
    return out, k

def flat_marker(h, counts, two=False):
    S = max(1, round(120 / h))
    sh, k = flat_shield(h * S // 1, counts, two, S=1) if False else flat_shield(h, counts, two, S=S * 8 // 8 if S >= 8 else 8)
    s8 = sh.width / (round(h * 25 / 30) * 1.0)       # pixels per output px
    SS = (sh.width - 2 * k) / round(h * 25 / 30)
    Wc, Hc = int(h * 1.6 * SS), int(h * 1.75 * SS)
    can = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0))
    ox, oy = (Wc - sh.width) // 2, int(h * 0.36 * SS) - k
    mx, my = Wc // 2, oy + k + int(h * 0.50 * SS)
    sp = flat_sword(int(h * 1.72 * SS), two)
    for a in (36, -36):
        r = sp.rotate(a, resample=Image.BICUBIC, expand=True)
        can.alpha_composite(r, (mx - r.width // 2, my - r.height // 2))
    can.alpha_composite(sh, (ox, oy))
    return can.resize((round(Wc / SS), round(Hc / SS)), Image.LANCZOS)

if __name__ == '__main__':
    opts = [('M', 'Before: extra shades (light-gold rivets, near-black outline)', lambda h, c: (globals().__setitem__('PALETTE_ONLY', False), flat_marker(h, c, False))[1]),
            ('M', 'Now: our colours only (gold, blue, navy, silver)', lambda h, c: (globals().__setitem__('PALETTE_ONLY', True), flat_marker(h, c, False))[1])]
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
        big = fn(150, (1, 2, 3)); big = big.resize((250, round(big.height * 250 / big.width)), Image.LANCZOS)
        bb = Image.new('RGB', big.size, BG); bb.paste(big, (0, 0), big)
        t.paste(bb, (cw * 2 + 40, 60))
        tiles.append(t)
    key = Image.new('RGB', (tiles[0].width, 40), BG)
    ImageDraw.Draw(key).text((10, 10), 'Left: actual size on the map  ·  middle: 2x  ·  right: close-up.  Same colours, same shapes; only the shading changes.',
                             font=F(15), fill=DIM)
    out = Image.new('RGB', (tiles[0].width, sum(t.height for t in tiles) + key.height), BG)
    out.paste(key, (0, 0)); y = key.height
    for t in tiles: out.paste(t, (0, y)); y += t.height
    out.save(R + 'mock/out_quest_shield_M.png'); print(out.size)
