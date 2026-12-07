# Unit tooltip colors (user, Dec 7 16:08): "the enemy/target tooltip uses the
# same colors. Could we use different colors to denote player or mob level,
# and distinguish between horde and alliance players?"
# Today: name red (hostile) or gold, "Level 10" and the rest white.
# Mockup at the user's in-game scale (1.6 px per UI unit) and a 3x zoom, on
# the Barrens from their screenshot. Example: you are level 18, Alliance.
# Level colors = AetherFrames' DIFF (the level badge on the unit frames):
# gray, green, Aether gold (the suite's only yellow), orange, red.
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
FD = R + 'AetherHub/Media/Fonts/FiraSans-'
PX = 1.6; UP = 3; SC = PX * UP
def C(t): return tuple(int(v * 255) for v in t)
GOLD = C((1, 0.69, 0)); BLUE = C((0.3, 0.65, 1)); WHITE = (255, 255, 255)
HOSTILE = C((0.9, 0.3, 0.22)); HORDE = C((0.88, 0.28, 0.28)); ALLI = C((0.3, 0.65, 1))
DIFF = {'red': C((1, 0.13, 0.13)), 'orange': C((1, 0.5, 0.13)), 'gold': GOLD,
        'green': C((0.25, 0.75, 0.25)), 'gray': C((0.55, 0.55, 0.55))}
FILL = C((0.055, 0.1, 0.19)) + (242,)
def F(n, w='Regular'): return ImageFont.truetype(FD + w + '.ttf', int(round(n * SC)))

# three tooltips: (name, kind, lines) ; kind: mob / horde / alliance
EX = [
    dict(name='Razormane Water Seeker', who='mob', level=10, diff='gray',
         rest=['Humanoid']),
    dict(name='Grukk', who='horde', level=21, diff='orange', guild='<Blood of the Mountain>',
         rest=['Orc Warrior (Player)', 'Horde']),
    dict(name='Elarra', who='alliance', level=18, diff='gold', guild='<Silver Hand>',
         rest=['Night Elf Druid (Player)', 'Alliance']),
]

def name_color(e, opt):
    if opt == 'today':
        return HOSTILE if e['who'] in ('mob', 'horde') else GOLD
    if e['who'] == 'horde': return HORDE
    if e['who'] == 'alliance': return ALLI
    return HOSTILE

def tooltip(e, opt):
    head = F(14, 'Regular'); body = F(12)
    lines = []
    lines.append((e['name'], head, name_color(e, opt)))
    if e.get('guild'): lines.append((e['guild'], body, WHITE))
    lv = 'Level %d' % e['level']
    lines.append((lv, body, WHITE if opt in ('today', 'C') else DIFF[e['diff']]))
    for t in e['rest']:
        c = WHITE
        if t in ('Horde', 'Alliance') and opt != 'today': c = HORDE if t == 'Horde' else ALLI
        lines.append((t, body, c))
    pad = 10
    w = max(f.getlength(t) for t, f, _ in lines) / SC + pad * 2 + (26 if opt == 'C' else 0)
    h = pad * 2 + 16 + (len(lines) - 1) * 14 + 4
    W, H = int(w * SC), int(h * SC)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=6 * SC, fill=FILL, outline=BLUE + (230,), width=int(SC))
    y = pad * SC
    for i, (t, f, c) in enumerate(lines):
        d.text((pad * SC + SC, y + SC), t, font=f, fill=(0, 0, 0))
        d.text((pad * SC, y), t, font=f, fill=c)
        if i == 0:
            ly = y + 17 * SC
            lc = GOLD if opt != 'B' else DIFF[e['diff']]
            d.line([(pad * SC, ly), (W - pad * SC, ly)], fill=lc + (150 if opt != 'B' else 255,), width=max(1, int(SC * (1 if opt != 'B' else 2))))
            y += 20 * SC
        else:
            y += 14 * SC
    if opt == 'C':      # a level badge, like the unit frames'
        r = 10 * SC; cx = W - pad * SC - r; cy = pad * SC + 8 * SC
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=C((0.075, 0.157, 0.29)), outline=DIFF[e['diff']], width=int(2 * SC))
        d.text((cx, cy), str(e['level']), font=F(10, 'Bold'), fill=DIFF[e['diff']], anchor='mm')
    return im

OPTS = [('today', 'Today'),
        ('A', 'A  Level in its difficulty color; players by faction (my pick)'),
        ('B', 'B  A + the line under the name in the level color'),
        ('C', 'C  Level badge (like the unit frames); players by faction')]

bg = Image.open('/mnt/user-data/uploads/3df1023c-image.png').convert('RGB').crop((420, 560, 1000, 760))
def row(opt):
    tips = [tooltip(e, opt) for e in EX]
    gap = int(16 * SC)
    W = sum(t.width for t in tips) + gap * (len(tips) + 1)
    H = max(t.height for t in tips) + gap * 2
    base = bg.resize((W, H), Image.LANCZOS).convert('RGBA')
    x = gap
    for t in tips:
        base.alpha_composite(t, (x, gap)); x += t.width + gap
    return base

LAB = ImageFont.truetype(FD + 'SemiBold.ttf', 26)
def sheet(scale, path):
    rows = [(lab, row(o)) for o, lab in OPTS]
    rows = [(lab, r.resize((int(r.width * scale / UP), int(r.height * scale / UP)), Image.LANCZOS)) for lab, r in rows]
    w = max(r.width for _, r in rows) + 40
    h = sum(r.height + 56 for _, r in rows) + 20
    S = Image.new('RGB', (max(w, 900), h), (24, 26, 32)); d = ImageDraw.Draw(S); y = 12
    for lab, r in rows:
        d.text((20, y), lab, font=LAB, fill=GOLD if 'pick' in lab else (235, 235, 235)); y += 40
        S.paste(r.convert('RGB'), (20, y)); y += r.height + 16
    S.save(path)
sheet(1, '/mnt/user-data/outputs/unit_tooltip_actual.png')
sheet(UP, '/mnt/user-data/outputs/unit_tooltip_zoom.png')
print('ok')
