"""Crisper unit frames (user Dec 21 15:19: "the level and threat circles, as
well as the bars, look a bit low res"). On a frame of the user's 15:17 clip.
Now | A crisp type (thin shadow, dark numerals on coin badges)
    | B A + beveled bars | C B + sharper ring art (approximated)."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC = '/home/claude/v3/f8.png'
BOX = (780, 1010, 1520, 1250)
FIRA = '/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-%s.ttf'
K = 4

# bars: y0, y1, x0, x1, left text, right text, text left x, text right x
BARS = [(1078, 1091, 902, 1110, '100%', '1840', 915, 1080, 1.00, False, (57, 173, 71)),
        (1098, 1109, 897, 1098, '78%', '1069', 915, 1080, 0.78, False, (35, 113, 205)),
        (1078, 1091, 1192, 1407, '335', '45%', 1222, 1387, 0.45, True, (57, 173, 71)),
        (1098, 1109, 1192, 1407, '0', '0%', 1222, 1387, 0.0, True, (35, 113, 205)),
        (1196, 1207, 942, 1104, '98%', '1755', 955, 1090, 0.98, False, (57, 173, 71)),
        (1196, 1207, 1196, 1368, '1755', '98%', 1212, 1345, 0.98, True, (57, 173, 71))]
EMPTY = (8, 8, 14)
# badges: cx, cy, r, text, kind
BADGES = [(845.0, 1130.0, 12.8, '33', 'gold'), (899.5, 1231.0, 9.6, '32', 'gold'),
          (1458.8, 1131.3, 12.6, '22', 'silver'), (1404.5, 1231.0, 9.6, '32', 'gold'),
          (1483.8, 1040.0, 13.0, '76', 'gem')]

def load():
    return np.array(Image.open(SRC).convert('RGB'))

def clear_text(a):
    """repaint each bar's inside from its real fill (text gone)"""
    out = a.copy()
    for y0, y1, x0, x1, lt, rt, lx, rx, pct, rev, col in BARS:
        w = x1 - x0 + 1; n = int(round(w * pct))
        band = np.zeros((y1 - y0 + 1, w, 3), np.uint8); band[:] = EMPTY
        if rev: band[:, w - n:] = col
        else: band[:, :n] = col
        out[y0:y1+1, x0:x1+1] = band
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    for bx, by, br in ((892.5, 1083.5, 13.5), (931.5, 1196.5, 10.5)):   # the medallions stay on top
        m = (np.hypot(xx + .5 - bx, yy + .5 - by) < br)
        out[m] = a[m]
    return out

def bevel_bars(a):
    out = a.astype(np.float32)
    for y0, y1, x0, x1, *_ in BARS:
        h = y1 - y0 + 1
        t = (np.arange(h) + .5) / h
        prof = 1.22 - 0.42 * t                                # lit from above, shaded below
        prof[0] += 0.25                                       # a bright top edge
        prof[-1] -= 0.15
        out[y0:y1+1, x0:x1+1] *= prof[:, None, None]
    return np.clip(out, 0, 255).astype(np.uint8)

def draw_text(img, a_scale=K):
    """bar numbers: Fira SemiBold, white, soft 1 px shadow, no heavy outline"""
    big = img.resize((img.width*K, img.height*K), Image.BICUBIC).convert('RGBA')
    sh = Image.new('RGBA', big.size, (0, 0, 0, 0)); tx = Image.new('RGBA', big.size, (0, 0, 0, 0))
    ds, dt = ImageDraw.Draw(sh), ImageDraw.Draw(tx)
    for y0, y1, x0, x1, lt, rt, lx, rx, *_ in BARS:
        size = (15 if y1 - y0 > 12 else 14) * K
        F = ImageFont.truetype(FIRA % 'SemiBold', size)
        cy = (y0 + y1 + 1) / 2 - BOX[1]
        for s, x, anchor in ((lt, lx - BOX[0], 'lm'), (rt, rx - BOX[0], 'rm')):
            ds.text((x*K, cy*K + K), s, font=F, fill=(0, 0, 0, 230), anchor=anchor, stroke_width=K//2, stroke_fill=(0, 0, 0, 230))
            dt.text((x*K, cy*K), s, font=F, fill=(255, 255, 255, 255), anchor=anchor)
    sh = sh.filter(ImageFilter.GaussianBlur(K*0.6))
    big.alpha_composite(sh); big.alpha_composite(tx)
    return big.resize(img.size, Image.LANCZOS).convert('RGB')

def coins(img):
    big = img.resize((img.width*K, img.height*K), Image.BICUBIC).convert('RGBA')
    for cx, cy, r, s, kind in BADGES:
        cx, cy = (cx - BOX[0])*K, (cy - BOX[1])*K; R = r*K
        n = int(R*2 + 8); yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
        dx, dy = xx + .5 - n/2, yy + .5 - n/2; d = np.hypot(dx, dy)/R
        lit = np.clip(0.5 - 0.5*(dx*0.55 + dy*0.83)/R, 0, 1)            # from the top left
        if kind == 'gold':   lo, hi, edge, ink = (196, 128, 8), (255, 222, 110), (70, 42, 0), (40, 22, 2)
        elif kind == 'silver': lo, hi, edge, ink = (120, 126, 140), (236, 240, 248), (34, 38, 48), (24, 26, 34)
        else:                lo, hi, edge, ink = (40, 44, 58), (92, 100, 122), (150, 158, 178), (255, 255, 255)
        col = np.array(lo)[None, None] + (np.array(hi) - np.array(lo))[None, None]*lit[..., None]
        rim = np.clip((d - 0.80)/0.08, 0, 1)                            # a bevelled rim, lit opposite
        col = col*(1 - 0.35*rim[..., None]) + np.array(hi)*0.35*rim[..., None]*(1 - lit[..., None])
        outline = np.clip((d - 0.93)/0.05, 0, 1)
        col = col*(1 - outline[..., None]) + np.array(edge)*outline[..., None]
        alpha = np.clip((1 - d)*R + .5, 0, 1)
        coin = Image.fromarray(np.dstack([np.clip(col, 0, 255), alpha*255]).astype(np.uint8), 'RGBA')
        big.alpha_composite(coin, (int(round(cx - n/2)), int(round(cy - n/2))))
        F = ImageFont.truetype(FIRA % 'Bold', int(R*1.25))
        t = Image.new('RGBA', big.size, (0, 0, 0, 0)); dt = ImageDraw.Draw(t)
        if kind == 'gem':
            dt.text((cx, cy + K*0.6), s, font=F, fill=(0, 0, 0, 200), anchor='mm')
            t = t.filter(ImageFilter.GaussianBlur(K*0.5)); dt = ImageDraw.Draw(t)
        dt.text((cx, cy), s, font=F, fill=ink + (255,), anchor='mm')
        big.alpha_composite(t)
    return big.resize(img.size, Image.LANCZOS).convert('RGB')

def sharpen_rings(img):
    a = np.array(img).astype(np.float32)
    blur = cv2.GaussianBlur(a, (0, 0), 1.0)
    sharp = np.clip(a + 0.9*(a - blur), 0, 255)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    m = np.zeros(a.shape[:2], np.float32)
    for cx, cy, R in ((845.0, 1083.3, 47.3), (898.1, 1195.4, 33.8)):
        d = np.hypot(xx + BOX[0] - cx, yy + BOX[1] - cy)/R
        m = np.maximum(m, ((d > 0.78) & (d < 1.3)).astype(np.float32))
    m = cv2.GaussianBlur(m, (0, 0), 1)[..., None]
    return Image.fromarray((a*(1 - m) + sharp*m).astype(np.uint8))

if __name__ == '__main__':
    full = load()
    now = Image.fromarray(full).crop(BOX)
    cleared = Image.fromarray(clear_text(full)).crop(BOX)
    A = coins(draw_text(cleared))
    Bb = Image.fromarray(bevel_bars(clear_text(full))).crop(BOX)
    B = coins(draw_text(Bb))
    F = ImageFont.truetype(FIRA % 'SemiBold', 20)
    tiles = [('Now', now), ('A  crisp type, coin badges', A), ('B  A + bevelled bars', B)]
    w, h = now.size
    real = Image.new('RGB', (w + 20, (h + 34)*3 + 10), (20, 20, 24)); d = ImageDraw.Draw(real)
    for i, (lab, im) in enumerate(tiles):
        y = 10 + i*(h + 34)
        d.text((10, y + 2), lab + '  (actual size)', fill=(240, 220, 150), font=F); real.paste(im, (10, y + 30))
    real.save('/home/claude/v3/crisp_actual.png')
    Z = 3
    crops = [(40, 20, 340, 240), (560, 0, 740, 150)]
    zoom = Image.new('RGB', (10 + sum((c[2]-c[0])*Z + 10 for c in crops), (220*Z + 40)*3), (20, 20, 24)); d = ImageDraw.Draw(zoom)
    for i, (lab, im) in enumerate(tiles):
        y = i*(220*Z + 40); x = 10
        d.text((10, y + 8), lab + '  (3x zoom)', fill=(240, 220, 150), font=F)
        for c in crops:
            zoom.paste(im.crop(c).resize(((c[2]-c[0])*Z, (c[3]-c[1])*Z), Image.LANCZOS), (x, y + 36)); x += (c[2]-c[0])*Z + 10
    zoom.save('/home/claude/v3/crisp_zoom.png')
