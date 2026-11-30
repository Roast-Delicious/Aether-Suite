# Minimap mail icon, flat (user, Nov 30 08:05): larger, flat art, in place of
# Blizzard's envelope left of the zone pill. Built on the user's 08:05
# screenshot (1.5 px per UI unit there; pill 20 units = 30 px).
from PIL import Image, ImageDraw, ImageFont
SRC = '/mnt/user-data/uploads/ad110b3d-image.png'
FONT = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-Bold.ttf'
GOLD, NAVY, BLUE, INK = (255, 176, 0), (19, 38, 70), (77, 166, 255), (10, 16, 30)
S = 8                                  # supersample
PILL_X, PILL_T, PILL_B = 109, 90, 119   # zone pill's left edge, top, bottom
MID = (PILL_T + PILL_B) / 2

base = Image.open(SRC).convert('RGB')
clean = base.copy()                     # paint over Blizzard's envelope with the wood to its left
clean.paste(base.crop((2, 84, 52, 124)), (52, 84))
clean.paste(base.crop((2, 84, 8, 124)), (100, 84))

def layer(w, h):
    return Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
def down(im, w, h):
    return im.resize((w, h), Image.LANCZOS)

def envelope(d, x, y, w, h, body, flap, line=None, lw=1.6, outline_only=False):
    """Flat envelope in a w x h box (supersampled units)."""
    r = h * 0.14
    if outline_only:
        d.rounded_rectangle((x, y, x + w, y + h), r, outline=body, width=int(lw * S))
        d.line((x + lw * S, y + lw * S, x + w / 2, y + h * 0.58, x + w - lw * S, y + lw * S), fill=body, width=int(lw * S), joint="curve")
        return
    d.rounded_rectangle((x, y, x + w, y + h), r, fill=body)
    # back flap lines (bottom corners to the middle) and the top flap
    if line:
        d.line((x + r * 0.4, y + h - r * 0.4, x + w * 0.40, y + h * 0.52), fill=line, width=int(lw * S))
        d.line((x + w - r * 0.4, y + h - r * 0.4, x + w * 0.60, y + h * 0.52), fill=line, width=int(lw * S))
    d.polygon([(x + r * 0.3, y + r * 0.3), (x + w - r * 0.3, y + r * 0.3), (x + w / 2, y + h * 0.60)], fill=flap)

def opt_a(im):   # gold envelope, navy fold lines, no backing (larger)
    w, h = 44, 30
    L = layer(w, h); d = ImageDraw.Draw(L)
    envelope(d, 0, 0, w * S - 1, h * S - 1, GOLD, (214, 140, 0), line=INK + (200,), lw=1.4)
    im.paste(down(L, w, h), (PILL_X - w - 6, int(MID - h / 2)), down(L, w, h))
def backed(im, shape):
    W = 50 if shape == "pill" else 36; H = 30 if shape == "pill" else 36
    L = layer(W, H); d = ImageDraw.Draw(L)
    box = (0, 0, W * S - 1, H * S - 1)
    if shape == "pill": d.rounded_rectangle(box, H * S / 2, fill=NAVY, outline=BLUE, width=int(1.5 * S))
    else: d.ellipse(box, fill=NAVY, outline=BLUE, width=int(1.5 * S))
    ew, eh = (30, 20) if shape == "pill" else (24, 16)
    envelope(d, (W - ew) / 2 * S, (H - eh) / 2 * S, ew * S, eh * S, GOLD, (214, 140, 0), line=INK + (200,), lw=1.1)
    im.paste(down(L, W, H), (PILL_X - W - 5, int(MID - H / 2 + 0.5)), down(L, W, H))
def opt_b(im): backed(im, "pill")
def opt_c(im): backed(im, "disc")
def opt_d(im):   # Aether-blue line art, gold seal dot
    w, h = 44, 30
    L = layer(w, h); d = ImageDraw.Draw(L)
    envelope(d, 1.5 * S, 1.5 * S, (w - 3) * S, (h - 3) * S, BLUE, None, lw=2.2, outline_only=True)
    cx, cy, r = w / 2 * S, h * 0.58 * S, 3.6 * S
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GOLD)
    im.paste(down(L, w, h), (PILL_X - w - 6, int(MID - h / 2)), down(L, w, h))

OPTS = [("A  Gold envelope, no backing", opt_a), ("B  Gold envelope in a small pill", opt_b),
        ("C  Gold envelope in a disc", opt_c), ("D  Blue line envelope, gold seal", opt_d)]
lab = ImageFont.truetype(FONT, 18)
crop = (0, 40, 366, 144); Z = 3
cw, ch = crop[2] - crop[0], crop[3] - crop[1]
zc = (40, 80, 200, 128); zw, zh = (zc[2] - zc[0]) * Z, (zc[3] - zc[1]) * Z
rows = [("Now", None)] + OPTS
sheet = Image.new('RGB', (cw + zw + 60, len(rows) * (zh + 44) + 50), (24, 26, 32))
sd = ImageDraw.Draw(sheet)
sd.text((20, 12), "Mail icon: actual size (left), 3x zoom (right)", font=lab, fill=(230, 232, 238))
y = 46
for name, fn in rows:
    im = base.copy() if fn is None else clean.copy()
    if fn: fn(im); im.save('out_mail_%s.png' % name[0])
    sd.text((20, y), name, font=lab, fill=(230, 232, 238))
    sheet.paste(im.crop(crop), (20, y + 26))
    sheet.paste(im.crop(zc).resize((zw, zh), Image.LANCZOS), (cw + 40, y + 26))
    y += max(ch, zh) + 44
sheet.save('out_mail_options.png')
