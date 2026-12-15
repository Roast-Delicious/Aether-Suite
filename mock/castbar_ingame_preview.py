# Preview of the cast strip as the game will stack it: the real art from
# tools/gen_cast_art.py, laid out and blended as AetherFrames' Cast block does
# (sizes in UI units, masks, ADD layers), on the user's screenshot.
import numpy as np, sys
from PIL import Image
MED = '/home/claude/aether-suite/AetherHub/Media/'
SHOT = Image.open('/mnt/user-data/uploads/526336c3-image.png').convert('RGB')
BOX = (860, 1105, 1260, 1275); K = 2
U = 53 / 40.0 * K
BG = np.array(SHOT.crop(BOX).resize(((BOX[2] - BOX[0]) * K, (BOX[3] - BOX[1]) * K), Image.LANCZOS)).astype(np.float32) / 255
H, W = BG.shape[:2]
CX, CY = 77.7 * K, 96.7 * K
def art(n): return np.array(Image.open(MED + n + '.tga'))[..., 3].astype(np.float32) / 255
def place(a, x0, y0, w, h, u0=0.0, u1=1.0, tile=False):
    """a (texture alpha) drawn on the rect (UI units from the crest center), u range."""
    out = np.zeros((H, W), np.float32)
    X0, Y0 = int(round(CX + x0 * U)), int(round(CY + y0 * U)); X1, Y1 = int(round(CX + (x0 + w) * U)), int(round(CY + (y0 + h) * U))
    if X1 <= X0 or Y1 <= Y0: return out
    th, tw = a.shape
    xs = (np.arange(X1 - X0) + 0.5) / (X1 - X0); us = u0 + xs * (u1 - u0)
    ix = ((us % 1.0) * tw).astype(int) if tile else np.clip((us * tw).astype(int), 0, tw - 1)
    iy = np.clip(((np.arange(Y1 - Y0) + 0.5) / (Y1 - Y0) * th).astype(int), 0, th - 1)
    out[max(0, Y0):Y1, max(0, X0):X1] = a[iy][:, ix][max(0, -Y0):, max(0, -X0):][:Y1 - max(0, Y0), :X1 - max(0, X0)]
    return out
CAP_TOP = -27.5
X0, W0, CH = 27.6, 224 - 12 - 27.6, 13
TOP = CAP_TOP - 3 - CH; MID = TOP + CH / 2
def frame(prog, color, t):
    img = BG.copy()
    head = X0 + W0 * prog
    span = W0 / 64
    upto = np.zeros((H, W), np.float32); upto[:, :int(CX + head * U)] = 1
    ramp = np.zeros((H, W), np.float32)
    xs = (np.arange(W) - CX) / U
    ramp[:] = np.clip((xs - (head - 50)) / 50, 0, 1) * (xs <= head)
    c = np.array(color, np.float32)
    def over(a, col, k=1.0): nonlocal img; img = img * (1 - a[..., None] * k) + np.array(col) * a[..., None] * k
    def add(a, col, k=1.0): nonlocal img; img = img + np.array(col) * a[..., None] * k
    dark = (0.02, 0.027, 0.05)
    over(place(art('cast_smoke'), X0, MID - 9, W0, 18, -t * 0.12, -t * 0.12 + span, True) * upto * np.clip(0.4 + 0.6 * (xs - X0) / W0, 0.4, 1)[None, :], dark, 0.88)
    over(place(art('cast_lead'), head, MID - 9, 32, 18), dark, 0.88)
    add(place(art('cast_glow'), X0, MID - 13, W0, 26, 0, span, True) * upto, c, 0.45)
    body = place(art('cast_flame'), X0, MID - 8, W0, 16, t * 0.55, t * 0.55 + span, True) * upto
    grad = np.clip(0.12 + 0.88 * (xs - X0) / W0, 0.12, 1)[None, :]
    over(body * grad, c)
    add(place(art('cast_trail'), head - 50, MID - 6, 50, 12) * upto, c + (1 - c) * 0.45)
    over(place(art('cast_flares'), X0, MID - 16, W0, 32, t * 0.07, t * 0.07 + span, True) * upto * ramp, c + (1 - c) * 0.15, 1.0)
    add(place(art('cast_head'), head - 17, MID - 13, 34, 26), c, 0.55)
    add(place(art('cast_head'), head - 7.5, MID - 6.5, 15, 13), c + (1 - c) * 0.85, 0.9)
    return np.clip(img, 0, 1)
rows = [frame(p, col, t) for p, col, t in ((0.35, (1, 0.69, 0), 1.0), (0.6, (0.5, 1, 1), 2.0), (0.8, (0.3, 1, 0.3), 3.0), (0.55, (0.5, 0.5, 1), 4.0))]
Image.fromarray((np.vstack(rows) * 255).astype(np.uint8)).save('/home/claude/mk/castbar_ingame_preview.png')
