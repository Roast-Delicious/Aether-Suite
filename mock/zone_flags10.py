# The small war banners read as mini shields (user Dec 23 04:42-04:43 asked
# three times what the two kinds mean). On the user's full-map shot: a plain
# flag on a pole for zones without quests (A), and A without the outgrown
# zones (B).   python3 mock/zone_flags10.py <shot.png> <out.png>
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import zone_banner9 as B, quest_shield8 as S
from zone_axes6 import GRAY, GREEN, GOLD, RED, FONT
U = S.U
def flag(col, horde=False):
    s, c = B.surf(96, 96); P = B.FILL[col]
    c.rectangle(25, 14, 6, 74); B.ink(c, B.lin(25, 0, 31, 0, ((0, (.72, .50, .30)), (1, (.36, .22, .12)))), 4)
    c.arc(28, 12, 6, 0, 7); B.ink(c, B.AG if not horde else (.62, .62, .68), 4)
    B.pts(c, [(33, 19), (50, 14, 62, 26, 82, 20), (75, 36), (82, 53), (62, 59, 50, 47, 33, 52)])
    B.ink(c, B.lin(33, 0, 82, 0, ((0, B.mul(P, .72)), (.35, B.mix(P, (1, 1, 1), .14)), (.65, B.mul(P, .86)), (1, P))), 4.5)
    return B.done(s)
if __name__ == "__main__":
    shot = Image.open(sys.argv[1]).convert('RGB'); k = shot.width / 2419
    P = [(1066, 406, GRAY), (1031, 531, GRAY), (1316, 873, GRAY), (1124, 1095, GRAY), (1276, 1107, GRAY), (1036, 1184, GRAY), (1217, 431, RED), (1378, 411, RED),
         (1323, 536, RED), (1199, 960, RED), (1217, 1029, RED), (1238, 1192, RED), (1288, 1251, RED), (1373, 1034, GOLD)]
    a = np.asarray(shot); m = np.zeros(a.shape[:2], np.uint8)
    for x, y, c in P:
        n = round((26 if c == GRAY else 32) * U); o = (np.asarray(S.fit(B.banner(c, False), n, n))[..., 3] > 10).astype(np.uint8) * 255
        o = cv2.dilate(cv2.copyMakeBorder(o, 4, 4, 4, 4, cv2.BORDER_CONSTANT), np.ones((5, 5), np.uint8)); x0, y0 = round(x * k - n / 2) - 4, round(y * k - n / 2) - 4; m[y0:y0 + o.shape[0], x0:x0 + o.shape[1]] |= o
    clean = Image.fromarray(cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA)).convert('RGBA'); clean.paste(shot.crop([round(v * k) for v in (1328, 1010, 1362, 1052)]), (round(1328 * k), round(1010 * k)))
    T = {c: flag(c) for c in (GRAY, GREEN, GOLD, RED)}
    def put(gray):
        p = clean.copy()
        for x, y, c in P:
            if c == GRAY and not gray: continue
            n = round((22 if c == GRAY else 28) * U); im = S.fit(T[c], n, n)
            if c == GRAY: im.putalpha(im.getchannel('A').point(lambda v: int(v * .65)))
            p.alpha_composite(im, (round(x * k - n / 2), round(y * k - n / 2)))
        return p.convert('RGB')
    box = [round(v * k) for v in (920, 340, 1520, 1420)]; bw, bh = box[2] - box[0], box[3] - box[1]; G = 16
    f = ImageFont.truetype(FONT, 28); I = Image.new('RGB', (3 * bw + 4 * G, bh + 70), (11, 14, 22)); d = ImageDraw.Draw(I)
    for i, (t, im) in enumerate((("Now", shot), ("A  Plain flags", put(True)), ("B  Plain flags, outgrown zones hidden", put(False)))):
        d.text((G + i * (bw + G), 14), t, font=f, fill=(255, 176, 0)); I.paste(im.crop(box), (G + i * (bw + G), 56))
    I.save(sys.argv[2])
