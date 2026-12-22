"""Health texture from the user's clip (20:03): a glossy, rolling red 3D
surface (Pexels 11727415, ref/red_velvet_waves.mp4), recolored to the
'redclip' blood red of the last mockup, poured into the approved slosh bar.
Mana stays B with the stretched dark ending.

Two scales:
  'true'   the clip's full width cut to the bar's shape (big soft swells)
  'squash' a taller band squeezed 3x down: the highlights lie along the
           tube like light on a liquid in glass
"""
import numpy as np, subprocess, sys
from PIL import Image
sys.path.insert(0, '/home/claude/aether-suite/mock')
import frames_blood_health as BH

RAW = np.fromfile('/tmp/velvet640.raw', np.uint8).reshape(-1, 360, 640, 3)
CF = 30                                   # 1 s cross-fade end into start
NL = len(RAW) - CF
LO, MID, HI = (np.array(c, np.float32) for c in ((18, 0, 2), (150, 10, 16), (255, 150, 140)))
MODE = 'true'

def frame(i):
    if i < CF:
        a = i / CF
        return RAW[i].astype(np.float32) * a + RAW[NL + i].astype(np.float32) * (1 - a)
    return RAW[i].astype(np.float32)

def recolor(img):
    sh = np.clip((img[..., 0] - 132) / 85.0, 0, 1)            # the red channel holds the shading
    sp = np.clip((img[..., 1] - 22) / 90.0, 0, 1) ** 1.3      # green/blue hold the gloss
    col = LO + (MID - LO) * (0.25 + 0.75 * np.clip(sh / 0.6, 0, 1)[..., None] ** 0.8)
    col = col + (np.clip((sh - 0.6) / 0.4, 0, 1) * 0.45)[..., None] * (HI - col)
    return col + sp[..., None] * (HI - col) * 0.9

_C = {}
def texture(kind, t, w, h):
    fi = int(t * 30 * 0.6) % NL          # played a little slower
    key = (MODE, fi, w, h)
    if key not in _C:
        src = frame(fi)
        if MODE == 'true':
            band = int(round(640 * h / w)); y0 = 200
        else:
            band = int(round(640 * h / w * 3)); y0 = 170
        crop = np.clip(src[y0:y0 + band], 0, 255).astype(np.uint8)
        img = np.array(Image.fromarray(crop).resize((w * BH.K, h * BH.K), Image.LANCZOS)).astype(np.float32)
        _C.clear(); _C[key] = recolor(img)
    return _C[key]
BH.texture = texture
