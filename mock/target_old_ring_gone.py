# Dec 23 (user's 02:07 clip): the target's circle with the leftover gold ring
# (now) and without it (fix). The shipped water art and gold line are drawn
# where the game draws them, on a frame of the clip.
#   python3 mock/target_old_ring_gone.py <frame.png> <out.png>
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(H, '..', 'AetherHub', 'Media')
im = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
def tga(n): return np.asarray(Image.open(os.path.join(M, n)).convert('RGBA')).astype(np.float32) / 255
def over(img, art, cx, cy, size, tint=(1, 1, 1), keep=None):
    h, w = img.shape[:2]; k = size / art.shape[0]
    a = art.copy(); a[..., :3] *= a[..., 3:]
    if k < 1: a = cv2.GaussianBlur(a, (0, 0), 0.35 / k)
    A = np.float32([[k, 0, cx - size / 2], [0, k, cy - size / 2]])
    a = cv2.warpAffine(a, A, (w, h), flags=cv2.INTER_LINEAR)
    al = a[..., 3:] * (1 if keep is None else (1 - keep[..., None]))
    rgb = a[..., :3] * 255 * np.array(tint) * (1 if keep is None else (1 - keep[..., None]))
    return img * (1 - al) + rgb
def fix(img, cx, cy, R, badge):
    keep = np.zeros(img.shape[:2], np.float32)
    for bx, by, r in badge:
        pts = np.array([[bx + r * np.sin(a), by - r * np.cos(a)] for a in np.arange(6) * np.pi / 3])
        cv2.fillPoly(keep, [np.round(pts).astype(np.int32)], 1.0)
    # what the old ring's soft outer edge covered: the ground just outside it
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]; rr = np.hypot(xx + .5 - cx, yy + .5 - cy)
    m = ((rr > R - 3) & (rr < R + 2.2) & (keep < .5)).astype(np.uint8)
    out = cv2.inpaint(img.clip(0, 255).astype(np.uint8), m, 3, cv2.INPAINT_TELEA).astype(np.float32)
    out = over(out, tga('thr_water.tga')[0:256, 0:256], cx, cy, 2 * R * 1.25, keep=keep)
    return over(out, tga('crest80_gold.tga'), cx, cy, 2 * R * .8 / .97, (1, .69, 0), keep)
if __name__ == '__main__':
    T = (1459.8, 1083.3, 48.4)
    b = 13.4
    out = fix(im, *T, [(T[0], T[1] + 48.2, b), (T[0] + 24.6, T[1] - 42.6, b)])
    box = (1180, 1015, 1530, 1155); Z = 3
    def crop(a): return Image.fromarray(a[box[1]:box[3], box[0]:box[2]].clip(0, 255).astype(np.uint8)).resize(((box[2] - box[0]) * Z, (box[3] - box[1]) * Z), Image.LANCZOS)
    A, B = crop(im), crop(out); f = ImageFont.truetype(os.path.join(M, 'Fonts', 'FiraSans-Bold.ttf'), 34)
    W = Image.new('RGB', (A.width, 2 * (A.height + 56)), (11, 14, 22)); d = ImageDraw.Draw(W)
    for i, (p, t) in enumerate(((A, 'Now: leftover gold ring on top of the water ring'), (B, 'Fixed: just the water ring, like yours'))):
        y = i * (A.height + 56); d.text((20, y + 8), t, font=f, fill=(255, 176, 0)); W.paste(p, (0, y + 56))
    W.save(sys.argv[2])
