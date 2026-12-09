"""Minimap mockup: NPC icons that move off quest markers and the player arrow,
with lead lines back to where the NPC really stands. Built on the user's
screenshot (Darkshire inn, Dec 9). Usage: python3 minimap_leadlines.py SHOT OUT"""
import sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SHOT = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads/10caf659-image.png'
OUT = sys.argv[2] if len(sys.argv) > 2 else None
FONT = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-Bold.ttf'
S = 4                                  # supersampling
src = Image.open(SHOT).convert('RGB')
OX, OY = 2230, 90                      # minimap crop in the 2560x1600 shot
base = src.crop((OX, OY, OX + 300, OY + 300))
C = (147, 152)                         # minimap center in the crop
d0 = ImageDraw.Draw(base)
d0.ellipse((C[0] - 136, C[1] - 136, C[0] + 136, C[1] + 136), fill=(0, 0, 0))

def icon(cx, cy, r=10):
    """Cut a real Pathfinder icon out of the screenshot (round, on black)."""
    im = src.crop((cx - r, cy - r, cx + r, cy + r)).resize((2 * r * S, 2 * r * S), Image.LANCZOS)
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).ellipse((0, 0, im.size[0] - 1, im.size[1] - 1), fill=255)
    return im, m

ICONS = {                              # screenshot centers of real icons
    'food': (2415, 230), 'food2': (2418, 249), 'pet': (2322, 289),
    'gray': (2370, 308), 'mail': (2360, 329), 'stable': (2464, 228),
}
cut = {k: icon(*v) for k, v in ICONS.items()}

# Scene (offsets from the center, 1x pixels; y down)
QUEST = (17, -5)                       # Smitts' "?"
NPCS = [                               # (icon, true spot)
    ('food', (17, -5)),                # Smitts himself, right on his "?"
    ('food2', (24, 6)),                # brushes the "?"
    ('gray', (-3, -6)),                # under your arrow
    ('mail', (5, 9)),                  # under your arrow
    ('pet', (-42, 40)),                # clear
    ('stable', (60, -14)),             # clear
]
GOLDQ = (255, 209, 0)
LINE = (235, 235, 235, 200)

def arrow(d, cx, cy):
    k = S
    pts = [(cx, cy - 9 * k), (cx + 6 * k, cy + 7 * k), (cx, cy + 3 * k), (cx - 6 * k, cy + 7 * k)]
    d.polygon(pts, fill=(250, 245, 230), outline=(20, 20, 20))

def qmark(img, cx, cy):
    f = ImageFont.truetype(FONT, 15 * S)
    d = ImageDraw.Draw(img)
    d.text((cx, cy), '?', font=f, fill=GOLDQ, anchor='mm', stroke_width=S, stroke_fill=(0, 0, 0))

def render(placed, dots, lines, alphas, bg=None, line=None, edge=None, dot=None, dotedge=None):
    img = (bg or base).resize((300 * S, 300 * S), Image.LANCZOS).convert('RGBA')
    LN = line or LINE
    cx, cy = C[0] * S, C[1] * S
    qmark(img, cx + QUEST[0] * S, cy + QUEST[1] * S)
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for (name, true), pos in zip(NPCS, placed):
        tx, ty = cx + true[0] * S, cy + true[1] * S
        px, py = cx + pos[0] * S, cy + pos[1] * S
        if lines and pos != true:
            ang = math.atan2(ty - py, tx - px)
            sx, sy = px + math.cos(ang) * 10.5 * S, py + math.sin(ang) * 10.5 * S
            if edge:
                d.line((sx, sy, tx, ty), fill=edge, width=3 * S)
            d.line((sx, sy, tx, ty), fill=LN, width=S)
        if dots and pos != true:
            d.ellipse((tx - 1.6 * S, ty - 1.6 * S, tx + 1.6 * S, ty + 1.6 * S), fill=dot or (245, 245, 245, 230),
                      outline=dotedge or (0, 0, 0, 255), width=S if dotedge else 1)
    img = Image.alpha_composite(img, ov)
    # icons (alpha for the "today" panel), then the arrow on top like the game
    for (name, true), pos, a in zip(NPCS, placed, alphas):
        im, m = cut[name]
        if a < 1:
            m = m.point(lambda v: int(v * a))
        img.paste(im, (int(cx + pos[0] * S - im.size[0] / 2), int(cy + pos[1] * S - im.size[1] / 2)), m)
    arrow(ImageDraw.Draw(img), cx, cy)
    img = img.convert('RGB')
    box = ((C[0] - 75) * S, (C[1] - 75) * S, (C[0] + 75) * S, (C[1] + 75) * S)
    hi = img.crop(box)
    return hi.resize((150, 150), Image.LANCZOS), hi.resize((450, 450), Image.LANCZOS)

T = [t for _, t in NPCS]
# A/B: pushed straight away from what they cover, just far enough
PUSH = [(37, -21), (42, 17), (-20, -23), (6, 28), (-42, 40), (64, -18)]
# C: a fan around your arrow (icons on a ring, in order of their angle)
FAN = [(28, -26), (34, 22), (-28, -20), (-6, 32), (-42, 40), (64, -18)]

if OUT:
  rows = [
      ("Today (1.17.0): icons fade to 40% on the \"?\", 30% under you", T, False, False,
       [0.4, 0.4, 0.3, 0.3, 1, 1]),
      ("A. Move aside + thin line + dot where they stand (my pick)", PUSH, True, True, [1] * 6),
      ("B. Move aside + thin line, no dot", PUSH, False, True, [1] * 6),
      ("C. Fan out around you + lines + dots", FAN, True, True, [1] * 6),
      ("D. Move aside, dot only (no line)", PUSH, True, False, [1] * 6),
  ]
  BG, GOLD_T, DIM = (14, 20, 36), (255, 176, 0), (200, 205, 215)
  ft = ImageFont.truetype(FONT.replace('Bold', 'SemiBold'), 22)
  fl = ImageFont.truetype(FONT.replace('Bold', 'Regular'), 17)
  W, RH = 700, 500
  out = Image.new('RGB', (W, 70 + RH * len(rows)), BG)
  d = ImageDraw.Draw(out)
  d.text((20, 18), "Minimap: icons step off the \"?\" and your arrow", font=ft, fill=GOLD_T)
  y = 70
  for title, placed, dots, lines, alphas in rows:
      one, three = render(placed, dots, lines, alphas)
      d.text((20, y), title, font=fl, fill=DIM)
      d.text((20, y + 30), "actual size", font=fl, fill=(130, 140, 160))
      out.paste(one, (20, y + 56))
      d.text((200, y + 30), "3x", font=fl, fill=(130, 140, 160))
      out.paste(three, (200, y + 56))
      y += RH
  out.save(OUT)
  print('ok', out.size)
