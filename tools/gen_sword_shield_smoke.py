# Shield and smoke behind the crossed flame swords (user approved Dec 3 18:18:
# mock/sword_shield_mist.py -> out_sword_shield_smoke_sim.gif).
#   mm_sword_shield.tga  256 x 256, the same square as one sword flipbook cell
#                        (crossing at x 0.5, y 31/66 from the top): navy
#                        heater shield (Dec 4 12:34; was Aether blue), gold
#                        rim, centered on the crossing.
#   mm_sword_smoke.tga   2048 x 1024 flipbook, 16 x 8 cells of 128 px, 96
#                        frames = 12 s at 8 fps. Each cell covers the mockup's
#                        smoke canvas (170 x 160 px at a 59 px sword square),
#                        padded to 170 x 170 so the crossing sits at (85, 125).
#                        White; alpha = smoke density (Lua sets the strength).
# Then: python3 tools/compress_tga.py AetherHub/Media
import os, sys
import numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE)
from gen_bag_art import write_tga
src = open(os.path.join(ROOT, 'mock', 'sword_shield_mist.py')).read().split(chr(10) + "if __name__ == '__main__':")[0]
M = {}; exec(compile(src, 'sword_shield_mist', 'exec'), M)
OUT = os.path.join(ROOT, 'AetherHub', 'Media')

SQ = 59.0                        # sword square in the mockup, px
CROSS_Y = 31 / 66                # crossing, from the square's top

def shield_tex(px=256):
    k = px / SQ
    w, h = round(M['SHW'] * k), round(M['SHH'] * k)
    sh = M['shield'](w, h, M['GOLD'], 2 * k, M['NAVY'])
    im = Image.new('RGBA', (px, px), (0, 0, 0, 0))
    cx, cy = px / 2, CROSS_Y * px + 1 * k          # shield centered on the crossing, 1 px (mockup) lower
    im.alpha_composite(sh, (round(cx - w / 2), round(cy - h / 2)))
    return im

N, FPS, FADE, CELL, COLS = 96, 8, 8, 128, 16
def smoke_atlas():
    raw = M['simulate'](N + FADE, fps=FPS)
    frames = []
    for i in range(N):
        f = raw[i]
        if i < FADE:                              # loop: cross-fade the start with one loop later
            w = i / FADE; f = raw[i + N] * (1 - w) + raw[i] * w
        frames.append(f)
    PW, PH = M['PW'], M['PH']                     # 170 x 160, crossing at (85, 115)
    rows = 8                                      # 2048 x 1024: power-of-two sizes for WoW (96 frames use 6 rows)
    atlas = np.zeros((rows * CELL, COLS * CELL, 4), np.uint8)
    for i, f in enumerate(frames):
        sq = np.zeros((PW, PW), np.float32); sq[PW - PH:, :] = f     # pad 10 rows on top: crossing at (85, 125)
        a = 1 - np.exp(-cv2.resize(sq, (CELL, CELL), interpolation=cv2.INTER_AREA))
        r, c = divmod(i, COLS)
        cell = atlas[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL]
        cell[..., :3] = 255; cell[..., 3] = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(atlas, 'RGBA')

if __name__ == '__main__':
    write_tga(os.path.join(OUT, 'mm_sword_shield.tga'), shield_tex())
    if 'shield' in sys.argv[1:]:              # python3 tools/gen_sword_shield_smoke.py shield: the shield only
        print('mm_sword_shield.tga -> %s' % OUT); sys.exit(0)
    write_tga(os.path.join(OUT, 'mm_sword_smoke.tga'), smoke_atlas())
    print('mm_sword_shield.tga, mm_sword_smoke.tga (%d frames, %d fps) -> %s' % (N, FPS, OUT))
