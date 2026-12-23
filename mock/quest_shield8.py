# The map's quest shields, redrawn (user Dec 23 04:01 sent a pair of crossed
# swords and a lion shield with swords: "so far, I like F best. Before we
# proceed, however, what can you do with these?"). Our own simplified
# drawings, no game emblems; the three numbers keep their places and colors.
#   G  Alliance: pointed gold and navy shield, swords hilts up, a pennant
#   H  Alliance: the same shield, swords drawn (blades up), winged guards
#   I  Horde: spiked iron and hide, a skull on top, cleavers (goes with axe F)
#   python3 mock/quest_shield8.py <shot.png> <outdir>
import sys, os, math
import numpy as np, cv2
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from zone_axes4 import shrink
from zone_axes5 import in_game
from zone_axes6 import scene, GRAY, GREEN, GOLD, RED, FONT, PX
import zone_axes7 as A
W, HT, K = 117, 128, 8                          # the texture's units (AetherCoords' constants), drawn 8x
CX, CY = 58.3, 62.75                            # the shield face's middle
INK, AG, lin, mix, mul = A.INK, A.AG, A.lin, A.mix, A.mul
STEEL, NAVY = (.74, .77, .84), (.08, .16, .42)
U = 1.55                                        # screen px per UI unit
SW, SH = W * 30 / 73 * U, HT * 30 / 73 * U      # on the user's screen

def new():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W * K, HT * K); c = cairo.Context(s); c.scale(K, K)
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); return s, c
def arr(s):
    a = np.frombuffer(s.get_data(), np.uint8).reshape(HT * K, W * K, 4).astype(np.float32) / 255
    return a[..., [2, 1, 0]], a[..., 3]
def poly(c, pts, k=1, ox=CX, oy=CY):
    for i, (x, y) in enumerate(pts): (c.line_to if i else c.move_to)(ox + x * k, oy + y * k)
    c.close_path()
def fillink(c, src, lw=1.6):
    c.set_source(src) if not isinstance(src, tuple) else c.set_source_rgb(*src)
    c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(lw); c.stroke()

def sword(c, sd, up, look):
    """One of the pair. Drawn along +y from the pommel; up = blade up."""
    c.save(); c.translate(CX, CY + 1); 
    if up: c.scale(1, -1)
    c.scale(sd, 1); c.rotate(math.radians(-39 if not up else -37)); c.translate(0, -70)
    grip = NAVY if look != "I" else (.40, .23, .13); metal = AG if look != "I" else (.55, .55, .61)
    if look == "I":                             # a cleaver: broad and notched
        b = [(-5, 26), (-5.5, 80), (-9, 84), (-6.5, 90), (-10, 96), (-7, 104), (-8, 112), (1, 139), (6, 122), (6, 26)]
    else:
        b = [(-5, 26), (-5.5, 108), (0, 138), (5.5, 108), (5, 26)]
    poly(c, b, 1, 0, 0); c.set_source(lin(-7, 0, 7, 0, ((0, (.97, .98, 1)), (.48, STEEL), (.52, mul(STEEL, .62)), (1, mul(STEEL, .5))))); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(2.2); c.stroke()
    if look != "I":                             # a level-headed fuller in gold
        c.move_to(0, 60); c.line_to(0, 118); c.set_source_rgb(*mul(AG, .8)); c.set_line_width(1.6); c.stroke()
    c.rectangle(-3.6, 6, 7.2, 18); fillink(c, lin(-3.6, 0, 3.6, 0, ((0, mul(grip, .9)), (.35, mix(grip, (1, 1, 1), .3)), (1, mul(grip, .5)))), 2)
    for y in (10, 15, 20): c.move_to(-3.6, y + 2); c.line_to(3.6, y - 1); c.set_source_rgb(*mul(grip, .4)); c.set_line_width(1); c.stroke()
    g = lin(0, 20, 0, 34, ((0, mix(metal, (1, 1, 1), .4)), (.5, metal), (1, mul(metal, .55))))
    if look == "H":                             # winged guard
        for s2 in (1, -1):
            c.move_to(0, 22); c.curve_to(s2 * 6, 20, s2 * 12, 17, s2 * 17, 10); c.line_to(s2 * 16, 18); c.line_to(s2 * 13.5, 18.5); c.line_to(s2 * 13.5, 24); c.line_to(s2 * 10, 24); c.line_to(s2 * 9, 29); c.line_to(0, 31); c.close_path(); fillink(c, g, 2)
    elif look == "G":                           # curved horns toward the blade
        for s2 in (1, -1):
            c.move_to(0, 21); c.curve_to(s2 * 8, 21, s2 * 14, 24, s2 * 15, 35); c.curve_to(s2 * 11, 30, s2 * 7, 29, 0, 31); c.close_path(); fillink(c, g, 2)
    else:                                       # a spiked bar
        poly(c, [(-15, 25), (-9, 21), (9, 21), (15, 25), (9, 30), (-9, 30)], 1, 0, 0); fillink(c, g, 2)
    if look == "I": poly(c, [(-4.5, 6), (0, -3), (4.5, 6)], 1, 0, 0); fillink(c, metal, 2)
    else:
        poly(c, [(0, -4.5), (5.8, 1.5), (0, 8), (-5.8, 1.5)], 1, 0, 0); fillink(c, g if look == "H" else metal, 2)
        poly(c, [(0, -1.4), (2.6, 1.6), (0, 4.8), (-2.6, 1.6)], 1, 0, 0); c.set_source_rgb(.25, .55, 1); c.fill()
    c.restore()

def heater(c, k=1.0):
    X = lambda v: CX + v * k; Y = lambda v: CY + 2 + (v - 2) * k
    c.move_to(X(0), Y(-43)); c.curve_to(X(7), Y(-37), X(18), Y(-33), X(31.5), Y(-37))
    c.curve_to(X(29.5), Y(-28), X(31), Y(-20), X(32), Y(-10)); c.curve_to(X(32), Y(10), X(22), Y(29), X(0), Y(43))
    c.curve_to(X(-22), Y(29), X(-32), Y(10), X(-32), Y(-10)); c.curve_to(X(-31), Y(-20), X(-29.5), Y(-28), X(-31.5), Y(-37)); c.curve_to(X(-18), Y(-33), X(-7), Y(-37), X(0), Y(-43)); c.close_path()
def iron(c, k=1.0):
    X = lambda v: CX + v * k; Y = lambda v: CY + 1 + (v - 1) * k
    c.move_to(X(-24), Y(-36)); c.curve_to(X(-10), Y(-31), X(10), Y(-31), X(24), Y(-36)); c.curve_to(X(32), Y(-22), X(34), Y(-4), X(28), Y(14)); c.curve_to(X(22), Y(28), X(12), Y(36), X(0), Y(42))
    c.curve_to(X(-12), Y(36), X(-22), Y(28), X(-28), Y(14)); c.curve_to(X(-34), Y(-4), X(-32), Y(-22), X(-24), Y(-36)); c.close_path()

def shield(look, bare=False):            # bare: no swords or pennant (zone_banner9.py)
    s, c = new(); up = look == "H"
    for sd in (() if bare else (1, -1)): sword(c, sd, up, look)
    horde = look == "I"
    if not up and not bare:                                  # a pennant (hide, for the Horde) under the point
        cl = NAVY if not horde else (.42, .07, .06); tr = AG if not horde else (.24, .15, .09)
        poly(c, [(-13, 20), (13, 20), (11, 47), (6, 50), (0, 61), (-6, 50), (-11, 47)]); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke_preserve(); c.set_source_rgb(*tr); c.set_line_width(3); c.stroke_preserve(); c.set_source(lin(0, 82, 0, 124, ((0, mul(cl, .5)), (1, mix(cl, (1, 1, 1), .1))))); c.fill()
    shp = iron if horde else heater
    if horde:                                   # spikes round the rim
        for a in (-62, -20, 20, 200, 160, 242):
            pass
        for sd in (1, -1):
            for x, y, dx, dy in ((30, -20, 10, -5), (31, 2, 10, 2), (22, 24, 8, 7)):
                nx, ny = -dy, dx; n = math.hypot(nx, ny); nx, ny = nx / n * 5, ny / n * 5
                poly(c, [(sd * (x - 3 + nx), y + ny), (sd * (x + dx), y + dy), (sd * (x - 3 - nx), y - ny)]); fillink(c, (.72, .72, .78), 2)
    rim = (lin(CX - 25, CY - 40, CX + 25, CY + 40, ((0, (1, .88, .48)), (.4, AG), (.75, (.80, .50, .02)), (1, (.55, .32, .02)))) if not horde
           else lin(CX - 25, CY - 40, CX + 25, CY + 40, ((0, (.80, .81, .87)), (.45, (.50, .51, .57)), (1, (.26, .26, .31)))))
    shp(c, 1.0); c.set_source_rgb(*INK); c.set_line_width(3.6); c.stroke_preserve(); c.set_source(rim); c.fill()
    shp(c, .93); c.set_source_rgba(1, 1, 1, .30); c.set_line_width(1); c.stroke()
    shp(c, .81); face = ((.16, .10, .07), (.07, .045, .035)) if horde else ((.12, .22, .50), (.03, .07, .20))
    c.set_source_rgb(*INK); c.set_line_width(2.4); c.stroke_preserve(); c.set_source(lin(0, CY - 34, 0, CY + 34, ((0, face[0]), (1, face[1])))); c.fill()
    c.save(); shp(c, .81); c.clip()             # the seams between the three numbers
    seam = AG if not horde else (.55, .55, .61)
    for col, lw in ((INK, 4.2), (seam, 2.0)):
        c.move_to(CX, CY - 40); c.line_to(CX, CY + 3); c.set_source_rgb(*col); c.set_line_width(lw); c.stroke()
        for sd in (1, -1): c.move_to(CX, CY + 3); c.line_to(CX + sd * 32, CY + 14); c.stroke()
    c.restore()
    if not horde:
        for sd in (1, -1):                      # rivets
            for x, y in ((23.5, -30.5), (28.4, -9), (24.5, 9), (14, 26)): c.arc(CX + sd * x, CY + y, 1.7, 0, 7); c.set_source_rgb(.10, .16, .36); c.fill()
        poly(c, [(0, -56), (9.5, -39), (0, -23), (-9.5, -39)]); fillink(c, rim, 2.6)
        poly(c, [(0, -48), (5, -38.5), (0, -29.5), (-5, -38.5)]); c.set_source(lin(CX - 5, 0, CX + 5, 0, ((0, (.65, .85, 1)), (.49, (.25, .52, 1)), (.51, (.10, .28, .80)), (1, (.05, .16, .55))))); c.fill()
    else:
        for sd in (1, -1):
            for x, y in ((26.5, -18), (28.5, -1), (22, 18), (10.5, 31)): c.arc(CX + sd * x, CY + y, 1.8, 0, 7); c.set_source_rgb(.12, .11, .13); c.fill()
            for lw, col in ((9, INK), (5.6, (.86, .78, .63))):     # tusks
                c.move_to(CX + sd * 9, CY - 38); c.curve_to(CX + sd * 20, CY - 37, CX + sd * 25, CY - 45, CX + sd * 21, CY - 55); c.set_source_rgb(*col); c.set_line_width(lw); c.stroke()
        p = [(-11, -44), (-7, -52), (0, -54), (7, -52), (11, -44), (9, -36), (5, -33), (4, -25), (-4, -25), (-5, -33), (-9, -36)]
        poly(c, p); fillink(c, lin(0, CY - 54, 0, CY - 25, ((0, (.98, .94, .83)), (1, (.68, .57, .42)))), 3)
        for sd in (1, -1): poly(c, [(sd * 2, -40), (sd * 8, -45), (sd * 7.5, -38.5)]); c.set_source_rgb(*INK); c.fill()
        for x in (-1.6, 1.6): c.move_to(CX + x, CY - 30.5); c.line_to(CX + x, CY - 26); c.set_source_rgb(*INK); c.set_line_width(1); c.stroke()
    rgb, a = arr(s)
    kk = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)); r = cv2.GaussianBlur(cv2.dilate(a.copy(), kk), (0, 0), 1.6)
    rgb = rgb + np.array(INK, np.float32) * (r * (1 - a))[..., None]; a = a + r * (1 - a)
    rgb = np.where(a[..., None] > 1e-4, rgb / np.maximum(a[..., None], 1e-4), 0)
    return Image.fromarray((np.dstack([np.clip(rgb, 0, 1), np.clip(a, 0, 1)]) * 255 + .5).astype(np.uint8), 'RGBA')

def fit(im, w, h):
    a = np.asarray(im).astype(np.float32) / 255; pm = np.dstack([a[..., :3] * a[..., 3:], a[..., 3:]]); pm = cv2.resize(pm, (w, h), interpolation=cv2.INTER_AREA)
    al = pm[..., 3:]; return Image.fromarray((np.clip(np.dstack([np.where(al > 1e-4, pm[..., :3] / np.maximum(al, 1e-4), 0), al]), 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')
COLS = ((255, 176, 0), (77, 166, 255), (245, 247, 252))
def numbers(im, x, y, k, nums):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, round(10 * k * 73 / 30))
    for n, (fx, fy), col in zip(nums, ((.30, .33), (.70, .33), (.50, .72)), COLS):
        if n: d.text((x + (27.9 + fx * 60.83) * k, y + (26.25 + fy * 73) * k), str(n), font=f, fill=col, anchor='mm')

def ground(clean, s):
    """The map without its shields, and where they go."""
    Z = 1620 / (540 * s)
    Q = [((455, -3), (0, 0, 7)), ((839, 117), (1, 5, 1)), ((801, 512), (1, 2, 0)), ((477, 870), (0, 1, 0)), ((559, 747), (0, 0, 3)), ((957, 1085), (0, 0, 5)),
         ((204, 1420), (1, 0, 3)), ((452, 1787), (0, 1, 0)), ((965, 1750), (0, 0, 6))]
    k = 30 / 73 * U; w, h = round(SW), round(SH)
    Q = [(200 * s + x / Z - CX * k, 260 * s + y / Z - CY * k, n) for (x, y), n in Q]
    old = Image.open(os.path.join(H, '..', 'art-archive', '2026-12-23_AetherCoords-1.9.8', 'mq_shield.tga')).convert('RGBA').crop((0, 0, W, HT))
    oa = cv2.dilate((np.asarray(fit(old, w, h))[..., 3] > 8).astype(np.uint8) * 255, np.ones((5, 5), np.uint8)); m = np.zeros((clean.height, clean.width), np.uint8)
    for x, y, _ in Q: x, y = int(round(x)), int(round(y)); m[y:y + h, x:x + w] |= oa
    ground = Image.fromarray(cv2.inpaint(np.asarray(clean.convert('RGB')), m, 5, cv2.INPAINT_TELEA)).convert('RGBA')
    return ground, Q, k, w, h

if __name__ == "__main__":
    shot, clean, spots, s = scene(sys.argv[1]); OUT = sys.argv[2]
    ground, Q, k, w, h = globals()["ground"](clean, s)
    T = {l: shield(l) for l in "GHI"}; axes = {c: A.axe(c, "F") for c in A.FILL}
    def put(l):
        p = ground.copy()
        for x, y, c, _ in spots:
            px = PX if c != GRAY else round(PX * .8); ic = in_game(axes[c], px)
            if c == GRAY: ic.putalpha(ic.getchannel('A').point(lambda v: int(v * .65)))
            p.alpha_composite(ic, (int(round(x - px / 2)), int(round(y - px / 2))))
        t = fit(T[l], w, h)
        for x, y, n in Q: x, y = int(round(x)), int(round(y)); p.alpha_composite(t, (x, y)); numbers(p, x, y, k, n)
        return p.convert('RGB')
    names = (("G", "G  Alliance, hilts up"), ("H", "H  Alliance, blades up"), ("I", "I  Horde, skull"))
    maps = [("Now", shot.convert('RGB'))] + [(n, put(l)) for l, n in names]
    box = [int(v * s) for v in (232, 262, 672, 918)]; bw, bh = box[2] - box[0], box[3] - box[1]; G = 16
    f = ImageFont.truetype(FONT, 26); I = Image.new('RGB', (4 * bw + 5 * G, bh + 66), (11, 14, 22)); d = ImageDraw.Draw(I)
    for i, (l, im) in enumerate(maps): d.text((G + i * (bw + G), 12), l, font=f, fill=(255, 176, 0)); I.paste(im.crop(box), (G + i * (bw + G), 50))
    I.save(os.path.join(OUT, 'quest_shields_actual_size.png'))
    f = ImageFont.truetype(FONT, 34); gw, gh = 468, 512; B = Image.new('RGB', (3 * gw + 4 * G, gh + 76), (11, 14, 22)); d = ImageDraw.Draw(B)
    bg0 = ground.crop((int(400 * s), int(660 * s), int(400 * s) + 47, int(660 * s) + 51)).resize((gw, gh))
    for i, (l, n) in enumerate(names):
        bg = bg0.copy(); bg.alpha_composite(fit(T[l], gw, gh)); numbers(bg, 0, 0, gw / W, (1, 5, 3)); d.text((G + i * (gw + G), 10), n, font=f, fill=(255, 176, 0)); B.paste(bg.convert('RGB'), (G + i * (gw + G), 58))
    B.save(os.path.join(OUT, 'quest_shields_close_up.png'))
    z = [int(v * s) for v in (400, 262, 610, 480)]; zw, zh = (z[2] - z[0]) * 3, (z[3] - z[1]) * 3; C = Image.new('RGB', (2 * zw + 3 * G, 2 * (zh + 60) + G), (11, 14, 22)); d = ImageDraw.Draw(C)
    for i, (l, im) in enumerate(maps):
        x, y = G + (i % 2) * (zw + G), (i // 2) * (zh + 60); d.text((x, y + 10), l, font=f, fill=(255, 176, 0)); C.paste(im.crop(z).resize((zw, zh), Image.LANCZOS), (x, y + 56))
    C.save(os.path.join(OUT, 'quest_shields_map_zoom.png'))
