# Where you come into a zone on your route (user, Dec 24 07:40: "entry/exit
# didn't show up in the swamp of sorrows. do we not have the data?"). On his
# Swamp map (07:39 clip): entry 5.84, 60.78 from Deadwind Pass, to 88.8, 73.2.
# python3 route_entry_marks.py <map.png, the clip cropped at 10,235> <out.png>
import sys, cv2, numpy as np, cairocffi as cairo
M = cv2.imread(sys.argv[1]); H, W = M.shape[:2]; SS = 4
def at(x, y): return 20 - 10 + x * 9.45, 243 - 235 + y * 6.3
E, T = at(5.84, 60.78), at(88.8, 73.2); BLUE, NAVY = (.30, .65, 1), (.05, .09, .17)
def layer(draw):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W * SS, H * SS); c = cairo.Context(s); c.scale(SS, SS); draw(c)
    a = cv2.resize(np.frombuffer(s.get_data(), np.uint8).reshape(H * SS, W * SS, 4), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
    return np.clip(M * (1 - a[..., 3:] / 255) + a[..., :3], 0, 255).astype(np.uint8)
def chevrons(c, x, y, ang, k=1.0):                          # the suite's flat double chevron, pointing the way you go
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(k, k); c.set_line_join(cairo.LINE_JOIN_MITER)
    for w, col in ((7.5, NAVY), (3.6, BLUE)):
        c.set_source_rgb(*col); c.set_line_width(w)
        for dx in (-4.5, 3.5): c.move_to(dx - 3.2, -7.5); c.line_to(dx + 3.2, 0); c.line_to(dx - 3.2, 7.5); c.stroke()
    c.restore()
ANG = np.arctan2(T[1] - E[1], T[0] - E[0])
def a(c): chevrons(c, *E, ANG)
def b(c):
    d = np.hypot(T[0] - E[0], T[1] - E[1]); n = int(d / 13)
    for i in range(2, n - 1):
        k = i / n; c.arc(E[0] + (T[0] - E[0]) * k, E[1] + (T[1] - E[1]) * k, 2.6, 0, 7); c.set_source_rgba(*NAVY, .85); c.fill_preserve(); c.new_path()
        c.arc(E[0] + (T[0] - E[0]) * k, E[1] + (T[1] - E[1]) * k, 1.7, 0, 7); c.set_source_rgb(*BLUE); c.fill()
    chevrons(c, *E, ANG)
def g(c):                                                   # a little gateway
    x, y = E
    for r, col in ((11.5, BLUE), (9.6, NAVY)): c.arc(x, y, r, 0, 7); c.set_source_rgb(*col); c.fill()
    c.set_source_rgb(*BLUE); c.set_line_width(2.4); c.move_to(x - 4, y + 5.5); c.line_to(x - 4, y - 1); c.arc(x, y - 1, 4, np.pi, 0); c.line_to(x + 4, y + 5.5); c.stroke()
rows = [("Today", M), ("A  Chevrons where you come in", layer(a)), ("B  Chevrons and a dotted line", layer(b)), ("C  A gateway", layer(g))]
cw, zh = 960, 0; S = np.full((2 * (H + 60) + 20, 2 * W + 60, 3), (24, 20, 16), np.uint8)
for i, (t, im) in enumerate(rows):
    x, y = 20 + (i % 2) * (W + 20), 20 + (i // 2) * (H + 60); cv2.putText(S, t, (x, y + 28), cv2.FONT_HERSHEY_SIMPLEX, .95, (240, 240, 240), 2, cv2.LINE_AA)
    im = im.copy(); ex, ey = int(E[0]), int(E[1]); z = im[ey - 30:ey + 30, max(0, ex - 45):max(0, ex - 45) + 90]; z = cv2.resize(z, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
    im[70:70 + z.shape[0], 330:330 + z.shape[1]] = z; cv2.rectangle(im, (329, 69), (330 + z.shape[1], 70 + z.shape[0]), (255, 166, 77), 2); cv2.putText(im, "3x", (340, 95), cv2.FONT_HERSHEY_SIMPLEX, .6, (20, 20, 20), 2, cv2.LINE_AA)
    S[y + 40:y + 40 + H, x:x + W] = im
cv2.imwrite(sys.argv[2], S)
