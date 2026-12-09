"""How far moved icons spread (user 09:20-09:22: still too close zoomed out,
lines barely show as you zoom in). Runs the real AetherPathfinder_Arrange.lua
with different gaps on the Darkshire inn scene, drawn with the user's own
icons. Usage: python3 minimap_spread.py SHOT OUT"""
import sys, math, lupa
from PIL import Image, ImageDraw, ImageFont

SHOT, OUT = sys.argv[1:3]
FONT = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-Bold.ttf'
src = Image.open(SHOT).convert('RGB')
PX = 1.5                     # screen px per UI unit on the user's 2560 screen
S = 4                        # supersampling
PIN = 13.2
BLUE, NAVY, BLACK = (77, 166, 255, 255), (20, 34, 80, 255), (0, 0, 0, 255)

def cut(cx, cy, r=9):
    im = src.crop((cx - r, cy - r, cx + r, cy + r)).resize((int(PIN * PX * S), int(PIN * PX * S)), Image.LANCZOS)
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse((0, 0, im.size[0] - 1, im.size[1] - 1), fill=255)
    return im, m

IC = {'pink': cut(2394, 214), 'bag': cut(2335, 247), 'mail': cut(2367, 261), 'cyan': cut(2412, 242),
      'white': cut(2465, 227), 'cyan1': cut(2322, 289), 'gray': cut(2370, 307)}

# the scene in UI units from your arrow (y up). Smitts (pink) has the "?".
QUEST = (-4, 3)
ITEMS = [('pink', -4, 3), ('bag', -1, -2), ('bag', 1, -3), ('bag', -2, -1), ('mail', 4, -6), ('mail', 5, -5),
         ('cyan', 31, -4), ('cyan', 32, -3), ('cyan', 30, -5), ('cyan', 31, -2), ('white', 66, 6), ('white', 67, 7),
         ('cyan1', -29, -35), ('gray', 3, -47), ('gray', -4, -62)]

L = lupa.LuaRuntime(unpack_returned_tuples=True)
L.execute(open('/home/claude/aether-suite/AetherPathfinder/AetherPathfinder_Arrange.lua').read())
def arrange(gap, minmove, quest_r, arrow_r, spacing):
    items = L.table_from([L.table_from({'x': x, 'y': y, 'key': i}) for i, (_, x, y) in enumerate(ITEMS)])
    obs = L.table_from([L.table_from({'x': 0, 'y': 0, 'r': arrow_r}), L.table_from({'x': QUEST[0], 'y': QUEST[1], 'r': quest_r})])
    opt = L.table_from({'size': PIN, 'gap': gap, 'minMove': minmove, 'spacing': spacing,
                        'inside': L.eval('function(x, y) return x * x + y * y <= 64 * 64 end')})
    g, n = L.globals().AetherPathfinder_Arrange.Arrange(items, obs, opt)
    out = []
    for k in range(1, n + 1):
        gr = g[k]
        mem = [ITEMS[gr.members[j] - 1][0] for j in range(1, len(gr.members) + 1)]
        out.append(dict(x=gr.x, y=gr.y, tx=gr.tx, ty=gr.ty, moved=gr.moved, members=mem))
    return out

def render(groups, dot_on_quest=True):
    W = 200
    img = Image.new('RGBA', (W * S, W * S), (0, 0, 0, 255))
    c = W * S / 2
    def P(x, y): return c + x * PX * S, c - y * PX * S
    d = ImageDraw.Draw(img)
    qx, qy = P(*QUEST)
    d.text((qx, qy), '?', font=ImageFont.truetype(FONT, int(14 * S)), fill=(255, 209, 0), anchor='mm',
           stroke_width=S, stroke_fill=(0, 0, 0))
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
    for g in groups:
        if not g['moved']: continue
        x, y = P(g['x'], g['y']); tx, ty = P(g['tx'], g['ty'])
        on_q = math.hypot(g['tx'] - QUEST[0], g['ty'] - QUEST[1]) < 4
        dd = math.hypot(tx - x, ty - y); r0 = PIN / 2 * PX * S
        ex, ey = tx, ty
        if on_q and not dot_on_quest:                         # stop at the "?"'s edge, no dot
            ex, ey = tx + (x - tx) / dd * 6 * PX * S, ty + (y - ty) / dd * 6 * PX * S
        sx, sy = x + (tx - x) / dd * r0, y + (ty - y) / dd * r0
        do.line((sx, sy, ex, ey), fill=BLUE, width=int(2.2 * PX * S))
        do.line((sx, sy, ex, ey), fill=NAVY, width=int(0.8 * PX * S))
        if dot_on_quest or not on_q:
            r = 1.9 * PX * S; do.ellipse((ex - r, ey - r, ex + r, ey + r), fill=BLUE, outline=BLACK, width=S)
    img = Image.alpha_composite(img, ov); d = ImageDraw.Draw(img)
    # your arrow
    k = PX * S
    d.polygon([(c, c - 8 * k), (c + 5 * k, c + 6 * k), (c, c + 3 * k), (c - 5 * k, c + 6 * k)], fill=(200, 200, 205), outline=(20, 20, 20))
    for g in groups:
        x, y = P(g['x'], g['y']); n = len(g['members'])
        if n > 1:
            for kk in (2, 1):
                ox, oy = x - 2 * kk * PX * S, y - 2 * kk * PX * S; r = PIN / 2 * PX * S
                d.ellipse((ox - r, oy - r, ox + r, oy + r), fill=(13, 18, 30), outline=BLUE, width=int(1.3 * PX * S))
        im, m = IC[g['members'][0]]
        img.paste(im, (int(x - im.width / 2), int(y - im.height / 2)), m)
        if n > 1:
            d = ImageDraw.Draw(img)
            bx, by = x + PIN * 0.38 * PX * S, y + PIN * 0.38 * PX * S; r = 3.8 * PX * S
            d.ellipse((bx - r, by - r, bx + r, by + r), fill=NAVY, outline=BLUE, width=int(0.8 * PX * S))
            d.text((bx, by), str(n), font=ImageFont.truetype(FONT, int(5.6 * PX * S)), fill=(255, 255, 255), anchor='mm')
    img = img.convert('RGB')
    return img.resize((W, W), Image.LANCZOS), img.resize((W * 3, W * 3), Image.LANCZOS)

ROWS = [
    ("Installed (1.18.1): gap 0.6 icon", dict(gap=PIN * 0.6, minmove=PIN / 2 + 3.5, quest_r=PIN / 2 + 7, arrow_r=12, spacing=3), True),
    ("A. Gap 1.2 icons, lines at least 1 icon long", dict(gap=PIN * 1.2, minmove=PIN * 1.5, quest_r=PIN / 2 + 7, arrow_r=14, spacing=4), False),
    ("B. Gap 2 icons, lines at least 2 icons long (my pick)", dict(gap=PIN * 2, minmove=PIN * 2.5, quest_r=PIN / 2 + 7, arrow_r=14, spacing=5), False),
    ("C. Gap 3 icons: a wide ring around you", dict(gap=PIN * 3, minmove=PIN * 3.5, quest_r=PIN / 2 + 7, arrow_r=14, spacing=6), False),
]
BG, GOLD_T, DIM, SUB = (14, 20, 36), (255, 176, 0), (200, 205, 215), (130, 140, 160)
ft = ImageFont.truetype(FONT.replace('Bold', 'SemiBold'), 22)
fl = ImageFont.truetype(FONT.replace('Bold', 'Regular'), 17)
RH = 600 + 80
out = Image.new("RGB", (20 + 200 + 20 + 600 + 20, 70 + RH * len(ROWS)), BG)
d = ImageDraw.Draw(out)
d.text((20, 18), "Spread: the inn, minimap zoomed all the way out", font=ft, fill=GOLD_T)
y = 70
for title, opt, dotq in ROWS:
    one, three = render(arrange(**opt), dotq)
    d.text((20, y), title, font=fl, fill=DIM)
    d.text((20, y + 28), "actual size", font=fl, fill=SUB); out.paste(one, (20, y + 52))
    d.text((240, y + 28), "3x", font=fl, fill=SUB); out.paste(three, (240, y + 52))
    y += RH
out.save(OUT); print('ok', out.size)
