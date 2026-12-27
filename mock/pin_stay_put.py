# Minimap: your main NPC pins stay on their spots (user Dec 27 02:38: "the
# primary npc spots hanging out with lead lines for no apparent reason").
# python3 pin_stay_put.py <his 02:36 Crossroads shot> <out.png>
import sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
shot, out = sys.argv[1], sys.argv[2]
im = Image.open(shot).convert('RGB'); K = im.size[0] / 2419
X0, Y0, X1, Y1 = 2130, 130, 2340, 320              # in 2419-wide units; c() takes 7x of these
box = [round(v * K) for v in (X0, Y0, X1, Y1)]
src = im.crop(box); S = 4
def c(x, y): return x / 7 * K, y / 7 * K             # 7x crop coords -> native px
R = 9.6                                              # a pin's radius, native px
PINS = dict(barg=(748, 373), tari=(940, 397), fly=(576, 806), stable=(815, 525))
DOTS = dict(barg=(775, 608), tari=(787, 635), fly=(710, 708))
big = src.resize((src.width * S, src.height * S), Image.LANCZOS)
def sprite(name):
    x, y = c(*PINS[name]); r = R * S
    s = big.crop([round(x * S - r), round(y * S - r), round(x * S + r), round(y * S + r)]).convert('RGBA')
    m = Image.new('L', (s.width * 4, s.height * 4), 0)
    ImageDraw.Draw(m).ellipse([2, 2, m.width - 3, m.height - 3], fill=255)
    s.putalpha(m.resize(s.size, Image.LANCZOS)); return s
SP = {n: sprite(n) for n in PINS}
# clean map: take the moved pins, their lines and dots out
a = np.array(src); mask = np.zeros(a.shape[:2], np.uint8)
for n in ('barg', 'tari', 'fly'):
    p, d = c(*PINS[n]), c(*DOTS[n])
    cv2.circle(mask, (round(p[0]), round(p[1])), 13, 255, -1)
    far = c(*DOTS[n]) if n == 'fly' else c(*((768, 480) if n == 'barg' else (872, 480)))
    cv2.line(mask, tuple(int(round(v)) for v in p), tuple(int(round(v)) for v in far), 255, 6)
    cv2.circle(mask, (round(d[0]), round(d[1])), 3, 255, -1)
for q in ((768, 560), (790, 585)): cv2.circle(mask, tuple(int(round(v)) for v in c(*q)), 2, 255, -1)
b3 = np.zeros_like(mask); q = c(630, 403); cv2.circle(b3, (round(q[0]), round(q[1])), 9, 255, -1)   # the other pile's count stays
q = c(567, 360); cv2.circle(b3, (round(q[0]), round(q[1])), 11, 255, -1)
mask[(b3 > 0)] = 0
blk = cv2.inpaint(a, cv2.bitwise_or(mask, b3), 3, cv2.INPAINT_TELEA); blk[b3 > 0] = a[b3 > 0]
clean = Image.fromarray(blk).resize(big.size, Image.LANCZOS)
F = lambda s: ImageFont.truetype('/home/claude/brand/AetherHub/Media/' + FN, s)
import glob, os
FN = os.path.relpath(sorted(glob.glob('/home/claude/brand/AetherHub/**/*Bold*.ttf', recursive=True))[0], '/home/claude/brand/AetherHub/Media')
def put(img, name, at, alpha):
    s = SP[name].copy(); s.putalpha(s.getchannel('A').point(lambda v: int(v * alpha)))
    x, y = c(*at); img.paste(s, (round(x * S - s.width / 2), round(y * S - s.height / 2)), s)
def pile(img, at, alpha):
    ov = Image.new('RGBA', img.size); d = ImageDraw.Draw(ov); x, y = [v * S for v in c(*at)]; r = R * S
    for k in (2, 1):
        o = k * 2 * 1.49 * S
        d.ellipse([x - r - o, y - r - o, x + r - o, y + r - o], fill=(13, 18, 31, 255), outline=(77, 166, 255, 255), width=8)
    s = SP['barg']; ov.paste(s, (round(x - s.width / 2), round(y - s.height / 2)), s)
    b = 5.25 * 1.49 * S; bx, by = x + r * .76, y + r * .76
    d.ellipse([bx - b, by - b, bx + b, by + b], fill=(20, 33, 79, 255), outline=(77, 166, 255, 255), width=5)
    d.text((bx, by), '2', font=F(int(8.5 * 1.49 * S)), fill='white', anchor='mm')
    ov.putalpha(ov.getchannel('A').point(lambda v: int(v * alpha))); img.paste(ov, (0, 0), ov)
def fixed(af, ap):
    i = clean.copy(); pile(i, (781, 622), ap); put(i, 'fly', (754, 712), af); return i
panels = [('TODAY', '3 lines, pins pushed away', big), ('A', 'On their spots, all fade near you', fixed(.35, .35)),
          ('B  (my pick)', 'Main NPCs stay bright, others fade', fixed(.8, .35))]
w, h = big.size; g = 24; top = 120
sheet = Image.new('RGB', (w * 3 + g * 4, h + top + g), (19, 40, 74)); d = ImageDraw.Draw(sheet)
for k, (t, sub, p) in enumerate(panels):
    x = g + k * (w + g)
    d.text((x, 18), t, font=F(44), fill=(255, 176, 0)); d.text((x, 72), sub, font=F(30), fill='white')
    sheet.paste(p, (x, top))
    n = p.resize(src.size, Image.LANCZOS).crop((60, 30, 170, 150)); sheet.paste(n, (x + w - n.width - 6, top + h - n.height - 6))
    d.rectangle([x + w - n.width - 7, top + h - n.height - 7, x + w - 6, top + h - 6], outline=(77, 166, 255), width=2)
sheet.save(out)
