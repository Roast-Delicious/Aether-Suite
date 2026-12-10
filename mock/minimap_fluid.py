"""Minimap motion mock (user Dec 9 18:36: piles stack all the time, the lead
lines follow you around, the movement feels jumpy; "We need a solution more
visually fluid"). A short walk past a pile, a quest giver and a few NPCs,
side by side: today's 1.18.4 rules (the real AetherPathfinder_Arrange.lua)
and the proposed fluid rules. Writes an animated GIF and an MP4.
Usage: python3 minimap_fluid.py OUT_BASENAME"""
import sys, math, subprocess, os, lupa
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]
FONT = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-Bold.ttf'
PIN = 13.2
R = 70                     # minimap radius, UI units
S = 2                      # px per UI unit in the mock
W = 2 * R * S + 20
FPS, SECONDS = 20, 9
BLUE, NAVY = (77, 166, 255), (20, 34, 80)
QY = (255, 209, 0)

# the world (UI units at this zoom); you walk left to right, a little up
NPCS = [  # id, x, y, color
    (1, -10, 18, (170, 170, 180)), (2, -8, 19, (150, 150, 160)),     # a forge and an anvil, together
    (3, 30, -6, (230, 150, 60)),                                       # a quest giver (has a "!")
    (4, 60, 22, (80, 200, 220)), (5, -40, -26, (200, 120, 220)), (6, 75, -30, (120, 210, 120)),
]
QUEST = [(30, -3.5, '!')]
def player(t):             # t 0..1
    return -70 + 150 * t, -10 + 12 * t

# ---- today: the real Arrange, with 1.18.4's numbers
L = lupa.LuaRuntime(unpack_returned_tuples=True)
L.execute(open('/home/claude/aether-suite/AetherPathfinder/AetherPathfinder_Arrange.lua').read())
L.execute('MOVED = {}')
def today(px, py):
    items = L.table_from([L.table_from({'x': x - px, 'y': y - py, 'key': i}) for i, x, y, _ in NPCS])
    obs = [L.table_from({'x': 0, 'y': 0, 'r': 14})] + \
          [L.table_from({'x': qx - px, 'y': qy - py, 'r': PIN / 2 + 7}) for qx, qy, _ in QUEST]
    opt = L.table_from({'size': PIN, 'gap': PIN * 2, 'minMove': PIN * 2.5, 'spacing': 5,
                        'wasMoved': L.eval('MOVED'),
                        'inside': L.eval('function(x, y) return x * x + y * y <= 63 * 63 end')})
    g, n = L.globals().AetherPathfinder_Arrange.Arrange(items, L.table_from(obs), opt)
    L.execute('for k in pairs(MOVED) do MOVED[k] = nil end')
    out = []
    for k in range(1, n + 1):
        gr = g[k]
        mem = [NPCS[gr.members[j] - 1] for j in range(1, len(gr.members) + 1)]
        if gr.moved and gr.key is not None: L.eval('function(k) MOVED[k] = true end')(gr.key)
        out.append(dict(members=mem, x=gr.x, y=gr.y, tx=gr.tx, ty=gr.ty, moved=gr.moved, alpha=1))
    return out

# ---- proposed: nothing jumps
OPEN_YARDS = 30            # a pile this close to you opens up
state = {}                 # id -> shown x, y, alpha (eased)
def proposed(px, py):
    # piles: only icons that really cover each other (3/4 of an icon)
    rel = [(i, x - px, y - py, c) for i, x, y, c in NPCS]
    groups = []
    for it in rel:
        for g in groups:
            if math.hypot(it[1] - g['tx'], it[2] - g['ty']) < PIN * 0.75:
                g['members'].append(it); n = len(g['members'])
                g['tx'] = sum(m[1] for m in g['members']) / n; g['ty'] = sum(m[2] for m in g['members']) / n
                break
        else:
            groups.append(dict(members=[it], tx=it[1], ty=it[2]))
    targets = {}
    for g in groups:
        near = math.hypot(g['tx'], g['ty']) < OPEN_YARDS
        if len(g['members']) > 1 and near:
            # open up: a small ring around their spot, short lines in
            n = len(g['members'])
            for k, m in enumerate(g['members']):
                a = math.pi * 0.75 + 2 * math.pi * k / n
                targets[m[0]] = (g['tx'] + math.cos(a) * PIN * 0.85, g['ty'] + math.sin(a) * PIN * 0.85, g['tx'], g['ty'], m, None)
        elif len(g['members']) > 1:
            targets[('pile', g['members'][0][0])] = (g['tx'], g['ty'], g['tx'], g['ty'], g['members'], 'pile')
        else:
            m = g['members'][0]
            x, y = m[1], m[2]
            # on a quest marker: step aside once, to a fixed spot beside the marker
            for qx, qy, _ in QUEST:
                qx, qy = qx - px, qy - py
                d = math.hypot(x - qx, y - qy)
                if d < PIN / 2 + 7:
                    ux, uy = ((x - qx) / d, (y - qy) / d) if d > 0.1 else (-0.707, 0.707)
                    x, y = qx + ux * (PIN / 2 + 9), qy + uy * (PIN / 2 + 9)
            targets[m[0]] = (x, y, m[1], m[2], m, None)
    out = []
    for key, (x, y, tx, ty, m, kind) in targets.items():
        d = math.hypot(x, y)
        alpha = max(0.35, min(1, (d - 4) / 16))          # under your arrow: fade, never move
        s = state.get(key)
        if s is None: s = state[key] = [x, y, alpha]
        k = 0.25                                          # glide (about 0.2 s to settle)
        s[0] += (x - s[0]) * k; s[1] += (y - s[1]) * k; s[2] += (alpha - s[2]) * k
        members = m if kind == 'pile' else [m]
        out.append(dict(members=members, x=s[0], y=s[1], tx=tx, ty=ty,
                        moved=math.hypot(s[0] - tx, s[1] - ty) > 3, alpha=s[2]))
    # forget icons that left
    for key in list(state):
        if key not in targets: del state[key]
    return out

# ---- drawing
def draw(groups, px, py, title):
    img = Image.new('RGB', (W, W + 34), (14, 20, 36))
    d = ImageDraw.Draw(img)
    d.text((10, 6), title, font=ImageFont.truetype(FONT, 15), fill=(255, 176, 0))
    cx, cy = W // 2, W // 2 + 34
    d.ellipse((cx - R * S, cy - R * S, cx + R * S, cy + R * S), fill=(96, 78, 52), outline=(255, 176, 0), width=4)
    def P(x, y): return cx + x * S, cy - y * S
    # ground texture: a road that scrolls with you
    for k in range(-8, 9):
        x0 = (k * 30 - px) % 300 - 150
        d.line([P(x0, -25 - py * 0.0), P(x0 + 10, -22)], fill=(110, 92, 64), width=2)
    for qx, qy, sym in QUEST:
        x, y = P(qx - px, qy - py)
        if math.hypot(qx - px, qy - py) < R - 6:
            d.text((x, y), sym, font=ImageFont.truetype(FONT, 22), fill=QY, anchor='mm', stroke_width=2, stroke_fill=(0, 0, 0))
    over = Image.new('RGBA', img.size, (0, 0, 0, 0)); do = ImageDraw.Draw(over)
    for g in groups:
        if math.hypot(g['x'], g['y']) > R - 6: continue
        x, y = P(g['x'], g['y']); tx, ty = P(g['tx'], g['ty'])
        a = int(255 * g['alpha'])
        if g['moved']:
            do.line([(x, y), (tx, ty)], fill=BLUE + (a,), width=4)
            do.line([(x, y), (tx, ty)], fill=NAVY + (a,), width=2)
            do.ellipse((tx - 4, ty - 4, tx + 4, ty + 4), fill=BLUE + (a,), outline=(0, 0, 0, a))
        r = PIN / 2 * S
        if len(g['members']) > 1:
            for k in (2, 1):
                ox, oy = x - 3 * k, y - 3 * k
                do.ellipse((ox - r, oy - r, ox + r, oy + r), fill=(13, 18, 30, a), outline=BLUE + (a,), width=2)
        col = g['members'][0][3]
        do.ellipse((x - r, y - r, x + r, y + r), fill=(20, 22, 30, a), outline=(235, 235, 240, a), width=2)
        do.ellipse((x - r + 5, y - r + 5, x + r - 5, y + r - 5), fill=col + (a,))
        if len(g['members']) > 1:
            bx, by = x + r * 0.75, y + r * 0.75
            do.ellipse((bx - 8, by - 8, bx + 8, by + 8), fill=NAVY + (a,), outline=BLUE + (a,), width=2)
            do.text((bx, by), str(len(g['members'])), font=ImageFont.truetype(FONT, 12), fill=(255, 255, 255, a), anchor='mm')
    img = Image.alpha_composite(img.convert('RGBA'), over).convert('RGB')
    d = ImageDraw.Draw(img)
    d.polygon([(cx, cy - 11), (cx + 7, cy + 8), (cx, cy + 4), (cx - 7, cy + 8)], fill=(220, 220, 225), outline=(20, 20, 20))
    return img

frames = []
N = FPS * SECONDS
for f in range(N):
    t = f / (N - 1)
    px, py = player(t)
    a = draw(today(px, py), px, py, "Today (1.18.4)")
    b = draw(proposed(px, py), px, py, "Proposed: fluid")
    fr = Image.new('RGB', (2 * W + 10, W + 34), (14, 20, 36))
    fr.paste(a, (0, 0)); fr.paste(b, (W + 10, 0))
    frames.append(fr)
frames[0].save(OUT + '.gif', save_all=True, append_images=frames[1:], duration=int(1000 / FPS), loop=0)
tmp = '/tmp/fluid_frames'; os.makedirs(tmp, exist_ok=True)
for i, fr in enumerate(frames): fr.save(f'{tmp}/{i:04d}.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{tmp}/%04d.png', '-c:v', 'libx264',
                '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2', OUT + '.mp4'], check=True)
print('ok', len(frames))
