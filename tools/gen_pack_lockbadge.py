# AetherPack locked-item badge (user, Dec 7 18:01-18:03): the reagent R
# badge's look (navy disc, Aether-gold ring) with a flat gold padlock.
# -> AetherHub/Media/pack_lockbadge.tga (64x64, drawn at 13x13 UI units,
# top left of the item).
import struct, numpy as np
from PIL import Image, ImageDraw
N, SS = 64, 8
NAVY, GOLD = (18, 36, 82), (255, 176, 0)
B = N * SS
im = Image.new('RGBA', (B, B), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
ring = B * 0.8 / 13
d.ellipse((0, 0, B - 1, B - 1), fill=GOLD + (255,))
d.ellipse((ring, ring, B - 1 - ring, B - 1 - ring), fill=NAVY + (255,))
# padlock: shackle (thick arc) over a rounded body with a navy keyhole
cx = B / 2
bw, bh = B * 0.46, B * 0.32
by = B * 0.47
sw = B * 0.075                                   # shackle thickness
sr = B * 0.155                                   # shackle outer radius
d.rounded_rectangle((cx - sr, by - sr * 1.55, cx + sr, by + sr * 0.6), radius=sr, outline=GOLD + (255,), width=int(sw))
d.rounded_rectangle((cx - bw / 2, by, cx + bw / 2, by + bh), radius=B * 0.05, fill=GOLD + (255,))
kr = B * 0.045
d.ellipse((cx - kr, by + bh * 0.28, cx + kr, by + bh * 0.28 + 2 * kr), fill=NAVY + (255,))
d.rectangle((cx - kr * 0.45, by + bh * 0.28 + kr, cx + kr * 0.45, by + bh * 0.78), fill=NAVY + (255,))
small = np.asarray(im.resize((N, N), Image.LANCZOS))
bgra = small[::-1][..., [2, 1, 0, 3]]
hdr = struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, N, N, 32, 8)
with open('/home/claude/aether-suite/AetherHub/Media/pack_lockbadge.tga', 'wb') as fh:
    fh.write(hdr); fh.write(bgra.tobytes())
Image.fromarray(small).resize((N * 4, N * 4), Image.NEAREST).save('/home/claude/aether-suite/mock/out_pack_lockbadge_tex.png')
print("ok")
