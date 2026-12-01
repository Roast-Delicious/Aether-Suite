# Minimap ring: solid gold, narrower (user, Dec 1 06:53: "try A but reduce the
# width"). The ring keeps hugging the map's edge; the outer part of today's
# band goes back to the game world behind it. Widths ~2/3 and ~1/2 of today's.
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
src = open('minimap_gold_ring.py').read()
exec(src[:src.index("P = [label(shot")])

# the old band, minus the buttons and the chevrons' gold: give the world back
band = (np.hypot(xs - cx, ys - cy) >= r_in - 0.5) & (np.hypot(xs - cx, ys - cy) <= r_out + 1.0) & ~keep
world = cv2.inpaint(cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2BGR), band.astype(np.uint8) * 255, 5, cv2.INPAINT_TELEA)
world = cv2.cvtColor(world, cv2.COLOR_BGR2RGB).astype(float)

def thin(width):
    L = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); dr = ImageDraw.Draw(L)
    r0, r1 = r_in - 0.3, r_in - 0.3 + width
    dr.ellipse(((cx - r1) * SS, (cy - r1) * SS, (cx + r1) * SS, (cy + r1) * SS), fill=GOLD + (255,))
    dr.ellipse(((cx - r0) * SS, (cy - r0) * SS, (cx + r0) * SS, (cy + r0) * SS), fill=(0, 0, 0, 0))
    L = L.resize((W, H), Image.LANCZOS)
    ov = np.asarray(L).astype(float)
    al = ov[..., 3:4] / 255 * (~keep)[..., None]
    out = world * (1 - al) + ov[..., :3] * al
    return Image.fromarray(out.astype(np.uint8))

P = [label(render(False), 'A  Solid gold (as before)', "Today's full width, about 9 px"),
     label(thin(6), 'A, narrower', 'About 6 px, hugging the map'),
     label(thin(4), 'A, narrowest', 'About 4 px')]
sheet = Image.new('RGB', (P[0].size[0] * 3 + 20, P[0].size[1]), (8, 12, 22))
for i, p in enumerate(P): sheet.paste(p, (i * (p.size[0] + 10), 0))
sheet.save('out_minimap_gold_thin.png')
thin(6).save('out_minimap_gold_thin_actual.png')
print('ok')
