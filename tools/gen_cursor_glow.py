# The cursor glow (user, Dec 1 03:40, option D3 "blue only"): a soft round
# glow, white (tinted light blue in game), 128x128, fading out like the mockup's
# blurred disc (mock/cursor_glow_blizz.py).
import struct, numpy as np
M = '/home/claude/brand/AetherHub/Media/cursor_glow.tga'
n = 128; c = (n - 1) / 2
yy, xx = np.mgrid[0:n, 0:n]
r = np.hypot(xx - c, yy - c) / (n / 2)            # 0 center .. 1 edge
a = np.clip(np.exp(-(r / 0.48) ** 2) - np.exp(-(1 / 0.48) ** 2), 0, 1)
a = (a / a.max() * 255).astype(np.uint8)
img = np.zeros((n, n, 4), np.uint8); img[..., :3] = 255; img[..., 3] = a
with open(M, 'wb') as f:
    f.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, n, n, 32, 8))
    f.write(img[::-1][..., [2, 1, 0, 3]].tobytes())
print('ok', a[0, 0], a[64, 64])
