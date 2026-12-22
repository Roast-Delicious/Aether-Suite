# The whole medallion set in option 2 (Dec 22 13:59, before building): the 9
# class glyphs and the 3 happiness faces from tools/gen_medal_art.py, tinted as
# the game would, zoomed; then in place on the 13:40 screenshot, centred on the
# ring and 15% smaller (placement B).
#   python3 mock/medal_set.py <shot> <outdir>
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import gen_medal_art as G
SHOT, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
FT = ImageFont.truetype(os.path.join(HERE, '..', 'AetherHub', 'Media', 'Fonts', 'FiraSans-Bold.ttf'), 22)
GOLD = (1.0, 0.69, 0.0);   # the frames' GOLD
BLUE = (0.30, 0.65, 1.0); RED = (0.90, 0.20, 0.20); DARK = (0.07, 0.07, 0.09)
A = G.make()

def tint(im, col):
    a = np.asarray(im).astype(float) / 255
    return np.dstack([a[..., :3] * col, a[..., 3:]]) if col else a
def stack(layers):
    out = np.zeros((G.N, G.N, 4))
    for l in layers:
        a = l[..., 3:]; out[..., :3] = out[..., :3] * (1 - a) + l[..., :3] * a; out[..., 3:] = out[..., 3:] + a * (1 - out[..., 3:])
    return Image.fromarray((out * 255).clip(0, 255).astype(np.uint8), 'RGBA')
def medal(cls):
    return stack([tint(A['medal_shadow'], (0, 0, 0)), tint(A['medal_rim'], GOLD), tint(A['medal_face'], None),
                  tint(A['medal_glyphshadow_' + cls], (0, 0, 0)), tint(A['class_' + cls], GOLD)])
def face(mood):
    col = dict(happy=GOLD, neutral=BLUE, sad=RED)[mood]
    return stack([tint(A['medal_shadow'], (0, 0, 0)), tint(A['medal_rim'], GOLD), tint(A['face_disc'], col),
                  tint(A['face_' + mood], DARK), tint(A['face_gloss'], (1, 1, 1))])

classes = ['druid', 'hunter', 'mage', 'paladin', 'priest', 'rogue', 'shaman', 'warlock', 'warrior']
items = [(c.capitalize(), medal(c)) for c in classes] + [("Happy", face('happy')), ("Content", face('neutral')), ("Unhappy", face('sad'))]
cell = 150
grid = Image.new('RGB', (6 * cell, 2 * (cell + 30)), (32, 36, 44)); d = ImageDraw.Draw(grid)
for k, (t, im) in enumerate(items):
    x, y = (k % 6) * cell, (k // 6) * (cell + 30)
    grid.paste(im.resize((128, 128), Image.LANCZOS), (x + 11, y + 6), im.resize((128, 128), Image.LANCZOS))
    d.text((x + cell // 2, y + 146), t, font=FT, fill=(250, 214, 110), anchor='mm')
# in place, on the ring, 15% smaller (placement B)
shot = Image.open(SHOT).convert('RGB'); a = np.asarray(shot).copy()
sys.path.insert(0, HERE)
import importlib.util
spec = importlib.util.spec_from_file_location('mor', os.path.join(HERE, 'medal_on_ring.py'))
src = open(os.path.join(HERE, 'medal_on_ring.py')).read().split('\ndef variant')[0]   # CRESTS + move() only
ns = {'__file__': os.path.join(HERE, 'medal_on_ring.py')}; sys_argv = sys.argv; sys.argv = ['x', SHOT, OUT]
exec(src, ns); sys.argv = sys_argv
# Dec 22 14:08: the class medallions on the ring's other (outer) side, 15%
# larger than B (0.85 x 1.15, about today's size); the pet's face stays on
# the bar side of the ring, at B's size
for crest, kind in zip(ns['CRESTS'], ['hunter', 'hunter', 'happy', 'hunter']):
    (cx, cy), rf, ro, (mx, my), r, side = crest
    tmp = a.copy(); ns['move'](tmp, ((cx, cy), rf, ro, (mx, my), r + 3.5, side), 0.01)   # takes the old one away, its dark backing too
    dist = (rf + ro) / 2
    if kind == 'happy': nx = cx + side * dist; dia = 2 * r * 0.85 + 2
    else: nx = cx - side * dist; dia = 2 * r * 0.85 * 1.15 + 2
    new = (face('happy') if kind == 'happy' else medal('hunter')).resize((int(round(dia)),) * 2, Image.LANCZOS)
    im = Image.fromarray(tmp); im.paste(new, (int(round(nx - new.width / 2)), int(round(my - new.height / 2))), new)
    a = np.asarray(im).copy()
placed = Image.fromarray(a)
real = placed.crop((870, 1150, 1690, 1390))
zoom = placed.crop((860, 1150, 1060, 1380)).resize((400, 460), Image.LANCZOS)
zoom2 = placed.crop((1495, 1150, 1695, 1380)).resize((400, 460), Image.LANCZOS)
W = max(grid.width, real.width + 20 + 0)
sheet = Image.new('RGB', (max(grid.width, zoom.width * 2 + 20, real.width), 40 + grid.height + 50 + real.height + 20 + zoom.height + 10), (14, 16, 20))
dd = ImageDraw.Draw(sheet)
dd.text((10, 8), "The set: 9 class glyphs, 3 happiness faces (128 px)", font=FT, fill=(250, 214, 110))
sheet.paste(grid, (0, 40)); y = 40 + grid.height + 10
dd.text((10, y + 8), "In place: class on the ring's outer side (15% larger than B); pet's face on the bar side", font=FT, fill=(250, 214, 110))
sheet.paste(real, (0, y + 40)); y += 40 + real.height + 20
sheet.paste(zoom, (0, y)); sheet.paste(zoom2, (zoom.width + 20, y))
sheet.save(os.path.join(OUT, 'medal_set.png')); print('ok', sheet.size)
