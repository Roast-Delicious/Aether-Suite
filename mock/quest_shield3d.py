# Continent-map quest shield, 3D (user Dec 4 10:16): same shield as
# quest_shield.py option B (all panels Aether blue, gold rim and seams,
# gold / navy / white numbers with drop shadows), lit from the top left.
# One height map (rim tube, seam ridges, cushioned panels) -> normals ->
# diffuse + specular light, then the numbers on top.
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from quest_shield import (shield_pts, F, R, GOLD, ABLUE, NAVY, WHITE, BG, DIM,
                          SRC, CROP, ZONES, quest_shield)

STYLES = {
    #        rim  seam  pillow dome  spec  shine gloss
    'soft':  (1.0, 0.5, 0.35, 0.0,  0.25, 18,  0.0),
    'domed': (1.2, 0.6, 0.45, 0.9,  0.45, 22,  0.35),
    'metal': (1.5, 0.7, 0.45, 0.9,  0.95, 40,  0.35),
}
# user 10:30: treat the shield as one piece. (dome, edge bevel, spec, shine, gloss)
WHOLE = {
    'low':   (0.55, 1.0, 0.30, 20, 0.0),
    'dome':  (1.00, 1.2, 0.40, 24, 0.30),
    'deep':  (1.50, 1.6, 0.55, 30, 0.30),
}

def quest_shield3d(h, counts, style='domed', drop=True, numshadow=True):
    whole = style in WHOLE
    if whole:
        domeH, bevel, specK, shine, gloss = WHOLE[style]
    else:
        rimH, seamH, pillowH, domeH, specK, shine, gloss = STYLES[style]
    S = 8; w = round(h * 25 / 30)
    Wp, Hp = w * S, h * S
    pad = int(Hp * 0.12)                      # room for the drop shadow
    rim = max(1.4, h / 15) * S
    def mask(pts):
        m = Image.new('L', (Wp, Hp), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
        return np.array(m) > 127
    M = mask(shield_pts(Wp, Hp, 0)); I = mask(shield_pts(Wp, Hp, rim))
    cx, cy = Wp / 2, Hp * 0.50; ly = cy + Wp * 0.28
    sw = max(2, int(rim * 0.45))
    sm = Image.new('L', (Wp, Hp), 0); sd = ImageDraw.Draw(sm)
    sd.line([(cx, 0), (cx, cy)], fill=255, width=sw)
    sd.line([(0, ly), (cx, cy), (Wp, ly)], fill=255, width=sw)
    SEAM = (np.array(sm) > 127) & I
    RIM = M & ~I; PANEL = I & ~SEAM

    # colour
    col = np.zeros((Hp, Wp, 3), np.float32)
    col[M] = GOLD; col[PANEL] = ABLUE

    # height map
    u8 = lambda b: b.astype(np.uint8)
    dM = cv2.distanceTransform(u8(M), cv2.DIST_L2, 5)
    yy, xx = np.mgrid[0:Hp, 0:Wp].astype(np.float32)
    if whole:
        E = rim * 2.0 * bevel                    # rounded outer edge, then one dome
        e = np.clip(dM / E, 0, 1)
        hgt = np.where(M, np.sqrt(1 - (1 - e) ** 2) * E * 0.55, 0)
        dome = 1 - ((xx - Wp / 2) / (Wp * 0.60)) ** 2 - ((yy - Hp * 0.42) / (Hp * 0.72)) ** 2
        hgt += np.where(M, np.clip(dome, 0, 1) * Wp * 0.16 * domeH, 0)
    else:
      hgt = 0
      t = np.clip(dM / rim, 0, 1)
      hgt = np.where(RIM, np.sin(np.pi * t) * rim * rimH * 0.6, 0)        # round rim tube
      dP = cv2.distanceTransform(u8(PANEL), cv2.DIST_L2, 5)
      D = rim * 2.2
      q = np.clip(dP / D, 0, 1)
      hgt += np.where(PANEL, np.sqrt(1 - (1 - q) ** 2) * D * pillowH, 0)  # cushioned panels
      dome = 1 - ((xx - Wp / 2) / (Wp * 0.62)) ** 2 - ((yy - Hp * 0.45) / (Hp * 0.75)) ** 2
      hgt += np.where(I, np.clip(dome, 0, 1) * Wp * 0.12 * domeH, 0)    # whole face bulges out
      dS = cv2.distanceTransform(u8(SEAM), cv2.DIST_L2, 5)
      hgt += np.where(SEAM, np.sqrt(np.clip(dS / (sw / 2), 0, 1)) * sw * 0.6 * seamH, 0)
    hgt = cv2.GaussianBlur(hgt.astype(np.float32), (0, 0), S * 0.35)

    # lighting from the top left
    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3) / 8
    gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3) / 8
    n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    L = np.array([-0.55, -0.65, 0.75]); L /= np.linalg.norm(L)
    diff = np.clip(n @ L, 0, 1); flat = L[2]
    shade = 0.55 + 0.45 * diff / flat                     # 1.0 on a flat face
    Hv = L + np.array([0, 0, 1.0]); Hv /= np.linalg.norm(Hv)
    spec = np.clip(n @ Hv, 0, 1) ** shine
    k = np.where(RIM | SEAM, specK, specK * 0.45)[..., None]
    out = col * shade[..., None] + 255 * spec[..., None] * k

    # rim casts a soft shadow into the panels below-right of it
    if not whole:
      inner_sh = cv2.GaussianBlur((~I).astype(np.float32), (0, 0), rim * 0.5)
      inner_sh = np.roll(np.roll(inner_sh, int(rim * 0.35), 0), int(rim * 0.25), 1)
      out[PANEL] *= (1 - 0.35 * inner_sh[PANEL])[:, None]

    # glossy highlight across the upper face
    if gloss:
        g = Image.new('L', (Wp, Hp), 0)
        ImageDraw.Draw(g).ellipse([Wp * 0.05, -Hp * 0.30, Wp * 0.95, Hp * 0.40], fill=255)
        g = np.array(g.filter(ImageFilter.GaussianBlur(Hp * 0.04))) / 255.0
        g *= np.clip(1 - yy / (Hp * 0.40), 0, 1)
        G = M if whole else I
        out[G] += (255 - out[G]) * (g[G] * gloss)[:, None]

    rgba = np.dstack([np.clip(out, 0, 255), M * 255.0]).astype(np.uint8)
    face = Image.fromarray(rgba, 'RGBA')
    im = Image.new('RGBA', (Wp + pad, Hp + pad), (0, 0, 0, 0))
    if drop:      # shield sits above the map
        ds = Image.new('RGBA', im.size, (0, 0, 0, 0))
        a = Image.fromarray((M * 150).astype(np.uint8))
        ds.paste((4, 10, 24, 255), (int(Hp * 0.04), int(Hp * 0.06)), a)
        ds.putalpha(ds.getchannel('A').filter(ImageFilter.GaussianBlur(Hp * 0.03)))
        im.alpha_composite(ds)
    im.alpha_composite(face)

    f = F(int(Hp * 0.36), 'Bold')
    def num(nm, x, y, c):
        if nm <= 0: return
        tx = str(nm) if nm < 10 else '9+'
        if numshadow:
          sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
          ImageDraw.Draw(sh).text((x + Hp * 0.022, y + Hp * 0.03), tx, font=f, fill=(8, 18, 40, 200), anchor='mm')
          im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(Hp * 0.012)))
        ImageDraw.Draw(im).text((x, y), tx, font=f, fill=c, anchor='mm')
    done, prog, avail = counts
    num(done, Wp * 0.27, Hp * 0.27, GOLD)
    num(prog, Wp * 0.73, Hp * 0.27, NAVY)
    num(avail, Wp * 0.5, Hp * 0.73, WHITE)
    return im.resize(((Wp + pad) // S, (Hp + pad) // S), Image.LANCZOS)

def on_map(h, fn):
    img = SRC.copy().convert('RGBA')
    for (x, y), c in ZONES:
        s = fn(h, c)
        sx = round(h * 25 / 30)
        img.alpha_composite(s, (x - sx // 2, y - h // 2))
    return img.convert('RGB')

if __name__ == '__main__':
    opts = [('C', 'Before: number shadows on', lambda h, c: quest_shield3d(h, c, 'deep')),
            ('C', 'Now: number shadows removed', lambda h, c: quest_shield3d(h, c, 'deep', numshadow=False))]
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
        big = fn(200, (2, 3, 5))
        bb = Image.new('RGB', big.size, BG); bb.paste(big, (0, 0), big)
        t.paste(bb, (cw * 2 + 40, 60))
        tiles.append(t)
    key = Image.new('RGB', (tiles[0].width, 40), BG)
    ImageDraw.Draw(key).text((10, 10), 'Light from the top left.  Left: actual size on the map  ·  middle: 2x  ·  right: close-up.  Colors unchanged: Aether blue panels, Aether gold rim.',
                             font=F(15), fill=DIM)
    out = Image.new('RGB', (tiles[0].width, sum(t.height for t in tiles) + key.height), BG)
    out.paste(key, (0, 0)); y = key.height
    for t in tiles: out.paste(t, (0, y)); y += t.height
    out.save(R + 'mock/out_quest_shield3d3.png'); print(out.size)
