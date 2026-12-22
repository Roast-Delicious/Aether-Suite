# User Dec 22 13:48: "the class and pet happiness indicators are pretty low res
# compared to the rest. open to suggestions". Today: 64-px flat art
# (badge_rim, medal_ring, class_*, badge_disc, face_*), thin strokes, shown at
# ~25 px on a 2560-wide screen. Options, drawn at 128 px (what the game would
# load) and shown on the user's 13:40 screenshot at real size and zoomed:
#   1  crisp: the same look, redrawn smooth at 4x with bolder strokes
#   2  hex-badge match: a metal rim with the hex badges' light-to-dark
#      ramp (tinted gold), a navy face, the glyph embossed (lit from above)
#   python3 mock/medal_hires.py <shot> <outdir>
import os, sys, math
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
SHOT, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
M = os.path.join(HERE, '..', 'AetherHub', 'Media')
FT = ImageFont.truetype(os.path.join(M, 'Fonts', 'FiraSans-Bold.ttf'), 24)
GOLD = (1.0, 0.78, 0.25); BLUE = (0.30, 0.65, 1.0); NAVY = (0.05, 0.08, 0.16)
N = 512                                            # drawn at 512, kept at 128


def surf():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, N, N); c = cairo.Context(s)
    c.scale(N / 2, N / 2); c.translate(1, 1)       # -1..1
    return s, c


def to_img(s):
    a = np.frombuffer(s.get_data(), np.uint8).reshape(N, N, 4)[:, :, [2, 1, 0, 3]].astype(float)
    al = a[:, :, 3:] / 255; rgb = np.where(al > 0, a[:, :, :3] / np.maximum(al, 1e-6), 0)
    im = Image.fromarray(np.dstack([rgb, a[:, :, 3:]]).clip(0, 255).astype(np.uint8), 'RGBA')
    return im.resize((128, 128), Image.LANCZOS)


def bow(c, lw):
    c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(0.18, -0.62); c.curve_to(-0.62, -0.50, -0.62, 0.50, 0.18, 0.62); c.stroke()   # limb
    c.set_line_width(lw * 0.55); c.move_to(0.18, -0.62); c.line_to(0.18, 0.62); c.stroke()  # string
    c.set_line_width(lw * 0.8); c.move_to(-0.60, 0); c.line_to(0.52, 0); c.stroke()          # arrow
    c.move_to(-0.60, 0); c.line_to(-0.44, -0.10); c.line_to(-0.44, 0.10); c.close_path(); c.fill()
    c.set_line_width(lw * 0.5)
    for dx in (0.40, 0.50):
        c.move_to(dx, 0); c.line_to(dx + 0.10, -0.10); c.stroke(); c.move_to(dx, 0); c.line_to(dx + 0.10, 0.10); c.stroke()


def smile(c, lw):
    c.arc(-0.30, -0.22, 0.12, 0, 2 * math.pi); c.fill(); c.arc(0.30, -0.22, 0.12, 0, 2 * math.pi); c.fill()
    c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.arc(0, 0.02, 0.44, math.radians(25), math.radians(155)); c.stroke()


def glyph_mask(draw, lw):
    s, c = surf(); c.set_source_rgba(1, 1, 1, 1); c.save(); c.scale(0.92, 0.92); draw(c, lw); c.restore()
    return np.frombuffer(s.get_data(), np.uint8).reshape(N, N, 4)[:, :, 3].astype(float) / 255


def disc(r):
    yy, xx = (np.mgrid[0:N, 0:N] + 0.5) / N * 2 - 1
    d = np.hypot(xx, yy)
    return np.clip((r - d) * N / 2 + 0.5, 0, 1), d, yy


def compose(layers):
    out = np.zeros((N, N, 4))
    for col, al in layers:
        a = al[..., None]
        out[..., :3] = out[..., :3] * (1 - a) + np.asarray(col)[..., :3] * a if np.ndim(col) == 3 else out[..., :3] * (1 - a) + np.array(col) * a
        out[..., 3:] = out[..., 3:] + a * (1 - out[..., 3:])
    im = Image.fromarray((out * [255, 255, 255, 255]).clip(0, 255).astype(np.uint8), 'RGBA')
    return im.resize((128, 128), Image.LANCZOS)


def option1(kind):
    outer, d, yy = disc(0.98); ring = np.clip(np.minimum((0.98 - d), (d - 0.89)) * N / 2 + 0.5, 0, 1)
    if kind == "class":
        g = glyph_mask(bow, 0.16)
        return compose([((0.04, 0.04, 0.055), outer), (GOLD, ring), (GOLD, g)])
    g = glyph_mask(smile, 0.20); face = disc(0.89)[0]
    return compose([((0.04, 0.04, 0.055), outer), (GOLD, face), ((0.07, 0.07, 0.09), g * face)])


def metal(base, yy, d, r0, r1):
    # the hex rim's ramp: light at the top, dark at the bottom, a bevel edge
    t = (yy + 1) / 2
    lit = 1.25 - 0.75 * t
    bevel = 1 + 0.35 * np.clip(1 - (d - r0) / (r1 - r0) * 2, -1, 1) * -yy
    k = np.clip(lit * bevel, 0.25, 1.6)[..., None]
    return np.clip(np.array(base) * k, 0, 1)


def option2(kind):
    outer, d, yy = disc(0.98); inner = disc(0.85)[0]
    rim = metal(GOLD, yy, d, 0.85, 0.98)
    shadow = disc(1.0)[0]
    if kind == "class":
        face = np.zeros((N, N, 3)) + np.array(NAVY) * (1.25 - 0.5 * (yy[..., None] + 1) / 2)
        g = glyph_mask(bow, 0.17)
        gi = Image.fromarray((g * 255).astype(np.uint8))
        hi = np.asarray(gi.filter(ImageFilter.GaussianBlur(3)).transform(gi.size, Image.AFFINE, (1, 0, 0, 0, 1, 6))).astype(float) / 255
        glyph_col = metal(GOLD, yy, d, 0, 0.8) * 1.05
        emb = np.clip(glyph_col * (0.85 + 0.35 * (g - hi)[..., None]), 0, 1)       # top edge lit, bottom shaded
        drop = np.asarray(gi.filter(ImageFilter.GaussianBlur(4)).transform(gi.size, Image.AFFINE, (1, 0, -4, 0, 1, -8))).astype(float) / 255
        return compose([((0, 0, 0), shadow * 0.55), (rim, outer), (face, inner), ((0, 0, 0), drop * inner * 0.7), (emb, g)])
    face_col = metal(GOLD, yy, d, 0, 0.8)
    g = glyph_mask(smile, 0.20)
    gloss = np.clip(1 - np.hypot((np.mgrid[0:N, 0:N][1] + .5) / N * 2 - 1 + 0.15, yy + 0.45) / 0.55, 0, 1) * 0.35
    return compose([((0, 0, 0), shadow * 0.55), (metal((0.55, 0.42, 0.18), yy, d, 0.85, 0.98), outer), (face_col, inner),
                    ((0.07, 0.07, 0.09), g * inner), ((1, 1, 1), gloss * inner)])


def now(kind):
    def L(n, col):
        im = Image.open(os.path.join(M, n + '.tga')).convert('RGBA')
        a = np.asarray(im).astype(float) / 255
        return np.dstack([a[..., :3] * col, a[..., 3:]])
    if kind == "class":
        layers = [L('badge_rim', (0.04, 0.04, 0.055)), L('medal_ring', GOLD), L('class_hunter', GOLD)]
    else:
        layers = [L('badge_rim', (0.04, 0.04, 0.055)), L('badge_disc', GOLD), L('face_happy', (0.07, 0.07, 0.09))]
    out = np.zeros((64, 64, 4))
    for l in layers:
        a = l[..., 3:]; out[..., :3] = out[..., :3] * (1 - a) + l[..., :3] * a; out[..., 3:] = out[..., 3:] + a * (1 - out[..., 3:])
    return Image.fromarray((out * 255).astype(np.uint8), 'RGBA')


# medallion spots on the screenshot (centre, on-screen diameter)
SPOTS = [("class", (991.3, 1205.0), 25), ("class", (1568.0, 1203.8), 25), ("happy", (1036.0, 1328.0), 20), ("class", (1524.0, 1328.0), 19.6)]
shot = Image.open(SHOT).convert('RGB')
def place(make):
    im = shot.copy()
    cache = {k: make(k) for k in ("class", "happy")}
    for kind, (x, y), dia in SPOTS:
        src = cache[kind]
        s = src.resize((int(round(dia)) + 2,) * 2, Image.LANCZOS)          # the game: the 128 (or 64) art scaled down
        im.paste(s, (int(round(x - s.width / 2)), int(round(y - s.height / 2))), s)
    return im
V = [("Now (64 px art)", now), ("1: crisp, the same look redrawn at 128 px", option1), ("2: matching the hex badges: gold metal rim, navy face, embossed glyph", option2)]
rows = []
for title, mk in V:
    im = place(mk)
    real = im.crop((870, 1150, 1690, 1390))
    art = Image.new('RGB', (2 * 260 + 10, 260), (14, 16, 20))
    for i, k in enumerate(("class", "happy")):
        a = mk(k); bg = Image.new('RGBA', a.size, (40, 44, 52, 255)); bg.alpha_composite(a)
        art.paste(bg.resize((256, 256), Image.LANCZOS).convert('RGB'), (i * 270, 2))
    zm = im.crop((955, 1180, 1065, 1350)).resize((110 * 2, 170 * 2), Image.LANCZOS)
    w = real.width + 20 + zm.width + 20 + art.width
    r = Image.new('RGB', (w, 40 + max(real.height, 340)), (14, 16, 20))
    ImageDraw.Draw(r).text((10, 8), title, font=FT, fill=(250, 214, 110))
    r.paste(real, (0, 40)); r.paste(zm, (real.width + 20, 40)); r.paste(art, (real.width + 40 + zm.width, 40))
    rows.append(r)
sheet = Image.new('RGB', (rows[0].width, sum(r.height + 16 for r in rows)), (14, 16, 20)); y = 0
for r in rows: sheet.paste(r, (0, y)); y += r.height + 16
sheet.save(os.path.join(OUT, 'medal_hires.png')); print('ok', sheet.size)
