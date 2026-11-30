# Window buttons as coins (user picked B2, Nov 30 13:34): a navy disc with a
# navy-blue ring (winbtn_coin.tga) and the hover face, solid Aether gold
# (winbtn_coin_gold.tga). 64x64, drawn at 19x19 UI units; edges bled so
# scaling never pulls in black.
import struct, sys, numpy as np
sys.path.insert(0, '/home/claude/aether-suite/tools')
from PIL import Image, ImageDraw
from mail_art import bleed
MEDIA = '/home/claude/brand/AetherHub/Media/'
S, N = 8, 64
NAVY, RING, GOLD = (19, 38, 70, 255), (40, 80, 150, 255), (255, 176, 0, 255)
def disc(fill, ring):
    B = N * S
    im = Image.new('RGBA', (B, B), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pad = 1 * S
    d.ellipse((pad, pad, B - 1 - pad, B - 1 - pad), fill=ring)
    w = B * 1.8 / 30                                  # ring: 1.8 of 30 in the mockup
    d.ellipse((pad + w, pad + w, B - 1 - pad - w, B - 1 - pad - w), fill=fill)
    small = im.convert('RGBa').resize((N, N), Image.LANCZOS).convert('RGBA')
    return bleed(small)
def write_tga(path, im):
    a = np.asarray(im)
    with open(path, 'wb') as fh:
        fh.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, N, N, 32, 8)); fh.write(a[::-1][..., [2, 1, 0, 3]].tobytes())
write_tga(MEDIA + 'winbtn_coin.tga', disc(NAVY, RING))
write_tga(MEDIA + 'winbtn_coin_gold.tga', disc(GOLD, GOLD))
print("ok")
