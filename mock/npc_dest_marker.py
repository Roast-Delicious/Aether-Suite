# The destination's marker (user Dec 16 06:22: "if there is a marker for an
# npc after it's selected, it's not very visible"). Now: the waypoint star,
# 18 px at half strength (so icons under it show). Proposed: the star of the
# place you have directions to stands out: full strength, bigger, a slow gold
# pulse, and the NPC's name under it; other waypoints stay faded.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
FD = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-'
def F(w, s): return ImageFont.truetype(FD + w + '.ttf', s)
M = '/home/claude/aether-suite/AetherHub/Media/'
def art(n):
    a = np.array(Image.open(M + n + '.tga').convert('RGBA')).astype(np.float32) / 255
    return a[..., 3] if a[..., 3].max() > 0 else a[..., 0]
def star(img, cx, cy, size, alpha, glow=0.0):
    out = np.array(img).astype(np.float32) / 255
    for name, col, a_ in (('wp_glow', (1, 0.69, 0), glow), ('wp_disc', (0.075, 0.157, 0.29), alpha * 0.92),
                          ('wp_ring', (1, 0.69, 0), alpha), ('wp_star', (1, 0.69, 0), alpha)):
        if a_ <= 0: continue
        s = size * (2.4 if name == 'wp_glow' else 1)
        t = Image.fromarray((art(name) * 255).astype(np.uint8)).resize((int(s), int(s)), Image.LANCZOS)
        m = np.array(t).astype(np.float32) / 255 * a_
        x0, y0 = int(cx - s / 2), int(cy - s / 2)
        reg = out[y0:y0 + m.shape[0], x0:x0 + m.shape[1], :3]
        if name == 'wp_glow':
            reg += np.array(col) * m[..., None] * 0.9
        else:
            reg[:] = reg * (1 - m[..., None]) + np.array(col) * m[..., None]
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))
src = Image.open('/mnt/user-data/uploads/2f433c78-image.png').convert('RGB')
crop = src.crop((420, 420, 860, 720))            # the Great Forge / Tinker Town on the map
W, H = crop.size
img = Image.new('RGB', (W * 2 + 30, H + 60), (8, 12, 20))
d = ImageDraw.Draw(img)
# the destination: an NPC icon near (610, 523) in the screenshot -> (190, 103) in the crop
cx, cy = 612 - 420, 523 - 420
a = star(crop.copy(), cx, cy, 18 * 1.05, 0.5)
b = star(crop.copy(), cx, cy, 28, 1.0, glow=0.75)
db = ImageDraw.Draw(b)
f = F('SemiBold', 15)
tw = db.textlength("Jormund Stonebrow", font=f)
db.text((cx - tw / 2, cy + 18), "Jormund Stonebrow", font=f, fill=(255, 214, 120), stroke_width=2, stroke_fill=(0, 0, 0))
img.paste(a, (0, 50)); img.paste(b, (W + 30, 50))
d.text((8, 12), "Now: faded, small", font=F('SemiBold', 22), fill=(255, 176, 0))
d.text((W + 38, 12), "Proposed: your destination stands out", font=F('SemiBold', 22), fill=(255, 176, 0))
img = img.resize((img.width * 2, img.height * 2), Image.LANCZOS)
img.save('/home/claude/mk/npc_dest_marker.png'); print('ok')
