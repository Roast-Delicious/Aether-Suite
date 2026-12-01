# Minimap ring in solid gold (user, Dec 1 06:50: "Solid gold ring?"), on the
# user's screenshot. Today: navy band between two fine gold lines.
# A: the whole band solid Aether gold. B: solid gold with a fine navy line
# on each edge, so it stays crisp against bright ground.
import numpy as np
from PIL import Image, ImageDraw, ImageFont
SRC = '/mnt/user-data/uploads/28cce186-image.png'
FS = '../AetherHub/Media/Fonts/FiraSans-SemiBold.ttf'
GOLD, NAVY = (255, 176, 0), (14, 26, 48)
shot = Image.open(SRC).convert('RGB')
a = np.asarray(shot).astype(float)
H, W = a.shape[:2]
cx, cy, r_in, r_out = 261.0, 225.0, 150.6, 159.6
ys, xs = np.mgrid[0:H, 0:W]
SS = 4
# keep: the three round buttons, the waypoint, and the chevrons' gold
keep = np.zeros((H, W), bool)
for bx, by, br in ((155, 117, 22.5), (368, 117, 22.5), (150, 334, 22.5), (390, 238, 20)):
    keep |= np.hypot(xs - bx, ys - by) <= br
R, G, B = a[..., 0], a[..., 1], a[..., 2]
for x0, y0, x1, y1 in ((240, 50, 282, 76), (240, 375, 282, 410), (88, 210, 110, 240), (412, 210, 434, 240)):
    sub = (R[y0:y1, x0:x1] > 150) & (B[y0:y1, x0:x1] < 80)
    keep[y0:y1, x0:x1] |= sub

def render(edge):
    L = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); dr = ImageDraw.Draw(L)
    def ann(r0, r1, col):
        dr.ellipse(((cx - r1) * SS, (cy - r1) * SS, (cx + r1) * SS, (cy + r1) * SS), fill=col + (255,))
        dr.ellipse(((cx - r0) * SS, (cy - r0) * SS, (cx + r0) * SS, (cy + r0) * SS), fill=(0, 0, 0, 0))
    if edge:
        ann(r_in - 0.3, r_out + 0.3, NAVY)
        L2 = Image.new('RGBA', L.size, (0, 0, 0, 0)); dr2 = ImageDraw.Draw(L2)
        r0, r1 = r_in + 1.0, r_out - 1.0
        dr2.ellipse(((cx - r1) * SS, (cy - r1) * SS, (cx + r1) * SS, (cy + r1) * SS), fill=GOLD + (255,))
        dr2.ellipse(((cx - r0) * SS, (cy - r0) * SS, (cx + r0) * SS, (cy + r0) * SS), fill=(0, 0, 0, 0))
        L = Image.alpha_composite(L, L2)
    else:
        ann(r_in - 0.3, r_out + 0.3, GOLD)
    L = L.resize((W, H), Image.LANCZOS)
    ov = np.asarray(L).astype(float)
    al = ov[..., 3:4] / 255 * (~keep)[..., None]
    out = a * (1 - al) + ov[..., :3] * al
    return Image.fromarray(out.astype(np.uint8))

def label(im, t, sub):
    im = im.resize((im.size[0] * 2, im.size[1] * 2), Image.LANCZOS).crop((150, 80, 900, 860))
    o = Image.new('RGB', (im.size[0], im.size[1] + 56), (8, 12, 22)); o.paste(im, (0, 56))
    d_ = ImageDraw.Draw(o); d_.text((14, 6), t, font=ImageFont.truetype(FS, 24), fill=GOLD)
    d_.text((14, 34), sub, font=ImageFont.truetype(FS, 15), fill=(160, 166, 178))
    return o
P = [label(shot, 'Today', 'Navy band between two fine gold lines'),
     label(render(False), 'A  Solid gold', 'The whole band in Aether gold'),
     label(render(True), 'B  Solid gold, navy edges', 'Gold band with a fine navy line each side')]
sheet = Image.new('RGB', (P[0].size[0] * 3 + 20, P[0].size[1]), (8, 12, 22))
for i, p in enumerate(P): sheet.paste(p, (i * (p.size[0] + 10), 0))
sheet.save('out_minimap_gold_ring.png')
print('ok')
