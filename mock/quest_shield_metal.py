# Quest shield after the user's third reference (Dec 4 10:37, "I like this
# one best, different colours"): raised gold rim band with rivets, a face
# set into it with a centre crease (right half lit, left half shaded),
# brushed metal. Our colours: gold rim, Aether blue panels, gold seams,
# gold / navy / white numbers, no number shadows.
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from quest_shield import shield_pts, F, R, GOLD, ABLUE, NAVY, WHITE, BG, DIM, SRC, CROP, ZONES

def metal_pts(Wp, Hp):
    base = shield_pts(Wp, Hp, 0)
    corner = Hp * 0.05; top = []
    for k in range(21):
        u = k / 20
        top.append((Wp * u, corner * abs(2 * u - 1) ** 1.3))     # shallow peak in the middle
    return top + base[2:-1]

def metal_shield(h, counts, rivets=True, brushed=True, drop=True):
    S = 8; w = round(h * 25 / 30)
    Wp, Hp = w * S, h * S
    pad = int(Hp * 0.12)
    rim = max(2.0, h / 8.5) * S
    m = Image.new('L', (Wp, Hp), 0); ImageDraw.Draw(m).polygon(metal_pts(Wp, Hp), fill=255)
    M = np.array(m) > 127
    disc = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(r) + 1, 2 * int(r) + 1))
    I = cv2.erode(M.astype(np.uint8), disc(rim), borderType=cv2.BORDER_CONSTANT, borderValue=0) > 0
    BAND = M & ~I
    cx, cy = Wp / 2, Hp * 0.53; ly = cy + Wp * 0.26
    sw = max(2, int(rim * 0.22))
    sm = Image.new('L', (Wp, Hp), 0); sd = ImageDraw.Draw(sm)
    sd.line([(0, ly), (cx, cy), (Wp, ly)], fill=255, width=sw)
    sd.line([(cx, 0), (cx, cy)], fill=255, width=sw)
    SEAM = (np.array(sm) > 127) & I
    col = np.zeros((Hp, Wp, 3), np.float32); col[M] = GOLD; col[I & ~SEAM] = ABLUE

    yy, xx = np.mgrid[0:Hp, 0:Wp].astype(np.float32)
    # centre crease: two planes meeting down the middle (rim follows it too)
    hgt = (1 - np.abs(xx - cx) / (Wp / 2)) * Wp * 0.13
    # raised rim band: rounded outer edge, a step down to the face
    dM = cv2.distanceTransform(np.pad(M, 1).astype(np.uint8), cv2.DIST_L2, 5)[1:-1, 1:-1]
    dI = cv2.distanceTransform((~I).astype(np.uint8), cv2.DIST_L2, 5)
    band = rim * 0.55 * np.sqrt(np.clip(dM / (rim * 0.45), 0, 1)) * np.sqrt(np.clip(dI / (rim * 0.25), 0, 1))
    hgt += np.where(BAND, band, 0)
    hgt += np.where(SEAM, sw * 0.4, 0)
    RIV = np.zeros_like(M)
    if rivets:
        mid = cv2.erode(M.astype(np.uint8), disc(rim * 0.5), borderType=cv2.BORDER_CONSTANT, borderValue=0)
        cs, _ = cv2.findContours(mid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(cs, key=len)[:, 0, :].astype(np.float32)
        seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
        gap = Hp * 0.105; rr = rim * 0.22
        rv = np.zeros((Hp, Wp), np.float32)
        for s in np.arange(gap / 2, seg[-1], seg[-1] / round(seg[-1] / gap)):
            px, py = c[np.searchsorted(seg, s)]
            d2 = ((xx - px) ** 2 + (yy - py) ** 2) / rr ** 2
            rv = np.maximum(rv, np.sqrt(np.clip(1 - d2, 0, 1)) * rr * 1.1)
        RIV = rv > 0
        hgt += rv
    hgt = np.where(M, hgt, 0).astype(np.float32)
    hgt = cv2.GaussianBlur(hgt, (0, 0), S * 0.25)

    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3) / 8
    gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3) / 8
    n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    L = np.array([0.5, -0.45, 0.75]); L /= np.linalg.norm(L)        # light from the upper right
    diff = np.clip(n @ L, 0, 1)
    out = col * (0.30 + 0.55 * diff / L[2])[..., None]
    Hv = L + np.array([0, 0, 1.0]); Hv /= np.linalg.norm(Hv)
    spec = np.clip(n @ Hv, 0, 1)
    out += 255 * (spec ** 30 * np.where(BAND, 0.55, 0.25) + spec ** 90 * RIV * 0.9)[..., None]
    # broad sheen down the lit half, like the reference
    sheen = np.exp(-((xx - Wp * 0.66) / (Wp * 0.13)) ** 2) * np.clip(1 - yy / Hp, 0.2, 1)
    out[I] += ((255 - out[I]) * (sheen[I] * 0.12)[:, None])
    if brushed:   # fine vertical grain
        rng = np.random.default_rng(3)
        g = cv2.GaussianBlur(rng.normal(0, 1, (Hp, Wp)).astype(np.float32), (0, 0), sigmaX=0.6, sigmaY=S * 6)
        g /= g.std() + 1e-6
        out *= (1 + 0.035 * g)[..., None]
    # rim throws a shadow onto the face, down and to the left
    sh = cv2.GaussianBlur((~I).astype(np.float32), (0, 0), rim * 0.35)
    sh = np.roll(np.roll(sh, int(rim * 0.3), 0), -int(rim * 0.3), 1)
    F_ = I & ~SEAM
    out[F_] *= (1 - 0.45 * sh[F_])[:, None]

    rgba = np.dstack([np.clip(out, 0, 255), M * 255.0]).astype(np.uint8)
    im = Image.new('RGBA', (Wp + pad, Hp + pad), (0, 0, 0, 0))
    if drop:
        ds = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ds.paste((4, 10, 24, 255), (int(Hp * 0.04), int(Hp * 0.06)), Image.fromarray((M * 150).astype(np.uint8)))
        ds.putalpha(ds.getchannel('A').filter(ImageFilter.GaussianBlur(Hp * 0.03)))
        im.alpha_composite(ds)
    im.alpha_composite(Image.fromarray(rgba, 'RGBA'))
    f = F(int(Hp * 0.31), 'Bold'); d = ImageDraw.Draw(im)
    for nm, x, y, c in ((counts[0], 0.30, 0.33, GOLD), (counts[1], 0.70, 0.33, NAVY), (counts[2], 0.5, 0.72, WHITE)):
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
    opts = [('G', 'Rim with rivets, brushed metal', 30, lambda h, c: metal_shield(h, c)),
            ('H', 'Same, no rivets (cleaner at map size)', 30, lambda h, c: metal_shield(h, c, rivets=False)),
            ('I', 'G a size bigger, so the rivets read', 38, lambda h, c: metal_shield(h, c))]
    cw, ch = CROP[2] - CROP[0], CROP[3] - CROP[1]
    tiles = []
    for k, lab, H0, fn in opts:
        m = on_map(H0, fn).crop(CROP)
        t = Image.new('RGB', (cw * 2 + 40 + 230, ch + 50), BG); d = ImageDraw.Draw(t)
        d.text((10, 8), k + '  ' + lab + '  (%d px tall)' % H0, font=F(17, 'SemiBold'), fill=WHITE)
        t.paste(m, (10, 44))
        z = m.crop((90, 150, 300, 410)).resize((420, 520), Image.LANCZOS)
        t.paste(z.crop((0, 0, 420, ch)), (cw + 20, 44))
        big = fn(200, (1, 2, 3)); big = big.resize((big.width * 200 // big.height, 200), Image.LANCZOS)
        bb = Image.new('RGB', big.size, BG); bb.paste(big, (0, 0), big)
        t.paste(bb, (cw * 2 + 40, 60))
        tiles.append(t)
    key = Image.new('RGB', (tiles[0].width, 40), BG)
    ImageDraw.Draw(key).text((10, 10), 'Left: actual size on the map  ·  middle: 2x  ·  right: close-up.  Gold rim and rivets, Aether blue panels, light from the upper right.',
                             font=F(15), fill=DIM)
    out = Image.new('RGB', (tiles[0].width, sum(t.height for t in tiles) + key.height), BG)
    out.paste(key, (0, 0)); y = key.height
    for t in tiles: out.paste(t, (0, y)); y += t.height
    out.save(R + 'mock/out_quest_shield_metal.png'); print(out.size)
