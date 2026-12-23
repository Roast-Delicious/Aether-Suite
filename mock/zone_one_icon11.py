# One icon for every zone (user Dec 23 04:44: "the big shield already has a
# flag. Why are we using two icons when we could use one?"). The shipped
# shield everywhere, its numbers empty where there are no quests.
#   1  the same size everywhere      2  smaller where there are no quests, and
#      nothing on outgrown zones without quests
#   python3 mock/zone_one_icon11.py <full-map shot.png> <out.png>
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import zone_banner9 as B, quest_shield8 as S
from zone_axes6 import GRAY, GREEN, GOLD, RED, FONT
U = S.U; M = os.path.join(H, '..', 'AetherHub', 'Media'); NAME = {GRAY: 'gray', RED: 'red', GOLD: 'gold'}
shot = Image.open(sys.argv[1]).convert('RGB'); k = shot.width / 2419
P = [(1066, 406, GRAY), (1031, 531, GRAY), (1316, 873, GRAY), (1124, 1095, GRAY), (1276, 1107, GRAY), (1036, 1184, GRAY), (1217, 431, RED), (1378, 411, RED),
     (1323, 536, RED), (1199, 960, RED), (1217, 1029, RED), (1238, 1192, RED), (1288, 1251, RED), (1373, 1034, GOLD)]
Q = [(1149, 505), (1144, 580), (1272, 620), (1260, 752), (1185, 831), (1145, 874), (1312, 945), (1060, 1057), (1143, 1180), (1318, 1166), (1170, 1341)]
a = np.asarray(shot); m = np.zeros(a.shape[:2], np.uint8)
for x, y, c in P:
    n = round((26 if c == GRAY else 32) * U); o = (np.asarray(S.fit(B.banner(c, False), n, n))[..., 3] > 10).astype(np.uint8) * 255
    o = cv2.dilate(cv2.copyMakeBorder(o, 4, 4, 4, 4, cv2.BORDER_CONSTANT), np.ones((5, 5), np.uint8)); x0, y0 = round(x * k - n / 2) - 4, round(y * k - n / 2) - 4; m[y0:y0 + o.shape[0], x0:x0 + o.shape[1]] |= o
clean = Image.fromarray(cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA)).convert('RGBA'); clean.paste(shot.crop([round(v * k) for v in (1328, 1010, 1362, 1052)]), (round(1328 * k), round(1010 * k)))
def put(size, gray):
    p = clean.copy(); kk = 30 / 73 * U * size
    for x, y, c in sorted(P, key=lambda t: -t[1]):
        if c == GRAY and not gray: continue
        im = S.fit(Image.open(os.path.join(M, 'zm_shield_a_%s.tga' % NAME[c])).convert('RGBA').crop((0, 0, 148, 168)), round(148 * kk), round(168 * kk))
        p.alpha_composite(im, (round(x * k - 74 * kk), round(y * k - 80 * kk)))
    for x, y in Q:                                       # the quest shields stay on top, as shot
        bx = [round((x - 42) * k), round((y - 38) * k), round((x + 42) * k), round((y + 62) * k)]
        w, h = round(148 * 30 / 73 * U), round(168 * 30 / 73 * U); al = S.fit(Image.open(os.path.join(M, 'zm_shield_a_gray.tga')).convert('RGBA').crop((0, 0, 148, 168)), w, h).getchannel('A')
        tl = (round(x * k - w / 2), round(y * k - 68 * 30 / 73 * U)); p.paste(shot.crop((tl[0], tl[1], tl[0] + w, tl[1] + h)), tl, al)
    return p.convert('RGB')
box = [round(v * k) for v in (920, 340, 1520, 1420)]; bw, bh = box[2] - box[0], box[3] - box[1]; G = 16
f = ImageFont.truetype(FONT, 27); I = Image.new('RGB', (3 * bw + 4 * G, bh + 70), (11, 14, 22)); d = ImageDraw.Draw(I)
for i, (t, im) in enumerate((("Now", shot), ("1  One shield, same size", put(1, True)), ("2  One shield, smaller without quests", put(.62, False)))):
    d.text((G + i * (bw + G), 14), t, font=f, fill=(255, 176, 0)); I.paste(im.crop(box), (G + i * (bw + G), 56))
I.save(sys.argv[2])
