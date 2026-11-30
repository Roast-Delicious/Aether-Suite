# AetherPack reagent-bag badge (user picked B1, Nov 30 07:57): a deep navy
# disc, Aether-gold ring, gold "R" centered on its own glyph box.
# -> AetherHub/Media/pack_rbadge.tga (64x64, drawn at 13x13 UI units).
import struct, numpy as np
from PIL import Image, ImageDraw, ImageFont
N, SS = 64, 8
NAVY, GOLD = (18, 36, 82), (255, 176, 0)
FONT = '/home/claude/brand/AetherHub/Media/Fonts/FiraSans-Bold.ttf'
B = N * SS
im = Image.new('RGBA', (B, B), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
ring = B * 0.8 / 13            # a thin gold ring (1 px on screen, like the mockup)
d.ellipse((0, 0, B - 1, B - 1), fill=GOLD + (255,))
d.ellipse((ring, ring, B - 1 - ring, B - 1 - ring), fill=NAVY + (255,))
f = ImageFont.truetype(FONT, int(B * 0.66))
l, t, r, b = d.textbbox((0, 0), "R", font=f)
d.text((B / 2 - (l + r) / 2, B / 2 - (t + b) / 2), "R", font=f, fill=GOLD + (255,))
small = np.asarray(im.resize((N, N), Image.LANCZOS))
# premultiplied edges look dark in game: keep color, alpha does the edge
rgba = small.copy()
rows = rgba[::-1]
bgra = rows[..., [2, 1, 0, 3]]
hdr = struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, N, N, 32, 8)
with open('/home/claude/brand/AetherHub/Media/pack_rbadge.tga', 'wb') as fh:
    fh.write(hdr); fh.write(bgra.tobytes())
Image.fromarray(small).resize((N * 4, N * 4), Image.NEAREST).save('/home/claude/aether-suite/mock/out_pack_rbadge_tex.png')
print("ok")
