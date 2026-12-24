# The gateway, "a bit more gatey" (user, Dec 24 07:42), after C of
# route_entry_marks.py. Three gates, about 28 px in game, no round frame (every
# other icon on the map is round). python3 route_gates.py <map.png> <out.png>
import sys, math, cv2, numpy as np, cairocffi as cairo
M = cv2.imread(sys.argv[1]); H, W = M.shape[:2]
def at(x, y): return 10 + x * 9.45, 8 + y * 6.3
E = at(5.84, 60.78); INK = (.035, .05, .09); N = 512
rng = np.random.default_rng(5)
def lin(x0, y0, x1, y1, *st):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, c in st: g.add_color_stop_rgba(o, *(c + (1,) if len(c) == 3 else c))
    return g
S1, S2, S3 = (.80, .86, .95), (.50, .58, .72), (.24, .30, .42)      # lit, mid, shaded blue-gray stone
def glow(c, x, y0, y1, w):                                    # light from the other side
    c.set_source(lin(0, y0, 0, y1, (0, (.10, .22, .48)), (.55, (.30, .65, 1)), (1, (.80, .94, 1)))); c.paint()
def arch(c, x, w, top, base): c.move_to(x - w, base); c.line_to(x - w, top + w); c.arc(x, top + w, w, math.pi, 0); c.line_to(x + w, base); c.close_path()
def outline(c, f, w=2.2):
    f(); c.set_source_rgb(*INK); c.set_line_width(w); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
def merlons(c, x0, x1, y, n, h):
    s = (x1 - x0) / (2 * n - 1); c.move_to(x0, y + h)
    for i in range(n): a = x0 + 2 * i * s; c.line_to(a, y); c.line_to(a + s, y); c.line_to(a + s, y + h); c.line_to(min(x1, a + 2 * s), y + h)
def portcullis(c, x, w, top, y):
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    for col, lw in ((INK, 2.0), ((.62, .70, .82), .95)):
        c.set_source_rgb(*col); c.set_line_width(lw)
        for k in range(-2, 3): c.move_to(x + k * w / 2.6, top); c.line_to(x + k * w / 2.6, y)
        for yy in (y - 2.4, y - 6.2): c.move_to(x - w, yy); c.line_to(x + w, yy)
        c.stroke()
    for k in range(-2, 3): c.move_to(x + k * w / 2.6 - 1, y); c.line_to(x + k * w / 2.6 + 1, y); c.line_to(x + k * w / 2.6, y + 1.9); c.close_path()
    c.set_source_rgb(.62, .70, .82); c.fill()
def g1(c):                                                    # a stone arch, its portcullis half up
    c.save(); arch(c, 16, 7, 9, 29); c.clip(); glow(c, 16, 7, 29, 7); portcullis(c, 16, 7, 6, 17.5); c.restore()
    def ring(): arch(c, 16, 12.4, 3.4, 29.5); arch(c, 16, 7, 9, 29.5)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); ring(); c.set_source(lin(4, 3, 29, 28, (0, S1), (.5, S2), (1, S3))); c.fill(); outline(c, ring, 1.7)
    c.set_line_width(.8); c.set_source_rgba(*INK, .75)
    for a in np.linspace(math.pi, 2 * math.pi, 8)[1:-1]: c.move_to(16 + 7 * math.cos(a), 16 + 7 * math.sin(a)); c.line_to(16 + 12.4 * math.cos(a), 15.8 + 12.4 * math.sin(a))
    for y in (17, 21.2, 25.4):
        for s in (-1, 1): c.move_to(16 + s * 7, y); c.line_to(16 + s * 12.4, y)
    c.stroke(); c.move_to(13.6, 2.2); c.line_to(18.4, 2.2); c.line_to(17.5, 9.6); c.line_to(14.5, 9.6); c.close_path(); c.set_source(lin(0, 2, 0, 10, (0, (1, 1, 1)), (1, S2))); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(1.2); c.stroke()
def g2(c):                                                    # a gatehouse: two towers, open doors
    def mid(): merlons(c, 9, 23, 7.5, 4, 2.6); c.line_to(23, 29); c.line_to(9, 29); c.close_path()
    mid(); c.set_source(lin(0, 7, 0, 29, (0, S2), (1, S3))); c.fill(); outline(c, mid, 1.6)
    c.save(); arch(c, 16, 5.2, 13, 29); c.clip(); glow(c, 16, 12, 29, 5)
    for s in (-1, 1):                                         # the door leaves, swung in
        c.move_to(16 + s * 5.2, 13); c.line_to(16 + s * 2.7, 15.6); c.line_to(16 + s * 2.7, 27.6); c.line_to(16 + s * 5.2, 30); c.close_path(); c.set_source_rgb(.33, .20, .11); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(.8); c.stroke()
    c.restore(); outline(c, lambda: arch(c, 16, 5.2, 13, 29), 1.5)
    for x0 in (2.2, 21.6):
        def tw(): merlons(c, x0 - .4, x0 + 8.6, 2.2, 3, 2.8); c.line_to(x0 + 8.6, 7.4); c.line_to(x0 + 7.8, 8.4); c.line_to(x0 + 7.8, 29.6); c.line_to(x0 + .4, 29.6); c.line_to(x0 + .4, 8.4); c.line_to(x0 - .4, 7.4); c.close_path()
        tw(); c.set_source(lin(x0, 0, x0 + 8, 0, (0, S1), (.45, S2), (1, S3))); c.fill(); outline(c, tw, 1.6)
        c.rectangle(x0 + 3.3, 12, 1.7, 5); c.set_source_rgb(.30, .65, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(.9); c.stroke()
def g3(c):                                                    # iron gates between pillars, standing open
    c.save(); c.rectangle(7, 9, 18, 20.4); c.clip(); g = cairo.RadialGradient(16, 25, 1, 16, 22, 15)
    for o, col in ((0, (.85, .96, 1, 1)), (.45, (.30, .65, 1, .95)), (1, (.08, .18, .42, .75))): g.add_color_stop_rgba(o, *col)
    c.set_source(g); c.paint(); c.restore()
    for s in (-1, 1):
        for col, lw in ((INK, 2.1), ((.70, .78, .90), 1.05)):
            c.set_source_rgb(*col); c.set_line_width(lw)
            for k in range(4): x = 16 + s * (8.6 - k * 1.95); c.move_to(x, 28.6 - k * .7); c.line_to(x, 9.2 + k * 1.5)
            c.move_to(16 + s * 9, 13); c.line_to(16 + s * 2.6, 16.6); c.move_to(16 + s * 9, 26); c.line_to(16 + s * 2.6, 24.4); c.stroke()
        x0 = 16 + s * 11.6
        def pil(): c.rectangle(x0 - 2.9, 9, 5.8, 20.6)
        pil(); c.set_source(lin(x0 - 3, 0, x0 + 3, 0, (0, S1), (.5, S2), (1, S3))); c.fill(); outline(c, pil, 1.5)
        def cap(): c.rectangle(x0 - 3.9, 6.8, 7.8, 2.8)
        cap(); c.set_source_rgb(*S1); c.fill(); outline(c, cap, 1.4)
        c.arc(x0, 4.3, 2.4, 0, 7); c.set_source_rgb(.45, .75, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(1.3); c.stroke()
def art(f):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, N, N); c = cairo.Context(s); c.scale(N / 32, N / 32); f(c); a = np.frombuffer(s.get_data(), np.uint8).reshape(N, N, 4).astype(np.float32).copy()
    sh = cv2.GaussianBlur(cv2.dilate(a[..., 3], np.ones((9, 9))), (0, 0), 13) * .75; al = a[..., 3:] / 255        # a soft dark edge lifts it off the map
    return np.dstack([a[..., :3], np.maximum(a[..., 3], sh * (1 - al[..., 0]) + a[..., 3])])
def paste(im, a, cx, cy, n):
    k = cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA); x, y = int(round(cx - n / 2)), int(round(cy - n / 2)); r = im[y:y + n, x:x + n].astype(np.float32)
    im[y:y + n, x:x + n] = np.clip(r * (1 - k[..., 3:] / 255) + k[..., :3], 0, 255)
rows = [("C1  Stone arch, portcullis up", g1), ("C2  Gatehouse with towers", g2), ("C3  Open iron gates", g3)]
CW = 620; S = np.full((610, 3 * CW + 80, 3), (24, 20, 16), np.uint8)
for i, (t, f) in enumerate(rows):
    x = 20 + i * (CW + 20); a = art(f); cv2.putText(S, t, (x, 44), cv2.FONT_HERSHEY_SIMPLEX, .95, (240, 240, 240), 2, cv2.LINE_AA)
    im = M.copy(); paste(im, a, *E, 30); im = im[250:560, 0:CW]; z = cv2.resize(M[380:470, 200:290], (270, 270), interpolation=cv2.INTER_CUBIC); paste(z, a, 135, 135, 210)
    S[62:62 + 310, x:x + CW] = im; S[62 + 20:62 + 290, x + CW - 290:x + CW - 20] = z; cv2.rectangle(S, (x + CW - 291, 81), (x + CW - 20, 352), (255, 166, 77), 2)
    v = cv2.resize(im[125:205, 25:135], None, fx=4.6, fy=2.25 * 2.044, interpolation=cv2.INTER_CUBIC)[:, :]; v = cv2.resize(im[140:182, 20:130], (CW, 210), interpolation=cv2.INTER_CUBIC) if False else None
    cv2.putText(S, "Left: actual size on your map. Box: close up.", (x, 400), cv2.FONT_HERSHEY_SIMPLEX, .55, (180, 180, 180), 1, cv2.LINE_AA)
    w = M.copy(); q = [(75, "In"), (300, "Out")]
    strip = cv2.resize(M[400:460, 40:350], (CW, 120), interpolation=cv2.INTER_CUBIC)
    for sx, sz in ((110, 60), (310, 45), (480, 30)): paste(strip, a, sx, 60, sz)
    S[430:550, x:x + CW] = strip; cv2.putText(S, "Twice, 1.5x, and actual size", (x, 580), cv2.FONT_HERSHEY_SIMPLEX, .55, (180, 180, 180), 1, cv2.LINE_AA)
cv2.imwrite(sys.argv[2], S)
