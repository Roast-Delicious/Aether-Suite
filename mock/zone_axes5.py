# Zone level axes, take 5 (user Dec 21 09:39: "I like F, but try for a bit
# more high res"). F (runed iron, mock/zone_axes4.py) with more detail
# (hammered iron, a lit spine, rivets, runes cut dark with a white-hot core),
# a 128 px texture (was 64) made by area-averaging a 768 px drawing and
# sharpening it, and the game's own bilinear scaling to map size simulated.
# Shown at today's size (20 units) and a little bigger (24).
# Writes /mnt/user-data/outputs/zone_axes5.png.
import sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from zone_axes4 import draw, shrink, GRAY, GREEN, GOLD, RED

TEX = 128

def texture(col):
    return shrink(draw(768, col, "F"), TEX, 0.5)

def in_game(tex, px):
    # WoW scales the texture to the pin with bilinear filtering (premultiplied)
    a = np.array(tex).astype(np.float32) / 255
    pm = np.concatenate([a[..., :3] * a[..., 3:], a[..., 3:]], 2)
    sm = cv2.resize(pm, (px, px), interpolation=cv2.INTER_AREA)
    al = sm[..., 3:]
    rgb = np.where(al > 1e-4, sm[..., :3] / np.maximum(al, 1e-4), 0)
    return Image.fromarray((np.clip(np.concatenate([rgb, al], 2), 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA')

if __name__ == "__main__":
    shot = Image.open(sys.argv[1]).convert('RGBA')
    s = shot.size[0] / 2419
    axes = [((511, 498), GRAY), ((531, 541), RED), ((612, 544), RED), ((604, 397), RED), ((681, 487), RED),
            ((793, 630), RED), ((560, 693), GRAY), ((413, 767), GRAY), ((725, 838), GRAY), ((377, 911), GREEN)]
    UNIT = 1.55                              # screen px per UI unit on the user's screen
    crop = (int(380 * s), int(360 * s), int(860 * s), int(860 * s))
    base = shot.crop(crop)
    a0 = np.array(shot.convert('RGB')); mask = np.zeros(a0.shape[:2], np.uint8)
    for (x, y), _ in axes:
        x, y = int(x * s), int(y * s); mask[y - 17:y + 18, x - 15:x + 16] = 255
    clean = Image.fromarray(cv2.inpaint(a0, mask, 7, cv2.INPAINT_TELEA)).convert('RGBA')
    tex = {c: texture(c) for c in (GRAY, GREEN, GOLD, RED)}
    panels = []
    for units in (20, 24):
        px = round(units * UNIT)
        p = clean.copy()
        for (x, y), col in axes:
            ic = in_game(tex[col], px)
            p.alpha_composite(ic, (int(x * s - px / 2), int(y * s - px / 2)))
        panels.append((p.crop(crop), "F hi-res, %d (%s)" % (units, "today's size" if units == 20 else "a bit bigger")))
    ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
    fs = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
    bw, bh = base.size
    big = 300
    W = Image.new('RGB', (bw * 3 + 40, 60 + bh + 60 + big + 30), (16, 20, 32))
    d = ImageDraw.Draw(W)
    for i, (im, lab) in enumerate([(base, "Now")] + panels):
        x = 10 + i * (bw + 10)
        W.paste(im.convert('RGB'), (x, 50)); d.text((x, 12), lab, fill=(255, 176, 0), font=ft)
    y0 = 50 + bh + 30
    d.text((10, y0), "The 128 px texture, large: gray / green / gold / red", fill=(200, 205, 215), font=fs)
    for j, col in enumerate((GRAY, GREEN, GOLD, RED)):
        bg = Image.new('RGBA', (big, big), (150, 120, 40, 255))
        bg.alpha_composite(tex[col].resize((big, big), Image.LANCZOS))
        W.paste(bg.convert('RGB'), (10 + j * (big + 16), y0 + 34))
    W.save('/mnt/user-data/outputs/zone_axes5.png'); print(W.size)
