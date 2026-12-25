# Ironforge's (and Thunder Bluff's) mist against the yellow city maps (user,
# Dec 25 11:58, "brown on yellow doesn't read very well").
# python3 gate_contrast.py <screenshot> <out dir>
import sys, os
A1 = sys.argv[:]; H1 = os.path.dirname(os.path.realpath(__file__)); G = {'__name__': 'x', '__file__': H1 + '/../tools/gen_gate_art.py'}
sys.argv = ['x', '/tmp']; exec(compile(open(H1 + '/../tools/gen_gate_art.py').read(), 'gen', 'exec'), G)
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
f = lambda s, w='Regular': ImageFont.truetype(H1 + '/../AetherHub/Media/Fonts/FiraSans-%s.ttf' % w, s)
C6, watch = G['C6'], {k: v[6] for k, v in G['C6'].items()}
# light, back mist, front mist, eyes
OPT = [('Now', 'orange mist', None, None),
       ('A', 'black smoke, glowing coals', ((1, .30, .02), (.10, .05, .04), (.24, .13, .10), (1, .80, .30)), ((.55, .26, .06), (.09, .06, .04), (.25, .17, .11), (1, .74, .34))),
       ('B', 'deep red-brown', ((.95, .20, .03), (.26, .05, .02), (.52, .15, .07), (1, .90, .55)), ((.52, .20, .07), (.20, .09, .05), (.42, .22, .13), (1, .78, .40))),
       ('C', 'another color: steel white, turquoise', ((.85, .90, 1), (.42, .47, .55), (.90, .94, 1), (1, .55, .12)), ((.10, .72, .68), (.06, .32, .32), (.42, .86, .80), (1, .80, .35)))]
def draw(key, o, t=1.0):
    z = C6[key]
    if o: C6[key] = (z[0], z[1], *o, watch[key]); old = G['TF6'][key]; G['TF6'][key] = G['tint'](G['FRONT'], o[0])
    g = G['misty'](key, t).astype(np.float32)
    if o: C6[key] = z; G['TF6'][key] = old
    return g
S = cv2.imread(A1[1]).astype(np.float32); GX, GY = [int(v) for v in A1[3:5]]; n = int(A1[5]); mk = np.zeros(S.shape[:2], np.uint8); h = n // 2 + 2; cv2.rectangle(mk, (GX - h, GY - h), (GX + h, GY + h), 255, -1); land = cv2.inpaint(S.astype(np.uint8), mk, 7, cv2.INPAINT_TELEA).astype(np.float32)
def on(b, g, z, x, y): s = cv2.resize(g, (z, z), interpolation=cv2.INTER_AREA); r = b[y:y + z, x:x + z]; r[:] = r * (1 - s[..., 3:] / 255) + s[..., :3]; return b
pil = lambda a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)[..., ::-1]); W = 400; im = Image.new('RGB', (150 + 4 * (W + 14), 70 + 2 * 440 + 70), (22, 25, 31)); d = ImageDraw.Draw(im); d.text((20, 14), 'The two brownish gates on your Ironforge map: actual size, and zoomed in', font=f(28, 'Medium'), fill=(255, 176, 0))
tile = cv2.resize(land[GY - 110:GY - 40, GX + 60:GX + 130], (240, 240), interpolation=cv2.INTER_CUBIC)
for r, key in enumerate(('ironforge', 'thunder')):
    y = 62 + r * 440; d.text((16, y + 180), C6[key][0].replace(' ', '\n'), font=f(23, 'Medium'), fill=(255, 255, 255))
    for i, o in enumerate(OPT):
        x = 150 + i * (W + 14); g = draw(key, o[2 + r]); b = land.copy(); on(b, g, n, GX - n // 2, GY - n // 2); im.paste(pil(b[GY - 90:GY + 90, GX - 105:GX + 295]), (x, y)); b = cv2.resize(tile, (W, 246)); on(b, g, 240, 80, 3); im.paste(pil(b), (x, y + 184))
for i, o in enumerate(OPT): x = 150 + i * (W + 14); d.text((x, 942), o[0], font=f(27, 'Medium'), fill=(255, 255, 255)); d.text((x + 50, 948), o[1] if o[0] != 'Now' else '', font=f(20), fill=(200, 204, 212))
im.save(A1[2] + '/gate_contrast.png')
