# Zone level axes, take 4 (user Dec 21 09:35: "none of those. try something a
# bit more exciting/realistic"). Painted, shaded steel and wood; the level color
# is an enchantment on the axe, the way WoW shows enchanted weapons:
#   E  Enchanted edge: polished steel double-bit, its edges burning with the
#      level color, a soft aura round the head
#   F  Runed iron: dark forged iron, glowing runes cut into the blades and a
#      thin glowing edge
#   G  War axe: ornate steel blades with curled horns and a top spike, a
#      faceted gem in the level color set in the head, glowing
#   (H was dropped: the smoke doesn't survive at map size)
#   H  Smoldering: steel axe trailing smoke in the level color off its edges
#      (like the cast bar's smoke)
# Gray (outleveled) is the same axe with the enchantment gone dull.
# Writes /mnt/user-data/outputs/zone_axes4.png: the user's 09:00 shot with each
# look in place at actual size, and a 4x zoom.
import math, sys
import cairocffi as cairo
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

GRAY, GREEN, GOLD, RED = (150, 150, 160), (36, 168, 72), (255, 176, 0), (230, 64, 64)
GLOW = {GRAY: (150, 155, 170), GREEN: (70, 255, 120), GOLD: (255, 190, 40), RED: (255, 70, 50)}
STRENGTH = {GRAY: 0.25, GREEN: 1.0, GOLD: 1.0, RED: 1.0}

def ctx_for(N):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, N, N)
    c = cairo.Context(s); c.scale(N, N)
    c.translate(0.5, 0.5); c.scale(0.86, 0.86); c.translate(-0.5, -0.5)   # room for horns and glow
    return s, c

def arr(s):
    N = s.get_width()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(N, N, 4).astype(np.float32) / 255
    return a[..., [2, 1, 0]], a[..., 3]          # premultiplied rgb, alpha

def head_path(c, look):
    """Both blades as one path (axe head), handle along x = 0.5."""
    if look == "G":       # ornate: curled horns, notched spine
        for sd in (1, -1):
            X = lambda x: 0.5 + sd * (x - 0.5)
            c.move_to(X(0.53), 0.24)
            c.curve_to(X(0.62), 0.24, X(0.70), 0.14, X(0.78), 0.06)
            c.curve_to(X(0.84), 0.04, X(0.90), 0.08, X(0.86), 0.13)     # curl at the top horn
            c.curve_to(X(1.00), 0.28, X(1.00), 0.48, X(0.86), 0.63)
            c.curve_to(X(0.90), 0.68, X(0.84), 0.72, X(0.78), 0.70)     # curl at the bottom horn
            c.curve_to(X(0.70), 0.60, X(0.62), 0.50, X(0.53), 0.50)
            c.curve_to(X(0.58), 0.44, X(0.58), 0.30, X(0.53), 0.24)
            c.close_path()
    else:
        for sd in (1, -1):
            X = lambda x: 0.5 + sd * (x - 0.5)
            c.move_to(X(0.53), 0.25)
            c.curve_to(X(0.64), 0.25, X(0.74), 0.15, X(0.84), 0.06)     # top horn, pointed
            c.curve_to(X(1.00), 0.24, X(1.00), 0.50, X(0.84), 0.68)     # wide crescent edge
            c.curve_to(X(0.74), 0.58, X(0.64), 0.48, X(0.53), 0.48)
            c.curve_to(X(0.57), 0.42, X(0.57), 0.31, X(0.53), 0.25)
            c.close_path()

def edge_path(c, look, inset=0.0):
    for sd in (1, -1):
        X = lambda x: 0.5 + sd * (x - 0.5)
        if look == "G":
            c.move_to(X(0.86 - inset), 0.13 + inset * 0.5); c.curve_to(X(1.00 - inset), 0.28, X(1.00 - inset), 0.48, X(0.86 - inset), 0.63 - inset * 0.5)
        else:
            c.move_to(X(0.84 - inset), 0.06 + inset * 0.6); c.curve_to(X(1.00 - inset), 0.24, X(1.00 - inset), 0.50, X(0.84 - inset), 0.68 - inset * 0.6)

def blur(a, s): return cv2.GaussianBlur(a, (0, 0), s)

def draw(N, col, look):
    glow = np.array(GLOW[col], np.float32) / 255
    k = STRENGTH[col]
    rng = np.random.default_rng(7)
    layers = []      # (premultiplied rgb, alpha) bottom to top

    def over(rgb, a):
        layers.append((rgb, a))

    # ---- the head's metal ----
    s, c = ctx_for(N)
    head_path(c, look)
    if look == "F":   # dark forged iron
        g = cairo.LinearGradient(0, 0.05, 0, 0.7)
        g.add_color_stop_rgb(0, 0.36, 0.37, 0.40); g.add_color_stop_rgb(0.45, 0.20, 0.21, 0.24); g.add_color_stop_rgb(1, 0.12, 0.12, 0.14)
    else:             # polished steel: bright bands like a reflection
        g = cairo.LinearGradient(0, 0.04, 0, 0.72)
        for t, v in ((0, 0.92), (0.18, 0.62), (0.34, 0.86), (0.52, 0.42), (0.7, 0.70), (1, 0.30)):
            g.add_color_stop_rgb(t, v * 0.97, v, v * 1.03)
    c.set_source(g); c.fill_preserve()
    c.set_source_rgba(0.06, 0.05, 0.05, 1); c.set_line_width(0.022); c.stroke()
    rgb, a = arr(s)
    # brushed-metal grain: streaks along the blade
    n = rng.normal(0, 1, (N, N)).astype(np.float32)
    n = blur(n, 0.6); n = cv2.GaussianBlur(n, (0, 0), sigmaX=N * 0.03, sigmaY=0.8)
    n = n / (n.std() + 1e-6)
    rgb = rgb * (1 + 0.10 * n[..., None]) * (a[..., None] > 0)
    # a bevel just inside the edge: lighter facet
    s2, c2 = ctx_for(N); head_path(c2, look); c2.clip()
    edge_path(c2, look, 0.0); c2.set_line_width(0.11); c2.set_source_rgba(1, 1, 1, 0.35 if look != "F" else 0.12); c2.stroke()
    edge_path(c2, look, 0.06); c2.set_line_width(0.012); c2.set_source_rgba(0, 0, 0, 0.45); c2.stroke()
    b_rgb, b_a = arr(s2)
    rgb = rgb * (1 - b_a[..., None]) + b_rgb
    # the enchantment tints the metal itself, so the level reads at map size
    lum = rgb.mean(2, keepdims=True)
    t = {"E": 0.70, "F": 0.30, "G": 0.60, "H": 0.60}[look] * k
    rgb = rgb * (1 - t) + np.clip(lum ** 1.25 * glow * 1.35, 0, 1) * t
    if look == "F":
        # hammered, forged iron: soft dents of light and dark
        hm = np.random.default_rng(21).normal(0, 1, (N, N)).astype(np.float32)
        hm = blur(hm, N * 0.012); hm /= hm.std() + 1e-6
        dents = blur(np.random.default_rng(22).normal(0, 1, (N, N)).astype(np.float32), N * 0.004); dents /= dents.std() + 1e-6
        rgb = rgb * (1 + (0.10 * hm + 0.05 * dents)[..., None]) * (a[..., None] > 0)
        # a lit ridge along each blade's spine (top) and a dark one under it
        sr, cr = ctx_for(N); head_path(cr, look); cr.clip()
        for sd in (1, -1):
            X = lambda x: 0.5 + sd * (x - 0.5)
            cr.move_to(X(0.56), 0.27); cr.curve_to(X(0.66), 0.27, X(0.75), 0.17, X(0.83), 0.09)
        cr.set_line_width(0.018); cr.set_source_rgba(1, 1, 1, 0.45); cr.stroke()
        for sd in (1, -1):
            X = lambda x: 0.5 + sd * (x - 0.5)
            cr.move_to(X(0.56), 0.46); cr.curve_to(X(0.66), 0.46, X(0.75), 0.56, X(0.83), 0.65)
        cr.set_line_width(0.014); cr.set_source_rgba(0, 0, 0, 0.55); cr.stroke()
        for sd in (1, -1):              # two rivets near the socket
            X = lambda x: 0.5 + sd * (x - 0.5)
            for y in (0.30, 0.43):
                rv = cairo.RadialGradient(X(0.60) - 0.004, y - 0.004, 0.001, X(0.60), y, 0.014)
                rv.add_color_stop_rgb(0, 0.85, 0.86, 0.9); rv.add_color_stop_rgb(1, 0.15, 0.15, 0.17)
                cr.arc(X(0.60), y, 0.013, 0, 2 * math.pi); cr.set_source(rv); cr.fill()
        r_rgb, r_a = arr(sr)
        rgb = rgb * (1 - r_a[..., None]) + r_rgb
    head = (np.clip(rgb, 0, 1), a)

    # ---- the enchantment ----
    s3, c3 = ctx_for(N); edge_path(c3, look, 0.0); c3.set_line_width(0.035); c3.set_source_rgba(1, 1, 1, 1); c3.stroke()
    _, edge = arr(s3)
    aura = np.zeros((N, N), np.float32)
    if look in ("E", "F", "H"):
        aura = np.clip(blur(edge, N * 0.035) * 3.0 + blur(a, N * 0.05) * 0.9, 0, 1) * k * 0.9
    if look == "G":
        aura = np.clip(blur(a, N * 0.05) * 0.8, 0, 1) * k * 0.8
    if look == "H":   # smoke trailing off the edges, drifting up and out
        sm = np.zeros((N, N), np.float32)
        r2 = np.random.default_rng(3)
        for sd in (1, -1):
            for i in range(40):     # puffs off the edge, rising and spreading out
                t = r2.uniform(0, 1); y = 0.06 + 0.62 * t
                out = r2.uniform(0.0, 0.16)
                x = 0.5 + sd * (0.84 + 0.14 * math.sin(math.pi * t) - 0.02 + out)
                cv2.circle(sm, (int((0.5 + (x - 0.5) * 0.86) * N), int((0.5 + (y - out * 0.9 - 0.5) * 0.86) * N)),
                           int(N * (0.025 + out * 0.25)), 1.0, -1, cv2.LINE_AA)
        nz = blur(np.random.default_rng(5).random((N, N)).astype(np.float32), N * 0.012)
        sm = blur(sm, N * 0.02) * (0.4 + 1.6 * (nz - nz.min()) / np.ptp(nz))
        sm = sm / (sm.max() + 1e-6)
        aura = np.clip(aura * 0.6 + sm * 1.1 * max(k, 0.5), 0, 1)
    over(glow[None, None] * aura[..., None], aura)
    # ---- the handle: wood with grain, leather wrap, steel pommel and spike ----
    s4, c4 = ctx_for(N)
    c4.move_to(0.5, 0.0); c4.line_to(0.535, 0.13); c4.line_to(0.465, 0.13); c4.close_path()     # top spike
    sp = cairo.LinearGradient(0.465, 0, 0.535, 0); sp.add_color_stop_rgb(0, 0.85, 0.86, 0.9); sp.add_color_stop_rgb(1, 0.35, 0.36, 0.4)
    c4.set_source(sp); c4.fill_preserve(); c4.set_source_rgb(0.06, 0.05, 0.05); c4.set_line_width(0.014); c4.stroke()
    c4.rectangle(0.462, 0.12, 0.076, 0.80)
    wd = cairo.LinearGradient(0.462, 0, 0.538, 0)
    wd.add_color_stop_rgb(0, 0.26, 0.16, 0.09); wd.add_color_stop_rgb(0.35, 0.50, 0.33, 0.19); wd.add_color_stop_rgb(1, 0.18, 0.11, 0.06)
    c4.set_source(wd); c4.fill_preserve(); c4.set_source_rgb(0.06, 0.05, 0.05); c4.set_line_width(0.014); c4.stroke()
    for i, y in enumerate(np.arange(0.58, 0.86, 0.034)):          # leather wrap
        c4.move_to(0.458, y + 0.022); c4.line_to(0.542, y)
        c4.set_source_rgb(0.20, 0.12, 0.08); c4.set_line_width(0.026); c4.stroke()
        c4.move_to(0.462, y + 0.016); c4.line_to(0.538, y - 0.004)
        c4.set_source_rgb(0.42, 0.28, 0.18); c4.set_line_width(0.008); c4.stroke()
    pm = cairo.RadialGradient(0.485, 0.925, 0.005, 0.5, 0.94, 0.06)
    pm.add_color_stop_rgb(0, 0.95, 0.95, 1); pm.add_color_stop_rgb(1, 0.30, 0.31, 0.35)
    c4.arc(0.5, 0.94, 0.05, 0, 2 * math.pi); c4.set_source(pm); c4.fill_preserve()
    c4.set_source_rgb(0.06, 0.05, 0.05); c4.set_line_width(0.012); c4.stroke()
    h_rgb, h_a = arr(s4)
    # wood grain on the shaft
    gn = cv2.GaussianBlur(np.random.default_rng(11).normal(0, 1, (N, N)).astype(np.float32), (0, 0), sigmaX=0.7, sigmaY=N * 0.05)
    h_rgb = h_rgb * (1 + 0.12 * (gn / (gn.std() + 1e-6))[..., None])
    over(np.clip(h_rgb, 0, 1), h_a)
    over(*head)
    # ---- on top of the head ----
    s5, c5 = ctx_for(N)
    # socket: a steel band where the head grips the shaft
    c5.rectangle(0.44, 0.22, 0.12, 0.30)
    so = cairo.LinearGradient(0.44, 0, 0.56, 0)
    so.add_color_stop_rgb(0, 0.30, 0.31, 0.35); so.add_color_stop_rgb(0.4, 0.80, 0.81, 0.86); so.add_color_stop_rgb(1, 0.22, 0.22, 0.26)
    c5.set_source(so); c5.fill_preserve(); c5.set_source_rgb(0.06, 0.05, 0.05); c5.set_line_width(0.014); c5.stroke()
    for y in (0.26, 0.48):
        c5.arc(0.5, y, 0.012, 0, 2 * math.pi); c5.set_source_rgb(0.1, 0.1, 0.12); c5.fill()
    o_rgb, o_a = arr(s5)
    over(np.clip(o_rgb, 0, 1), o_a)
    if look == "F":   # glowing runes on each blade
        s6, c6 = ctx_for(N)
        for sd in (1, -1):
            X = lambda x: 0.5 + sd * (x - 0.5)
            cx, cy = X(0.73), 0.37
            c6.move_to(cx, cy - 0.12); c6.line_to(cx, cy + 0.12)
            c6.move_to(cx, cy - 0.06); c6.line_to(cx + sd * 0.06, cy - 0.11)
            c6.move_to(cx, cy + 0.02); c6.line_to(cx - sd * 0.06, cy - 0.04)
            c6.move_to(cx, cy + 0.06); c6.line_to(cx + sd * 0.06, cy + 0.11)
        c6.set_line_cap(cairo.LINE_CAP_ROUND); c6.set_line_width(0.034); c6.set_source_rgba(1, 1, 1, 1); c6.stroke()
        _, ra = arr(s6)
        cut = np.clip(cv2.dilate(ra, np.ones((3, 3), np.float32)) * 0.85, 0, 1)
        over(np.zeros((N, N, 3), np.float32), cut)                       # the cut, dark
        rg = np.clip(blur(ra, N * 0.016) * 1.8, 0, 1) * k
        over(glow[None, None] * rg[..., None], rg)
        core = ra * (0.35 + 0.65 * k)
        over(np.clip(glow * 0.75 + 0.3, 0, 1)[None, None] * core[..., None], core)
        thin = cv2.erode(ra, np.ones((3, 3), np.float32)) * k
        over(np.clip(glow * 0.25 + 0.8, 0, 1)[None, None] * thin[..., None], thin * 0.9)   # white-hot middle
    if look == "G":   # faceted gem in the head
        s7, c7 = ctx_for(N)
        pts = [(0.5, 0.25), (0.565, 0.31), (0.565, 0.43), (0.5, 0.49), (0.435, 0.43), (0.435, 0.31)]
        c7.move_to(*pts[0])
        for p in pts[1:]: c7.line_to(*p)
        c7.close_path(); c7.set_source_rgb(0.06, 0.05, 0.05); c7.set_line_width(0.03); c7.stroke_preserve()
        c7.set_source_rgb(*(glow * 0.55)); c7.fill()
        c7.move_to(0.5, 0.27); c7.line_to(0.55, 0.32); c7.line_to(0.5, 0.37); c7.line_to(0.45, 0.32); c7.close_path()
        c7.set_source_rgb(*np.clip(glow * 0.6 + 0.4, 0, 1)); c7.fill()
        g_rgb, g_a = arr(s7)
        gl = np.clip(blur(g_a, N * 0.04) * 1.5, 0, 1) * k
        over(glow[None, None] * gl[..., None], gl)
        over(np.clip(g_rgb, 0, 1), g_a)
    if look in ("E", "H"):   # the burning edge itself, on top
        core = np.clip(blur(edge, N * 0.006) * 1.2, 0, 1) * (0.25 + 0.75 * k)
        hot = np.clip(glow * 0.45 + 0.6, 0, 1)
        over(hot[None, None] * core[..., None], core)
    if look == "F":
        core = np.clip(blur(edge, N * 0.004), 0, 1) * 0.8 * k
        over(glow[None, None] * core[..., None], core)
    # composite (premultiplied over)
    out_rgb = np.zeros((N, N, 3), np.float32); out_a = np.zeros((N, N), np.float32)
    for rgb, a in layers:
        out_rgb = rgb + out_rgb * (1 - a[..., None]); out_a = a + out_a * (1 - a)
    rgb = np.where(out_a[..., None] > 1e-4, out_rgb / np.maximum(out_a[..., None], 1e-4), 0)
    img = np.concatenate([np.clip(rgb, 0, 1), out_a[..., None]], 2)
    return Image.fromarray((img * 255 + 0.5).astype(np.uint8), 'RGBA')

def shrink(im, px, amount=0.6):
    a = np.array(im).astype(np.float32) / 255
    pm = np.concatenate([a[..., :3] * a[..., 3:], a[..., 3:]], 2)        # premultiplied, so edges don't go dark
    sm = cv2.resize(pm, (px, px), interpolation=cv2.INTER_AREA)
    bl = cv2.GaussianBlur(sm, (0, 0), 0.8)
    sm = np.clip(sm + amount * (sm - bl), 0, 1)                         # unsharp: crisp at small size
    al = sm[..., 3:]
    rgb = np.where(al > 1e-4, sm[..., :3] / np.maximum(al, 1e-4), 0)
    return Image.fromarray((np.clip(np.concatenate([rgb, al], 2), 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA')

def icon(col, look, px, N=768):
    return shrink(draw(N, col, look), px)

if __name__ == "__main__":
    shot = Image.open(sys.argv[1]).convert('RGBA')
    s = shot.size[0] / 2419
    axes = [((511, 498), GRAY), ((531, 541), RED), ((612, 544), RED), ((604, 397), RED), ((681, 487), RED),
            ((793, 630), RED), ((560, 693), GRAY), ((413, 767), GRAY), ((725, 838), GRAY), ((377, 911), GREEN)]
    px = round(20 * 1.55 * 1.15)      # a touch bigger than today's 20 units (23)
    crop = (int(380 * s), int(360 * s), int(860 * s), int(860 * s))
    base = shot.crop(crop)
    a0 = np.array(shot.convert('RGB')); mask = np.zeros(a0.shape[:2], np.uint8)
    for (x, y), _ in axes:
        x, y = int(x * s), int(y * s); mask[y - 17:y + 18, x - 15:x + 16] = 255
    clean = Image.fromarray(cv2.inpaint(a0, mask, 7, cv2.INPAINT_TELEA)).convert('RGBA')
    looks = ["E", "F", "G"]
    names = {"E": "E  Enchanted edge", "F": "F  Runed iron", "G": "G  War axe + gem", "H": "H  Smoldering"}
    panels = []
    for lk in looks:
        p = clean.copy()
        for (x, y), col in axes:
            ic = icon(col, lk, px)
            p.alpha_composite(ic, (int(x * s - px / 2), int(y * s - px / 2)))
        panels.append(p.crop(crop))
    ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
    fs = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
    bw, bh = base.size
    zoom = 170
    W = Image.new('RGB', (bw * 4 + 50, 60 + bh + 40 + 3 * (zoom + 14) + 20), (16, 20, 32))
    d = ImageDraw.Draw(W)
    for i, (im, lab) in enumerate([(base, "Now")] + [(panels[k], names[l]) for k, l in enumerate(looks)]):
        x = 10 + i * (bw + 12)
        W.paste(im.convert('RGB'), (x, 50)); d.text((x, 12), lab, fill=(255, 176, 0), font=ft)
    y0 = 50 + bh + 36
    d.text((10, y0 - 4), "Zoom (4x): gray / green / gold / red", fill=(200, 205, 215), font=fs)
    for r, lk in enumerate(looks):
        yy = y0 + 30 + r * (zoom + 14)
        d.text((10, yy + zoom // 2 - 12), names[lk], fill=(255, 176, 0), font=fs)
        for j, col in enumerate((GRAY, GREEN, GOLD, RED)):
            bg = Image.new('RGBA', (zoom, zoom), (150, 120, 40, 255))
            bg.alpha_composite(draw(384, col, lk).resize((zoom, zoom), Image.LANCZOS))
            W.paste(bg.convert('RGB'), (300 + j * (zoom + 14), yy))
    W.save('/mnt/user-data/outputs/zone_axes4.png'); print(W.size)
