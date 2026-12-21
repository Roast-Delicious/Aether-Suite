# Threat on the OUTER ring (user Dec 21 13:45: "can we have the inner blue
# ring take up all of the ring space, except of the outer ring that will act
# as a threat indicator? mockups"). Built on the user's 11:25 zoom, where the
# 3D model drew over everything, so the whole model square shows: the face
# glow grows out to the crest's edge, the dark band goes, and the outer ring
# carries the threat state. The model square stays as it is (its corners reach
# the crest's edge, under the ring), so the shoulders end in a straight line
# inside the bigger circle: shown as it would look.
#   A  thin threat ring (3 units), no gold line
#   B  thicker threat ring (6 units) with the gold line inside it
#   C  B, with the face glow carried down under the shoulders' edge (a soft
#      dark floor, so the cut reads as the bottom of a bust)
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
SRC = sys.argv[1]
im = np.array(Image.open(SRC).convert('RGB')).astype(np.float32)
NOW = im.copy()
H, W = im.shape[:2]
CX, CY, RG, RO = 330, 345, 173, 245          # centre, gold ring (= model square half-side), crest edge
U = RO / 40.0                                # zoom px per game unit (crest radius 40 units)
yy, xx = np.mgrid[0:H, 0:W]
r = np.hypot(xx - CX, yy - CY)
# the old gold ring (r = RG) isn't part of the model: paint it out first
goldish = (np.abs(r - RG) < 6) & (im[..., 0] > 110) & (im[..., 1] > 70) & (im[..., 2] < 110) & (im[..., 0] > im[..., 2] + 50)
im = cv2.inpaint(np.clip(im, 0, 255).astype(np.uint8), (cv2.dilate(goldish.astype(np.uint8), np.ones((3, 3), np.uint8)) * 255), 4, cv2.INPAINT_TELEA).astype(np.float32)
inSq = (np.abs(xx - CX) <= RG) & (np.abs(yy - CY) <= RG)
sat = im[..., 2] - np.maximum(im[..., 0], im[..., 1])
lum = im.mean(2)
blueBG = (sat > 30) | ((sat > 12) & (lum < 110))          # the old glow and its navy edge, not the white hair
nearBlack = im.max(2) < 40
model = inSq & ~blueBG & ((r < RG - 3) | ((r < 212) & ~nearBlack))
model = cv2.morphologyEx(model.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
band = np.abs(r - RG) < 7                     # the old gold line: model only where the shoulders cross it
off = model & ~band
closed = cv2.morphologyEx(off.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((17, 17), np.uint8)) > 0
model = off | (band & closed & inSq)
ON_TOP = [(330, 590, 68), (578, 340, 66)]    # level badge, bow medallion (on top in game)
top = np.zeros((H, W), bool)
for bx, by, br in ON_TOP: top |= np.hypot(xx - bx, yy - by) < br

BLUE, AMBER, RED = (77, 166, 255), (255, 128, 30), (235, 50, 45)
def build(ring_u, gold, ring_col, floor=False):
    out = im.copy()
    rf = RO - ring_u * U
    t = np.clip(r / rf, 0, 1)[..., None]
    glow = np.array([110, 190, 250]) * (1 - t) ** 0.8 + np.array([22, 60, 125]) * (1 - (1 - t) ** 0.8)
    face = r < rf
    out[face] = glow[face]
    if floor:                                 # a soft dark floor under the bust's straight edge
        below = face & (yy > CY + RG - 4)
        k = np.clip((yy - (CY + RG - 4)) / 20.0, 0, 1)[..., None]
        out[below] = (out * (1 - 0.55 * k) + np.array([10, 20, 40]) * 0.55 * k)[below]
    out[model] = im[model]
    ring = (r >= rf) & (r <= RO)
    out[ring] = ring_col
    out[(r >= RO - 0.7 * U) & (r <= RO)] = np.array(ring_col) * 0.75      # a darker outer lip
    if gold:
        out[(r >= rf - 0.5 * U) & (r < rf + 0.1 * U)] = (205, 150, 40)
    out[top] = im[top]
    return out

def tile(a, label, f):
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).crop((40, 60, 700, 680))
    real = img.resize((int(img.width / 4.62), int(img.height / 4.62)), Image.LANCZOS)
    big = img.resize((330, 310), Image.LANCZOS)
    c = Image.new('RGB', (330 + 12 + real.width, 350), (16, 20, 32)); d = ImageDraw.Draw(c)
    c.paste(big, (0, 36)); c.paste(real, (342, 36 + 310 - real.height))
    d.text((0, 4), label, fill=(255, 176, 0), font=f)
    return c

f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
fs = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 17)
rows = [
    [(NOW, "Now (11:25, model over all)"), (build(3, False, BLUE), "A  thin ring, safe"), (build(6, True, BLUE), "B  thick ring + gold, safe"), (build(6, True, BLUE, True), "C  B + soft floor, safe")],
    [(build(3, False, RED), "A  aggro (red)"), (build(6, True, AMBER), "B  getting close (amber)"), (build(6, True, RED), "B  aggro (red)"), (build(6, True, RED, True), "C  aggro (red)")],
]
tiles = [[tile(a, l, f) for a, l in row] for row in rows]
tw, th = tiles[0][0].size
out = Image.new('RGB', (4 * tw + 50, 2 * th + 70), (16, 20, 32)); d = ImageDraw.Draw(out)
for ri, row in enumerate(tiles):
    for ci, t in enumerate(row): out.paste(t, (10 + ci * (tw + 10), 10 + ri * (th + 10)))
d.text((10, 2 * th + 32), "Each: zoom, and real size beside it. The shoulders' straight edge is the 3D model's square: it stays inside the bigger circle.", fill=(200, 205, 215), font=fs)
out.save('/mnt/user-data/outputs/threat_outer_ring.png'); print(out.size)
