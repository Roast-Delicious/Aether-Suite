# Quest shield, 3D after the user's reference (Dec 4 10:36): a centre
# crease (two angled halves), edges that roll forward and catch light,
# thin gold rim. Panels all Aether blue, no number shadows (10:31).
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from quest_shield import shield_pts, F, R, GOLD, ABLUE, NAVY, WHITE, BG, DIM, SRC, CROP, ZONES
from quest_shield3d import quest_shield3d

def arch_pts(Wp, Hp):
    """Reference silhouette: pointed top corners, top edge arching up to the middle."""
    base = shield_pts(Wp, Hp, 0)
    corner = Hp * 0.13; top = []
    for k in range(0, 21):
        u = k / 20; x = Wp * u
        top.append((x, corner * (1 - (1 - abs(2 * u - 1)) ** 0.7 * 0.0) - corner * (1 - abs(2 * u - 1) ** 1.6)))
    top = [(x, y + corner) for x, y in top]
    return top + base[2:-1]

def ridge_shield(h, counts, shape='ours', crease=1.0, roll=1.0, specK=0.8, drop=True, rimdiv=20):
    S = 8; w = round(h * 25 / 30)
    Wp, Hp = w * S, h * S
    pad = int(Hp * 0.12)
    rim = max(1.1, h / rimdiv) * S                      # thinner rim, like the reference
    pts = shield_pts(Wp, Hp, 0) if shape == 'ours' else arch_pts(Wp, Hp)
    m = Image.new('L', (Wp, Hp), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    M = np.array(m) > 127
    k = int(rim) | 1
    I = cv2.erode(M.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1))) > 0
    cx, cy = Wp / 2, Hp * 0.52; ly = cy + Wp * 0.28
    sw = max(2, int(rim * 0.5))
    sm = Image.new('L', (Wp, Hp), 0); sd = ImageDraw.Draw(sm)
    sd.line([(0, ly), (cx, cy), (Wp, ly)], fill=255, width=sw)
    sd.line([(cx, 0), (cx, cy)], fill=255, width=max(1, sw // 2))
    SEAM = (np.array(sm) > 127) & I
    col = np.zeros((Hp, Wp, 3), np.float32); col[M] = GOLD; col[I & ~SEAM] = ABLUE

    yy, xx = np.mgrid[0:Hp, 0:Wp].astype(np.float32)
    dM = cv2.distanceTransform(M.astype(np.uint8), cv2.DIST_L2, 5)
    # centre crease: the face is two planes meeting in a ridge down the middle
    hgt = (1 - np.abs(xx - cx) / (Wp / 2)) * Wp * 0.16 * crease
    # top and bottom lean back a little
    hgt -= ((yy - Hp * 0.45) / Hp) ** 2 * Hp * 0.18
    # rolled edge: a lip just inside the outline that curls toward you
    E = rim * 3.2
    e = np.clip(dM / E, 0, 1)
    hgt += np.sin(np.pi * e) * (dM < E) * E * 0.45 * roll + np.sqrt(e) * E * 0.25
    hgt = np.where(M, hgt, 0).astype(np.float32)
    hgt = cv2.GaussianBlur(hgt, (0, 0), S * 0.3)

    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3) / 8
    gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3) / 8
    n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    L = np.array([0.35, -0.55, 0.8]); L /= np.linalg.norm(L)      # light up and to the right
    diff = np.clip(n @ L, 0, 1)
    shade = 0.45 + 0.6 * diff / L[2]
    out = col * shade[..., None]
    # two highlights: a broad key from the light, and a sharp one from the viewer
    for Ld, sh, kk in ((L, 40, specK), (np.array([-0.5, -0.3, 0.81]), 60, specK * 0.8)):
        Hv = Ld / np.linalg.norm(Ld) + np.array([0, 0, 1.0]); Hv /= np.linalg.norm(Hv)
        out += 255 * (np.clip(n @ Hv, 0, 1) ** sh)[..., None] * kk
    # the bottom of the shield falls into shade
    out *= (1 - 0.25 * np.clip((yy / Hp - 0.6) / 0.4, 0, 1))[..., None]

    rgba = np.dstack([np.clip(out, 0, 255), M * 255.0]).astype(np.uint8)
    im = Image.new('RGBA', (Wp + pad, Hp + pad), (0, 0, 0, 0))
    if drop:
        ds = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ds.paste((4, 10, 24, 255), (int(Hp * 0.04), int(Hp * 0.06)), Image.fromarray((M * 150).astype(np.uint8)))
        ds.putalpha(ds.getchannel('A').filter(ImageFilter.GaussianBlur(Hp * 0.03)))
        im.alpha_composite(ds)
    im.alpha_composite(Image.fromarray(rgba, 'RGBA'))
    f = F(int(Hp * 0.36), 'Bold')
    d = ImageDraw.Draw(im)
    for nm, x, y, c in ((counts[0], 0.27, 0.30, GOLD), (counts[1], 0.73, 0.30, NAVY), (counts[2], 0.5, 0.74, WHITE)):
        if nm > 0:
            d.text((Wp * x, Hp * y), str(nm) if nm < 10 else '9+', font=f, fill=c, anchor='mm')
    return im.resize(((Wp + pad) // S, (Hp + pad) // S), Image.LANCZOS)

def on_map(h, fn):
    img = SRC.copy().convert('RGBA')
    for (x, y), c in ZONES:
        s = fn(h, c); sx = round(h * 25 / 30)
        img.alpha_composite(s, (x - sx // 2, y - h // 2))
    return img.convert('RGB')

if __name__ == '__main__':
    opts = [('C', 'Last round (one-piece dome), for comparison', lambda h, c: quest_shield3d(h, c, 'deep', numshadow=False)),
            ('D', 'Our shield shape, with your picture\'s crease and rolled edges', lambda h, c: ridge_shield(h, c, 'ours')),
            ('E', 'Your first picture: arched top, crease, rolled edges', lambda h, c: ridge_shield(h, c, 'arch')),
            ('F', 'Your second picture: arched top, wide gold rim, softer curve', lambda h, c: ridge_shield(h, c, 'arch', crease=0.45, roll=0.6, specK=0.6, rimdiv=9))]
    H0 = 30
    cw, ch = CROP[2] - CROP[0], CROP[3] - CROP[1]
    tiles = []
    for k, lab, fn in opts:
        m = on_map(H0, fn).crop(CROP)
        t = Image.new('RGB', (cw * 2 + 40 + 230, ch + 50), BG); d = ImageDraw.Draw(t)
        d.text((10, 8), k + '  ' + lab + '  (%d px tall)' % H0, font=F(17, 'SemiBold'), fill=WHITE)
        t.paste(m, (10, 44))
        z = m.crop((90, 150, 300, 410)).resize((420, 520), Image.LANCZOS)
        t.paste(z.crop((0, 0, 420, ch)), (cw + 20, 44))
        big = fn(200, (1, 2, 3))
        bb = Image.new('RGB', big.size, BG); bb.paste(big, (0, 0), big)
        t.paste(bb, (cw * 2 + 40, 60))
        tiles.append(t)
    key = Image.new('RGB', (tiles[0].width, 40), BG)
    ImageDraw.Draw(key).text((10, 10), 'Left: actual size on the map  ·  middle: 2x  ·  right: close-up.  All panels Aether blue, Aether gold rim, no number shadows.',
                             font=F(15), fill=DIM)
    out = Image.new('RGB', (tiles[0].width, sum(t.height for t in tiles) + key.height), BG)
    out.paste(key, (0, 0)); y = key.height
    for t in tiles: out.paste(t, (0, y)); y += t.height
    out.save(R + 'mock/out_quest_shield_ridge.png'); print(out.size)
