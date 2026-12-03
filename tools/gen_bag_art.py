# Flat bag-button art for AetherBars (user approved round 6, Dec 3 2026 10:05).
# Gold bags on navy. Size = how many bags (1: up to 7 slots, 2: 8-11, 3: 12-19,
# 4: 20+); kind = the mark on the front bag. Quivers: more arrows; ammo
# pouches: more bullets. The backpack is always the backpack.
# Drawing code: mock/bags_flat.py (draw3 / draw2), the approved mockup.
# Writes AetherHub/Media/bags/<kind>_<1-4>.tga and backpack.tga (128 px),
# then run: python3 tools/compress_tga.py
import os, sys, struct
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(ROOT, 'mock'))
import bags_flat as B
B.TILE = False

PX = 128
OUT = os.path.join(ROOT, 'AetherHub', 'Media', 'bags')
# Lua kind -> mockup kind
KINDS = {
    'bag': 'bag', 'reagent': 'mortar', 'alchemy': 'alchemy', 'herb': 'herb',
    'enchant': 'enchant', 'engineer': 'engineer', 'mining': 'mining', 'soul': 'soul',
    'quiver': 'quiver', 'ammo': 'ammo',
}

def write_tga(path, im):
    a = np.array(im.convert('RGBA'))
    h, w = a.shape[:2]
    bgra = a[::-1][..., [2, 1, 0, 3]]          # bottom-left origin, BGRA
    hdr = struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8)
    with open(path, 'wb') as fh: fh.write(hdr); fh.write(bgra.tobytes())

def centered(kind, tier):
    # glyph alone, then centered on the navy square by its real outline
    # (user Dec 3 11:38: stacks of 3-4 bags sat off-center)
    keep = B.tile; B.tile = lambda d, n: None
    art = B.draw3(kind, tier, PX)
    B.tile = keep
    bb = art.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox()
    out = Image.new('RGBA', (PX, PX), B.NAVY + (255,))
    if bb:
        out.alpha_composite(art, (round(PX / 2 - (bb[0] + bb[2]) / 2), round(PX / 2 - (bb[1] + bb[3]) / 2)))
    return out

def main():
    os.makedirs(OUT, exist_ok=True)
    n = 0
    for lua, mk in KINDS.items():
        for t in range(4):
            write_tga(os.path.join(OUT, '%s_%d.tga' % (lua, t + 1)), centered(mk, t)); n += 1
    write_tga(os.path.join(OUT, 'backpack.tga'), centered('backpack', 3)); n += 1
    print('%d bag images -> %s' % (n, OUT))

if __name__ == '__main__':
    main()
