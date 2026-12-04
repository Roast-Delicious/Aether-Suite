# User 12:38: the minimap emblem (navy shield, crossed flame swords, smoke)
# gets lost among the map icons: make it slightly larger than the sun button.
# The whole emblem scales together; the sword tips stay where they are.
# Emblem layer recovered by drawing it on black and on white (the swords'
# blend is linear in the background, so colour = on-black, alpha = 1 -
# (white - black) / 255), then scaled and laid on the real minimap.
import numpy as np
from PIL import Image, ImageDraw, ImageFont
src = open('sword_shield_mist.py').read().split("\nif __name__ == '__main__':")[0]
M = {'__name__': 'mm'}; exec(compile(src, 'sword_shield_mist', 'exec'), M)
R = M['R']; font = ImageFont.truetype(M['FB'], 16)
N = 24
M['SMK'] = M['smoke_frames'](N * 2)
REAL = M['BASE'].copy(); RCX, RCY = M['CX'], M['CY']
PADW, PADH, PCX, PCY = 300, 320, 150.0, 220.0
def layer(t, tm):
    outs = []
    for v in (0, 255):
        M['BASE'] = Image.new('RGBA', (PADW, PADH), (v, v, v, 255)); M['CX'], M['CY'] = PCX, PCY
        outs.append(np.asarray(M['scene'](t, fill=M['NAVY'], between=True, smoke_on=True, tm=tm)).astype(float))
    b, w = outs
    a = np.clip(1 - (w - b).mean(axis=2) / 255, 0, 1)
    return b, a
def place(b, a, f):
    h, w = a.shape
    nw, nh = round(w * f), round(h * f)
    B = np.asarray(Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).resize((nw, nh), Image.LANCZOS)).astype(float)
    A = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((nw, nh), Image.LANCZOS)).astype(float)[..., None] / 255
    rows = np.where(a.max(axis=1) > 0.3)[0]; tip = rows.max() - PCY       # sword tips below the crossing, px
    cx, cy = RCX, RCY - (f - 1) * tip                                      # tips stay put
    x0, y0 = int(round(cx - PCX * f)), int(round(cy - PCY * f))
    bg = np.asarray(REAL.convert('RGB')).astype(float).copy()
    H, W = bg.shape[:2]
    sx0, sy0 = max(0, -x0), max(0, -y0); dx0, dy0 = max(0, x0), max(0, y0)
    ww, hh = min(nw - sx0, W - dx0), min(nh - sy0, H - dy0)
    reg = bg[dy0:dy0 + hh, dx0:dx0 + ww]
    reg[:] = reg * (1 - A[sy0:sy0 + hh, sx0:sx0 + ww]) + B[sy0:sy0 + hh, sx0:sx0 + ww]
    return Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8))
OPTS = [('Now', 'as it is', 1.0), ('A', 'same height as the sun button', 1.43),
        ('B', 'slightly larger than the sun', 1.6), ('C', 'larger still', 1.8)]
frames = []
for i in range(N * 2):
    b, a = layer((i % N) / N, i / (N * 2))
    tiles = []
    for k, lab, f in OPTS:
        full = place(b, a, f)
        c = full.crop((230, 0, 570, 270))
        z = full.crop((320, 0, 480, 110)); z = z.resize((z.width * 2, z.height * 2), Image.LANCZOS)
        tile = Image.new('RGB', (c.width + z.width + 30, max(c.height, z.height) + 36), (20, 22, 28))
        tile.paste(c, (10, 30)); tile.paste(z, (c.width + 20, 30))
        ImageDraw.Draw(tile).text((10, 6), '%s  %s  (x%.2f; actual size, the top at 2x)' % (k, lab, f), font=font, fill=(230, 230, 235))
        tiles.append(tile)
    Wt, Ht = tiles[0].size
    sheet = Image.new('RGB', (Wt * 2 + 10, Ht * 2 + 10), (10, 10, 12))
    for j, tl in enumerate(tiles): sheet.paste(tl, ((j % 2) * (Wt + 10), (j // 2) * (Ht + 10)))
    frames.append(sheet)
frames[0].save(R + 'mock/out_minimap_shield_size.gif', save_all=True, append_images=frames[1:], duration=83, loop=0)
frames[10].save(R + 'mock/out_minimap_shield_size.png'); print('done', frames[0].size)
