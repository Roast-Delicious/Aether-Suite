# Elite and rare marks as a skull and crossbones on top of the circle, in
# place of the gold leaves (user Dec 23 08:47). Original art, drawn here.
#   python3 mock/skull_marks.py <frame without a cast.png> <out_looks.png> <out_ranks.png>
import sys, os, math
import numpy as np, cv2
try: import cairo
except ImportError: import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); FB = os.path.join(H, '..', 'AetherHub', 'Media', 'Fonts', 'FiraSans-Bold.ttf')
GOLD = (1, .69, 0); INK = (.035, .04, .07)
PAL = {   # light, mid, dark, socket glow
    'bone': ((.99, .96, .86), (.86, .79, .64), (.50, .41, .30), None),
    'gold': ((1, .86, .45), (1, .69, 0), (.55, .32, .02), None),
    'silver': ((.97, .98, 1), (.72, .76, .84), (.33, .37, .47), (.35, .70, 1)),
    'boss': ((.99, .95, .86), (.84, .76, .62), (.42, .30, .24), (1, .16, .10)),
}
N = 512                      # the art's box; the skull stands about its middle
def grad(c, p, x=-55, y=-75, r=235):
    g = cairo.RadialGradient(x, y, 8, x, y, r); g.add_color_stop_rgb(0, *p[0]); g.add_color_stop_rgb(.45, *p[1]); g.add_color_stop_rgb(1, *p[2]); c.set_source(g)
def ink(c, w=15): c.set_source_rgb(*INK); c.set_line_width(w); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
def bone(c, p, ang, L=212, w=25, k=33):
    c.save(); c.rotate(ang)
    def path():
        c.new_path(); c.rectangle(-L, -w, 2 * L, 2 * w)
        for sx in (-1, 1):
            for sy in (-1, 1): c.new_sub_path(); c.arc(sx * (L + 4), sy * k * .82, k, 0, 7)
    path(); ink(c, 32)
    g = cairo.LinearGradient(0, -60, 0, 60); g.add_color_stop_rgb(.15, *p[0]); g.add_color_stop_rgb(.5, *p[1]); g.add_color_stop_rgb(.95, *p[2]); path(); c.set_source(g); c.fill()
    c.restore()
def cranium(c):
    c.new_path(); c.move_to(0, -128)
    c.curve_to(78, -128, 122, -78, 120, -8); c.curve_to(119, 26, 108, 38, 104, 58); c.curve_to(100, 80, 76, 84, 64, 88)
    c.line_to(60, 128); c.curve_to(40, 142, -40, 142, -60, 128); c.line_to(-64, 88)
    c.curve_to(-76, 84, -100, 80, -104, 58); c.curve_to(-108, 38, -119, 26, -120, -8); c.curve_to(-122, -78, -78, -128, 0, -128); c.close_path()
def skull(c, p, angry=True):
    cranium(c); ink(c, 32); cranium(c); grad(c, p); c.fill()
    c.save(); cranium(c); c.clip()                                      # cheek and temple shade, a bright crown
    for sx in (-1, 1):
        g = cairo.RadialGradient(sx * 128, 40, 5, sx * 128, 40, 74); g.add_color_stop_rgba(0, *p[2], .85); g.add_color_stop_rgba(1, *p[2], 0); c.set_source(g); c.paint()
    g = cairo.RadialGradient(-42, -84, 2, -42, -84, 60); g.add_color_stop_rgba(0, 1, 1, 1, .75); g.add_color_stop_rgba(1, 1, 1, 1, 0); c.set_source(g); c.paint(); c.restore()
    for sx in (-1, 1):                                                  # sockets: slanted, so it reads as a warning
        c.save(); c.scale(sx, 1); c.new_path(); c.move_to(14, 14)
        if angry: c.curve_to(30, -14, 66, -36, 88, -34); c.curve_to(104, -8, 96, 40, 60, 46); c.curve_to(34, 48, 16, 40, 14, 14)
        else: c.arc(54, 6, 36, 0, 7)
        c.close_path(); c.set_source_rgb(*INK); c.fill()
        if p[3]:
            g = cairo.RadialGradient(56, 10, 2, 56, 10, 34); g.add_color_stop_rgba(0, 1, 1, 1, 1); g.add_color_stop_rgba(.25, *p[3], 1); g.add_color_stop_rgba(1, *p[3], 0); c.set_source(g); c.arc(56, 10, 34, 0, 7); c.fill()
        c.restore()
    c.new_path(); c.move_to(0, 40); c.line_to(20, 72); c.curve_to(10, 80, 4, 74, 0, 70); c.curve_to(-4, 74, -10, 80, -20, 72); c.close_path(); c.set_source_rgb(*INK); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for x in (-36, -12, 12, 36): c.move_to(x, 100); c.line_to(x, 128); c.stroke()
    c.move_to(-54, 98); c.curve_to(-20, 106, 20, 106, 54, 98); c.set_line_width(7); c.stroke()
def crown(c):
    c.new_path(); pts = [(-92, -96), (-112, -186), (-58, -146), (0, -214), (58, -146), (112, -186), (92, -96)]
    c.move_to(*pts[0]); [c.line_to(*q) for q in pts[1:]]; c.curve_to(50, -124, -50, -124, -92, -96); c.close_path(); path = c.copy_path(); ink(c, 32); c.append_path(path); grad(c, PAL['gold'], -40, -190, 190); c.fill()
    for x, y, r in ((0, -150, 15), (-62, -128, 9), (62, -128, 9)):
        c.arc(x, y, r + 5, 0, 7); c.set_source_rgb(*INK); c.fill(); c.arc(x, y, r, 0, 7); c.set_source_rgb(.18, .45, .95); c.fill()
def medal(c, rim=GOLD):
    def hexa(r): c.new_path(); [c.line_to(r * math.sin(i * math.pi / 3), -r * math.cos(i * math.pi / 3)) for i in range(6)]; c.close_path()
    hexa(206); ink(c, 30); hexa(200); c.set_source_rgb(.30, .33, .42); c.fill(); hexa(184); c.set_source_rgb(*rim); c.fill()
    hexa(168); g = cairo.LinearGradient(0, -170, 0, 170); g.add_color_stop_rgb(0, .12, .22, .42); g.add_color_stop_rgb(1, .04, .07, .15); c.set_source(g); c.fill()
def art(look, rank='elite'):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, N, N); c = cairo.Context(s); c.translate(N / 2, N / 2 + 20)
    p = PAL[look]
    return s, c, p
def done(s): a = np.ndarray((N, N, 4), np.uint8, bytes(s.get_data())).copy(); al = a[..., 3:].astype(np.float32) / 255; rgb = np.where(al > 0, a[..., :3] / np.maximum(al, 1e-6), 0); return Image.fromarray(np.dstack([np.clip(rgb[..., ::-1], 0, 255).astype(np.uint8), a[..., 3]]))
def cross(look, bones=None, top=False, ang=.62, scale=1.0):
    s, c, p = art(look); c.scale(scale, scale); q = PAL[bones or look]
    c.save(); c.translate(0, 44); bone(c, q, ang); bone(c, q, -ang); c.restore(); skull(c, p)
    if top: crown(c)
    return done(s)
def medallion(look, rim=GOLD, top=False):
    s, c, p = art(look); c.translate(0, -20); medal(c, rim); c.scale(.60, .60); c.translate(0, -14)
    c.save(); c.translate(0, 44); bone(c, p, .62, 196); bone(c, p, -.62, 196); c.restore(); skull(c, p)
    if top: crown(c)
    return done(s)
def pirate(look):                 # bones low, like a collar on the ring
    s, c, p = art(look); c.save(); c.translate(0, 118); bone(c, p, .30, 188, 21, 28); bone(c, p, -.30, 188, 21, 28); c.restore(); skull(c, p); return done(s)

# ---- the user's frame, leaves off, the threat gem moved round to about two o'clock
Z = 6
F = cv2.imread(sys.argv[1]); X0, Y0, X1, Y1 = 1180, 1000, 1530, 1150; A = F[Y0:Y1, X0:X1].copy()
CX, CY = 1461.4 - X0, 1082.5 - Y0; R = 49.0        # the ring: center and outer edge, in screen px
hsv = cv2.cvtColor(A, cv2.COLOR_BGR2HSV); yy, xx = np.mgrid[0:A.shape[0], 0:A.shape[1]]; rr = np.hypot(xx - CX, yy - CY)
leaf = ((rr > R - 3) & (rr < R + 26) & (yy < CY - 14) & (hsv[..., 0] > 14) & (hsv[..., 0] < 32) & (hsv[..., 1] > 120) & (hsv[..., 2] > 95)).astype(np.uint8) * 255
gem = np.zeros(A.shape[:2], np.uint8); GX, GY = 1484.6 - X0, 1040.6 - Y0
cv2.fillPoly(gem, [np.array([[round(GX + 14.5 * math.sin(i * math.pi / 3)), round(GY - 14.5 * math.cos(i * math.pi / 3))] for i in range(6)])], 255)
leaf[(gem == 0) & (xx > CX - 70) & (cv2.dilate(leaf, np.ones((5, 5), np.uint8)) > 0) & (rr > R - 1)] = 255
gemcut = A.copy(); base = A.copy(); mir = cv2.remap(A, (2 * CX - xx).astype(np.float32), yy.astype(np.float32), cv2.INTER_LINEAR)
g2 = cv2.dilate(gem, np.ones((3, 3), np.uint8)) > 0; ringpart = g2 & (rr < R + 1); base[ringpart] = mir[ringpart]; hole = leaf.copy(); hole[g2 & ~ringpart] = 255; hole[ringpart] = 0
base = cv2.inpaint(base, hole, 4, cv2.INPAINT_TELEA)
def up(a, i=cv2.INTER_CUBIC): return cv2.resize(a, None, fx=Z, fy=Z, interpolation=i)
def rgb(a): return Image.fromarray(a[..., ::-1]).convert('RGBA')
B = rgb(up(base)); G = rgb(up(gemcut)); G.putalpha(Image.fromarray(cv2.GaussianBlur(up(gem, cv2.INTER_LINEAR), (0, 0), 2)))
def place(im, size, lift, deg=52):
    o = B.copy(); a = math.radians(deg); d = (R - 2) * Z; dx, dy = CX * Z + d * math.sin(a) - GX * Z, CY * Z - d * math.cos(a) - GY * Z
    t = Image.new('RGBA', o.size); t.paste(G, (round(dx), round(dy))); o.alpha_composite(t)
    if im is not None:
        n = round(size * Z); k = im.resize((n, n), Image.LANCZOS); o.alpha_composite(k, (round(CX * Z - n / 2), max(0, round((CY - R - lift) * Z - n / 2))))
    return o.convert('RGB')
def sheet(cells, out, cols=2):
    f, f2 = ImageFont.truetype(FB, 40), ImageFont.truetype(FB, 25); cx0 = round((CX - 128) * Z); crop = (cx0, 0, A.shape[1] * Z, A.shape[0] * Z); w, h = crop[2] - crop[0], crop[3] - crop[1]; s = .62; W, Hh = round(w * s), round(h * s); P = 22; T = 92
    rows = (len(cells) + cols - 1) // cols; I = Image.new('RGB', (cols * (W + P) + P, rows * (Hh + T + P) + P), (11, 14, 22)); d = ImageDraw.Draw(I)
    for i, (t, sub, im) in enumerate(cells):
        x, y = P + i % cols * (W + P), P + i // cols * (Hh + T + P); d.text((x, y), t, font=f, fill=(255, 176, 0)); d.text((x, y + 50), sub, font=f2, fill=(205, 212, 226))
        I.paste(im.crop(crop).resize((W, Hh), Image.LANCZOS), (x, y + T)); small = im.resize((round(A.shape[1] * 1.111), round(A.shape[0] * 1.111)), Image.LANCZOS)
        c = small.crop((round((CX - 62) * 1.111), 0, small.width, small.height)); I.paste(c, (x + 8, y + T + Hh - c.height - 8)); d.rectangle((x + 7, y + T + Hh - c.height - 9, x + 8 + c.width, y + T + Hh - 8), outline=(90, 100, 125))
    I.save(out); print(out, I.size)
def render(name, jaw, mat, bmat, eyes, horns, sigil=0, N=768):      # mock/skull3d.c, the sculpted ones
    import subprocess, tempfile
    d = os.path.join(tempfile.gettempdir(), 'skull3d'); os.makedirs(d, exist_ok=True); exe = os.path.join(d, 's'); raw = os.path.join(d, name + '.raw')
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(os.path.join(H, 'skull3d.c')): subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', os.path.join(H, 'skull3d.c'), '-o', exe, '-lm'])
    subprocess.check_call([exe, raw] + [str(v) for v in (N, jaw, mat, bmat, eyes, horns, 1, sigil)])
    a = np.fromfile(raw, np.uint8).reshape(N, N, 4); al = a[..., 3].astype(np.float32); sh = cv2.GaussianBlur(cv2.dilate(al, np.ones((9, 9), np.uint8)), (0, 0), 11) * .92      # a soft dark edge lifts it off the ring
    k = al[..., None] / 255; o = np.dstack([a[..., :3] * k, np.maximum(al, sh)]); o[..., :3] = np.where(o[..., 3:] > 0, o[..., :3] / np.maximum(o[..., 3:] / 255, 1e-3), 0)
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))
if __name__ == '__main__' and len(sys.argv) > 4 and sys.argv[4] == 'blood':      # M picked (09:34): fresher blood, so it reads at game size
    m1, m2, m3 = [render(*q) for q in (('m1', .5, 2, 2, 2, 0, 3), ('m2', .5, 2, 2, 2, 0, 4), ('m3', .5, 2, 3, 2, 0, 4))]
    sheet([('M  as you saw it', 'rare', place(m1, 64, 2)), ('M2  Fresh blood', 'rare: brighter, thicker, longer drips', place(m2, 64, 2)), ('M2  Rare elite', 'gold bones', place(m3, 64, 2)), ('M2  20% bigger', 'rare', place(m2, 77, 5))], sys.argv[2], 2)
    f = ImageFont.truetype(FB, 34); o = Image.new('RGBA', (1800, 660), (24, 24, 26, 255)); d = ImageDraw.Draw(o)
    for i, (k, t) in enumerate(((m1, 'M  as you saw it'), (m2, 'M2  Fresh blood'), (m3, 'M2  Rare elite'))): o.alpha_composite(k.resize((640, 640), Image.LANCZOS), (i * 600 - 20, 10)); d.text((i * 600 + 24, 20), t, font=f, fill=(255, 176, 0))
    o.convert('RGB').save(sys.argv[3])
elif __name__ == '__main__' and len(sys.argv) > 4 and sys.argv[4] == 'star':       # a red, upside-down pentagram on the rares (09:30)
    r1, r2, r3, e1 = [render(*q) for q in (('r1', .5, 2, 2, 2, 0, 1), ('r2', .5, 2, 2, 2, 0, 2), ('r3', .5, 2, 2, 2, 0, 3), ('e1', .5, 2, 3, 2, 0, 1))]
    sheet([('K  Burning', 'rare: glowing star', place(r1, 64, 2)), ('L  In a circle', 'rare: glowing star and ring', place(r2, 64, 2)), ('M  Blood', 'rare: painted, dripping', place(r3, 64, 2)), ('Rare elite', 'K with gold bones', place(e1, 64, 2))], sys.argv[2], 2)
    f = ImageFont.truetype(FB, 34); o = Image.new('RGBA', (1800, 660), (24, 24, 26, 255)); d = ImageDraw.Draw(o)
    for i, (k, t) in enumerate(((r1, 'K  Burning'), (r2, 'L  In a circle'), (r3, 'M  Blood'))): o.alpha_composite(k.resize((640, 640), Image.LANCZOS), (i * 600 - 20, 10)); d.text((i * 600 + 24, 20), t, font=f, fill=(255, 176, 0))
    o.convert('RGB').save(sys.argv[3])
elif __name__ == '__main__' and len(sys.argv) > 4:            # "scary/less cartoony" (08:51)
    now = rgb(up(A)).convert('RGB'); S3 = 64
    old, scream, iron, ember, ghost, ghost2, horn = [render(*q) for q in (('old', .15, 0, 0, 0, 0), ('scream', .95, 0, 0, 1, 0), ('iron', .40, 1, 3, 1, 0), ('ember', .4, 0, 3, 1, 0), ('ghost', .4, 2, 2, 2, 0, 3), ('ghost2', .4, 2, 3, 2, 0, 3), ('horn', .5, 0, 3, 3, 1))]
    sheet([('Now', 'gold leaves', now), ('F  Old bone', 'hollow eyes, cracked', place(old, S3, 2)), ('G  Screamer', 'jaw wide open, ember eyes', place(scream, S3, 3)), ('H  Black iron', 'gold bones, ember eyes', place(iron, S3, 2)),
           ('I  Ember', 'bone skull, gold bones, ember eyes', place(ember, S3, 2)), ('J  Horned', 'red eyes', place(horn, S3, 4))], sys.argv[2], 2)
    sheet([('Elite', 'bone, gold bones, ember eyes', place(ember, S3, 2)), ('Rare', 'pale ghost, blue eyes, blood star', place(ghost, S3, 2)), ('Rare elite', 'ghost with gold bones', place(ghost2, S3, 2)), ('Boss', 'horns and red eyes', place(horn, S3 + 6, 5))], sys.argv[3], 2)
elif __name__ == '__main__':
    now = rgb(up(A)).convert('RGB')
    sheet([('Now', 'gold leaves', now), ('A  Bone', 'ivory, crossed bones behind', place(cross('bone'), 46, 2)), ('B  Gold', 'same shape in Aether gold', place(cross('gold'), 46, 2)),
           ('C  Medallion', 'on a badge like the threat and level ones', place(medallion('bone'), 38, -1)), ('D  Collar', 'bones lie along the ring', place(pirate('bone'), 48, 4)), ('E  Bone and gold', 'ivory skull, gold bones', place(cross('bone', 'gold'), 46, 2))], sys.argv[2], 2)
    sheet([('Elite', 'ivory skull, gold bones', place(cross('bone', 'gold'), 46, 2)), ('Rare', 'silver, blue eyes', place(cross('silver'), 46, 2)),
           ('Rare elite', 'silver skull, blue eyes, gold bones', place(cross('silver', 'gold'), 46, 2)), ('Boss', 'crown and red eyes', place(cross('boss', 'gold', True, scale=.94), 52, 4))], sys.argv[3], 2)
