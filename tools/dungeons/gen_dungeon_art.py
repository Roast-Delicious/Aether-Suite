# Art for the dungeon maps (Ledger 1.27.0): white + alpha, tinted in game, RLE TGA.
#   dg_diamond  boss marker fill      dg_ring   its outline (also the "next" and "picked" frames)
#   dg_check    killed                dg_chev   the flat double chevron for paths (points right)
#   dg_dot      "you (about)" (Ledger 1.27.1)
import os, numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'AetherLedger', 'Media')
N, SS = 64, 8
c = (np.arange(N * SS) + 0.5) / (N * SS) * N
X, Y = np.meshgrid(c, c)
def save(name, mask):
    a = mask.reshape(N, SS, N, SS).mean(axis=(1, 3))
    rgba = np.zeros((N, N, 4), np.uint8); rgba[..., :3] = 255; rgba[..., 3] = np.clip(np.round(a * 255), 0, 255)
    Image.fromarray(rgba, 'RGBA').save(os.path.join(OUT, name + '.tga'), format='TGA', compression='tga_rle')
d = np.abs(X - 32) + np.abs(Y - 32)                  # diamond distance
save('dg_diamond', (d <= 30).astype(float))
save('dg_ring', ((d <= 31) & (d >= 26)).astype(float))
def seg(ax, ay, bx, by, w):
    px, py = X - ax, Y - ay; vx, vy = bx - ax, by - ay
    t = np.clip((px * vx + py * vy) / (vx * vx + vy * vy), 0, 1)
    return np.hypot(px - t * vx, py - t * vy) <= w / 2
save('dg_check', (seg(17, 33, 27, 43, 7) | seg(27, 43, 47, 21, 7)).astype(float))
chev = np.zeros_like(X, bool)
for ox in (-8, 8):                                    # two chevrons, 16 apart, pointing right
    chev |= seg(22 + ox, 18, 36 + ox, 32, 6.5) | seg(36 + ox, 32, 22 + ox, 46, 6.5)
save('dg_chev', chev.astype(float))
save('dg_dot', ((np.hypot(X - 32, Y - 32) <= 30)).astype(float))
print('ok')
