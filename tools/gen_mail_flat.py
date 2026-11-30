# Minimap mail art (user, Nov 30): the flat A1 envelope from tools/mail_art.py
# (folds end on the flap, see-through pixels carry the edge color).
#   mail_flat.tga       blue edge, the envelope that stays (08:16 blue)
#   mail_flat_gold.tga  gold edge, the fly-in starts gold and fades to blue
#   mail_glow.tga       soft gold-white glow (tinted gold in game), canvas =
#                       envelope + a 13-unit pad (56x46 units at rest)
# Envelopes: 512x256, the envelope fills texcoords 72/512..440/512,
# 4/256..252/256 (368x248 px, so the 5x pop-up stays sharp).
import struct, sys, numpy as np
sys.path.insert(0, '/home/claude/aether-suite/tools')
from PIL import Image
from mail_art import envelope, glow, BLUE, GOLD, bleed
MEDIA = '/home/claude/brand/AetherHub/Media/'
def write_tga(path, im):
    a = np.asarray(im.convert('RGBA'))
    h, w = a.shape[:2]
    bgra = a[::-1][..., [2, 1, 0, 3]]
    with open(path, 'wb') as fh:
        fh.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8)); fh.write(bgra.tobytes())
for name, edge in (('mail_flat', BLUE), ('mail_flat_gold', GOLD)):
    canvas = Image.new('RGBA', (512, 256), (0, 0, 0, 0))
    env = envelope(368, 248, edge)
    canvas.paste(env, (72, 4))
    write_tga(MEDIA + name + '.tga', bleed(canvas))
# the glow: envelope 30x20 + 13 pad -> 56x46 units, drawn on 128x128
g = glow(30 * 4, 20 * 4, 13 * 4, color=(255, 255, 255, 255), blur=13 * 4 * 0.45)
m = np.asarray(g.getchannel('A')).astype(np.float32)
m = np.clip(m * 2.4, 0, 255)                  # the reminder's strength ("today's level")
im = Image.new('RGBA', g.size, (255, 255, 255, 0)); im.putalpha(Image.fromarray(m.astype(np.uint8)))
write_tga(MEDIA + 'mail_glow.tga', im.resize((128, 128), Image.LANCZOS))
Image.open(MEDIA + 'mail_flat.tga').save('/home/claude/aether-suite/mock/out_mail_tex_blue.png')
print("ok")
