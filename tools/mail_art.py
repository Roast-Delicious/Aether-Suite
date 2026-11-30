# The flat mail envelope (A1), shared by tools/gen_mail_flat.py and the
# mock/mail_fly*.py mockups. Folds end exactly on the flap's edges (user,
# Nov 30 08:35: the lines didn't meet), and see-through pixels carry the
# edge color so scaling never pulls in black (the dark halo).
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
S = 8
NAVY = (19, 38, 70, 255)
BLUE = (77, 166, 255, 255)
GOLD = (255, 176, 0, 255)

def _draw(w, h, edge):
    L = Image.new('RGBA', (int(w * S), int(h * S)), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    lw = max(1.6, h / 30 * 1.6) * S; r = h * S * 0.14
    x0, y0, x1, y1 = lw / 2, lw / 2, w * S - 1 - lw / 2, h * S - 1 - lw / 2
    d.rounded_rectangle((x0, y0, x1, y1), r, fill=NAVY, outline=edge, width=int(lw))
    inset = lw * 0.6
    tl, tr = (x0 + inset, y0 + inset), (x1 - inset, y0 + inset)
    apex = ((x0 + x1) / 2, y0 + (y1 - y0) * 0.62)
    # the folds: from the bottom corners to a point ON each flap edge
    k = 0.72
    pl = (tl[0] + (apex[0] - tl[0]) * k, tl[1] + (apex[1] - tl[1]) * k)
    pr = (tr[0] + (apex[0] - tr[0]) * k, tr[1] + (apex[1] - tr[1]) * k)
    fw = int(lw * 0.85)
    d.line((x0 + r * 0.45, y1 - r * 0.45, pl[0], pl[1]), fill=edge, width=fw)
    d.line((x1 - r * 0.45, y1 - r * 0.45, pr[0], pr[1]), fill=edge, width=fw)
    d.line((tl, apex, tr), fill=edge, width=int(lw), joint="curve")
    return L

def bleed(im):
    """Give fully see-through pixels the color of the nearest drawn pixel."""
    a = np.asarray(im).astype(np.float32)
    out = a.copy()
    filled = a[..., 3] > 0
    for _ in range(max(im.size)):      # spread outward until every pixel has a color
        if filled.all(): break
        src = out.copy()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sh = np.roll(np.roll(src, dy, 0), dx, 1)
            shf = np.roll(np.roll(filled, dy, 0), dx, 1)
            take = (~filled) & shf
            out[take, :3] = sh[take, :3]
            filled = filled | take
    return Image.fromarray(out.astype(np.uint8), 'RGBA')

def envelope(w, h, edge=BLUE):
    """The envelope at w x h px, premultiplied downscale, edges bled."""
    big = _draw(w, h, edge)
    small = big.convert('RGBa').resize((max(1, int(round(w))), max(1, int(round(h)))), Image.LANCZOS).convert('RGBA')
    return bleed(small)

def glow(w, h, pad, color=GOLD, blur=None):
    """A soft glow around a w x h envelope, on a (w + 2 pad) x (h + 2 pad) canvas."""
    W, H = int(w + 2 * pad), int(h + 2 * pad)
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle((pad, pad, pad + w, pad + h), h * 0.14, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(blur or pad * 0.45))
    g = Image.new('RGBA', (W, H), color[:3] + (0,))
    g.putalpha(m)
    return g
