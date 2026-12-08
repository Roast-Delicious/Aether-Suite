# The minimap's crossed flame swords (user Dec 1 21:15-21:34, mockup
# mock/crossed_swords.py "B"): gold and silver swords pointing down, turned
# 30 degrees each way about the blades' middle so they cross; the fire still
# rises straight up (made after the turn). 24 frames (12 fps, 2 s loop) in a
# 5 x 5 flipbook of 200 x 200 squares (1024 sheet, last slot empty).
# -> AetherHub/Media/mm_sword_x_gold.tga, mm_sword_x_silver.tga
# The crossing point is at 31/66 of a square's height (MID), centered across.
import struct, importlib.util, numpy as np
from PIL import Image
R = '/home/claude/aether-suite/'
spec = importlib.util.spec_from_file_location('cs', R + 'mock/crossed_swords.py'); cs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)
FS, COLS, N, DEG = 200, 5, 24, 30
for name, deg, silver in (('mm_sword_x_gold', -DEG, False), ('mm_sword_x_silver', DEG, True)):
    sheet = np.zeros((1024, 1024, 4), np.uint8)
    col = (cs.SILVER if silver else cs.GOLD0).astype(np.uint8)
    for i in range(N):
        cs.fs.SIL, cs.fs.CORE = cs.turned(cs.SILQ, deg), cs.turned(cs.COREQ, deg)
        cs.fs.GOLD, cs.fs.PALE = (cs.SILVER, cs.SCORE) if silver else (cs.GOLD0, cs.PALE0)
        f = np.asarray(cs.fs.frame(i / N, (FS, FS))).copy()
        f[..., :3][f[..., 3] == 0] = col
        r, c = divmod(i, COLS)
        sheet[r * FS:(r + 1) * FS, c * FS:(c + 1) * FS] = f
    with open(R + 'AetherHub/Media/' + name + '.tga', 'wb') as fh:
        fh.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, 1024, 1024, 32, 8))
        fh.write(sheet[::-1][..., [2, 1, 0, 3]].tobytes())
    Image.fromarray(sheet).save('/tmp/%s.png' % name); print(name, 'ok')
