# Minimap without the chevrons, flame sword at 80% (user Dec 1 18:29), on the
# user's in-game shot refs/minimap_sword_src.png (sword already built there).
import numpy as np, cv2, importlib.util
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/Aether-Suite/'
spec = importlib.util.spec_from_file_location('fs', R + 'mock/flame_sword.py'); fs = importlib.util.module_from_spec(spec); spec.loader.exec_module(fs)
FB = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'
src = np.asarray(Image.open(R + 'refs/minimap_sword_src.png').convert('RGB')).copy()
H0, W0 = src.shape[:2]
CX = 210
POMMEL, OLD_TIP, OLD_PILL = 373, 424, 429      # measured on the shot
SCALE = 0.65
# 1) the three chevrons: inpaint (they sit in the smooth glow)
#    -> the ring and glow from 20 degrees round (the glow is the same all the
#    way round), feathered in, so nothing is smeared
CY = 215
rot = cv2.warpAffine(src, cv2.getRotationMatrix2D((CX, CY), 20, 1.0), (W0, H0), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
a = src.astype(float)
for x0, x1, y0, y1 in ((186, 234, 26, 72), (20, 66, 195, 238), (354, 399, 195, 238)):
    hw = np.ones(x1 - x0); r = np.linspace(0, 1, 6); hw[:6] = r; hw[-6:] = r[::-1]
    vw = np.ones(y1 - y0); r2 = np.linspace(0, 1, 6); vw[:6] = r2; vw[-6:] = r2[::-1]
    ww = (hw[None, :] * vw[:, None])[..., None]
    a[y0:y1, x0:x1] = rot[y0:y1, x0:x1] * ww + a[y0:y1, x0:x1] * (1 - ww)
a = a.astype(np.uint8)
# 2) the old sword: background from 55 px to the left, feathered
f = a.astype(float); y0, y1, x0, x1 = 371, 428, 186, 236
pt = f[y0:y1, x0 - 55:x1 - 55]; ds = f[y0:y1, x0:x1]
wx = np.ones(x1 - x0); r = np.linspace(0, 1, 12); wx[:12] = r; wx[-12:] = r[::-1]
wy = np.ones(y1 - y0); ry = np.linspace(0, 1, 3); wy[:3] = ry; wy[-3:] = ry[::-1]
w = (wx[None, :] * wy[:, None])[..., None]
f[y0:y1, x0:x1] = pt * w + ds * (1 - w)
a = f.astype(np.uint8)
# 3) the pill moves up by the length the sword lost (gap kept)
L = 50 * SCALE
new_tip = POMMEL + L
shift = int(round(OLD_TIP - new_tip))
out = a.copy()
out[OLD_PILL - 2 - shift:H0 - shift] = a[OLD_PILL - 2:H0]
out = out[:H0 - shift]
# the rows between the new tip and the pill: background from the left of the sword
base = Image.fromarray(out).convert('RGBA')
SW, SH = round(fs.SW * SCALE), round(fs.SH * SCALE)
SILVER, SILVER_CORE = np.array([196, 210, 230], float), np.array([248, 251, 255], float)
GOLD0, PALE0 = fs.GOLD.copy(), fs.PALE.copy()
PAIR = 9.5          # each sword's center this far from the middle (user 18:55: a silver one beside the gold)
def sword(t, silver=False):
    fs.GOLD, fs.PALE = (SILVER, SILVER_CORE) if silver else (GOLD0, PALE0)
    return fs.frame(t, (SW, SH))
def scene(t):
    top = int(round(POMMEL - 6 * SCALE))
    im = fs.add(base, sword(t), int(round(CX - PAIR - SW / 2)), top)
    im = fs.add(im, sword((t + 0.37) % 1, True), int(round(CX + PAIR - SW / 2)), top)   # its own flicker
    return im.convert('RGB')
if __name__ == '__main__':
    print('sword', L, 'px; pill up', shift, 'px')
    fr = []
    for i in range(24):
        c = scene(i / 24)
        z = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
        tl = Image.new('RGB', (c.width + z.width + 30, z.height + 20), (20, 22, 28))
        tl.paste(c, (10, 10 + z.height - c.height)); tl.paste(z, (c.width + 20, 10)); fr.append(tl)
    fr[0].save(R + 'mock/out_flame_swords_pair.gif', save_all=True, append_images=fr[1:], duration=83, loop=0)
    fr[5].save('/tmp/fss.png'); print('done')
