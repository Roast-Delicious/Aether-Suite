# Zone level axes, take 3 (user Dec 21 09:02: "let's improve the axe appearance.
# they look simplistic compared to our other art"). Four looks, flat art with
# shading in tones (no 3D), level color on the blades:
#   A  battle axe: crescent double-bit, dark bevel band, light cutting edge,
#      steel collars, wrapped grip, spike and pommel
#   (B, A on a navy roundel, was dropped: at map size it shrank the axe)
#   C  bearded axe: one hooked blade and a back spike
#   D  A with a soft glow in the level color behind it
# Writes /mnt/user-data/outputs/zone_axes3.png: the user's screenshot with each
# look in place (actual size), and a zoom.
import math, sys
import cairocffi as cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

GRAY, GREEN, GOLD, RED = (150, 150, 160), (36, 168, 72), (255, 176, 0), (230, 64, 64)
NAVY, AGOLD = (30, 52, 98), (255, 176, 0)
OUT = (22, 16, 12)
WOOD, WOOD_D = (92, 60, 38), (60, 38, 24)
STEEL, STEEL_D = (120, 126, 140), (70, 74, 86)

def c(rgb, k=1.0, a=1.0):
    return (min(1, rgb[0] / 255 * k), min(1, rgb[1] / 255 * k), min(1, rgb[2] / 255 * k), a)

def mix(a, b, t): return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))

def surface(N):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, N, N)
    return s, cairo.Context(s)

def to_pil(s):
    N = s.get_width()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(N, N, 4).copy()
    rgb = a[..., [2, 1, 0]].astype(np.float32); al = a[..., 3:4].astype(np.float32)
    rgb = np.where(al > 0, rgb * 255 / np.maximum(al, 1), 0)
    return Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), al], 2).astype(np.uint8), 'RGBA')

def blade_path(ctx, side, beard=False):
    # one blade, drawn for the right side (side=1) in a 0..1 box, centered at
    # the handle (0.5, 0.36); mirrored for the left
    def X(x): return 0.5 + side * (x - 0.5)
    ctx.move_to(X(0.54), 0.27)
    if beard:
        ctx.curve_to(X(0.66), 0.25, X(0.78), 0.16, X(0.86), 0.12)      # top horn
        ctx.curve_to(X(0.95), 0.30, X(0.95), 0.52, X(0.84), 0.74)      # long edge down to the beard
        ctx.curve_to(X(0.76), 0.66, X(0.66), 0.52, X(0.54), 0.47)      # hooked beard back to the eye
    else:
        ctx.curve_to(X(0.66), 0.27, X(0.76), 0.16, X(0.86), 0.10)      # upper horn
        ctx.curve_to(X(0.97), 0.26, X(0.97), 0.46, X(0.86), 0.62)      # crescent edge
        ctx.curve_to(X(0.76), 0.56, X(0.66), 0.45, X(0.54), 0.45)      # lower horn back in
    ctx.close_path()

def edge_path(ctx, side, beard=False, inset=0.0):
    def X(x): return 0.5 + side * (x - 0.5)
    if beard:
        ctx.move_to(X(0.86 - inset), 0.12 + inset * 0.6)
        ctx.curve_to(X(0.95 - inset), 0.30, X(0.95 - inset), 0.52, X(0.84 - inset), 0.74 - inset * 0.6)
    else:
        ctx.move_to(X(0.86 - inset), 0.10 + inset * 0.6)
        ctx.curve_to(X(0.97 - inset), 0.26, X(0.97 - inset), 0.46, X(0.86 - inset), 0.62 - inset * 0.6)

def draw_axe(N, col, look):
    s, ctx = surface(N)
    ctx.scale(N, N)
    ctx.translate(0.5, 0.5); ctx.scale(0.93, 0.93); ctx.translate(-0.5, -0.5)   # room for the outline
    beard = look == "C"
    if look == "B":
        # roundel: navy disc, gold rim with dots (the quest shield's rim)
        ctx.arc(0.5, 0.5, 0.48, 0, 2 * math.pi); ctx.set_source_rgba(*c(OUT)); ctx.fill()
        ctx.arc(0.5, 0.5, 0.45, 0, 2 * math.pi); ctx.set_source_rgba(*c(AGOLD)); ctx.fill()
        ctx.arc(0.5, 0.5, 0.385, 0, 2 * math.pi); ctx.set_source_rgba(*c(NAVY)); ctx.fill()
        for k in range(16):
            a = k / 16 * 2 * math.pi
            ctx.arc(0.5 + 0.418 * math.cos(a), 0.5 + 0.418 * math.sin(a), 0.016, 0, 2 * math.pi)
        ctx.set_source_rgba(*c(OUT, 1, 0.9)); ctx.fill()
        ctx.translate(0.5, 0.5); ctx.scale(0.72, 0.72); ctx.translate(-0.5, -0.47)
    lw = 0.05
    # handle: dark wood, wrapped grip, pommel; a spike on top
    def handle():
        ctx.move_to(0.5, 0.02); ctx.line_to(0.545, 0.12); ctx.line_to(0.455, 0.12); ctx.close_path()   # spike
        ctx.rectangle(0.455, 0.10, 0.09, 0.80)
        ctx.arc(0.5, 0.92, 0.065, 0, 2 * math.pi)                                                      # pommel
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    handle(); ctx.set_source_rgba(*c(OUT)); ctx.set_line_width(lw * 1.4); ctx.stroke_preserve(); ctx.fill()
    ctx.rectangle(0.47, 0.12, 0.06, 0.76); ctx.set_source_rgba(*c(WOOD)); ctx.fill()
    ctx.rectangle(0.50, 0.12, 0.03, 0.76); ctx.set_source_rgba(*c(WOOD_D)); ctx.fill()
    for y in np.arange(0.60, 0.84, 0.045):                       # leather wrap
        ctx.move_to(0.462, y + 0.02); ctx.line_to(0.538, y); ctx.set_line_width(0.018)
        ctx.set_source_rgba(*c(OUT, 1, 0.85)); ctx.stroke()
    ctx.arc(0.5, 0.92, 0.042, 0, 2 * math.pi); ctx.set_source_rgba(*c(STEEL)); ctx.fill()
    ctx.move_to(0.5, 0.045); ctx.line_to(0.528, 0.115); ctx.line_to(0.5, 0.115); ctx.close_path()
    ctx.set_source_rgba(*c(STEEL)); ctx.fill()
    # blades
    sides = (1,) if beard else (1, -1)
    ctx.save(); ctx.translate(0.5, 0.36); ctx.scale(1.0, 1.2); ctx.translate(-0.5, -0.36)   # a bigger head
    for sd in sides:
        blade_path(ctx, sd, beard); ctx.set_source_rgba(*c(OUT)); ctx.set_line_width(lw * 1.4); ctx.stroke_preserve()
        ctx.set_source_rgba(*c(col, 0.74)); ctx.fill()                         # darker body
        ctx.save(); blade_path(ctx, sd, beard); ctx.clip()
        # lighter face toward the edge (flat band, not a gradient)
        ctx.set_source_rgba(*c(col, 1.0)); edge_path(ctx, sd, beard, 0.0)
        ctx.set_line_width(0.20); ctx.stroke()
        # a bevel line between the face and the body
        ctx.set_source_rgba(*c(col, 0.45)); edge_path(ctx, sd, beard, 0.115); ctx.set_line_width(0.022); ctx.stroke()
        # the honed cutting edge
        ctx.set_source_rgba(*c(mix(col, (255, 255, 255), 0.65))); edge_path(ctx, sd, beard, 0.0)
        ctx.set_line_width(0.05); ctx.stroke()
        ctx.restore()
    ctx.restore()
    if beard:   # back spike on the left
        ctx.move_to(0.46, 0.28); ctx.line_to(0.22, 0.36); ctx.line_to(0.46, 0.44); ctx.close_path()
        ctx.set_source_rgba(*c(OUT)); ctx.set_line_width(lw * 1.4); ctx.stroke_preserve()
        ctx.set_source_rgba(*c(col, 0.62)); ctx.fill()
        ctx.move_to(0.46, 0.33); ctx.line_to(0.24, 0.36); ctx.line_to(0.46, 0.37); ctx.close_path()
        ctx.set_source_rgba(*c(col, 1.0)); ctx.fill()
    # steel collars where the head meets the handle
    for y in (0.24, 0.44):
        ctx.rectangle(0.435, y, 0.13, 0.05); ctx.set_source_rgba(*c(OUT)); ctx.set_line_width(lw * 0.8)
        ctx.stroke_preserve(); ctx.set_source_rgba(*c(STEEL)); ctx.fill()
        ctx.rectangle(0.50, y, 0.065, 0.05); ctx.set_source_rgba(*c(STEEL_D)); ctx.fill()
    # eye of the head: a small dark rivet
    ctx.arc(0.5, 0.36, 0.028, 0, 2 * math.pi); ctx.set_source_rgba(*c(OUT)); ctx.fill()
    im = to_pil(s)
    if look == "D":
        g = Image.new('RGBA', im.size, col + (0,))
        a = np.array(im)[..., 3].astype(np.float32)
        halo = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(int(N * 0.06) | 1)).filter(ImageFilter.GaussianBlur(N * 0.06))
        ha = np.clip(np.array(halo).astype(np.float32) * 1.0, 0, 235).astype(np.uint8)
        g.putalpha(Image.fromarray(ha))
        g.alpha_composite(im); im = g
    return im

if __name__ == "__main__":
    shot = Image.open(sys.argv[1]).convert('RGBA')
    s = shot.size[0] / 2419
    # the axes in the user's 09:00 shot (display coords) and their colors
    axes = [((511, 498), GRAY), ((531, 541), RED), ((612, 544), RED), ((604, 397), RED), ((681, 487), RED),
            ((793, 630), RED), ((560, 693), GRAY), ((413, 767), GRAY), ((725, 838), GRAY), ((377, 911), GREEN)]
    # icon size in game: 20 UI units, about 1.55 screen px each
    px = round(20 * 1.55)
    crop = (int(380 * s), int(360 * s), int(860 * s), int(860 * s))
    base = shot.crop(crop)
    arr = np.array(shot.convert('RGB'))
    mask = np.zeros(arr.shape[:2], np.uint8)
    import cv2
    for (x, y), _ in axes:
        x, y = int(x * s), int(y * s)
        mask[y - 17:y + 18, x - 15:x + 16] = 255
    clean = Image.fromarray(cv2.inpaint(arr, mask, 7, cv2.INPAINT_TELEA)).convert('RGBA')
    looks = ["A", "C", "D"]
    names = {"A": "A  Battle axe", "B": "B  On a crest roundel", "C": "C  Bearded axe", "D": "D  Battle axe + glow"}
    panels = []
    for lk in looks:
        p = clean.copy()
        for (x, y), col in axes:
            ic = draw_axe(256, col, lk).resize((px, px), Image.LANCZOS)
            p.alpha_composite(ic, (int(x * s - px / 2), int(y * s - px / 2)))
        panels.append(p.crop(crop))
    ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
    fs = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
    bw, bh = base.size
    zoom = 150
    W = Image.new('RGB', (bw * 4 + 50, 60 + bh + 30 + 4 * (zoom + 16) + 20), (16, 20, 32))
    d = ImageDraw.Draw(W)
    for i, (im, lab) in enumerate([(base, "Now")] + [(panels[k], names[l]) for k, l in enumerate(looks)]):
        x = 10 + i * (bw + 12)
        W.paste(im.convert('RGB'), (x, 50)); d.text((x, 12), lab, fill=AGOLD, font=ft)
    y0 = 50 + bh + 30
    d.text((10, y0 - 4), "Zoom (4x), gray / green / gold / red:", fill=(200, 205, 215), font=fs)
    cur = {n: Image.open('/home/claude/aether-suite/AetherHub/Media/zl_axe_%s.tga' % n).convert('RGBA') for n in ("gray", "green", "gold", "red")}
    rows = [("Now", None)] + [(names[l], l) for l in looks]
    for r, (lab, lk) in enumerate(rows):
        yy = y0 + 30 + r * (zoom + 16)
        d.text((10, yy + zoom // 2 - 12), lab, fill=AGOLD, font=fs)
        for j, (n, col) in enumerate((("gray", GRAY), ("green", GREEN), ("gold", GOLD), ("red", RED))):
            bg = Image.new('RGBA', (zoom, zoom), (150, 120, 40, 255))
            ic = cur[n].resize((zoom, zoom), Image.LANCZOS) if lk is None else draw_axe(512, col, lk).resize((zoom, zoom), Image.LANCZOS)
            bg.alpha_composite(ic); W.paste(bg.convert('RGB'), (300 + j * (zoom + 14), yy))
    W.save('/mnt/user-data/outputs/zone_axes3.png')
    print(W.size)
