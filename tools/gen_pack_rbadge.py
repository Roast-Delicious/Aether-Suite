# AetherPack special-bag badges (user picked B1, Nov 30 07:57; every special
# bag, Dec 8 16:16, mock/bag_badges.py A): a deep navy disc, Aether-gold
# ring, a gold letter centered on its own glyph box.
# -> AetherHub/Media/pack_rbadge.tga and pack_badge_<letter>.tga
#    (64x64, drawn at 13x13 UI units).
import struct, numpy as np
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
N, SS = 64, 8
NAVY, GOLD = (18, 36, 82), (255, 176, 0)
FONT = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'
B = N * SS
def badge(letter, name):
    im = Image.new('RGBA', (B, B), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ring = B * 0.8 / 13            # a thin gold ring (1 px on screen, like the mockup)
    d.ellipse((0, 0, B - 1, B - 1), fill=GOLD + (255,))
    d.ellipse((ring, ring, B - 1 - ring, B - 1 - ring), fill=NAVY + (255,))
    f = ImageFont.truetype(FONT, int(B * 0.66))
    l, t, r, b = d.textbbox((0, 0), letter, font=f)
    d.text((B / 2 - (l + r) / 2, B / 2 - (t + b) / 2), letter, font=f, fill=GOLD + (255,))
    small = np.asarray(im.resize((N, N), Image.LANCZOS))
    # premultiplied edges look dark in game: keep color, alpha does the edge
    bgra = small[::-1][..., [2, 1, 0, 3]]
    hdr = struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, N, N, 32, 8)
    with open(R + 'AetherHub/Media/' + name + '.tga', 'wb') as fh:
        fh.write(hdr); fh.write(bgra.tobytes())
    return small
tiles = [badge('R', 'pack_rbadge')]
for L in 'SAHETLMJI':
    tiles.append(badge(L, 'pack_badge_' + L.lower()))
Image.fromarray(np.hstack(tiles)).resize((N * 4 * len(tiles) // 2, N * 2), Image.NEAREST).save(R + 'mock/out_pack_badges_tex.png')
print("ok", len(tiles))
