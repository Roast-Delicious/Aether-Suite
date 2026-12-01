# Look A from the real game textures, at the user's minimap size (screenshot
# Nov 30 17:01): the 1024 ring scaled to screen, the gold-rimmed buttons and
# logo C. Run: python3 mm_a_check.py <screenshot>
import sys, numpy as np
from PIL import Image
sys.argv = sys.argv[:2]
import mm_colors as M
MED = '../AetherHub/Media/'
base = M.render(ring=None, lines=(), rim=M.GOLD)          # old ring out, rims and pills gold
def tex(n): return Image.open(MED + n + '.tga').convert('RGBA')
def scaled(im, px):                                         # roughly what mipmapped sampling gives
    out = im
    while out.size[0] >= 2 * px: out = out.resize((out.size[0] // 2,) * 2, Image.BOX)
    return out.resize((px, px), Image.BILINEAR)
size = round(1024 * M.ROUT / 430)                           # ring texture on screen
ring = scaled(tex('ring_plain'), size)
im = base.convert('RGBA')
ringL = Image.new('RGBA', im.size, (0, 0, 0, 0)); ringL.paste(ring, (round(M.CX - size / 2), round(M.CY - size / 2)))
# the ring goes under the buttons and chevrons: cut it where they are
a = np.asarray(ringL).copy(); keep = (~M.inbtn) & (~M.gold); a[..., 3] = (a[..., 3] * keep).astype(np.uint8)
im = Image.alpha_composite(im, Image.fromarray(a))
# buttons: sun and magnifier keep their icons (rims recolored by M.render); the logo button gets logo C
D = 40
logo = scaled(tex('aether_logo_small'), D)
bx, by = M.BUTTONS[2]
im.alpha_composite(logo, (round(bx - D / 2), round(by - D / 2)))
im = im.convert('RGB'); im.save('out_mm_A_real.png')
z = im.crop((20, 30, 200, 210)).resize((720, 720), Image.NEAREST); z.save('out_mm_A_real_zoom.png')
print('ok', size)
