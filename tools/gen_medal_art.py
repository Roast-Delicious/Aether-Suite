# Medallions at 128 px (AetherFrames 1.28.0; Dec 22 13:46-13:59: option 2 of
# mock/medal_hires.py, placement B of mock/medal_on_ring.py): the class
# medallion and the pet's happiness face, drawn to match the hex badges.
# Layers (white art is tinted by the game; the rest keeps its own colors):
#   medal_shadow    soft dark disc under it (tinted black)
#   medal_rim       the rim: a white-to-dark metal ramp with a bevel (tinted gold)
#   medal_face      the navy face inside the rim (its own colors)
#   class_<class>   the glyph, white with an emboss (lit top edge, shaded
#                   bottom), tinted gold; 9 classes
#   medal_glyphshadow_<class>  the glyph's drop shadow on the face (black)
#   face_disc       the happiness face: a white metal ramp disc (tinted gold,
#                   blue or red by mood)
#   face_happy, face_neutral, face_sad  its features, white (tinted dark)
#   face_gloss      a soft white shine on the face's upper left
#   python3 tools/gen_medal_art.py [outdir]     (default: AetherHub/Media)
import os, sys, math
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
MEDIA = os.path.join(HERE, '..', 'AetherHub', 'Media')
N, S = 128, 512                        # kept at 128, drawn at 512
RIM_IN, RIM_OUT = 0.85, 0.98           # the rim, of the half box (the face is inside RIM_IN)
yy, xx = (np.mgrid[0:S, 0:S] + 0.5) / S * 2 - 1
D = np.hypot(xx, yy)


def disc(r, soft=1.0):
    return np.clip((r - D) * S / 2 / soft + 0.5, 0, 1)


def keep(rgb, a):
    """512 float rgb (0-1) + alpha -> 128 RGBA image"""
    if np.ndim(rgb) == 1: rgb = np.broadcast_to(rgb, (S, S, 3))
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 1) * 255, np.clip(a, 0, 1)[..., None] * 255]).astype(np.uint8), 'RGBA')
    return im.resize((N, N), Image.LANCZOS)


def ramp(lit_top=1.25, lit_bot=0.50):
    t = (yy + 1) / 2
    return lit_top + (lit_bot - lit_top) * t


# ---- glyphs (cairo, coordinates -1..1, drawn at 0.92 inside the face) -------
def stroke(c, lw, cap=cairo.LINE_CAP_ROUND):
    c.set_line_width(lw); c.set_line_cap(cap); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()

def g_hunter(c, lw):
    c.move_to(0.18, -0.62); c.curve_to(-0.62, -0.50, -0.62, 0.50, 0.18, 0.62); stroke(c, lw)
    c.move_to(0.18, -0.62); c.line_to(0.18, 0.62); stroke(c, lw * 0.55)
    c.move_to(-0.60, 0); c.line_to(0.52, 0); stroke(c, lw * 0.8)
    c.move_to(-0.66, 0); c.line_to(-0.46, -0.12); c.line_to(-0.46, 0.12); c.close_path(); c.fill()
    for dx in (0.40, 0.50):
        c.move_to(dx, 0); c.line_to(dx + 0.10, -0.10); stroke(c, lw * 0.5)
        c.move_to(dx, 0); c.line_to(dx + 0.10, 0.10); stroke(c, lw * 0.5)

def g_warrior(c, lw):
    c.move_to(0, -0.74); c.line_to(0.13, -0.56); c.line_to(0.13, 0.28); c.line_to(-0.13, 0.28); c.line_to(-0.13, -0.56); c.close_path(); c.fill()
    c.move_to(-0.36, 0.30); c.line_to(0.36, 0.30); stroke(c, lw)
    c.move_to(0, 0.32); c.line_to(0, 0.62); stroke(c, lw * 0.9)
    c.arc(0, 0.70, 0.08, 0, 2 * math.pi); c.fill()

def star4(c, x, y, r, k=0.28):
    for i in range(8):
        a = i * math.pi / 4 - math.pi / 2; rr = r if i % 2 == 0 else r * k
        (c.move_to if i == 0 else c.line_to)(x + rr * math.cos(a), y + rr * math.sin(a))
    c.close_path(); c.fill()

def g_mage(c, lw):
    star4(c, -0.06, 0.06, 0.58); star4(c, 0.46, -0.44, 0.22); star4(c, -0.50, 0.50, 0.16)

def g_paladin(c, lw):
    c.rectangle(-0.42, -0.64, 0.84, 0.34); c.fill()
    c.move_to(0, -0.30); c.line_to(0, 0.62); stroke(c, lw * 1.05, cairo.LINE_CAP_BUTT)
    for y in (0.30, 0.42): c.move_to(-0.12, y); c.line_to(0.12, y); stroke(c, lw * 0.45)
    c.arc(0, 0.68, 0.08, 0, 2 * math.pi); c.fill()

def g_priest(c, lw):
    c.arc(0, 0, 0.22, 0, 2 * math.pi); stroke(c, lw)
    for i in range(8):
        a = i * math.pi / 4
        c.move_to(0.38 * math.cos(a), 0.38 * math.sin(a)); c.line_to(0.62 * math.cos(a), 0.62 * math.sin(a)); stroke(c, lw * 0.8)

def g_rogue(c, lw):
    c.move_to(-0.44, 0.36); c.curve_to(-0.04, 0.12, 0.34, -0.16, 0.54, -0.68)
    c.curve_to(0.52, -0.06, 0.16, 0.34, -0.26, 0.56); c.close_path(); c.fill()
    c.move_to(-0.52, 0.18); c.line_to(-0.18, 0.66); stroke(c, lw)
    c.move_to(-0.36, 0.44); c.line_to(-0.60, 0.64); stroke(c, lw * 0.9)

def g_shaman(c, lw):
    c.move_to(0.16, -0.72); c.line_to(-0.30, 0.08); c.line_to(0.02, 0.08); c.line_to(-0.16, 0.72)
    c.line_to(0.32, -0.12); c.line_to(0.00, -0.12); c.line_to(0.22, -0.72); c.close_path(); c.fill()

def g_warlock(c, lw):
    c.move_to(0, -0.70); c.curve_to(0.30, -0.30, 0.48, -0.06, 0.42, 0.26); c.curve_to(0.36, 0.58, 0.14, 0.70, 0, 0.70)
    c.curve_to(-0.14, 0.70, -0.40, 0.58, -0.44, 0.26); c.curve_to(-0.48, -0.02, -0.26, -0.18, -0.16, -0.40)
    c.curve_to(-0.10, -0.24, -0.04, -0.20, 0.00, -0.70); c.close_path(); stroke(c, lw * 0.85)
    c.move_to(0.02, -0.10); c.curve_to(0.20, 0.10, 0.22, 0.30, 0.16, 0.42); c.curve_to(0.10, 0.54, -0.10, 0.54, -0.16, 0.42)
    c.curve_to(-0.22, 0.28, -0.12, 0.16, -0.04, 0.10); c.close_path(); c.fill()

def g_druid(c, lw):
    c.move_to(-0.50, 0.50); c.curve_to(-0.62, -0.10, -0.10, -0.60, 0.58, -0.58)
    c.curve_to(0.60, 0.10, 0.10, 0.62, -0.50, 0.50); c.close_path(); stroke(c, lw * 0.85)
    c.move_to(-0.62, 0.62); c.line_to(0.40, -0.40); stroke(c, lw * 0.7)
    for t in (0.25, 0.48, 0.70):
        x = -0.62 + 1.02 * t; y = 0.62 - 1.02 * t
        c.move_to(x, y); c.line_to(x - 0.04, y - 0.22); stroke(c, lw * 0.45)
        c.move_to(x, y); c.line_to(x + 0.22, y + 0.04); stroke(c, lw * 0.45)

GLYPHS = dict(druid=g_druid, hunter=g_hunter, mage=g_mage, paladin=g_paladin, priest=g_priest,
              rogue=g_rogue, shaman=g_shaman, warlock=g_warlock, warrior=g_warrior)


def glyph_alpha(draw, lw=0.17, scale=0.92):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(s)
    c.scale(S / 2, S / 2); c.translate(1, 1); c.scale(scale * RIM_IN, scale * RIM_IN)
    c.set_source_rgba(1, 1, 1, 1); draw(c, lw)
    return np.frombuffer(s.get_data(), np.uint8).reshape(S, S, 4)[:, :, 3].astype(np.float32) / 255


def blur(a, r, dx=0, dy=0):
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))
    if dx or dy: im = im.transform(im.size, Image.AFFINE, (1, 0, -dx, 0, 1, -dy))
    return np.asarray(im).astype(np.float32) / 255


def make():
    out = {}
    out['medal_shadow'] = keep(np.ones(3), blur(disc(0.99), 6, 0, 6) * 0.85)
    rim_a = np.clip(disc(RIM_OUT) - disc(RIM_IN) * 0 , 0, 1)
    # the frames' gold at the top, darkening toward the bottom, a bevel
    k = ramp(1.0, 0.62) * (1 + 0.18 * np.clip(1 - (D - RIM_IN) / (RIM_OUT - RIM_IN) * 2, -1, 1) * -yy)
    out['medal_rim'] = keep(np.clip(k, 0, 1.0)[..., None] * np.ones(3), rim_a)
    navy = np.array([0.05, 0.08, 0.16]) * ramp(1.25, 0.75)[..., None]
    out['medal_face'] = keep(navy, disc(RIM_IN))
    for name, draw in GLYPHS.items():
        g = glyph_alpha(draw)
        # full brightness, so the game's tint gives exactly the frames' gold
        # (the ring's line, the name's underline; Dec 22 14:08); only the
        # lower edge is shaded, for the engraved look
        lo = blur(g, 3, 0, -6)                                 # the glyph moved up: its lower edge in shade
        shade = np.clip(1.0 - 0.30 * np.clip(g - lo, 0, 1), 0.70, 1.0)
        out['class_' + name] = keep(shade[..., None] * np.ones(3), g)
        out['medal_glyphshadow_' + name] = keep(np.ones(3), blur(g, 4, 4, 8) * disc(RIM_IN) * 0.75)
    fd = ramp(1.20, 0.62)
    out['face_disc'] = keep(np.clip(fd, 0, 1.2)[..., None] / 1.2 * np.ones(3), disc(RIM_IN))
    def features(mouth):
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(s)
        c.scale(S / 2, S / 2); c.translate(1, 1); c.scale(RIM_IN, RIM_IN); c.set_source_rgba(1, 1, 1, 1)
        c.arc(-0.30, -0.22, 0.13, 0, 2 * math.pi); c.fill(); c.arc(0.30, -0.22, 0.13, 0, 2 * math.pi); c.fill()
        c.set_line_width(0.20); c.set_line_cap(cairo.LINE_CAP_ROUND)
        if mouth == 'happy': c.arc(0, 0.02, 0.46, math.radians(25), math.radians(155)); c.stroke()
        elif mouth == 'neutral': c.move_to(-0.30, 0.34); c.line_to(0.30, 0.34); c.stroke()
        else: c.arc(0, 0.82, 0.46, math.radians(-150), math.radians(-30)); c.stroke()
        return np.frombuffer(s.get_data(), np.uint8).reshape(S, S, 4)[:, :, 3].astype(np.float32) / 255
    for m in ('happy', 'neutral', 'sad'):
        out['face_' + m] = keep(np.ones(3), features(m))
    gl = np.clip(1 - np.hypot(xx + 0.18, yy + 0.42) / 0.55, 0, 1) ** 1.5 * 0.55 * disc(RIM_IN)
    out['face_gloss'] = keep(np.ones(3), gl)
    return out


if __name__ == '__main__':
    dst = sys.argv[1] if len(sys.argv) > 1 else MEDIA
    os.makedirs(dst, exist_ok=True)
    sys.argv = sys.argv[:1]                   # gen_skins_art reads argv on import
    from gen_skins_art import write_rgba
    art = make()
    for name, im in art.items():
        write_rgba(os.path.join(dst, name + '.tga'), im)
    print('wrote', len(art), 'files to', dst)
