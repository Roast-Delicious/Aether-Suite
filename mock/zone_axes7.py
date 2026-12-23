# Zone level axes, take 7 (user Dec 23 03:55 sent four detailed axes: "some axe
# ideas. I know these are too detailed, but see what you can do. I prefer the
# alliance options but I'm open to both"). Our own simplified drawings in that
# spirit, no game emblems, with the level color filling the blades:
#   D  Alliance, winged: jagged blades, navy and gold shield, navy wrap
#   E  Alliance, lion: smooth pointed blades, gold lion's head and crown
#   F  Horde: jagged blades, horned skull, leather wrap
# Short handles, so the head is bigger in the same 24 units. Outgrown (gray)
# zones step back as in B of zone_axes6.py.
#   python3 mock/zone_axes7.py <shot.png> <outdir>
import sys, os, math
import numpy as np, cv2
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from zone_axes4 import shrink, arr
from zone_axes5 import texture, in_game
from zone_axes6 import scene, GRAY, GREEN, GOLD, RED, PAINT, FONT, PX
N = 768
INK = (.045, .04, .05)
AG = (1, .69, 0)
FILL = {GRAY: (.56, .57, .61), GREEN: (.10, .80, .28), GOLD: (1, .69, 0), RED: (.92, .13, .13)}

def new():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, N, N); c = cairo.Context(s); c.scale(N, N)
    c.translate(.5, .5); c.scale(.93, .93); c.translate(-.5, -.5); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    return s, c
def path(c, sd, ops):
    f = lambda v: [w for i in range(0, len(v), 2) for w in (.5 + sd * v[i], v[i + 1])]
    for i, o in enumerate(ops):
        if i == 0: c.move_to(*f(o))
        elif len(o) == 2: c.line_to(*f(o))
        else: c.curve_to(*f(o))
    c.close_path()
def lin(x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for t, col in stops: g.add_color_stop_rgb(t, *[min(1, max(0, v)) for v in col])
    return g
def mul(col, k): return tuple(v * k for v in col)
def mix(a, b, t): return tuple(x * (1 - t) + y * t for x, y in zip(a, b))

WING = [(.165, .015), (.28, .02, .37, .08, .415, .165), (.385, .17), (.435, .22, .465, .29, .485, .385), (.45, .365, .43, .37, .415, .39),
        (.41, .44, .40, .49, .385, .535), (.36, .52, .345, .525, .33, .54), (.29, .61, .245, .67, .175, .72),
        (.215, .64, .225, .57, .195, .52), (.155, .465, .10, .47, .04, .485), (.04, .235), (.10, .25, .165, .245, .195, .20), (.225, .14, .21, .07, .165, .015)]
WING_P = [(.075, .285), (.16, .29, .215, .255, .245, .125), (.33, .175, .385, .265, .415, .365), (.385, .45, .335, .535, .25, .60), (.25, .50, .18, .43, .075, .44)]
LION = [(.20, .01), (.30, .06, .385, .14, .425, .27), (.49, .37), (.425, .47), (.385, .60, .30, .68, .20, .73),
        (.24, .64, .235, .56, .185, .515), (.14, .475, .09, .475, .04, .485), (.04, .245), (.09, .26, .15, .26, .185, .22), (.225, .17, .23, .09, .20, .01)]
LION_P = [(.075, .29), (.16, .295, .235, .25, .26, .125), (.33, .19, .375, .27, .385, .37), (.375, .47, .33, .555, .26, .615), (.25, .50, .175, .435, .075, .445)]
HORN = [(.115, .0), (.25, .0, .35, .05, .40, .13), (.365, .14), (.43, .20, .47, .26, .49, .35), (.445, .335, .42, .345, .405, .37),
        (.42, .42, .425, .46, .42, .52), (.385, .49, .36, .50, .34, .52), (.33, .57, .325, .60, .31, .645), (.285, .62, .27, .62, .255, .635), (.23, .67, .20, .70, .15, .735),
        (.185, .65, .19, .57, .165, .525), (.13, .48, .09, .475, .04, .485), (.04, .235), (.09, .25, .15, .23, .17, .17), (.185, .10, .16, .04, .115, .0)]
HORN_P = [(.075, .285), (.15, .285, .205, .235, .215, .11), (.31, .15, .38, .235, .41, .335), (.385, .43, .33, .53, .235, .60), (.235, .50, .17, .435, .075, .44)]

def handle(c, wrap, metal, y0=.40, y1=.955):
    c.rectangle(.462, y0, .076, y1 - y0 - .03); c.set_source(lin(.462, 0, .538, 0, ((0, mul(wrap, .75)), (.35, mul(wrap, 1.5)), (1, mul(wrap, .5))))); c.fill()
    for y in np.arange(.57, .86, .06):
        c.move_to(.462, y + .035); c.line_to(.538, y); c.set_source_rgb(*mul(wrap, .35)); c.set_line_width(.012); c.stroke()
    for y, w, h in ((.70, .056, .042), (.86, .06, .05)):
        c.rectangle(.5 - w, y, 2 * w, h); c.set_source(lin(.5 - w, 0, .5 + w, 0, ((0, mul(metal, .6)), (.35, mix(metal, (1, 1, 1), .35)), (1, mul(metal, .45))))); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(.008); c.stroke()
    c.move_to(.455, .91); c.line_to(.545, .91); c.line_to(.5, .995); c.close_path(); c.set_source(lin(.455, 0, .545, 0, ((0, mul(metal, 1.1)), (1, mul(metal, .5))))); c.fill()
def spike(c, metal, y=.02, base=.20):
    c.move_to(.5, y); c.line_to(.54, base); c.line_to(.46, base); c.close_path()
    c.set_source(lin(.46, 0, .54, 0, ((0, mix(metal, (1, 1, 1), .3)), (.5, metal), (.51, mul(metal, .55)), (1, mul(metal, .5))))); c.fill()

def center(c, look):
    if look == "D":                       # a plain navy shield with a gold rim and a star of light
        spike(c, AG, .03, .22)
        def sh(k):
            p = [(-.085, .215), (0, .185), (.085, .215), (.085, .39), (0, .49), (-.085, .39)]
            for i, (x, y) in enumerate(p): (c.line_to if i else c.move_to)(.5 + x * k, .335 + (y - .335) * k)
            c.close_path()
        sh(1.12); c.set_source_rgb(*INK); c.fill()
        sh(1); c.set_source(lin(0, .18, 0, .5, ((0, (1, .86, .42)), (.45, AG), (1, (.62, .38, .02))))); c.fill()
        sh(.70); c.set_source(lin(0, .2, 0, .47, ((0, (.12, .24, .56)), (1, (.04, .09, .26))))); c.fill()
        for i in range(8):
            a = i * math.pi / 4; r = .042 if i % 2 == 0 else .013
            (c.line_to if i else c.move_to)(.5 + r * math.sin(a), .325 - r * 1.25 * math.cos(a))
        c.close_path(); c.set_source_rgb(.80, .92, 1); c.fill()
    elif look == "E":                     # a lion's head: mane, muzzle, blue eyes, crown
        def ring(n, r1, r2, cy, col):
            for i in range(2 * n):
                a = i * math.pi / n; r = r1 if i % 2 == 0 else r2
                (c.line_to if i else c.move_to)(.5 + r * math.sin(a), cy + r * 1.12 * math.cos(a))
            c.close_path(); c.set_source(col)
        ring(11, .15, .12, .355, lin(0, 0, 1, 0, ((0, INK), (1, INK)))); c.fill()
        ring(11, .132, .10, .355, lin(0, .2, 0, .52, ((0, (.92, .60, .08)), (1, (.48, .27, .03))))); c.fill()
        c.save(); c.translate(.5, .35); c.scale(.078, .10); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source(lin(0, .25, 0, .45, ((0, (1, .86, .42)), (1, (.90, .58, .08))))); c.fill()
        for sd in (1, -1):
            c.move_to(.5 + sd * .016, .345); c.line_to(.5 + sd * .062, .315); c.line_to(.5 + sd * .058, .35); c.close_path(); c.set_source_rgb(.10, .22, .55); c.fill_preserve(); c.set_line_width(.008); c.set_source_rgb(.55, .85, 1); c.stroke()
        c.move_to(.475, .378); c.line_to(.525, .378); c.line_to(.5, .402); c.close_path(); c.set_source_rgb(.25, .12, .02); c.fill()
        c.move_to(.465, .425); c.line_to(.535, .425); c.line_to(.52, .455); c.line_to(.48, .455); c.close_path(); c.set_source_rgb(.18, .07, .02); c.fill()
        pts = [(-.095, .245), (-.115, .12), (-.055, .175), (0, .055), (.055, .175), (.115, .12), (.095, .245)]
        for i, (x, y) in enumerate(pts): (c.line_to if i else c.move_to)(.5 + x, y)
        c.close_path(); c.set_source_rgb(*INK); c.set_line_width(.035); c.stroke_preserve()
        c.set_source(lin(0, .06, 0, .25, ((0, (1, .90, .50)), (1, (.85, .52, .02))))); c.fill()
        c.arc(.5, .195, .02, 0, 2 * math.pi); c.set_source_rgb(.25, .55, 1); c.fill()
    else:                                 # a horned skull
        spike(c, (.62, .62, .68), .03, .2)
        for sd in (1, -1):
            for lw, col in ((.055, INK), (.034, (.50, .38, .27))):
                c.move_to(.5 + sd * .06, .24); c.curve_to(.5 + sd * .14, .23, .5 + sd * .15, .16, .5 + sd * .125, .09); c.set_line_width(lw); c.set_source_rgb(*col); c.stroke()
        def sk(k):
            p = [(-.085, .27), (-.06, .205), (0, .19), (.06, .205), (.085, .27), (.075, .345), (.045, .375), (.04, .46), (0, .485), (-.04, .46), (-.045, .375), (-.075, .345)]
            for i, (x, y) in enumerate(p): (c.line_to if i else c.move_to)(.5 + x * k, .335 + (y - .335) * k)
            c.close_path()
        sk(1.16); c.set_source_rgb(*INK); c.fill(); sk(1); c.set_source(lin(0, .19, 0, .49, ((0, (.97, .92, .80)), (1, (.66, .55, .40))))); c.fill()
        for sd in (1, -1):
            c.move_to(.5 + sd * .014, .325); c.line_to(.5 + sd * .064, .285); c.line_to(.5 + sd * .058, .335); c.close_path(); c.set_source_rgb(*INK); c.fill()
        c.move_to(.5, .35); c.line_to(.516, .385); c.line_to(.484, .385); c.close_path(); c.fill()
        for x in (-.018, 0, .018): c.move_to(.5 + x, .42); c.line_to(.5 + x, .465); c.set_line_width(.007); c.stroke()

LOOKS = {"D": (WING, WING_P, (.10, .20, .52), (.95, .64, .05)), "E": (LION, LION_P, (.10, .20, .52), (.95, .64, .05)), "F": (HORN, HORN_P, (.42, .25, .14), (.52, .52, .58))}

def axe(col, look):
    blade, panel, wrap, metal = LOOKS[look]; P = FILL[col]
    s, c = new(); handle(c, wrap, metal); hr, ha = arr(s)
    s, c = new()                                  # steel blades, lit from above
    for sd in (1, -1):
        path(c, sd, blade); c.set_source(lin(0, .0, 0, .73, ((0, (.93, .94, .98)), (.4, (.70, .72, .78)), (1, (.38, .39, .45))))); c.fill()
    br, ba = arr(s)
    r = np.random.default_rng(4); n = cv2.GaussianBlur(r.normal(0, 1, (N, N)).astype(np.float32), (0, 0), 9); n /= n.std()
    br = br * (1 + .07 * n[..., None]) * (ba[..., None] > 0)
    s, c = new()                                  # the panel: the level's color, with a dark seam and a light trim
    for sd in (1, -1):
        path(c, sd, panel); c.set_source_rgb(*INK); c.set_line_width(.05); c.stroke()
        path(c, sd, panel); c.set_source(lin(0, .12, 0, .62, ((0, mix(P, (1, 1, 1), .22)), (.35, P), (1, mul(P, .62))))); c.fill()
        path(c, sd, panel); c.set_source_rgb(*mix(P, (1, 1, 1), .45)); c.set_line_width(.018); c.stroke()
    if look == "F":                               # two cut runes a side
        for sd in (1, -1):
            X = lambda u: .5 + sd * u
            for a in (((.235, .24), (.30, .30), (.24, .35)), ((.29, .37), (.23, .43), (.275, .49))):
                for i, (u, y) in enumerate(a): (c.line_to if i else c.move_to)(X(u), y)
                c.set_source_rgba(*mul(P, .22), .85); c.set_line_width(.022); c.stroke()
    pr, pa = arr(s); pa_in = pa * (ba > .5); pr = pr * (ba[..., None] > .5)
    s, c = new(); center(c, look); cr, ca = arr(s)
    out = np.zeros((N, N, 3), np.float32); al = np.zeros((N, N), np.float32)
    body = np.maximum.reduce([ha, ba, ca])
    k = 27; rim = cv2.GaussianBlur(cv2.dilate(body, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))), (0, 0), 2)
    for rgb, a in ((np.array(INK, np.float32) * rim[..., None], rim), (hr, ha), (br, ba), (pr, pa_in), (cr, ca)):
        out = rgb + out * (1 - a[..., None]); al = a + al * (1 - a)
    rgb = np.where(al[..., None] > 1e-4, out / np.maximum(al[..., None], 1e-4), 0)
    return shrink(Image.fromarray((np.dstack([np.clip(rgb, 0, 1), np.clip(al, 0, 1)]) * 255 + .5).astype(np.uint8), 'RGBA'), 128, .5)

if __name__ == "__main__":
    shot, clean, spots, s = scene(sys.argv[1]); OUT = sys.argv[2]
    T = {k: {c: axe(c, k) for c in FILL} for k in LOOKS}
    def put(tex, px0=PX):
        p = clean.copy()
        for x, y, c, _ in spots:
            px = px0 if c != GRAY else round(px0 * .8); ic = in_game(tex[c], px)
            if c == GRAY: ic.putalpha(ic.getchannel('A').point(lambda v: int(v * .65)))
            p.alpha_composite(ic, (int(round(x - px / 2)), int(round(y - px / 2))))
        return p.convert('RGB')
    maps = [("Now", shot.convert('RGB'))] + [(l, put(T[k])) for k, l in (("D", "D  Alliance shield"), ("E", "E  Alliance lion"), ("F", "F  Horde skull"))]
    box = [int(v * s) for v in (232, 262, 672, 918)]; bw, bh = box[2] - box[0], box[3] - box[1]; G = 16
    f = ImageFont.truetype(FONT, 26); A = Image.new('RGB', (4 * bw + 5 * G, bh + 66), (11, 14, 22)); d = ImageDraw.Draw(A)
    for i, (l, im) in enumerate(maps): d.text((G + i * (bw + G), 12), l, font=f, fill=(255, 176, 0)); A.paste(im.crop(box), (G + i * (bw + G), 50))
    A.save(os.path.join(OUT, 'axe_ideas_actual_size.png'))
    z = [int(v * s) for v in (380, 580, 610, 890)]; zw, zh = (z[2] - z[0]) * 3, (z[3] - z[1]) * 3; g = 300
    f = ImageFont.truetype(FONT, 34); B = Image.new('RGB', (4 * g + 5 * G, 3 * (g + 60) + G), (11, 14, 22)); d = ImageDraw.Draw(B)
    bgp = clean.crop((int(400 * s), int(660 * s), int(400 * s) + 40, int(660 * s) + 40)).resize((g, g))
    for r, (k, l) in enumerate((("D", "D  Alliance shield"), ("E", "E  Alliance lion"), ("F", "F  Horde skull"))):
        y = r * (g + 60); d.text((G, y + 10), l, font=f, fill=(255, 176, 0))
        for i, c in enumerate(FILL):
            bg = bgp.copy(); bg.alpha_composite(T[k][c].resize((g - 14, g - 14), Image.LANCZOS), (7, 7)); B.paste(bg.convert('RGB'), (G + i * (g + G), y + 56))
    B.save(os.path.join(OUT, 'axe_ideas_close_up.png'))
    C = Image.new('RGB', (2 * zw + 3 * G, 2 * (zh + 60) + G), (11, 14, 22)); d = ImageDraw.Draw(C)
    for i, (l, im) in enumerate(maps):
        x, y = G + (i % 2) * (zw + G), (i // 2) * (zh + 60); d.text((x, y + 10), l, font=f, fill=(255, 176, 0)); C.paste(im.crop(z).resize((zw, zh), Image.LANCZOS), (x, y + 56))
    C.save(os.path.join(OUT, 'axe_ideas_map_zoom.png'))
