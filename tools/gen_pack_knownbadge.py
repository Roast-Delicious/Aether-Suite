# AetherPack "already known" badge (user, Dec 8 04:16-04:17): the R badge's
# navy disc with a gray ring and a gray check mark, for recipes and books you
# already know. -> AetherHub/Media/pack_knownbadge.tga (64x64, drawn at
# 13x13 UI units, top right of the item).
import struct, numpy as np
from PIL import Image, ImageDraw
N, SS = 64, 8
NAVY, GRAY = (18, 36, 82), (170, 174, 182)
B = N * SS
im = Image.new('RGBA', (B, B), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
ring = B * 0.8 / 13
d.ellipse((0, 0, B - 1, B - 1), fill=GRAY + (255,))
d.ellipse((ring, ring, B - 1 - ring, B - 1 - ring), fill=NAVY + (255,))
w = int(B * 0.11)
pts = [(B * 0.28, B * 0.52), (B * 0.44, B * 0.68), (B * 0.73, B * 0.34)]
d.line(pts, fill=GRAY + (255,), width=w, joint='curve')
for x, y in (pts[0], pts[2]):
    d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=GRAY + (255,))
small = np.asarray(im.resize((N, N), Image.LANCZOS))
bgra = small[::-1][..., [2, 1, 0, 3]]
hdr = struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, N, N, 32, 8)
with open('/home/claude/aether-suite/AetherHub/Media/pack_knownbadge.tga', 'wb') as fh:
    fh.write(hdr); fh.write(bgra.tobytes())
Image.fromarray(small).resize((N * 4, N * 4), Image.NEAREST).save('/home/claude/aether-suite/mock/out_pack_knownbadge_tex.png')
print("ok")
