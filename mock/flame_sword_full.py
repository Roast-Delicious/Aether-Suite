# Flame sword on the user's larger shot (refs/minimap_bottom_src2.png, Dec 1
# 17:31), with the zone row below the coordinates. Layout (user 17:30): equal
# gaps ring -> sword -> coordinates; coordinates and the zone row move down
# together (their own 9 px gap kept).
import numpy as np, importlib.util
from PIL import Image
R = '/home/claude/Aether-Suite/'
spec = importlib.util.spec_from_file_location('fs', R + 'mock/flame_sword.py'); fs = importlib.util.module_from_spec(spec); spec.loader.exec_module(fs)
src = np.asarray(Image.open(R + 'refs/minimap_bottom_src2.png').convert('RGB')).copy()
H0, W0 = src.shape[:2]
RB, CX = 373, 302          # ring's outer bottom, center
GAP = 6
SWORD_TOP = RB + GAP                         # silhouette top
SWORD_BOT = SWORD_TOP + 50                   # tip (silhouette is 50 px)
PILL_TOP0 = 413                              # coordinates pill top in the shot
D = SWORD_BOT + GAP - PILL_TOP0              # how far the pill rows move down
# 1) erase the chevron: background from 60 px to the left, feathered edges
a = src.astype(float)
x0, x1, y0, y1 = 270, 336, 378, 412
patch = a[y0:y1, x0 - 60:x1 - 60]; dst = a[y0:y1, x0:x1]
w = np.ones(x1 - x0); r = np.linspace(0, 1, 14); w[:14] = r; w[-14:] = r[::-1]
a[y0:y1, x0:x1] = patch * w[None, :, None] + dst * (1 - w[None, :, None])
a = a.astype(np.uint8)
# 2) new canvas: rows above 412 stay, rows from 412 down move down by D,
#    the D new rows are background (rows just above, mirrored)
out = np.zeros((H0 + D, W0, 3), np.uint8)
out[:412] = a[:412]
out[412 + D:] = a[412:]
# stretch the background band under the ring (378-412) to cover the new
# rows: no mirror seam
band = Image.fromarray(a[378:412]).resize((W0, 34 + D), Image.BICUBIC)
out[378:412 + D] = np.asarray(band)
# 3) the sword's band: clean background from 90 px to the left (feathered),
#    so no chevron leftovers or mirror seam sit behind the sword
o = out.astype(float); by0, by1, bx0, bx1 = 377, SWORD_BOT + 4, 254, 352
pt = o[by0:by1, bx0 - 90:bx1 - 90]; ds = o[by0:by1, bx0:bx1]
wx = np.ones(bx1 - bx0); rr = np.linspace(0, 1, 18); wx[:18] = rr; wx[-18:] = rr[::-1]
wy = np.ones(by1 - by0); ry = np.linspace(0, 1, 4); wy[:4] = ry; wy[-4:] = ry[::-1]
ww = (wx[None, :] * wy[:, None])[..., None]
o[by0:by1, bx0:bx1] = pt * ww + ds * (1 - ww)
out = o.astype(np.uint8)
base = Image.fromarray(out).convert('RGBA')
def scene(t):
    spr = fs.frame(t)
    return fs.add(base, spr, int(CX - fs.SW / 2), int(SWORD_TOP - 6)).convert('RGB')
if __name__ == '__main__':
    print('pill moves down', D, 'px; gaps', GAP, GAP)
    crop = (110, 40, W0, H0 + D)
    fr = []
    for i in range(24):
        c = scene(i / 24).crop(crop); z = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
        t = Image.new('RGB', (c.width + z.width + 30, z.height + 20), (20, 22, 28))
        t.paste(c, (10, 10 + (z.height - c.height))); t.paste(z, (c.width + 20, 10)); fr.append(t)
    fr[0].save(R + 'mock/out_flame_sword_full.gif', save_all=True, append_images=fr[1:], duration=83, loop=0)
    fr[5].save('/tmp/fsf.png'); print('done')
