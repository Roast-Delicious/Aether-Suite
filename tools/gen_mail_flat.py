# Minimap mail icon, flat (user picked A1, Nov 30 08:12): navy envelope with
# gold edge, gold folds and gold flap outline. Same drawing as
# mock/mail_flat_a2.py. -> AetherHub/Media/mail_flat.tga (128x64; the
# envelope fills texcoords 17/128 .. 111/128 with a 1 px margin, drawn at 30x20 UI units).
import struct, numpy as np
from PIL import Image, ImageDraw
S = 8
GOLD, NAVY = (255, 176, 0, 255), (19, 38, 70, 255)
W, H = 92, 62                      # the envelope, in texture pixels (1 px margin)
im = Image.new('RGBA', (128 * S, 64 * S), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
ox, oy = 18 * S, 1 * S
lw = 1.6 * S * (H / 30)            # mockup: 1.6 px at 30 px tall
r = H * S * 0.14
x0, y0, x1, y1 = ox + lw / 2, oy + lw / 2, ox + W * S - 1 - lw / 2, oy + H * S - 1 - lw / 2
d.rounded_rectangle((x0, y0, x1, y1), r, fill=NAVY, outline=GOLD, width=int(lw))
bw, bh = x1 - x0, y1 - y0
d.line((x0 + r * 0.5, y1 - r * 0.5, x0 + bw * 0.40, y0 + bh * 0.54), fill=GOLD, width=int(lw * 0.8))
d.line((x1 - r * 0.5, y1 - r * 0.5, x0 + bw * 0.60, y0 + bh * 0.54), fill=GOLD, width=int(lw * 0.8))
tri = [(x0 + lw * 0.6, y0 + lw * 0.6), (x1 - lw * 0.6, y0 + lw * 0.6), (x0 + bw / 2, y0 + bh * 0.62)]
d.line(tri + [tri[0]], fill=GOLD, width=int(lw), joint="curve")
small = np.asarray(im.resize((128, 64), Image.LANCZOS))
bgra = small[::-1][..., [2, 1, 0, 3]]
hdr = struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, 128, 64, 32, 8)
with open('/home/claude/brand/AetherHub/Media/mail_flat.tga', 'wb') as fh:
    fh.write(hdr); fh.write(bgra.tobytes())
Image.fromarray(small).resize((512, 256), Image.NEAREST).save('/home/claude/aether-suite/mock/out_mail_flat_tex.png')
print("ok")
