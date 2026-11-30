# Flat minimap ring and flat gold chevrons (user, Nov 30 14:41-14:42: "the
# ring is beveled ... mockups without the bevel and with flat art chevron
# options"). Built on the minimap from the user's 07:57 video and the
# spellbook screenshot (13:25).
import numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFont
MM = '/home/claude/vid/flat/mm_src.png'
SB = '/mnt/user-data/uploads/66f59f0b-image.png'
FONT = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-Bold.ttf'
GOLD, BLUE, NAVY, RING2, DEEP = (255, 176, 0), (77, 166, 255), (19, 38, 70), (40, 80, 150), (10, 18, 36)
S = 8
CX, CY, R_OUT, BAND = 183, 187, 139, 8             # the ring in the minimap crop (blue band 8 px)
BUTTONS = [(87, 92), (278, 92), (112, 307)]          # tracking, sun, the orb: kept on top of the ring
CHEVS = [("up", 183, 36), ("down", 183, 342), ("left", 31, 191), ("right", 333, 191)]

def inpaint(im, boxes):
    a = np.asarray(im)[..., ::-1].copy(); m = np.zeros(a.shape[:2], np.uint8)
    for x0, y0, x1, y1 in boxes: m[y0:y1, x0:x1] = 255
    return Image.fromarray(cv2.inpaint(a, m, 7, cv2.INPAINT_TELEA)[..., ::-1])

mm = Image.open(MM).convert('RGB')
def inpaint_ring(im, boxes, r0, r1):
    a = np.asarray(im)[..., ::-1].copy(); m = np.zeros(a.shape[:2], np.uint8)
    cv2.circle(m, (CX, CY), (r0 + r1) // 2, 255, r1 - r0 + 1)          # the old bevel's outer shadow
    for x0, y0, x1, y1 in boxes: m[y0:y1, x0:x1] = 255
    for bx, by in BUTTONS: cv2.circle(m, (bx, by), 19, 0, -1)          # leave the round buttons alone
    return Image.fromarray(cv2.inpaint(a, m, 7, cv2.INPAINT_TELEA)[..., ::-1])
mm_clean = inpaint_ring(mm, [(166, 24, 202, 50), (166, 326, 202, 356), (16, 174, 48, 208), (318, 174, 350, 208)], R_OUT - 1, R_OUT + 7)
sb = Image.open(SB).convert('RGB')
sb_clean = inpaint(sb, [(442, 27, 470, 50)])

def layer(w, h): return Image.new('RGBA', (int(w * S), int(h * S)), (0, 0, 0, 0))
def put(im, L, cx, cy, w, h):
    sm = L.convert('RGBa').resize((int(w), int(h)), Image.LANCZOS).convert('RGBA')
    im.paste(sm, (int(round(cx - w / 2)), int(round(cy - h / 2))), sm)

def flat_ring(im):
    W = (R_OUT + 4) * 2
    L = layer(W, W); d = ImageDraw.Draw(L); c = W * S / 2
    ro, ri = R_OUT * S, (R_OUT - BAND) * S
    # wipe the old bevel (and its shadow) with the map's dark edge first
    d.ellipse((c - (R_OUT + 2) * S, c - (R_OUT + 2) * S, c + (R_OUT + 2) * S, c + (R_OUT + 2) * S), outline=(0, 0, 0, 0))
    d.ellipse((c - ro, c - ro, c + ro, c + ro), fill=BLUE + (255,))
    d.ellipse((c - ri, c - ri, c + ri, c + ri), fill=(0, 0, 0, 0))
    # the inner circle: restore the map by punching through (alpha 0 keeps the screenshot)
    put(im, L, CX, CY, W, W)
    # cover the old inner shadow ring with the map black, a thin band just inside
    d2 = ImageDraw.Draw(im)
    for r in range(R_OUT - BAND - 3, R_OUT - BAND):
        d2.ellipse((CX - r, CY - r, CX + r, CY + r), outline=(0, 0, 0))
    # the outer navy shadow of the old bevel: blend it away with the world around it
    for r in range(R_OUT + 1, R_OUT + 5):
        pass
    # the round buttons sit on the ring: put them back on top
    for bx, by in BUTTONS:
        m = Image.new('L', mm.size, 0); ImageDraw.Draw(m).ellipse((bx - 19, by - 19, bx + 19, by + 19), fill=255)
        im.paste(mm, (0, 0), m)

def chev_shape(d, cx, cy, size, color, w, double=True):
    # one or two "^" strokes, rounded ends; pointing up (rotated later)
    h = size * 0.42
    offs = (-size * 0.18, size * 0.18) if double else (0,)
    for oy in offs:
        pts = [(cx - size / 2, cy + oy + h / 2), (cx, cy + oy - h / 2), (cx + size / 2, cy + oy + h / 2)]
        d.line(pts, fill=color, width=int(w), joint="curve")
        for p in (pts[0], pts[2]): d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=color)

ROT = {"up": 0, "down": 180, "left": 90, "right": -90}
def chevron(im, kind, dirn, cx, cy, size):
    B = size * 2.0
    L = layer(B, B); d = ImageDraw.Draw(L); c = B * S / 2
    if kind == "double":
        chev_shape(d, c, c, size * S, (0, 0, 0, 150), size * 0.30 * S)          # soft dark edge for busy backgrounds
        chev_shape(d, c, c, size * S, GOLD + (255,), size * 0.19 * S)
    elif kind == "single":
        chev_shape(d, c, c + size * 0.05 * S, size * S, (0, 0, 0, 150), size * 0.32 * S, double=False)
        chev_shape(d, c, c + size * 0.05 * S, size * S, GOLD + (255,), size * 0.21 * S, double=False)
    else:   # coin
        r = size * 0.78 * S
        d.ellipse((c - r, c - r, c + r, c + r), fill=NAVY + (255,), outline=RING2 + (255,), width=int(size * 0.09 * S))
        chev_shape(d, c, c + size * 0.05 * S, size * 0.62 * S, GOLD + (255,), size * 0.15 * S)
    L = L.rotate(ROT[dirn], resample=Image.BICUBIC)
    put(im, L, cx, cy, B, B)

OPTS = [("A", "Flat ring, flat double chevrons", "double"), ("B", "Flat ring, single chevrons", "single"),
        ("C", "Flat ring, chevrons on navy coins", "coin")]
lab = ImageFont.truetype(FONT, 22); small = ImageFont.truetype(FONT, 16)
mmw, mmh = mm.size
sbc = (400, 14, 520, 74)                         # window top, around the chevron
Z = 2
cols = [("Now", None)] + [(k + "  " + n, kind) for k, n, kind in OPTS]
tile_w, tile_h = mmw * Z, mmh * Z
sheet = Image.new('RGB', (len(cols) * (tile_w + 20) + 20, tile_h + (sbc[3] - sbc[1]) * 4 + 120), (24, 26, 32))
sd = ImageDraw.Draw(sheet)
sd.text((20, 10), "Minimap ring and chevrons at 2x; a window's top chevron (spellbook) at 4x below", font=small, fill=(200, 204, 212))
for i, (name, kind) in enumerate(cols):
    x = 20 + i * (tile_w + 20)
    if kind is None:
        m, s = mm, sb
    else:
        m = mm_clean.copy(); flat_ring(m)
        for dirn, cx, cy in CHEVS: chevron(m, kind, dirn, cx, cy, 22)
        s = sb_clean.copy(); chevron(s, kind, "up", 456, 39, 22)
        m.save('out_flat_mm_%s.png' % name[0]); s.save('out_flat_win_%s.png' % name[0])
    sd.text((x, 34), name, font=lab, fill=(230, 232, 238))
    sheet.paste(m.resize((tile_w, tile_h), Image.LANCZOS), (x, 64))
    w = s.crop(sbc).resize(((sbc[2] - sbc[0]) * 4, (sbc[3] - sbc[1]) * 4), Image.LANCZOS)
    sheet.paste(w, (x, 64 + tile_h + 16))
sheet.save('out_flat_ring_chev.png')
print("ok")
