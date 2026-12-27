# Our own player arrow above the minimap pins (user Dec 27 03:15: "can't see
# the player ... can the player arrow be modified at all?"). It can't be in
# Forever (no Minimap:SetPlayerTexture), so this one is laid over the game's.
# python3 player_arrow.py <his 03:15 Ratchet shot> <out.png>
import sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
shot, out = sys.argv[1], sys.argv[2]
im = Image.open(shot).convert('RGB'); K = im.size[0] / 2419
box = [round(v * K) for v in (2168, 150, 2312, 294)]; CX, CY = 2239.5 * K - box[0], 222 * K - box[1]
src = im.crop(box); S = 5
U = 1.41 * K                                   # native px per UI unit
FACE = math.radians(205)                       # facing south-southwest, into the inn (a guess: his arrow is hidden)
def arrow(style, px):                          # pointing up, px = length
    n = 512; a = Image.new('RGBA', (n, n)); d = ImageDraw.Draw(a)
    tip, l, r, notch = (256, 40), (112, 452), (400, 452), (256, 366)
    left, right, edge = {'silver': ((246, 248, 252), (168, 176, 190), (14, 22, 44)),
                         'blue': ((150, 205, 255), (52, 128, 225), (12, 24, 54)),
                         'gold': ((255, 208, 92), (232, 146, 0), (19, 40, 74))}[style]
    pts = [tip, r, notch, l]
    d.line(pts + [tip, r], fill=edge + (255,), width=58, joint='curve')
    for p in pts: d.ellipse([p[0] - 29, p[1] - 29, p[0] + 29, p[1] + 29], fill=edge + (255,))
    d.polygon([tip, notch, l], fill=left + (255,)); d.polygon([tip, r, notch], fill=right + (255,))
    k = px / 470; return a.rotate(-math.degrees(FACE), Image.BICUBIC).resize((round(n * k), round(n * k)), Image.LANCZOS)
def scene(style):
    big = src.resize((src.width * S, src.height * S), Image.LANCZOS)
    if style:
        a = arrow(style, 15 * U * S); x, y = CX * S - a.width / 2, CY * S - a.height / 2
        sh = Image.new('RGBA', a.size); sh.putalpha(a.getchannel('A').point(lambda v: v * 6 // 10)); sh = sh.filter(ImageFilter.GaussianBlur(5))
        big.paste(sh, (round(x), round(y + 4)), sh); big.paste(a, (round(x), round(y)), a)
    return big
F = lambda s: ImageFont.truetype('/home/claude/brand/AetherHub/Media/Fonts/FiraSans-Bold.ttf', s)
P = [('NOW', 'Your arrow is under 3 pins', None), ('A  (my pick)', 'Silver, close to the game\'s', 'silver'), ('B', 'Aether blue', 'blue'), ('C', 'Aether gold', 'gold')]
w, h = src.width * S, src.height * S; g = 24; top = 120
sh = Image.new('RGB', (w * 4 + g * 5, h + top + g), (19, 40, 74)); d = ImageDraw.Draw(sh)
for k, (t, sub, st) in enumerate(P):
    x = g + k * (w + g); s = scene(st)
    d.text((x, 16), t, font=F(46), fill=(255, 176, 0)); d.text((x, 72), sub, font=F(31), fill='white'); sh.paste(s, (x, top))
    n = s.resize(src.size, Image.LANCZOS); sh.paste(n, (x + w - n.width - 6, top + h - n.height - 6))
    d.rectangle([x + w - n.width - 7, top + h - n.height - 7, x + w - 6, top + h - 6], outline=(77, 166, 255), width=2)
sh.save(out)
