# The minimap's flame sword (user Dec 1 16:17-17:36; mockups mock/flame_sword.py
# and mock/flame_sword_full.py): a sword made of gold fire, pointing down,
# with the minimap glow's rising heat. 24 frames (12 fps, 2 s loop) in a
# 6 x 4 flipbook, each frame 160 x 240 (the 44 x 66 px sprite at ~3.6x),
# straight color + alpha. -> AetherHub/Media/mm_sword.tga (gold) and
# mm_sword_silver.tga (silver, user Dec 1 18:55), 1024x1024 each.
import struct, importlib.util, numpy as np
from PIL import Image
R = '/home/claude/Aether-Suite/'
spec = importlib.util.spec_from_file_location('fs', R + 'mock/flame_sword.py'); fs = importlib.util.module_from_spec(spec); spec.loader.exec_module(fs)
FW, FH, COLS, ROWS, N = 160, 240, 6, 4, 24
import numpy as np
SILVER, SILVER_CORE = np.array([196, 210, 230], float), np.array([248, 251, 255], float)
GOLD0, PALE0 = fs.GOLD.copy(), fs.PALE.copy()
for name, (col, core) in (('mm_sword', (GOLD0, PALE0)), ('mm_sword_silver', (SILVER, SILVER_CORE))):
    fs.GOLD, fs.PALE = col, core
    sheet = np.zeros((1024, 1024, 4), np.uint8)
    for i in range(N):
        f = np.asarray(fs.frame(i / N, (FW, FH))).copy()
        f[..., :3][f[..., 3] == 0] = col.astype(np.uint8)      # no dark fringe when filtered
        r, c = divmod(i, COLS)
        sheet[r * FH:(r + 1) * FH, c * FW:(c + 1) * FW] = f
    with open(R + 'AetherHub/Media/' + name + '.tga', 'wb') as fh:
        fh.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, 1024, 1024, 32, 8))
        fh.write(sheet[::-1][..., [2, 1, 0, 3]].tobytes())
    print(name, 'ok')
