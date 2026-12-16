# The cast strip's crest end (user Dec 15 17:36 clip, Bolt of Silk Cloth: "the
# line on the left side of the cast bar is pretty jarring. ... fade out the
# flame, or make the origin smaller?"). The shipped art stacked as in game
# (castbar_ingame_preview.py), with a start mask: Now (hard edge), A fades in
# over the first 30 units, B fades in and narrows to a point (a wedge).
import numpy as np, sys
exec(open('/home/claude/aether-suite/mock/castbar_ingame_preview.py').read().split("rows = [")[0])
from PIL import Image, ImageDraw, ImageFont
FD = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-'
xs = (np.arange(W) - CX) / U
ys = (np.arange(H)[:, None] - CY) / U
LEN = 30.0
def start_mask(kind):
    t = np.clip((xs - X0) / LEN, 0, 1)[None, :] * np.ones((H, 1))
    if kind == 'now': return np.ones((H, W))
    ramp = t ** 1.3
    if kind == 'A': return ramp
    half = 1.5 + (20 - 1.5) * t ** 0.8                     # the allowed half height grows from a point
    wedge = np.clip((half - np.abs(ys - MID)) / 2.0, 0, 1)
    return ramp * wedge
_orig_place = place
def frame_masked(prog, color, t, kind):
    global place
    m = start_mask(kind)
    def masked(*a, **k): return _orig_place(*a, **k) * m
    # the head (halo, hot spot) stays unmasked so the spark still shows at the start
    src = frame.__code__
    place = masked
    try:
        img = frame(prog, color, t)
    finally:
        place = _orig_place
    return img
CAP = ImageFont.truetype(FD + 'SemiBold.ttf', 22)
tiles = []
for kind, title in (('now', 'Now'), ('A', 'A: fades in'), ('B', 'B: fades in, narrows to a point')):
    row = [frame_masked(p, (1, 0.69, 0), tt, kind)[45:160, 120:640] for p, tt in ((0.12, 1.0), (0.5, 2.0))]
    im = Image.fromarray((np.hstack(row) * 255).astype(np.uint8)).resize((1040 * 2 // 2 * 2 // 2, 100 * 2 // 2 * 2 // 2))
    im = Image.fromarray((np.hstack(row) * 255).astype(np.uint8))
    im = im.resize((im.width * 3 // 2, im.height * 3 // 2), Image.LANCZOS)
    t = Image.new('RGB', (im.width, im.height + 34), (16, 18, 24)); ImageDraw.Draw(t).text((10, 6), title, font=CAP, fill=(255, 176, 0)); t.paste(im, (0, 34))
    tiles.append(t)
out = Image.new('RGB', (tiles[0].width, sum(t.height + 6 for t in tiles)), (10, 11, 14)); y = 0
for t in tiles: out.paste(t, (0, y)); y += t.height + 6
out.save('/home/claude/mk/castbar_origin.png'); print(out.size)
