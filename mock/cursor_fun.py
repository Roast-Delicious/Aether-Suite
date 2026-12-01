# Fun cursor in the Aether colors (user, Dec 1 03:24). Addons can't swap the
# pointer itself over the 3D world (only over windows), so each option
# decorates around the real pointer. The pointer here is a plain stand-in arrow.
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC = '/mnt/user-data/uploads/952faccb-image.png'
GOLD, BLUE, NAVY = (255, 176, 0), (77, 166, 255), (19, 40, 74)
SS = 4
bg = Image.open(SRC).convert('RGBA').crop((700, 900, 1060, 1260))     # cobblestones
W = bg.size[0]; CX, CY = W // 2, W // 2

def layer(): 
    L = Image.new('RGBA', (W * SS, W * SS), (0, 0, 0, 0)); return L, ImageDraw.Draw(L)
def down(L): return L.resize((W, W), Image.LANCZOS)
def arrow(im, x, y):
    L, d = layer()
    pts = [(0, 0), (0, 26), (7, 19), (12, 30), (17, 28), (12, 17), (21, 17)]
    d.polygon([((x + px) * SS, (y + py) * SS) for px, py in pts], fill=(250, 250, 250, 255), outline=(20, 20, 20, 255), width=SS)
    return Image.alpha_composite(im, down(L))
def ring(d, r, col, w, a=255): d.ellipse(((CX - r) * SS, (CY - r) * SS, (CX + r) * SS, (CY + r) * SS), outline=col + (a,), width=int(w * SS))
def glow(im, r, col, a):
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.ellipse((CX - r, CY - r, CX + r, CY + r), fill=col + (a,))
    return Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(r / 2.2)))

def opt_a(im):   # gold ring with a navy outline
    L, d = layer(); ring(d, 19, NAVY, 5); ring(d, 18, GOLD, 2.4)
    return arrow(Image.alpha_composite(im, down(L)), CX, CY)
def opt_b(im):   # the Aether orbit: a tilted blue ellipse with a gold "moon" riding it
    L, d = layer()
    o = Image.new('RGBA', (W * SS, W * SS), (0, 0, 0, 0)); od = ImageDraw.Draw(o)
    od.ellipse(((CX - 26) * SS, (CY - 10) * SS, (CX + 26) * SS, (CY + 10) * SS), outline=NAVY + (255,), width=5 * SS)
    od.ellipse(((CX - 26) * SS, (CY - 10) * SS, (CX + 26) * SS, (CY + 10) * SS), outline=BLUE + (255,), width=3 * SS)
    t = math.radians(35); mx, my = CX + 26 * math.cos(t), CY + 10 * math.sin(t)
    od.ellipse(((mx - 4.5) * SS, (my - 4.5) * SS, (mx + 4.5) * SS, (my + 4.5) * SS), fill=GOLD + (255,), outline=NAVY + (255,), width=SS)
    o = o.rotate(-22, resample=Image.BICUBIC, center=(CX * SS, CY * SS))
    return arrow(Image.alpha_composite(im, down(o)), CX, CY)
def opt_c(im):   # a trail of small gold chevrons while you move (fading)
    L, d = layer()
    for i in range(5):
        k = i + 1; x, y = CX - 16 * k, CY + 9 * k; a = int(230 * (1 - i / 5.5)); s = 6.5 - i * 0.7
        ang = math.atan2(-9, 16)
        pts = [(-s, -s), (0, 0), (-s, s)]
        rot = [((x + px * math.cos(ang) - py * math.sin(ang)) * SS, (y + px * math.sin(ang) + py * math.cos(ang)) * SS) for px, py in pts]
        d.line(rot, fill=NAVY + (a,), width=int(4.5 * SS), joint='curve')
        d.line(rot, fill=GOLD + (a,), width=int(2.4 * SS), joint='curve')
    return arrow(Image.alpha_composite(im, down(L)), CX, CY)
def opt_d(im):   # soft glow under the pointer: blue, with a gold core
    im = glow(im, 26, BLUE, 150); im = glow(im, 10, GOLD, 200)
    return arrow(im, CX, CY)
def opt_e(im):   # a reticle for camera turning: gold dot, four blue ticks
    L, d = layer()
    d.ellipse(((CX - 3) * SS, (CY - 3) * SS, (CX + 3) * SS, (CY + 3) * SS), fill=GOLD + (255,), outline=NAVY + (255,), width=SS)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        a, b = 9, 18
        d.line(((CX + dx * a) * SS, (CY + dy * a) * SS, (CX + dx * b) * SS, (CY + dy * b) * SS), fill=NAVY + (255,), width=5 * SS)
        d.line(((CX + dx * a) * SS, (CY + dy * a) * SS, (CX + dx * b) * SS, (CY + dy * b) * SS), fill=BLUE + (255,), width=3 * SS)
    ring(d, 22, NAVY, 3, 160); ring(d, 22, GOLD, 1.4, 200)
    return Image.alpha_composite(im, down(L))
OPTS = [('Today', lambda im: arrow(im, CX, CY)), ('A  Gold ring', opt_a), ('B  Aether orbit', opt_b),
        ('C  Chevron trail', opt_c), ('D  Soft glow', opt_d), ('E  Camera reticle', opt_e)]
f = ImageFont.truetype('../AetherHub/Media/Fonts/FiraSans-SemiBold.ttf', 22)
Z = 2
tiles = [(n, fn(bg.copy())) for n, fn in OPTS]
sheet = Image.new('RGB', (W * Z * 3, (W * Z + 40) * 2), (14, 16, 22)); d = ImageDraw.Draw(sheet)
for i, (n, im) in enumerate(tiles):
    x, y = (i % 3) * W * Z, (i // 3) * (W * Z + 40)
    sheet.paste(im.resize((W * Z, W * Z), Image.LANCZOS).convert('RGB'), (x, y + 40)); d.text((x + 12, y + 8), n, font=f, fill=GOLD)
sheet.save('out_cursor_zoom.png')
row = Image.new('RGB', (W * 6, W + 34), (14, 16, 22)); d = ImageDraw.Draw(row)
f2 = ImageFont.truetype('../AetherHub/Media/Fonts/FiraSans-SemiBold.ttf', 18)
for i, (n, im) in enumerate(tiles):
    row.paste(im.convert('RGB'), (i * W, 34)); d.text((i * W + 8, 6), n, font=f2, fill=GOLD)
row.save('out_cursor_actual.png')
print('ok')
