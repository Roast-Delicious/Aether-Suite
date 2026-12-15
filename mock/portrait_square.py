# 3D portraits show square edges (user Dec 15 14:04: "square frames still
# visible in character portraits ghost mode, warlock pet frames"). The model
# is a square (S/sqrt2) and the rim's hole (S - 16) is wider than it, so a
# model that fills its square (a ghost's glow, a warlock pet's effects) shows
# its edges. Player crest S = 80, drawn 5x.
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import math
K = 5; S = 80
SHOT = Image.open('/mnt/user-data/uploads/37af2cb1-image.png').convert('RGBA')
GLOW = SHOT.crop((150, 128, 222, 200))          # the ghost's glow
BLUE = (77, 179, 255); GOLD = (255, 176, 0); DARK = (8, 10, 16)
FD = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-'
def crest(kind):
    W = (S + 40) * K
    im = Image.new('RGBA', (W, W), (24, 30, 38, 255))
    c = W / 2; R = S / 2 * K
    d = ImageDraw.Draw(im)
    side = S / math.sqrt(2) * K
    inner = (S - 14) * K
    hole = (S - 16) * K if kind == 'now' else side - 2 * K
    # model square, glow filling it
    m = GLOW.resize((int(side), int(side)), Image.LANCZOS)
    im.alpha_composite(m, (int(c - side / 2), int(c - side / 2)))
    # rim: dark disc with a hole
    rim = Image.new('RGBA', (W, W), (0, 0, 0, 0)); dr = ImageDraw.Draw(rim)
    dr.ellipse([c - R, c - R, c + R, c + R], fill=DARK + (255,))
    dr.ellipse([c - hole / 2, c - hole / 2, c + hole / 2, c + hole / 2], fill=(0, 0, 0, 0))
    im.alpha_composite(rim)
    d = ImageDraw.Draw(im)
    d.ellipse([c - R, c - R, c + R, c + R], outline=BLUE + (255,), width=int(1.6 * K))
    g = inner if kind != 'hug' else hole + 2 * K
    d.ellipse([c - g / 2, c - g / 2, c + g / 2, c + g / 2], outline=GOLD + (255,), width=int(1.2 * K))
    return im.resize((W // 2, W // 2), Image.LANCZOS)
def cap(im, t1, t2):
    out = Image.new('RGBA', (im.width, im.height + 80), (16, 18, 24, 255)); d = ImageDraw.Draw(out)
    d.text((12, 8), t1, font=ImageFont.truetype(FD + 'SemiBold.ttf', 24), fill=GOLD)
    d.text((12, 40), t2, font=ImageFont.truetype(FD + 'Regular.ttf', 16), fill=(200, 205, 215))
    out.alpha_composite(im, (0, 80)); return out
ps = [cap(crest('now'), "Now", "The square's edges show inside the ring"),
      cap(crest('small'), "A: smaller opening", "The rim covers the square;\nthe face sits a little in from the gold ring"),
      cap(crest('hug'), "B: gold ring moves in", "Same opening, the gold ring\nhugs the face (3D portraits only)")]
out = Image.new('RGBA', (sum(p.width for p in ps) + 40, ps[0].height + 20), (10, 11, 14, 255)); x = 10
for p in ps: out.alpha_composite(p, (x, 10)); x += p.width + 10
out.convert('RGB').save('/home/claude/mk/portrait_square.png'); print(out.size)
