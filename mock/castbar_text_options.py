# Where the cast bar's text goes (user Dec 15 16:32: "with the white letters,
# the cast bar is hard to see"). The shipped art (castbar_ingame_preview.py),
# a 20 s channel near its end (Tame Beast in the user's video) and a cast
# 60% in, with the text: A as shipped (on the flame), B above the flame,
# C only the time (the name shows for a moment at the start, then fades).
import numpy as np, sys
sys.argv = ['x']
exec(open('/home/claude/aether-suite/mock/castbar_ingame_preview.py').read().split("rows = [")[0])
from PIL import Image, ImageDraw, ImageFont
FD = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-'
def text(img, s, x, y, size, anchor, col=(255, 255, 255), stroke=2):
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.text((CX + x * U, CY + y * U), s, font=ImageFont.truetype(FD + 'Bold.ttf', int(size * U)), anchor=anchor,
           fill=col, stroke_width=stroke, stroke_fill=(0, 0, 0))
    return np.array(im).astype(np.float32) / 255
END = X0 + W0
def opt(kind, prog, color, name, left, t):
    img = frame(prog, color, t)
    if kind == 'A':
        img = text(img, name, X0 + 4, MID, 11 * 0.8, 'lm'); img = text(img, left, END - 9, MID, 11 * 0.8, 'rm')
    elif kind == 'B':
        img = text(img, name, X0 + 4, TOP - 1.5, 9.5 * 0.8, 'ls', (255, 214, 120)); img = text(img, left, END - 4, TOP - 1.5, 9.5 * 0.8, 'rs', (255, 214, 120))
    else:
        img = text(img, left, END - 4, TOP - 1.5, 9.5 * 0.8, 'rs', (255, 214, 120))
    return img
def cap(img, s):
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))[:, :] if False else Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    out = Image.new('RGB', (im.width, im.height + 40), (16, 18, 24)); d = ImageDraw.Draw(out)
    d.text((10, 8), s, font=ImageFont.truetype(FD + 'SemiBold.ttf', 22), fill=(255, 176, 0)); out.paste(im, (0, 40)); return out
cases = [((0.3, (1, 0.69, 0), 'Tame Strigid Screecher', '5.9', 1.0)), ((0.6, (0.5, 1, 1), 'Frostbolt', '1.0', 2.0))]
labels = {'A': 'A: as now, text on the flame', 'B': 'B: text above the flame, small, gold', 'C': 'C: only the time (name shows briefly at the start)'}
cols = []
for k in 'ABC':
    cols.append([cap(opt(k, *c)[:200], labels[k] if i == 0 else '') for i, c in enumerate(cases)])
W1, H1 = cols[0][0].size
out = Image.new('RGB', (W1 * 3 + 20, H1 * 2 + 10), (10, 11, 14))
for ci, col in enumerate(cols):
    for ri, im in enumerate(col): out.paste(im, (ci * (W1 + 10), ri * (H1 + 10)))
out.save('/home/claude/mk/castbar_text_options.png'); print(out.size)
