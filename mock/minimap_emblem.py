# The emblem above the minimap (user Dec 20 10:24: "Thoughts on either recoloring
# the swords and shield or getting rid of it?"). Since the ring became a sun and
# a moon, the flame swords + navy shield + smoke (Dec 1-4) sit where the sun's
# rays and arcs rise at the top and fight them in color (gold, blue, white
# fire against sunlight; against the white moon at night). On the user's
# Menethil shot (refs/sun_arcs_ingame_1228.png):
#   Now
#   E0 Gone: the ring is the emblem (my pick)
#   E1 Sunlit by day: swords and rim in the sun's light, the shield stays navy
#   E2 Moonlit by night: the same in moon-white
# Usage: python3 -I minimap_emblem.py out.png
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
OUT_E = sys.argv[1]
full = np.asarray(Image.open(R + 'refs/sun_arcs_ingame_1228.png').convert('RGB')).astype(np.float32)
X0, Y0, W_, H_ = 2180, 0, 380, 300
fr = full[Y0:Y0 + H_, X0:X0 + W_].copy()
# the emblem: inside its box, the pixels that aren't ground (bright, or saturated gold, or the navy shield)
bx0, by0, bx1, by1 = 2340 - X0, 4, 2410 - X0, 80
hsv = cv2.cvtColor(fr.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
box = np.zeros(fr.shape[:2], bool); box[by0:by1, bx0:bx1] = True
lum = fr.mean(2)
gold = (hsv[..., 0] > 12) & (hsv[..., 0] < 32) & (hsv[..., 1] > 150) & (hsv[..., 2] > 150)
white = (lum > 170) & (hsv[..., 1] < 90)
navy = (fr[..., 2] > fr[..., 0] + 25) & (fr[..., 2] > 60)
smoke = (lum > 120) & (hsv[..., 1] < 70)
# the ring and its rays below the emblem stay out of the mask
yy, xx = np.mgrid[0:H_, 0:W_]
ring_cy = 230 - Y0
em = box & (gold | white | navy | smoke | ((lum > 85) & (hsv[..., 1] < 80))) & (yy < 77)
em = cv2.dilate(em.astype(np.uint8), np.ones((3, 3), np.uint8), 3)
gone = cv2.inpaint(fr.astype(np.uint8), em, 6, cv2.INPAINT_TELEA).astype(np.float32)
def recolor(c_lit, c_rim):
    out = fr.copy()
    m = box & (yy < 66)
    g = m & gold
    w = m & (white | smoke)
    L = lum[..., None] / 255
    out[g] = (np.clip(L[g] * 1.25, 0, 1) * np.array(c_rim) * 255)
    out[w] = (np.clip(0.35 + 0.75 * L[w], 0, 1) * np.array(c_lit) * 255)
    return out
SUN, SUNW = [1.0, 0.88, 0.48], [1.0, 0.95, 0.78]
MOON, MOONW = [0.81, 0.86, 0.94], [0.95, 0.97, 1.0]
# Dec 20 10:26 (user: "How about E2, but the white would be the color of the sun?"): E3 = E2's
# silver rim and navy shield, the swords (and their smoke) in the sun's color
E3 = len(sys.argv) > 2 and sys.argv[2] == 'e3'
tiles = [('Now', fr), ('E0 Gone (my pick)', gone), ('E1 Sunlit by day', recolor(SUNW, SUN)), ('E2 Moonlit by night', recolor(MOONW, MOON))]
if E3: tiles = [('Now', fr), ('E2 Moonlit by night', recolor(MOONW, MOON)), ('E3 E2 with sun-colored swords', recolor(SUN, MOON)), ('E1 Sunlit by day', recolor(SUNW, SUN))]
font = ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf', 19)
Z = 2
outs = []
for name, img in tiles:
    t = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).crop((60, 0, 320, 200)).resize((260 * Z, 200 * Z), Image.BICUBIC)
    d = ImageDraw.Draw(t); d.rectangle((0, 0, 260 * Z, 27), fill=(8, 16, 34)); d.text((8, 3), name + ' (2x)', font=font, fill=(255, 176, 0))
    outs.append(np.asarray(t))
row1 = np.concatenate([outs[0], np.zeros((400, 6, 3), np.uint8), outs[1]], 1)
row2 = np.concatenate([outs[2], np.zeros((400, 6, 3), np.uint8), outs[3]], 1)
Image.fromarray(np.concatenate([row1, np.zeros((6, row1.shape[1], 3), np.uint8), row2], 0)).save(OUT_E)
